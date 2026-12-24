"""Las dos reglas congeladas en SPY, DIA y QQQ diarios 1993-2005, solo dias DESC: no eligieron nada. noche = cierre->apertura; dia = apertura->cierre."""
import re; src=open('E:/EdgeLab-turnos/flujo_20261222/tres/pan_viejo.py',encoding='utf8').read().split('\nfor k in A:')[0]; exec(src)
def T(x): m=x.groupby(x.index.to_period('M')).sum(); return m
for nom in('A','B'):
  L={}
  for k in A:
    d=lee(k); o,h,l,c=d.open,d.high,d.low,d.close; tr=pd.concat([h,c.shift()],axis=1).max(axis=1)-pd.concat([l,c.shift()],axis=1).min(axis=1); a=tr.rolling(20).mean(); ib=(c-l)/(h-l).clip(lower=1e-9); v=(V/V.rolling(10).mean()).reindex(d.index); no=(o-c.shift())/a; di=(c-o)/a; f=d.index.strftime('%Y%m%d').astype(int).to_numpy(); ok=holdout.mascara_a5_desc(f)
    R0=dict(regla=(ib<.3)&(v>=1.1),sin=(ib<.3)&(v<1.1),caida_sin_ibs=(ib>=.3)&(v>=1.1)) if nom=='A' else dict(regla=(no>.3)&(di<-.3),noche_no=(no<=.3)&(di<-.3),noche_baja=(no<-.3)&(di<-.3),r_2=(no>.2)&(di<-.3),r_5=(no>.3)&(di<-.5))
    for q,E in R0.items():
      E=E.to_numpy(); ii=ib.to_numpy(); cc=c.to_numpy(); aa=a.to_numpy(); p=-1; s={}
      for i in range(25,len(d)-1):
        if i<=p or not E[i] or not ok[i]: continue
        j=i+1
        if nom=='A':
          while j<min(i+5,len(d)-1) and ii[j]<=.5 and ok[j]: j+=1
        else: j=min(i+2,len(d)-1)
        if not ok[i+1:j+1].all(): j=i+1
        if not ok[j]: continue
        s[d.index[i]]=(cc[j]-cc[i])/aa[i]-3e-4*cc[i]/aa[i]; p=j
      L.setdefault(q,[]).append(pd.Series(s).rename(k))
  for q,x in L.items():
    z=pd.concat(x); g=z.groupby(z.index).mean(); m=T(z); al=pd.period_range('1993-03','2005-12',freq='M'); m=m.reindex(al).fillna(0); print(nom,q,'ops',len(z),'dias',len(g),f'neto/op {z.mean():+.3f} t por dia {tt(g):.2f} Sh {m.mean()/m.std()*12**.5:.2f}',{s.name:round(s.mean(),3) for s in x},'93-99 %.3f 00-05 %.3f'%(z[z.index<"2000"].mean(),z[z.index>="2000"].mean()))
