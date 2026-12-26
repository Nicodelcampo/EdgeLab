"""Recorta la toma elegida (sin estirar) y saca el tiempo de cada palabra."""
import json,difflib,re,unicodedata,soundfile as sf,numpy as np
from guion import L,D
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
SEL=json.load(open("seleccion.json"));nm=lambda s:re.sub(r"[^a-z0-9]","",unicodedata.normalize("NFD",s.lower()).encode("ascii","ignore").decode())
W=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=4);P={}
NUM={"casimil":"casi1000","diez":"10","doce":"12","dieciseis":"16"}
from types import SimpleNamespace as NS
def une(ws):
    o=[]
    for q in ws:
        if o and nm(o[-1].word).startswith(("edge","edch")) and nm(q.word).startswith("lab"): o[-1]=NS(word="edgelab",start=o[-1].start,end=q.end)
        else: o.append(q)
    return o
for i,_,c in L:
    x,sr=sf.read(f"voz3/{i}_{SEL[i]}.wav");x=resample_poly(x,2,1);sr*=2;w=c.split();a=[NUM.get(nm(q),nm(q)) for q in w]
    s_,_=W.transcribe(resample_poly(x,1,3).astype("float32"),language="es",word_timestamps=True,condition_on_previous_text=False);ws=[z for g in s_ for z in g.words];ws=une(ws);b=[nm(q.word) for q in ws];T=[None]*len(a)
    for op in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
        if op[0]=="equal" or op[0]=="replace" and op[2]-op[1]==op[4]-op[3]:
            for u,v in zip(range(op[1],op[2]),range(op[3],op[4])): T[u]=[ws[v].start,ws[v].end]
    falt=[w[u] for u in range(len(a)) if T[u] is None]
    e=np.convolve(np.abs(x),np.ones(480)/480,"same");k=np.where(e>.006)[0];fin=len(x)/sr
    ult=T[-1][1] if T[-1] else fin                      # lo que sobre después de la última palabra se corta en el primer silencio
    q=int(ult*sr)-int(.05*sr)
    while q<len(x) and e[min(q,len(x)-1)]>.008: q+=1
    ini=max(0,k[0]-int(.03*sr));q=min(len(x),q+int(.10*sr));x=x[ini:q].copy();n=int(.05*sr);x[-n:]*=np.cos(np.linspace(0,np.pi/2,n))**2;dur=len(x)/sr;o0=ini/sr
    T=[None if z is None else [max(.02,z[0]-o0),min(dur,z[1]-o0)] for z in T];u=0
    while u<len(T):
        if T[u] is None:
            v=u
            while v<len(T) and T[v] is None: v+=1
            t0=T[u-1][1] if u else .03;t1=T[v][0] if v<len(T) else dur-.09;d=max(.05,(t1-t0)/(v-u))
            for z in range(u,v): T[z]=[t0+(z-u)*d,t0+(z-u+1)*d]
            u=v
        else: u+=1
    o=f"voz/final_{i}.wav";sf.write(o,x,sr,subtype="PCM_24");P[i]=dict(arch=o,dur=round(dur,3),pal=[[round(p,3),round(q,3)] for p,q in T]);print(i,SEL[i],round(dur,2),"cola cortada",round(fin-o0-dur,2)," ".join(z.word.strip() for z in ws) if falt else "","| interpoladas:" if falt else "",falt or "")
json.dump(P,open("palabras.json","w"));print("voz total",round(sum(p["dur"] for p in P.values()),1))
