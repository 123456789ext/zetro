#!/usr/bin/env python3
"""ORBIT CRAFT Hub — lightweight launcher scaffold."""
import json
import os
import shutil
import subprocess
import tkinter as tk
from tkinter import messagebox
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CATALOG = ROOT / "apps.json"

def load_apps():
    try:
        return json.loads(CATALOG.read_text(encoding="utf-8"))["applications"]
    except Exception as exc:
        messagebox.showerror("ORBIT CRAFT", f"Impossible de lire apps.json : {exc}")
        return []

class Hub(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ORBIT CRAFT")
        self.geometry("760x540")
        self.minsize(620, 420)
        self.configure(bg="#10131d")
        self.apps = load_apps()
        self._build()

    def _build(self):
        header = tk.Frame(self, bg="#10131d", padx=24, pady=20)
        header.pack(fill="x")
        tk.Label(header, text="ORBIT CRAFT", fg="#ffffff", bg="#10131d",
                 font=("Sans", 24, "bold")).pack(anchor="w")
        tk.Label(header, text="Creative tools for Linux", fg="#9ca9c8",
                 bg="#10131d", font=("Sans", 11)).pack(anchor="w", pady=(3, 0))

        body = tk.Frame(self, bg="#10131d", padx=20, pady=4)
        body.pack(fill="both", expand=True)
        canvas = tk.Canvas(body, bg="#10131d", highlightthickness=0)
        scrollbar = tk.Scrollbar(body, orient="vertical", command=canvas.yview)
        listing = tk.Frame(canvas, bg="#10131d")
        listing.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=listing, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for app in self.apps:
            self._app_row(listing, app)

        footer = tk.Label(self, text="Version 0.1.0 • Projet en développement",
                          fg="#77819b", bg="#10131d", pady=12)
        footer.pack(fill="x")

    def _app_row(self, parent, app):
        row = tk.Frame(parent, bg="#1a2030", padx=14, pady=11)
        row.pack(fill="x", pady=5)
        info = tk.Frame(row, bg="#1a2030")
        info.pack(side="left", fill="x", expand=True)
        tk.Label(info, text=app["name"], fg="#ffffff", bg="#1a2030",
                 font=("Sans", 11, "bold")).pack(anchor="w")
        tk.Label(info, text=app["description"], fg="#aab4ca",
                 bg="#1a2030", font=("Sans", 9)).pack(anchor="w", pady=(3, 0))
        command = app.get("command")
        installed = bool(command and shutil.which(command))
        if installed:
            label, state = "Ouvrir", "ready"
        else:
            label, state = "En préparation", "planned"
        button = tk.Button(row, text=label, command=lambda a=app: self.launch(a),
                           state=("normal" if installed else "disabled"),
                           bg="#29344d", fg="#ffffff", activebackground="#405477",
                           activeforeground="#ffffff", relief="flat", padx=12, pady=6)
        button.pack(side="right", padx=(12, 0))

    def launch(self, app):
        command = app.get("command")
        if not command or not shutil.which(command):
            messagebox.showinfo("ORBIT CRAFT", "Cette application n'est pas encore installée.")
            return
        try:
            subprocess.Popen([command], start_new_session=True)
        except OSError as exc:
            messagebox.showerror("ORBIT CRAFT", str(exc))

if __name__ == "__main__":
    Hub().mainloop()
