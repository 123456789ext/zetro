#!/usr/bin/env python3
"""ORBIT Converter: PE inspection and native rebuilds from source."""
import os, struct, subprocess, shutil, tempfile, pathlib, threading, re, tkinter as tk
from tkinter import ttk, filedialog, messagebox

def inspect_pe(path):
    d=pathlib.Path(path).read_bytes()
    if len(d)<64 or d[:2]!=b"MZ": raise ValueError("Signature MZ Windows absente.")
    off=struct.unpack_from("<I",d,0x3c)[0]
    if off+26>len(d) or d[off:off+4]!=b"PE\0\0": raise ValueError("Signature PE absente.")
    machine,nsec=struct.unpack_from("<HH",d,off+4)
    opt=off+24; magic=struct.unpack_from("<H",d,opt)[0]
    arch={0x14c:"x86 32 bits",0x8664:"x86_64 64 bits",0x1c0:"ARM",0xaa64:"ARM64"}.get(machine,f"inconnu 0x{machine:04x}")
    low=d.lower()
    dll=sorted(set(x.decode("ascii","ignore") for x in re.findall(rb"[A-Za-z0-9_.-]{3,}\.dll",d,re.I)))
    hints=[]
    if b"mscoree.dll" in low or b"bsjb" in low: hints.append(".NET probable : une recompilation depuis le code source est généralement nécessaire.")
    if b"pyinstaller" in low: hints.append("Application Python possiblement empaquetée avec PyInstaller.")
    if b"mingw" in low or b"libgcc" in low: hints.append("Indices de compilation MinGW.")
    if not hints: hints.append("Aucun indice de portage automatique fiable.")
    return [f"Architecture : {arch}",f"Format : {'PE32+' if magic==0x20b else 'PE32' if magic==0x10b else hex(magic)}",f"Sections : {nsec}",f"Taille : {len(d):,} octets","","Indices :"]+[" • "+x for x in hints]+["","DLL repérées :"]+([" • "+x for x in dll[:40]] or ["Aucune détectée"]) + ["","Cette analyse ne convertit pas l'EXE. Pour produire un binaire Linux natif, le code source est généralement indispensable."]

