#!/usr/bin/env python3
"""Editor de Reels GBA: motor local SDR, datos de ficha revisada. No modifica fuentes."""
import json, math, pathlib, re, shutil, subprocess, sys, tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
REELS=ROOT/"reels"
FPS=30
LOOKS={
 "natural": "",
 "clean-crisp":"colorbalance=rs=-0.008:gs=-0.003:bs=0.015:rm=-0.010:gm=-0.003:bm=0.019:rh=-0.012:gh=-0.002:bh=0.020:pl=1,eq=contrast=1.052:brightness=0.008:gamma=1.028:saturation=1.018,unsharp=5:5:0.20:5:5:0",
 "cinematic-premium":"eq=contrast=1.045:brightness=-0.006:gamma=1.012:saturation=0.94,curves=all='0/0.015 0.25/0.23 0.5/0.50 0.78/0.80 1/0.98'",
 "warm-editorial":"colorbalance=rm=.008:bm=-.012:rh=.008:bh=-.008:pl=1,eq=contrast=1.015:saturation=.98",
 "cool-modern":"colorbalance=rm=-.008:bm=.012:rh=-.008:bh=.012:pl=1,eq=contrast=1.025:saturation=.98",
 "soft-neutral":"eq=contrast=.97:brightness=.008:gamma=1.01:saturation=.95"
}
def run(cmd,capture=False):
    return subprocess.run([str(x) for x in cmd],check=True,text=True,capture_output=capture)
def ff(*args,capture=False): return run(["ffmpeg","-hide_banner","-nostdin","-y",*args],capture)
def probe(p): return json.loads(run(["ffprobe","-v","error","-show_streams","-show_format","-of","json",p],True).stdout)
def writej(p,o): p.write_text(json.dumps(o,ensure_ascii=False,indent=2),encoding="utf-8")
def source(p):
    p=Path(p).expanduser(); p=p if p.is_absolute() else ROOT/p
    if not p.is_file(): raise ValueError(f"Falta archivo autorizado: {p}")
    return p
def color_tags(): return ["-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709","-bsf:v","h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1"]
def video_opts(): return ["-c:v","libx264","-pix_fmt","yuv420p","-crf","14","-preset","fast",*color_tags()]
def dimensions(j):
    v=next(s for s in j["streams"] if s["codec_type"]=="video")
    w,h=v["width"],v["height"]
    for d in v.get("side_data_list",[]):
        if abs(int(d.get("rotation",0)))%180==90:w,h=h,w
    return w,h,v
def check():
    print("Herramientas", {k:shutil.which(k) for k in ("ffmpeg","ffprobe","node","npm")})
    for m in ("numpy","cv2","faster_whisper"):
        try:__import__(m); print(m,"OK")
        except ImportError: print(m,"FALTA")
    print("Remotion local:", (REELS/"node_modules/.bin/remotion").exists())
