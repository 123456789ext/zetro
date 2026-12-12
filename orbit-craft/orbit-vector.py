#!/usr/bin/env python3
"""ORBIT Vector — lightweight SVG drawing editor."""
import tkinter as tk
from tkinter import filedialog, messagebox, colorchooser
import xml.etree.ElementTree as ET

class Vector(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ORBIT Vector")
        self.geometry("950x680")
        self.configure(bg="#171b27")
        self.items = []
        self.fill = "#4f8cff"
        self.kind = "rect"
        self.start = None
        self._ui()

    def _ui(self):
        bar = tk.Frame(self, bg="#222a3b", padx=8, pady=8); bar.pack(fill="x")
        for text, kind in [("Rectangle","rect"),("Ellipse","ellipse"),("Ligne","line"),("Texte","text")]:
            tk.Button(bar, text=text, command=lambda k=kind:self.set_kind(k), bg="#35415b", fg="white", relief="flat", padx=10).pack(side="left", padx=3)
        tk.Button(bar,text="Couleur",command=self.choose_color,bg="#35415b",fg="white",relief="flat",padx=10).pack(side="left",padx=3)
        tk.Button(bar,text="Nouveau",command=self.clear,bg="#35415b",fg="white",relief="flat",padx=10).pack(side="left",padx=3)
        tk.Button(bar,text="Ouvrir SVG",command=self.open_svg,bg="#35415b",fg="white",relief="flat",padx=10).pack(side="left",padx=3)
        tk.Button(bar,text="Exporter SVG",command=self.save_svg,bg="#28664e",fg="white",relief="flat",padx=10).pack(side="left",padx=3)
        self.canvas=tk.Canvas(self,bg="white",width=800,height=560,highlightthickness=0)
        self.canvas.pack(fill="both",expand=True,padx=12,pady=12)
        self.canvas.bind("<ButtonPress-1>",self.down); self.canvas.bind("<ButtonRelease-1>",self.up)
        self.status=tk.Label(self,text="Choisis une forme puis dessine sur la page.",bg="#171b27",fg="#b9c5dc",anchor="w",padx=12)
        self.status.pack(fill="x",pady=6)

    def set_kind(self,k): self.kind=k; self.status.config(text=f"Outil : {k}")
    def choose_color(self):
        c=colorchooser.askcolor(self.fill)[1]
        if c: self.fill=c
    def clear(self):
        self.items=[]; self.canvas.delete("all")
    def down(self,e): self.start=(e.x,e.y)
    def up(self,e):
        if not self.start: return
        x1,y1=self.start; x2,y2=e.x,e.y; self.start=None
        if self.kind=="rect":
            self.items.append(("rect",x1,y1,x2,y2,self.fill)); self.canvas.create_rectangle(x1,y1,x2,y2,fill=self.fill,outline="")
        elif self.kind=="ellipse":
            self.items.append(("ellipse",x1,y1,x2,y2,self.fill)); self.canvas.create_oval(x1,y1,x2,y2,fill=self.fill,outline="")
        elif self.kind=="line":
            self.items.append(("line",x1,y1,x2,y2,self.fill)); self.canvas.create_line(x1,y1,x2,y2,fill=self.fill,width=4)
        elif self.kind=="text":
            text=tk.simpledialog.askstring("Texte","Quel texte ajouter ?")
            if text:
                self.items.append(("text",x1,y1,text,self.fill)); self.canvas.create_text(x1,y1,text=text,fill=self.fill,font=("Sans",20))
    def save_svg(self):
        path=filedialog.asksaveasfilename(defaultextension=".svg",filetypes=[("SVG","*.svg")])
        if not path:return
        root=ET.Element("svg",{"xmlns":"http://www.w3.org/2000/svg","width":"950","height":"680","viewBox":"0 0 950 680"})
        for it in self.items:
            if it[0]=="rect":
                _,x,y,x2,y2,c=it; ET.SubElement(root,"rect",{"x":str(min(x,x2)),"y":str(min(y,y2)),"width":str(abs(x2-x)),"height":str(abs(y2-y)),"fill":c})
            elif it[0]=="ellipse":
                _,x,y,x2,y2,c=it; ET.SubElement(root,"ellipse",{"cx":str((x+x2)/2),"cy":str((y+y2)/2),"rx":str(abs(x2-x)/2),"ry":str(abs(y2-y)/2),"fill":c})
            elif it[0]=="line":
                _,x,y,x2,y2,c=it; ET.SubElement(root,"line",{"x1":str(x),"y1":str(y),"x2":str(x2),"y2":str(y2),"stroke":c,"stroke-width":"4"})
            else:
                _,x,y,t,c=it; el=ET.SubElement(root,"text",{"x":str(x),"y":str(y),"fill":c,"font-size":"20"}); el.text=t
        ET.ElementTree(root).write(path,encoding="utf-8",xml_declaration=True)
        self.status.config(text=f"SVG exporté : {path}")
    def open_svg(self):
        path=filedialog.askopenfilename(filetypes=[("SVG","*.svg")])
        if not path:return
        try:
            root=ET.parse(path).getroot(); self.clear()
            for el in root:
                tag=el.tag.split("}")[-1]
                if tag=="rect":
                    x=float(el.get("x",0)); y=float(el.get("y",0)); w=float(el.get("width",0)); h=float(el.get("height",0)); c=el.get("fill","#000000")
                    self.items.append(("rect",x,y,x+w,y+h,c)); self.canvas.create_rectangle(x,y,x+w,y+h,fill=c,outline="")
                elif tag=="ellipse":
                    cx=float(el.get("cx",0)); cy=float(el.get("cy",0)); rx=float(el.get("rx",0)); ry=float(el.get("ry",0)); c=el.get("fill","#000000")
                    self.items.append(("ellipse",cx-rx,cy-ry,cx+rx,cy+ry,c)); self.canvas.create_oval(cx-rx,cy-ry,cx+rx,cy+ry,fill=c,outline="")
                elif tag=="line":
                    x=float(el.get("x1",0)); y=float(el.get("y1",0)); x2=float(el.get("x2",0)); y2=float(el.get("y2",0)); c=el.get("stroke","#000000")
                    self.items.append(("line",x,y,x2,y2,c)); self.canvas.create_line(x,y,x2,y2,fill=c,width=4)
                elif tag=="text":
                    x=float(el.get("x",0)); y=float(el.get("y",0)); c=el.get("fill","#000000"); t=el.text or ""
                    self.items.append(("text",x,y,t,c)); self.canvas.create_text(x,y,text=t,fill=c,font=("Sans",20))
            self.status.config(text=f"SVG chargé : {path}")
        except Exception as exc: messagebox.showerror("ORBIT Vector",f"Lecture SVG impossible : {exc}")

if __name__=="__main__":
    import tkinter.simpledialog
    Vector().mainloop()