class App(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("ORBIT Converter"); self.geometry("820x590"); self.minsize(700,500); self.configure(bg="#111318")
        s=ttk.Style(self); s.theme_use("clam"); s.configure("TFrame",background="#111318"); s.configure("TLabel",background="#111318",foreground="#e9edf5"); s.configure("TButton",padding=8); s.configure("TNotebook",background="#111318"); s.configure("TNotebook.Tab",padding=(12,8))
        top=ttk.Frame(self,padding=16); top.pack(fill="x"); ttk.Label(top,text="ORBIT Converter",font=("Sans",20,"bold")).pack(anchor="w"); ttk.Label(top,text="Analyse Windows • compilation native Linux • paquet Debian",foreground="#aab3c2").pack(anchor="w")
        ttk.Label(self,text="Un fichier EXE seul ne peut généralement pas être transformé en programme Linux natif. Le code source est souvent nécessaire.",wraplength=780).pack(fill="x",padx=16,pady=8)
        tabs=ttk.Notebook(self); tabs.pack(fill="both",expand=True,padx=14,pady=8)
        a=ttk.Frame(tabs,padding=14); b=ttk.Frame(tabs,padding=14); tabs.add(a,text="Analyser un EXE"); tabs.add(b,text="Compiler le code source")
        self.exe=tk.StringVar(); r=ttk.Frame(a); r.pack(fill="x"); ttk.Entry(r,textvariable=self.exe).pack(side="left",fill="x",expand=True); ttk.Button(r,text="Choisir…",command=self.pick_exe).pack(side="left",padx=6)
        ttk.Button(a,text="Analyser",command=self.analyze).pack(anchor="w",pady=10); self.peout=self.textbox(a); self.peout.insert("end","Choisis un EXE Windows pour examiner son format, son architecture et ses DLL.")
        self.src=tk.StringVar(); self.bin=tk.StringVar(); self.pkg=tk.StringVar(value="mon-logiciel")
        for label,var,button in [("Dossier du code source",self.src,True),("Chemin relatif du binaire produit (ex. build/mon-app)",self.bin,False),("Nom du paquet",self.pkg,False)]:
            ttk.Label(b,text=label).pack(anchor="w",pady=(8,3)); row=ttk.Frame(b); row.pack(fill="x"); ttk.Entry(row,textvariable=var).pack(side="left",fill="x",expand=True)
            if button: ttk.Button(row,text="Parcourir…",command=self.pick_src).pack(side="left",padx=6)
        ttk.Label(b,text="Formats de compilation pris en charge : CMake, Meson, Make et Cargo. Le projet peut nécessiter des adaptations.",foreground="#aab3c2",wraplength=760).pack(anchor="w",pady=8)
        ttk.Button(b,text="Compiler et créer le paquet .deb",command=self.start).pack(anchor="w")
        self.logbox=self.textbox(b)
    def textbox(self,parent):
        t=tk.Text(parent,bg="#191e27",fg="#e9edf5",insertbackground="white",relief="flat",wrap="word",height=18); t.pack(fill="both",expand=True,pady=8); return t
    def pick_exe(self):
        p=filedialog.askopenfilename(filetypes=[("Windows EXE","*.exe"),("Tous les fichiers","*")])
        if p:self.exe.set(p)
    def pick_src(self):
        p=filedialog.askdirectory()
        if p:self.src.set(p)
    def analyze(self):
        try:
            lines=inspect_pe(self.exe.get()); self.peout.delete("1.0","end"); self.peout.insert("end","\n".join(lines))
        except Exception as e: messagebox.showerror("Analyse impossible",str(e))
    def write(self,s):
        self.after(0,lambda:(self.logbox.insert("end",s+"\n"),self.logbox.see("end")))
    def start(self):
        src=pathlib.Path(self.src.get()).expanduser(); name=re.sub(r"[^a-z0-9+.-]","-",self.pkg.get().lower()).strip("-."); rel=self.bin.get().strip()
        if not src.is_dir() or not name or not rel: messagebox.showwarning("Informations manquantes","Choisis le dossier source, le chemin du binaire et le nom du paquet."); return
        threading.Thread(target=self.build,args=(src,name,rel),daemon=True).start()
    def run(self,cmd,src):
        self.write("$ "+" ".join(cmd)); p=subprocess.Popen(cmd,cwd=src,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
        for line in p.stdout:self.write(line.rstrip())
        if p.wait()!=0: raise RuntimeError("Échec de compilation : "+" ".join(cmd))
    def build(self,src,name,rel):
        try:
            if (src/"CMakeLists.txt").exists():
                self.run(["cmake","-S",".","-B","build","-DCMAKE_BUILD_TYPE=Release"],src); self.run(["cmake","--build","build","--parallel"],src)
            elif (src/"meson.build").exists():
                self.run(["meson","setup","build","--buildtype=release"],src); self.run(["meson","compile","-C","build"],src)
            elif (src/"Cargo.toml").exists(): self.run(["cargo","build","--release"],src)
            elif (src/"Makefile").exists() or (src/"makefile").exists(): self.run(["make","-j"+str(os.cpu_count() or 2)],src)
            else: raise RuntimeError("Projet non reconnu : CMake, Meson, Make ou Cargo requis.")
            binary=(src/rel).resolve()
            if not binary.is_file() or not os.access(binary,os.X_OK): raise RuntimeError("Binaire exécutable introuvable. Vérifie le chemin relatif indiqué.")
            if not shutil.which("dpkg-deb"): raise RuntimeError("dpkg-deb absent : installe dpkg-dev.")
            out=src/"dist"; out.mkdir(exist_ok=True)
            with tempfile.TemporaryDirectory() as td:
                root=pathlib.Path(td)/"pkg"; (root/"DEBIAN").mkdir(parents=True); destdir=root/"usr"/"lib"/name; destdir.mkdir(parents=True)
                shutil.copy2(binary,destdir/binary.name); (destdir/binary.name).chmod(0o755)
                (root/"usr"/"bin").mkdir(parents=True); launcher=root/"usr"/"bin"/name
                launcher.write_text(f'#!/bin/sh\nexec /usr/lib/{name}/{binary.name} "$@"\n'); launcher.chmod(0o755)
                (root/"DEBIAN"/"control").write_text(f"Package: {name}\nVersion: 1.0.0\nSection: utils\nPriority: optional\nArchitecture: amd64\nMaintainer: ORBIT Converter\nDescription: Native Linux build from source\n Rebuilt from the supplied source project.\n")
                deb=out/f"{name}_1.0.0_amd64.deb"; subprocess.run(["dpkg-deb","--build","--root-owner-group",str(root),str(deb)],check=True)
            self.write("\nPAQUET CRÉÉ : "+str(deb)); self.after(0,lambda:messagebox.showinfo("Terminé","Paquet créé :\n"+str(deb)))
        except Exception as e:
            self.write("ERREUR : "+str(e)); self.after(0,lambda:messagebox.showerror("Compilation impossible",str(e)))
if __name__=="__main__": App().mainloop()