def soften(src,dst,keys):
    # Rectángulos normalizados al plano de salida; interpolar entre keyframes revisados.
    import cv2, numpy as np
    keys=sorted(keys,key=lambda k:k["t"])
    cap=cv2.VideoCapture(str(src)); w,h=1080,1920
    enc=subprocess.Popen(["ffmpeg","-v","error","-nostdin","-y","-f","rawvideo","-pixel_format","bgr24","-video_size",f"{w}x{h}","-framerate","30","-i","-","-an",*video_opts(),str(dst)],stdin=subprocess.PIPE)
    yy,xx=np.ogrid[:h,:w]
    n=0
    try:
        while True:
            ok,img=cap.read()
            if not ok:break
            t=n/FPS; a=max((k for k in keys if k["t"]<=t),key=lambda k:k["t"],default=keys[0]); b=min((k for k in keys if k["t"]>=t),key=lambda k:k["t"],default=keys[-1]); q=0 if b["t"]==a["t"] else (t-a["t"])/(b["t"]-a["t"])
            x,y,rw,rh=[float(u)+(float(v)-float(u))*q for u,v in zip(a["box"],b["box"])]
            X,Y,RW,RH=x*w,y*h,rw*w,rh*h
            ellipse=np.clip(1-(((xx-(X+RW*.5))/(max(1,RW*.50)))**2+((yy-(Y+RH*.49))/(max(1,RH*.50)))**2),0,1)
            c=cv2.cvtColor(img,cv2.COLOR_BGR2YCrCb)
            skin=((c[:,:,1]>=130)&(c[:,:,1]<=180)&(c[:,:,2]>=75)&(c[:,:,2]<=140)).astype(np.float32)
            mask=ellipse*skin
            # bandas conservadoras de ojos/cejas y labios/barba; exclusiones adicionales normalizadas al rostro.
            for ex in [[.0,.18,1,.24],[.0,.65,1,.35]]+a.get("excluir",[]):
                l,top,bw,bh=ex
                mask[(yy>=Y+top*RH)&(yy<Y+(top+bh)*RH)&(xx>=X+l*RW)&(xx<X+(l+bw)*RW)]=0
            mask=cv2.GaussianBlur(mask,(0,0),7)*.4
            smooth=cv2.bilateralFilter(img,7,20,10)
            out=(img.astype(np.float32)*(1-mask[:,:,None])+smooth.astype(np.float32)*mask[:,:,None]).clip(0,255).astype(np.uint8)
            enc.stdin.write(out.tobytes());n+=1
    finally:
        cap.release();enc.stdin.close()
    if enc.wait()!=0 or not n: raise RuntimeError("No fue posible aplicar máscara de retoque.")
def cut(f,job,pub):
    src=source(f["fuente"]); j=probe(src);W,H,v=dimensions(j)
    if v.get("color_transfer") in {"arib-std-b67","smpte2084"} or v.get("color_primaries")=="bt2020":
        raise ValueError("HDR/HLG/PQ: preparar copia SDR BT.709 con método aprobado; no relabelar sin conversión.")
    look=f["look"]
    if look not in LOOKS: raise ValueError("Look desconocido")
    props=[]; offsets=[];frames=0; notes=[]
    for k,s in enumerate(f["planos"]):
        a,z=float(s["inicio"]),float(s.get("zoom",1))
        if z<1 or z>1.25: raise ValueError("Zoom fuera de rango 1..1.25")
        n=round((float(s["fin"])-a)*FPS)
        if n<1 or a<0: raise ValueError("Intervalo inválido")
        if a+n/FPS>float(j["format"]["duration"])+.05: raise ValueError("Corte fuera del original")
        cw=int(min(W,H*9/16)/z)//2*2;ch=int(cw*16/9)//2*2
        if cw<1080:notes.append(f"Plano {k+1}: resolución de origen insuficiente para evitar ampliación ({cw/1080:.2f}x).")
        if cw<1080 and z>1: raise ValueError("Zoom perdería nitidez: corregir plano.")
        x=int(max(0,min(W-cw,float(s.get("cx",.5))*W-cw/2)))//2*2
        y=int(max(0,min(H-ch,float(s.get("cy",.5))*H-ch/2)))//2*2
        vf=f"crop={cw}:{ch}:{x}:{y},scale=1080:1920:flags=lanczos,setsar=1,fps=30"
        if s.get("protagonista") and LOOKS[look]:vf+=","+LOOKS[look]
        p=pub/f"plano-{k:03}.mp4"; raw=job/f"pre-{k:03}.mp4"
        keys=s.get("rostro",[])
        if s.get("protagonista") and not keys and not s.get("sin_retoque_autorizado"): raise ValueError(f"Plano {k+1}: falta máscara rostro revisada / excepción explícitamente autorizada.")
        ff("-v","error","-ss",a,"-i",src,"-an","-vf",vf,"-frames:v",n,*video_opts(),raw)
        if s.get("protagonista") and keys:
            for key in keys:
                x0,y0,bw,bh=key["box"]
                if min(x0,y0)<0 or min(bw,bh)<=0 or x0+bw>1 or y0+bh>1:raise ValueError("Máscara fuera de plano.")
            soften(raw,p,keys)
        else:shutil.copyfile(raw,p)
        props.append({"archivo":str(p.relative_to(REELS/"public")),"desde":frames,"cuadros":n});offsets.append((a,n/FPS,frames/FPS));frames+=n
    return j,props,offsets,frames,notes
