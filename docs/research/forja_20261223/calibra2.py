"""Iteracion 2: con ventaja plantada y sin ella, cuanto cuesta cada corte y si pedir que las condiciones sirvan por separado separa lo real de la suerte."""
import sys,time,json,numpy as np; sys.path.insert(0,'E:/EdgeLab-sistema')
from edgelab.forja.carrera import *; from edgelab import costos
m,v,mic=sys.argv[1:4]; or_,ca='E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'; T0=time.time()
B={x:Base(x,or_,ca) for x in MERCADOS}; P=Panel(B[m],VENTANAS[v],B,vix(or_)); O=[]; c=costos.friccion_rt_puntos(mic,'base'); A=[('nada',None),('p03',.03),('p05',.05)]
Z={n:Pista(P,c,5,None if a is None else (9,a)) for n,a in A}; g=np.random.default_rng(11); i=0
while time.time()-T0<75:
    q=sortear(FAMILIAS[i%len(FAMILIAS)],g); i+=1
    for n,z in Z.items():
        t=time.time(); o=z.correr(q,0 if n!='nada' else 109,cortar=False,unica=True)
        if 'repetida' in o: continue
        f=o.get('final'); O.append(dict(n=n,t1=o['t1'],t2=o['t2'],t3=o['t3'],tB=o.get('tB'),fin=f is not None,padres=f and f['padres'],bien=bool(f) and any(nombre(9)[:4]==x[:4] for x in f['cond']),ex=f and o['examen']['neto'],ops=o['ops'],seg=time.time()-t))
json.dump(O,open(f'E:/EdgeLab-turnos/forja/cal_{m}.json','w')); print(m,i,len(O),nombre(9))
