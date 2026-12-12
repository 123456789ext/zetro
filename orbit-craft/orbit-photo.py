#!/usr/bin/env python3
"""ORBIT Photo — basic raster editor."""
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk, ImageOps, ImageEnhance, ImageFilter
from pathlib import Path

class Photo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ORBIT Photo")
        self.geometry("1000x700")
        self.configure(bg="#171b27")
        self.image = None
        self.path = None
        self.preview = None
        self._ui()

    def _ui(self):
        bar = tk.Frame(self, bg="#222a3b", padx=8, pady=8)
        bar.pack(fill="x")
        actions = [
            ("Ouvrir", self.open_image), ("Enregistrer", self.save_image),
            ("Rotation gauche", lambda: self.transform(lambda im: im.rotate(90, expand=True))),
            ("Rotation droite", lambda: self.transform(lambda im: im.rotate(-90, expand=True))),
            ("Miroir", lambda: self.transform(ImageOps.mirror)),
            ("Niveaux gris", lambda: self.transform(ImageOps.grayscale)),
            ("Flou", lambda: self.transform(lambda im: im.filter(ImageFilter.GaussianBlur(2)))),
            ("Annuler", self.undo),
        ]
        for label, fn in actions:
            tk.Button(bar, text=label, command=fn, bg="#35415b", fg="white",
                      activebackground="#526486", relief="flat", padx=9, pady=6).pack(side="left", padx=3)
        self.status = tk.Label(self, text="Ouvre une image pour commencer.", bg="#171b27", fg="#b9c5dc", anchor="w", padx=12)
        self.status.pack(side="bottom", fill="x", pady=8)
        self.canvas = tk.Canvas(self, bg="#10131b", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=12, pady=12)
        self.canvas.bind("<Configure>", lambda _e: self.render())

    def open_image(self):
        name = filedialog.askopenfilename(filetypes=[("Images", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.webp"), ("Tous les fichiers", "*")])
        if not name: return
        try:
            self.image = Image.open(name).convert("RGBA")
            self.path = Path(name)
            self.undo_image = self.image.copy()
            self.status.config(text=f"{self.path.name} — {self.image.width} × {self.image.height}")
            self.render()
        except Exception as exc:
            messagebox.showerror("ORBIT Photo", f"Impossible d'ouvrir l'image : {exc}")

    def transform(self, operation):
        if self.image is None:
            messagebox.showinfo("ORBIT Photo", "Ouvre d'abord une image.")
            return
        self.undo_image = self.image.copy()
        try:
            self.image = operation(self.image)
            self.status.config(text=f"Modifié — {self.image.width} × {self.image.height} pixels")
            self.render()
        except Exception as exc:
            messagebox.showerror("ORBIT Photo", str(exc))

    def undo(self):
        if getattr(self, "undo_image", None) is not None:
            self.image, self.undo_image = self.undo_image, self.image
            self.render()

    def save_image(self):
        if self.image is None:
            messagebox.showinfo("ORBIT Photo", "Aucune image à enregistrer.")
            return
        name = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG", "*.png"), ("JPEG", "*.jpg"), ("WEBP", "*.webp"), ("BMP", "*.bmp")])
        if not name: return
        try:
            out = self.image
            if Path(name).suffix.lower() in (".jpg", ".jpeg"):
                out = out.convert("RGB")
            out.save(name)
            self.status.config(text=f"Enregistré : {name}")
        except Exception as exc:
            messagebox.showerror("ORBIT Photo", f"Enregistrement impossible : {exc}")

    def render(self):
        self.canvas.delete("all")
        if self.image is None: return
        im = self.image.copy()
        im.thumbnail((max(1, self.canvas.winfo_width()-30), max(1, self.canvas.winfo_height()-30)))
        self.preview = ImageTk.PhotoImage(im)
        self.canvas.create_image(self.canvas.winfo_width()//2, self.canvas.winfo_height()//2, image=self.preview, anchor="center")

if __name__ == "__main__":
    Photo().mainloop()
