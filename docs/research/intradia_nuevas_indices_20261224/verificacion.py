"""Verificación del hilo principal: el efecto minuto a minuto alrededor de 15:30-15:50. INTA=<carpeta temporal> .venv/bin/python verificacion.py"""
import base as B, numpy as np, pandas as pd
h=lambda m:f'{m//60:02d}:{m%60:02d}'
G={s:B.P(s) for s in('NQ','ES','YM','RTY')}
def cel(p,a,b,u=.15,t0='09:31',t1='15:55'):
    w=p.prev(np.where(p.entera,(p.sig(h(b))-p.sig(h(a)))/p.atr,np.nan)); return B.ops(p,-np.sign(w)*(np.abs(w)>u),t0,t1)
for s,p in G.items():
    print(s,'neto por operación; filas inicio, columnas fin'); print(pd.DataFrame({h(b):[round(cel(p,a,b).neto.mean(),3) for a in range(925,936)] for b in range(945,956)},index=[h(a) for a in range(925,936)]).to_string())
A=[cel(p,a,b).neto.mean() for a in range(925,936) for b in range(945,956) for p in [G['NQ']]]; print('NQ media de 121 vecinas',np.mean(A),'min',min(A),'max',max(A),'la elegida',cel(G['NQ'],930,950).neto.mean())
R={s:np.mean([cel(p,a,b).neto.mean() for a in range(925,936) for b in range(945,956)]) for s,p in G.items()}; print(R)
# suavizada: promedio de los movimientos de las 121 ventanas, umbral que da la misma cantidad de operaciones
for s,p in G.items():
    w=np.mean([p.sig(h(b))for b in range(945,956)],0)-np.mean([p.sig(h(a)) for a in range(925,936)],0); w=p.prev(np.where(p.entera,w/p.atr,np.nan)); u=np.nanquantile(np.abs(w),1-len(cel(p,930,950))/np.isfinite(w).sum()); o=B.ops(p,-np.sign(w)*(np.abs(w)>u),'09:31','15:55'); d=o.neto; print(s,'suavizada n',len(d),'neto',round(d.mean(),3),'t',round(d.mean()/d.std()*len(d)**.5,2),'2018+',round(d[o.f>20180000].mean(),3),'2022+',round(d[o.f>20220000].mean(),3))
