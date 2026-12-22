"""Placebo de familia: corre el calendario y se queda con el MEJOR t de toda la grilla (mide cuanto da elegir)."""
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): from ana import *
rng=np.random.default_rng(9)
def mejor(cells, reps=1000):
    # cells: (matriz neto dia, activa dia) por celda; t mensual
    def t(v,a,mi):
        s=np.bincount(mi,np.where(a,v,0.)); n=np.bincount(mi); s=s[n>0]; return s.mean()/s.std(ddof=1)*len(s)**.5 if s.std()>0 else 0
    ob=[t(*z) for z in cells]; mx=[]
    for _ in range(reps):
        u=rng.uniform(.02,.98); mx.append(max(t(v,np.roll(a,int(u*len(a))),mi) for v,a,mi in cells))
    return np.array(ob),np.array(mx)
Cs=[];nm=[]
curvas=[(cu,sen(cur=tuple(cu))) for cu in ("A","B","C","D","ABCD")]
for s in ("6J","6E","6B","GC","SI","HG"):
    for cu,o in curvas:
        for sal in ("15:55","09:25"):
            for l in (1,-1):
                R,a=yen(s=s,sal=sal,o=o,lado=l); v=R.iloc[:,0]; k=v.notna(); Cs.append((v[k].to_numpy(),a.iloc[:,0][k].to_numpy(),pd.factorize(v.index[k]//100)[0])); nm.append((s,cu,sal,l))
ob,mx=mejor(Cs); i=nm.index(("6J","ABCD","15:55",1)); print("YEN celdas",len(Cs),"t",round(ob[i],2),"p familia",(1+(mx>=ob[i]).sum())/1001,"q95 del maximo",round(np.quantile(mx,.95),2),"mejor",nm[int(ob.argmax())])
Cs=[];nm=[]
def dia(R,a):
    h=R.notna(); return R,a
VV={(sal,l):(tab(lambda s,t:((l*(t["p"+sal]-t["p18:30"])-c(s))/t.atr).where(t.limpia),I)) for sal in ("09:25","12:00","15:55") for l in (1,-1)}
def t2(v,a,mi): s=np.bincount(mi,(v*a).sum(1)); return s.mean()/s.std(ddof=1)*len(s)**.5 if s.std()>0 else 0
for (a0,b0) in (("15:55","16:45"),("16:00","16:45"),("15:55","16:10"),("16:10","16:45")):
    Z=X(a0,b0)
    for u in (.08,.12,.2):
        for sg in (-1,1):
            for q,v in VV.items(): Cs.append((v.fillna(0).to_numpy(),(((sg*Z)>u).reindex(v.index)).to_numpy(),pd.factorize(v.index//100)[0])); nm.append((a0,b0,u,sg)+q)
ob=np.array([t2(*z) for z in Cs]); mx=[]
for _ in range(500):
    u=rng.uniform(.02,.98); mx.append(max(t2(v,np.roll(a,int(u*len(a)),0),mi) for v,a,mi in Cs))
mx=np.array(mx); i=nm.index(("15:55","16:45",.12,-1,"09:25",1)); print("POSCIERRE celdas",len(Cs),"t",round(ob[i],2),"p familia",(1+(mx>=ob[i]).sum())/501,"q95 max",round(np.quantile(mx,.95),2),"mejor",nm[int(ob.argmax())],round(ob.max(),2))
