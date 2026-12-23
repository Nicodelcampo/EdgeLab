"""Encuentra la fabrica una ventaja inventada? Y cuanto se pierde por cortar temprano? Ventaja plantada bajo una condicion, en NQ/NY."""
import sys,time,json; import numpy as np; from pathlib import Path
from edgelab.forja import datos,panel,carrera
O=Path('E:/EdgeLab-fabrica/data/m1nt8'); C=Path('E:/EdgeLab-turnos/forja/velas'); val=float(sys.argv[1]); j=1+list(panel.FACTORES).index('toques_ayer')
B={m:panel.Base(m,O,C) for m in datos.MERCADOS}; P=carrera.Pista(panel.Panel(B['NQ'],186,B,datos.vix(O)),1.9775,3,planta=(j,val) if val else None); g=np.random.default_rng(5); R=[]; t=time.time()
while time.time()-t<30:
    q=panel.sortear(panel.FAMILIAS[len(R)%15],g); a=P.correr(q,0,False); R.append((all(a.get(f't{i+1}',-9)>=c for i,(_,c) in enumerate(carrera.ETAPAS)),'final' in a,a.get('tB',0),a['t1'],a['t2'],a['ops'],any('toques' in c for c in a.get('final',{}).get('cond',[]))))
R=np.array(R,float); p,f=R[:,0]>0,R[:,1]>0; print(f'plantado {val:+.2f} ATR: bases {len(R)}, terminadas sin corte {f.sum()}, con corte {(f&p).sum()}, pasan el corte {p.mean():.2f}, tB media {R[:,2].mean():+.2f} (con corte {np.where(p,R[:,2],0).mean():+.2f}), con la condicion correcta {R[f,6].mean() if f.any() else 0:.2f}')
