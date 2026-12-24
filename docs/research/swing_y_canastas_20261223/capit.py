from motor2 import *
vx=V.vix_close.to_numpy(); R=lambda k:lambda x:(x.c-prev(x.c,k))/x.atr
rk=lambda x:pct(x,250)
def comp(x,vol=True,bajista=True):
    s=1 if bajista else -1; f=[rk((x.hd-x.ld)/x.atr),rk(x.vol/mov(x.vol,20)),rk(-s*(x.c-x.o)/x.atr),rk(-s*R(3)(x))]
    if vol: f+= [rk(vx/prev(vx)),rk(vx/mov(vx,10))]
    return np.nanmean(np.array(f),0)
CB=matriz(lambda x:comp(x,True)); CP=matriz(lambda x:comp(x,False)); CU=matriz(lambda x:comp(x,False,False)); IB=matriz(lambda x:x.ibs); D1=matriz(R(1))
if __name__!="__main__": raise SystemExit
rows=[]
for ms,nm in ((IND,'US'),(EU,'EU'),(AS,'ASIA'),(COM,'COM'),(BON,'BON'),(FXF+FXD,'FX')):
    for H in (1,3,5):
        base=np.where(D1<0,1.,0)
        for n_,S in dict(ibs20=(IB<.2)*1.,cap70=(CB>.7)*1.,cap80=(CB>.8)*1.,cap70_ibs=((CB>.7)&(IB<.3))*1.,cap70_noibs=((CB>.7)&(IB>=.3))*1.,ibs_sin=((CB<=.7)&(IB<.2))*1.,peso=np.clip((CB-.5)*2,0,1)*(D1<0),propio75=(CP>.75)*1.,euforia75_corto=(CU>.75)*-1.).items(): rows.append(dict(z=nm,H=H,r=n_,**medir(S,H,ms,40)))
D=show([r for r in rows if r['z']=='US' or r['sh']>.35 or r['sh']<-.6]); pd.DataFrame(rows).to_pickle('capit.pkl'); print(len(rows))
