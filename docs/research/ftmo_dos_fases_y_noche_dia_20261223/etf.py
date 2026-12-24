"""Noche arriba y dia abajo en ETF diarios 2005-2026 (sectores, indices, bonos, oro) e indices del mundo. Entra al cierre."""
import io,contextlib,glob
with contextlib.redirect_stdout(io.StringIO()): from base import *
from edgelab import holdout
P='E:/EdgeLab-rev1206/data/fabrica_primas_prop/'; SEC=['XLB','XLE','XLF','XLI','XLK','XLP','XLU','XLV','XLY']; G=dict(SECTORES=SEC,INDICES=['SPY','QQQ'],MUNDO=['EFA','EEM'],CREDITO=['HYG','LQD'],BONOS=['TLT','IEF'],ORO_MAT=['GLD','DBC'])
CA={}; MK={}
def DK(m,f):
    if m not in MK: MK[m]=holdout.mascara_a5_desc(f)
    return MK[m]
def lee_(m):
    if m not in CA: d=pd.read_parquet(P+m+".parquet"); CA[m]=d[d.index<"2026-10-01"]
    return CA[m]
def corre(ms,c1,c2,H,modo='si',lado=1,des=0):
    M={}; n=0; su=0
    for m in ms:
        d=lee_(m); o,h,l,c=[d[k].to_numpy(float) for k in'ohlc']; pc=np.r_[np.nan,c[:-1]]; tr=np.maximum(h,pc)-np.minimum(l,pc); a=mov(tr,20); no=lado*(o-pc)/a; di=lado*(c-o)/a; s=no>c1; s=np.roll(s,des) if des else s; E=(s if modo=='si' else ~s if modo=='no' else np.ones(len(c),bool))&(di<-c2); f=d.index.strftime('%Y%m%d').astype(int).to_numpy(); dk=DK(m,f)
        i=np.flatnonzero(E&dk&np.isfinite(a)); i=i[i<len(c)-H]; i=i[dk[i+H]]; u=[];p=-1
        for z in i:
            if z>=p: u.append(z); p=z+H
        u=np.array(u,int); r=lado*(c[u+H]-c[u])/a[u]-3e-4*c[u]/a[u]
        for y,v in zip(f[u]//100,r): M[y]=M.get(y,0)+v
        n+=len(u); su+=r.sum()
    v=np.array([M.get(u,0) for u in U]); sh_=lambda z:z.mean()/(z.std(ddof=1)+1e-9)*12**.5; return n/len(U),su/max(n,1),sh_(v),sh_(v[R18]),t(v[ET]),t(v[~ET]),v
if __name__=='__main__':
    rg=np.random.default_rng(1)
    for g,ms in G.items():
        for lado in(1,-1):
            for c1,c2 in((.2,.2),(.3,.3),(.2,.5)):
                for H in(1,2,3):
                    a=corre(ms,c1,c2,H,'si',lado); b=corre(ms,c1,c2,H,'no',lado); pl=[corre(ms,c1,c2,H,'si',lado,int(z))[2] for z in rg.integers(60,2500,15)]; print(f'{g:9s} lado {lado:+d} noche>{c1} dia<-{c2} H{H} ops/mes {a[0]:4.1f} neto {a[1]:+.3f} Sh {a[2]:5.2f} 18+ {a[3]:5.2f} ta {a[4]:4.1f} ex {a[5]:4.1f} | sin noche {b[1]:+.3f} Sh {b[2]:5.2f} | corrido {np.mean(pl):5.2f} p {np.mean(np.array(pl)>=a[2]):.2f}')
