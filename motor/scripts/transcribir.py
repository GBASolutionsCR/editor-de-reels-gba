#!/usr/bin/env python3
"""Transcribe por regiones explícitas en segundos del crudo. Requiere faster-whisper y modelo disponible."""
import argparse,json,tempfile,subprocess
from pathlib import Path
from faster_whisper import WhisperModel
p=argparse.ArgumentParser();p.add_argument("video");p.add_argument("regiones",help="JSON de pares [inicio,fin]");p.add_argument("salida");p.add_argument("--model",default="medium");p.add_argument("--language",default="es");a=p.parse_args()
model=WhisperModel(a.model,device="cpu",compute_type="int8");out=[]
with tempfile.TemporaryDirectory() as d:
    for i,(start,end) in enumerate(json.loads(Path(a.regiones).read_text())):
        if end<=start or start<0:raise ValueError("Región inválida")
        wav=Path(d)/f"region-{i}.wav"
        subprocess.run(["ffmpeg","-v","error","-nostdin","-ss",str(start),"-i",a.video,"-t",str(end-start),"-vn","-ar","16000","-ac","1",str(wav)],check=True)
        segs,_=model.transcribe(str(wav),language=a.language,word_timestamps=True,vad_filter=True,condition_on_previous_text=False)
        for s in segs:
            for w in s.words or []:
                out.append({"t":w.word.strip(),"s":round(start+w.start,3),"e":round(start+w.end,3)})
Path(a.salida).write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding="utf-8")
print("Transcripción por regiones lista. Revisar palabras, nombres, cifras y tomas repetidas.")
