"""Puntúa las tomas (naturalidad, micro-cortes, texto oído) y guarda la tabla en tomas.json"""
import glob,json,re,unicodedata,difflib,os,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
from guion import L
from mos import mos
from metr import malos
nm=lambda s:re.sub(r"[^a-z0-9 ]","",unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode())
eq=lambda s:nm(s).replace("veinte mil","20000").replace("casi mil","casi 1000").replace("diez ","10 ").replace("doce","12").replace("dieciseis","16").replace("edch lab","edgelab").replace("edge lab","edgelab").replace(" ","")
T=json.load(open("tomas.json")) if os.path.exists("tomas.json") else {}
W=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2)
for i,_,c in L:
    for f in sorted(glob.glob(f"voz3/{i}_[0-9].wav")):
        if f in T: continue
        x,s=sf.read(f);y=resample_poly(x,2,3).astype("float32");g,_=W.transcribe(y,language="es",word_timestamps=True,condition_on_previous_text=False);t=" ".join(q.text.strip() for q in g)
        T[f]=dict(id=i,mos=round(mos(f),2),mic=round(malos(f),2),ig=round(difflib.SequenceMatcher(None,eq(c),eq(t),autojunk=False).ratio(),3),dur=round(len(x)/s,1),txt=t)
        json.dump(T,open("tomas.json","w"),ensure_ascii=False,indent=0)
for i,_,_ in L:
    for f,v in sorted(T.items()):
        if v["id"]==i: print(f[5:-4],v["mos"],v["mic"],v["ig"],v["dur"],v["txt"] if v["ig"]<.97 else "")