def words(f,offsets):
    out=[]
    for i,(a,d,t) in enumerate(offsets):
        for w in f["palabras"]:
            if a-.05<=float(w["s"])<a+d-.03:
                out.append({"t":str(w["t"]),"s":round(max(t,t+float(w["s"])-a),3),"e":round(min(t+d,t+float(w["e"])-a),3),"k":i})
    return sorted(out,key=lambda w:w["s"])
def assets(f,pub,total):
    out={}
    for kind in ("titulos","tarjetas","comparativos","clientes","cta"):
        out[kind]=[]
        prev=-1
        for i,ev in enumerate(sorted(f.get(kind,[]),key=lambda e:e["inicio"])):
            e=dict(ev);a,b=float(e["inicio"]),float(e["fin"])
            if not 0<=a<b<=total+.04:raise ValueError(f"Evento {kind} fuera del reel")
            if kind=="clientes" and a<prev-.001:raise ValueError("Clientes superpuestos: solo uno a la vez.")
            prev=b
            for field in ("src","izquierda","derecha"):
                if e.get(field):
                    src=source(e[field]); p=pub/f"{kind}-{i}-{field}{src.suffix.lower()}"
                    if src.suffix.lower() not in {".jpg",".jpeg",".png",".webp",".mp4",".mov",".webm"}: raise ValueError("Formato visual no admitido.")
                    if src.suffix.lower() in {".mp4",".mov",".webm"}:
                        vidmeta=probe(src)
                        if float(vidmeta["format"]["duration"])+.03<b-a: raise ValueError(f"Clip {kind} demasiado corto; no congelar.")
                        p=p.with_suffix(".mp4")
                        ff("-v","error","-i",src,"-an","-t",b-a,"-vf","scale=1080:1920:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1,fps=30","-c:v","libx264","-pix_fmt","yuv420p","-crf","18",p)
                    else:shutil.copyfile(src,p)
                    e[field]=str(p.relative_to(REELS/"public"))
            out[kind].append(e)
    return out
