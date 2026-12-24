"""Fabrica: evento x senal x ventana x unidad (32 mercados y 8 canastas). Elige con unos anios, mide con otros. rot>0 = placebo (resultados corridos rot sesiones)."""
import numpy as np,glob,sys,time,warnings; warnings.filterwarnings('ignore')
from prep_h import H
EVz=np.load('eventos.npz'); ses=EVz['ses']; EN=[k for k in EVz.files if k!='ses']; V=np.stack([EVz[k] for k in EN]).astype('f4'); XT=np.load('externas.npz'); XN=XT.files
an=ses//10000; ym=ses//100; ini=np.r_[True,ym[1:]!=ym[:-1]]; ND=len(ses); W=[(i,j) for i in range(26) for j in range(i+1,26)]
D={f[2:-4]:dict(np.load(f)) for f in sorted(glob.glob('g_*.npz'))}
def lag(x): return np.r_[np.nan,x[:-1]]
def suma(x,n): c=np.cumsum(np.nan_to_num(x)); y=c-np.r_[np.zeros(n),c[:-n]]; return lag(y)
def mtd(x): c=np.cumsum(np.nan_to_num(x)); b=np.where(ini,np.r_[0,c[:-1]],0); b=np.maximum.accumulate(np.where(ini,np.arange(ND),0)); return np.r_[0,c[:-1]]-np.r_[0,c][b]
for d in D.values(): d['pre']=np.stack([lag(d['r']),suma(d['r'],5),suma(d['r'],20),suma(d['r'],60),lag(d['ibs'])-.5,d['gap'],mtd(d['r']),lag(np.where(d['v']>1.3,d['r'],np.nan))],1)
PN=['ayer','5d','20d','60d','ibs','gap','mes','ayer_vol']; CR=['ES','ZN','6E','CL','GC']; CP=np.stack([lag(D[c]['r']) for c in CR]+[mtd(D[c]['r']) for c in('ES','ZN')],1); EX=np.stack([XT[k] for k in XN],1)
SN=['siempre']+PN+['desde_18h','ultimas_h','ventana_ayer','ventana_10d']+['ayer_'+c for c in CR]+['mes_ES','mes_ZN']+['hoy_'+c for c in CR]+list(XN); FIJO=np.c_[CP,EX]
def sig(x):
    s=np.nanstd(x,0); return np.where(np.abs(x)>.3*s,np.sign(x),0)
def sen(m,i,R):
    d=D[m]; G=d['G']; own=np.c_[np.ones(ND),d['pre'],G[:,i]-G[:,0],G[:,i]-G[:,max(i-3,0)],lag(R),suma(R,10)]; hoy=np.stack([D[c]['G'][:,i] for c in CR],1); return np.nan_to_num(np.c_[sig(own[:,:1]*1e9) if 0 else np.ones(ND),sig(own[:,1:]),FS[:,:len(CR)+2],sig(hoy),FS[:,len(CR)+2:]]).astype('f4')
FS=np.nan_to_num(sig(FIJO))
CL=dict(IDX=['ES','NQ','YM','RTY','EMD'],EUR=['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP'],USD=['D_EURUSD','D_GBPUSD','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF'],YEN=['D_EURJPY','D_GBPJPY','D_AUDJPY'],MET=['GC','SI','HG'],EN=['CL','NG'],BON=['ZN','ZB'],FUTFX=['6E','6B','6J']); U={**{m:[m] for m in D},**{'c_'+k:v for k,v in CL.items()}}
def rent(m,w,rot):   # neto por unidad de senal; el lado se aplica al signo bruto
    d=D[m]; i,j=W[w]; r=d['G'][:,j]-d['E'][:,i]; c=d['C'][:,i].copy(); r=np.where(d['desc'],r,np.nan); 
    if rot: r,c=np.roll(r,rot),np.roll(c,rot)
    return r,c
def matriz(u,w,rot):  # bruto y costo diarios de la unidad, ND x K
    i,j=W[w]; g=0; c=0; n=0
    for m in U[u]:
        r,k=rent(m,w,rot); s=sen(m,i,D[m]['G'][:,j]-D[m]['E'][:,i]); ok=np.isfinite(r)&np.isfinite(k); a=np.abs(s)*ok[:,None]; g=g+s*np.where(ok,r,0)[:,None]; c=c+a*np.where(ok,k,0)[:,None]; n=n+a
    q=np.maximum(n,1); return g/q,c/q,(n>0).astype('f4')
SP={'pares>impares':(an%2==0,an%2==1),'impares>pares':(an%2==1,an%2==0),'<=2019>2020+':(an<=2019,an>=2020),'<=2022>2023+':(an<=2022,an>=2023)}
if __name__=='__main__':
    parte,rot=int(sys.argv[1]),int(sys.argv[2]); T0=time.time(); out=[]; gr=[(p,q) for p in(an%2==0,an%2==1) for q in(an<=2019,(an>=2020)&(an<=2022),an>=2023)]; Vg=np.concatenate([V*(p&q)[None] for p,q in gr]).astype('f4'); nE=len(EN); cel=0
    enG={s:[k for k,(p,q) in enumerate(gr) if (tr[p&q]).all() and (p&q).any()] for s,(tr,te) in SP.items()}
    for u in list(U)[parte::2]:
        ac={s:[] for s in SP}
        for w in range(len(W)):
            g,c,n=matriz(u,w,rot); g=g.astype('f4'); c=c.astype('f4'); a=[(Vg@x).reshape(len(gr),nE,-1) for x in(n,g,c,g*g,g*c,c*c)]; cel+=nE*g.shape[1]
            for s in SP:
                N,Sg,Sc,Sgg,Sgc,Scc=(x[enG[s]].sum(0) for x in a); l=np.sign(Sg); neto=(np.abs(Sg)-Sc)/np.maximum(N,1); var=(Sgg+Scc-2*l*Sgc)/np.maximum(N,1)-neto**2; t=np.where(N>=30,neto/np.sqrt(np.maximum(var,1e-9)/np.maximum(N,1)),-9); e,k=np.where(t>2.2); ac[s].append(np.c_[np.full(len(e),w),e,k,l[e,k],t[e,k],N[e,k]])
        for s in SP:
            x=np.concatenate(ac[s]); x=x[np.argsort(-x[:,4])][:1500]; out+= [(u,s,*map(float,r)) for r in x]
    import pickle; pickle.dump((out,cel),open(f'cand_{rot}_{parte}.pkl','wb')); print(parte,rot,cel,len(out),round(time.time()-T0),flush=True)
