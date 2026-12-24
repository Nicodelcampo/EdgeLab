import modelo as M,numpy as np
P=M.P
# ventaja plantada: 0.06 ATR a favor de seguir la noche cuando ésta fue grande (|noche|>.3) en índices, sólo TAR
k=(P.cls==0)&(P.noche.abs()>.3); print('dias plantados por mes',k.sum()/P.ses.nunique()*21)
P.loc[k,'yTAR']+=.06*np.sign(P.noche[k])
for m in ('ridge','gbm'):
    q=M.corre('TAR',m)
    for c in (1,2): r,_=M.mide(q,'TAR',c); print(m,c,{a:round(float(b),3) for a,b in r.items()})