def audio(f,j,offsets,job,total):
    import numpy as np
    src=source(f["fuente"]); sr=48000
    if not any(s["codec_type"]=="audio" for s in j["streams"]): raise ValueError("No hay pista de audio para voz")
    # Extraer handles +/-20 ms y fundir en la posición de corte manteniendo duración.
    buffer=np.zeros(round(total*sr),np.float32)
    for i,(a,d,t) in enumerate(offsets):
        pre=min(.020,a,t) if i else 0
        post=min(.020,total-t-d) if i+1<len(offsets) else 0
        start=max(0,round((t-pre)*sr));n=round((d+pre+post)*sr)
        cmd=["ffmpeg","-v","error","-nostdin","-ss",str(a-pre),"-i",str(src),"-vn","-t",str(d+pre+post),"-ac","1","-ar",str(sr),"-f","f32le","-"]
        raw=subprocess.run(cmd,check=True,capture_output=True).stdout
        x=np.frombuffer(raw,np.float32).copy();x=np.pad(x[:n],(0,max(0,n-len(x))))
        if i:
            fade=min(n,round((pre+.020)*sr));x[:fade]*=np.linspace(0,1,fade,dtype=np.float32)
        if i+1<len(offsets):
            fade=min(n,round((post+.020)*sr));x[-fade:]*=np.linspace(1,0,fade,dtype=np.float32)
        stop=min(len(buffer),start+n); buffer[start:stop]+=x[:stop-start]
    raw=job/"voz.f32";raw.write_bytes(np.clip(buffer,-1,1).astype(np.float32).tobytes())
    voice=job/"voz.wav"
    ff("-v","error","-f","f32le","-ar",sr,"-ac",1,"-i",raw,"-af","loudnorm=I=-18:TP=-3:LRA=11","-ar",sr,voice)
    inputs=["-i",voice];filters=["[0:a]aformat=sample_rates=48000:channel_layouts=stereo[v0]"];labels=["[v0]"]
    music=f.get("musica")
    if music:
        p=source(music["archivo"]);inputs+=["-stream_loop","-1","-i",p];idx=1; db=float(music.get("db",-17))
        # Música normalizada por pista y nivel bajo voz; duck opcional por intervalos de segundos, con rampas.
        expr=str(10**(db/20))
        for d in music.get("duck",[]):
            a,b,dd=float(d["inicio"]),float(d["fin"]),float(d.get("db",-18));gain=10**(dd/20)
            expr += f"*(1-({1-gain})*max(0,min(1,min((t-{a})/0.3,({b}-t)/0.3))))"
        filters.append(f"[{idx}:a]atrim=duration={total},loudnorm=I=-18:TP=-3:LRA=11,aformat=sample_rates=48000:channel_layouts=stereo,volume='{expr}':eval=frame[m]");labels.append("[m]")
    for i,e in enumerate(f.get("efectos",[])):
        p=source(e["archivo"]);inputs+=["-i",p];idx=1+(1 if music else 0)+i;at=round(float(e["en"])*1000);db=float(e.get("db",-17))
        if not 0<=at<total*1000:raise ValueError("SFX fuera del reel")
        filters.append(f"[{idx}:a]loudnorm=I=-18:TP=-3:LRA=11,aformat=sample_rates=48000:channel_layouts=stereo,volume={10**(db/20)},adelay={at}|{at}[e{i}]");labels.append(f"[e{i}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:normalize=0,atrim=duration={total}[mix]")
    mixed=job/"mix.wav";ff("-v","error",*inputs,"-filter_complex",";".join(filters),"-map","[mix]","-ar",48000,mixed)
    # dos pasadas EBU R128, mantener duración de video.
    measured=ff("-i",mixed,"-af","loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json","-f","null","-",capture=True)
    data=json.loads(re.findall(r'\{[^{}]*"input_i"[^{}]*\}',measured.stderr,re.S)[-1])
    if not math.isfinite(float(data["input_i"])):raise ValueError("Audio silencioso; revisar fuente.")
    filt="loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={input_i}:measured_TP={input_tp}:measured_LRA={input_lra}:measured_thresh={input_thresh}:offset={target_offset}:linear=true".format(**data)
    final=job/"audio.wav";ff("-v","error","-i",mixed,"-af",filt,"-ar",48000,final)
    return final
def qa(p,report):
    j=probe(p);v=dimensions(j)[2]
    result=ff("-i",p,"-vf","blackdetect=d=0.1:pix_th=0.05,freezedetect=n=-55dB:d=0.7","-af","ebur128=peak=true","-f","null","-",capture=True)
    report.update({"video":{"width":v["width"],"height":v["height"],"codec":v["codec_name"],"fps":v["avg_frame_rate"],"color_transfer":v.get("color_transfer"),"color_space":v.get("color_space"),"color_primaries":v.get("color_primaries"),"pixel_format":v.get("pix_fmt"),"duration":j["format"]["duration"],"audio_codec":next((x.get("codec_name") for x in j["streams"] if x["codec_type"]=="audio"),None)},"audio_resumen":result.stderr[-2600:],"avisos_tecnicos":[l for l in result.stderr.splitlines() if "black_start" in l or "freeze_start" in l],"decodifica":True,"pendiente":"Inspección visual/audio, autorización, retranscripción y QC humano del manual."})
