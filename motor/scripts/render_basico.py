"""Exportador básico de cámara, títulos, subtítulos y CTA. Sin navegador ni composición avanzada."""
import pathlib, subprocess, unicodedata
from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np
def render(props,public,out):
    for key in ("tarjetas","comparativos","clientes"):
        if props.get(key):raise ValueError(f"El modo básico no renderiza {key}; usar Remotion o quitar solo con aprobación.")
    m=props["marca"];words=props["palabras"];groups=[];g=[]
    for i,w in enumerate(words):
        g.append(w);n=words[i+1] if i+1<len(words) else None
        if not n or n.get("k")!=w.get("k") or len(g)>=3 or w["t"].endswith((".",",","?","!",";",":")) or n["s"]-w["e"]>.35 or len(" ".join(x["t"] for x in g))+1+len(n["t"])>17:
            groups.append(g);g=[]
    def norm(s):return "".join(c for c in unicodedata.normalize("NFD",s.lower()) if c.isalnum())
    keys={norm(s) for s in props.get("claves",[])}
    fonts={}
    def font(size,head=False):
        k=(size,head)
        if k not in fonts:
            f=m.get("fuenteTitularArchivo" if head else "fuenteSubtituloArchivo")
            candidates=[str(public/f)] if f else []
            candidates+=["/System/Library/Fonts/Supplemental/Arial Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","C:/Windows/Fonts/arialbd.ttf"]
            for ff in candidates:
                try:fonts[k]=ImageFont.truetype(ff,size);break
                except OSError:pass
            else:fonts[k]=ImageFont.load_default(size=size)
        return fonts[k]
    def block(draw,txt,y,max_size,color,head=False):
        txt=txt.strip()
        if not txt:return
        s=max_size
        while s>18:
            ft=font(s,head);bb=draw.textbbox((0,0),txt,font=ft,stroke_width=2)
            if bb[2]-bb[0]<=868:break
            s-=3
        draw.text((506,y),txt,font=ft,fill=color,anchor="mt",stroke_width=3,stroke_fill="#101820")
    def event(kind,t):return next((e for e in props[kind] if e["inicio"]<=t<e["fin"]),None)
    enc=subprocess.Popen(["ffmpeg","-v","error","-nostdin","-y","-f","rawvideo","-pixel_format","rgb24","-video_size","1080x1920","-framerate","30","-i","-","-an","-c:v","libx264","-crf","14","-pix_fmt","yuv420p","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",str(out)],stdin=subprocess.PIPE)
    frame=0
    try:
        for p in props["planos"]:
            cap=cv2.VideoCapture(str(public/p["archivo"]))
            try:
                for _ in range(p["cuadros"]):
                    ok,img=cap.read()
                    if not ok:raise RuntimeError("Faltan cuadros de plano")
                    t=frame/30;im=Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGR2RGB));d=ImageDraw.Draw(im)
                    title,cta=event("titulos",t),event("cta",t)
                    for e in (title,cta):
                        if e:
                            y=e.get("y",1050 if e is cta else 320);block(d,e.get("texto",""),y,150 if e.get("clave") else 104,m["acentoClaro"] if e.get("clave") else m["texto"],True)
                            if e.get("sub"):block(d,e["sub"],y+165,56,m["texto"])
                    if not (title and title.get("ocultaSub") or cta and cta.get("ocultaSub")):
                        grp=next((g for i,g in enumerate(groups) if g[0]["s"]-.05<=t<min(groups[i+1][0]["s"]-.05 if i+1<len(groups) else 1e6,g[-1]["e"]+.35)),None)
                        if grp:
                            segments=[(w["t"].upper() if norm(w["t"]) in keys else w["t"],norm(w["t"]) in keys) for w in grp]
                            sz=[105 if k else 64 for _,k in segments]
                            widths=[d.textlength(s,font=font(z,k)) for (s,k),z in zip(segments,sz)];total=sum(widths)+14*(len(widths)-1)
                            if total>868:
                                sz=[max(20,int(x*868/total*.98)) for x in sz];widths=[d.textlength(s,font=font(z,k)) for (s,k),z in zip(segments,sz)];total=sum(widths)+14*(len(widths)-1)
                            x=506-total/2;y=m["subtitulosY"]
                            for (s,k),z,w in zip(segments,sz,widths):
                                d.text((x,y),s,font=font(z,k),fill=m["acentoClaro"] if k else m["texto"],anchor="lt",stroke_width=3,stroke_fill="#101820");x+=w+14
                    enc.stdin.write(np.asarray(im).tobytes());frame+=1
            finally:cap.release()
    finally:enc.stdin.close()
    if enc.wait()!=0 or frame!=props["total"]:raise RuntimeError("El render básico no terminó correctamente.")
