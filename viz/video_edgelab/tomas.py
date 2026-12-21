# python tomas.py resto toma0 toma1 [ids]: genera las líneas i%2==resto
from cb import *
import os
from guion import L
k=int(sys.argv[1]);a,b=int(sys.argv[2]),int(sys.argv[3]);ids=sys.argv[4:]
m=carga(2);m.prepare_conditionals("voz2/R2.wav",exaggeration=.5)
P=[(.5,.5),(.6,.45),(.5,.35),(.4,.5),(.65,.5),(.55,.4),(.5,.5),(.6,.35)]
for s in range(a,b):
    for j,(i,t,_) in enumerate(L):
        o=f"voz3/{i}_{s}.wav"
        if j%2!=k or ids and i not in ids or os.path.exists(o): continue
        e,c=P[s%len(P)];torch.manual_seed(1000*s+j);t0=time.time();w=m.generate(t,language_id="es",exaggeration=e,cfg_weight=c);sf.write(o,w.squeeze(0).numpy(),m.sr);print("OK",i,s,round(w.shape[-1]/m.sr,1),round(time.time()-t0),flush=True)