def main():
    if len(sys.argv)<2 or sys.argv[1]=="check":check();return
    if sys.argv[1]=="probe":print(json.dumps(probe(source(sys.argv[2])),indent=2));return
    f=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    if sys.argv[1]!="render":raise ValueError("Usar check, probe o render")
    if not f.get("modo_prueba") and not f.get("aprobado_diseno"):raise ValueError("Falta aprobación de diseño. Solo se permite prueba de hasta 6 s.")
    if not re.fullmatch(r"[a-zA-Z0-9_-]{1,64}",f["id"]):raise ValueError("ID inválido")
    if not f["planos"]:raise ValueError("Sin planos")
    if f.get("modo_prueba") and sum(p["fin"]-p["inicio"] for p in f["planos"])>6.001:raise ValueError("Prueba limitada a 6 s.")
    job=ROOT/"out"/f["id"];pub=REELS/"public"/"job"/f["id"]
    if job.exists() or pub.exists():raise ValueError("ID ya existe; usar versión nueva para no sobrescribir.")
    job.mkdir(parents=True);pub.mkdir(parents=True)
    j,planos,offsets,n,notes=cut(f,job,pub);total=n/FPS
    brand=dict(f["marca"])
    for k in ("fuenteTitularArchivo","fuenteSubtituloArchivo"):
        if brand.get(k):
            src=source(brand[k]);dst=pub/(k+src.suffix);shutil.copyfile(src,dst);brand[k]=str(dst.relative_to(REELS/"public"))
    props={"total":n,"marca":brand,"planos":planos,"palabras":words(f,offsets),"claves":f.get("claves",[]),**assets(f,pub,total)}
    pf=job/"props.json";writej(pf,props)
    audiofile=audio(f,j,offsets,job,total)
    raw=job/"visual.mp4"
    backend=f.get("backend","remotion")
    if backend=="ffmpeg-basico":
        from render_basico import render
        render(props,REELS/"public",raw)
        notes.append("Modo básico sin animaciones avanzadas; revisar tipografía y composición contra el perfil.")
    elif backend=="remotion":
        pkg=REELS/"node_modules/@remotion/cli/package.json"
        if not pkg.exists():raise ValueError("Instalar dependencias Remotion con npm ci.")
        cli_info=json.loads(pkg.read_text(encoding="utf-8"))["bin"]
        cli=pkg.parent/(cli_info["remotion"] if isinstance(cli_info,dict) else cli_info)
        if not cli.is_file():raise ValueError("CLI Remotion incompleto; revisar npm ci.")
        node=shutil.which("node")
        if not node:raise ValueError("Node.js no está disponible.")
        subprocess.run([node,str(cli),"render","src/index.tsx","EditorReelsGBA",str(raw),"--props",str(pf),"--image-format=jpeg","--jpeg-quality=100","--color-space=bt709","--crf=14","--concurrency=2","--muted","--timeout=180000","--bundle-cache=false"],cwd=REELS,check=True)
    else:raise ValueError("Backend desconocido")
    master=job/(f["id"]+"-master.mp4")
    ff("-v","error","-i",raw,"-i",audiofile,"-map","0:v:0","-map","1:a:0","-t",total,"-r",30,"-c:v","libx264","-crf","18","-preset","fast","-pix_fmt","yuv420p",*color_tags(),"-c:a","aac","-b:a","192k","-movflags","+faststart",master)
    rev=job/(f["id"]+"-revision.mp4")
    ff("-v","error","-i",master,"-vf","scale=720:1280:flags=lanczos","-c:v","libx264","-crf","23","-maxrate","1800k","-bufsize","3600k","-pix_fmt","yuv420p",*color_tags(),"-c:a","aac","-b:a","128k","-movflags","+faststart",rev)
    ff("-v","error","-ss",min(float(f.get("portada_seg",1)),max(0,total-.1)),"-i",master,"-frames:v",1,"-q:v",2,job/"portada.jpg")
    (job/"descripcion.txt").write_text(f.get("descripcion","Pendiente de redactar/aprobar."),encoding="utf-8")
    report={"avisos":notes,"modo_prueba":bool(f.get("modo_prueba")),"backend":backend}
    qa(master,report);qa_rev={};qa(rev,qa_rev);report["revision"]=qa_rev;writej(job/"qa.json",report)
    print("Archivos en",job,"| Revisar visual/audio antes de entregar.")
if __name__=="__main__":
    try:main()
    except Exception as e:print("ERROR:",e,file=sys.stderr);sys.exit(1)
