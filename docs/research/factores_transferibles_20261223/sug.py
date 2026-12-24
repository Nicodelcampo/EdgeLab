"""Sugeridor: con lo aprendido en unos meses, que factor probar en que regla; se juzga en otros meses."""
from vara import *; import stats; from stats import FN
def ef(X,m):       # efecto (pendiente) y su error con los meses m
    n=X['n'][:,m].sum(1); xy=X['xy'][:,m].sum(1)-X['x'][:,m].sum(1)*X['yv'][:,m].sum(1)/np.maximum(n,1); xx=X['xx'][:,m].sum(1); b=xy/np.maximum(xx,1e-9); mu=X['yv'][:,m].sum(1)/np.maximum(n,1); e=X['xy'][:,m]-X['x'][:,m]*mu[:,None]-b[:,None]*X['xx'][:,m]; se=np.sqrt((e**2).sum(1))/np.maximum(xx,1e-9); bad=(n<80)|(se<=0)|(xx<3); return np.where(bad,np.nan,b),np.where(bad,np.nan,se)
def mejora(X,m,sg_):   # bruto y neto de quedarse con la mitad buena, menos todo
    N=X['N'][:,m].sum(1)[:,None]; g=X['g'][:,m].sum(1)[:,None]; nh=X['nh'][:,m].sum(1); gh=X['gh'][:,m].sum(1); n=X['n'][:,m].sum(1); nl=n-nh; gl=g-gh; a=np.where(sg_>0,gh/np.maximum(nh,1),gl/np.maximum(np.where(n>.8*N,N-nh,nl),1)); return a-g/np.maximum(N,1),a
def fam(q): p=q.split('|'); r=p[0]; return ('I'+r[1:].split('_')[0] if r[0]=='I' and '_' in r else r) if len(p)>2 and p[1]=='rep' else ''.join(c for c in r.split('_')[0] if not c.isdigit() and c!='.')+('_'+r.split('_')[1] if '_' in r else '')
def meta(X):
    f=np.array([fam(q) for q in X['filas']]); m=np.array([q.split('|')[-1] for q in X['filas']]); cl=np.where(np.isin(m,['ES','NQ','YM','RTY']),0,1); s=np.array([q.split('|')[1] for q in X['filas']]); return f,m,cl,s
def grupo(b,se,G,mask):   # media ponderada por grupo, sin las filas vetadas; devuelve (filas x factores)
    w=np.where(np.isfinite(b)&mask[:,None],1/(se**2+.05**2),0); v=np.nan_to_num(b)*w; u,ix=np.unique(G,return_inverse=True); A=np.zeros((len(u),b.shape[1])); W=A.copy(); np.add.at(A,ix,v); np.add.at(W,ix,w); return (A/np.maximum(W,1e-9))[ix],W[ix]
def modelos(X,m,frio,rng):
    """frio: la familia entera no se probo con ese factor -> solo aprende de otras familias."""
    b,se=ef(X,m); f,mk,cl,s=meta(X); n,F=b.shape; P={k:np.full((n,F),np.nan) for k in('media','clase','firma','rango_bajo')}
    Z=np.c_[np.nan_to_num(pd.DataFrame(X['firma']).groupby(cl).transform(lambda v:(v-v.mean())/v.std()).to_numpy()).clip(-3,3),(X['hora']-np.nanmean(X['hora']))/np.nanstd(X['hora']),cl,s=='1h']; Z=(Z-Z.mean(0))/np.maximum(Z.std(0),1e-9)
    w=np.where(np.isfinite(b),1/(se**2+.05**2),0); B=np.nan_to_num(b); fs=np.unique(f); pl=np.array_split(rng.permutation(fs),8) if frio else [np.array([])]
    for q in pl:
        te=np.isin(f,q) if frio else np.ones(n,bool); tr=~te if frio else te; mu=(w[tr]*B[tr]).sum(0)/np.maximum(w[tr].sum(0),1e-9); P['media'][te]=mu
        for c in(0,1): t2=tr&(cl==c); P['clase'][te&(cl==c)]=(w[t2]*B[t2]).sum(0)/np.maximum(w[t2].sum(0),1e-9)
        base=np.where((cl==0)[:,None],P['clase'],P['clase'])*0
        for c in(0,1): t2=tr&(cl==c); base[cl==c]=(w[t2]*B[t2]).sum(0)/np.maximum(w[t2].sum(0),1e-9)
        for j in range(F):
            W=w[tr,j]; A=Z[tr]; y=B[tr,j]-base[tr,j]; k=W.sum()*1.; P['firma'][te,j]=base[te,j]+Z[te]@np.linalg.solve((A*W[:,None]).T@A+np.eye(A.shape[1])*k,(A*W[:,None]).T@y)
    if not frio:
        P['propio']=b; g1,w1=grupo(b-P['clase'],se,np.char.add(f.astype(str),cl.astype(str)),np.ones(n,bool)); tau=.06; pr=P['clase']+g1*w1/(w1+1/tau**2); t2=.06; k=(1/se**2)/(1/se**2+1/t2**2); P['mezcla']=np.where(np.isfinite(b),pr+k*(b-pr),pr); pf=P['firma']; pr2=(pr+pf)/2; P['mezcla_firma']=np.where(np.isfinite(b),pr2+k*(b-pr2),pr2)
        R=np.where(np.isfinite(b),P['mezcla'],0); u,sv,vt=np.linalg.svd(R/1.,full_matrices=False); P['rango_bajo']=(u[:,:3]*sv[:3])@vt[:3]
    else: del P['rango_bajo']
    return P
def examina(X,meses,frio,nf=4,sem=0):
    rng=np.random.default_rng(sem); pl=np.array_split(rng.permutation(meses),nf); R=[]
    for q in pl:
        tr=np.setdiff1d(meses,q); P=modelos(X,tr,frio,rng); b,se=ef(X,q); g=np.nan_to_num(X['g'][:,tr].sum(1)/np.maximum(X['N'][:,tr].sum(1),1))
        for k,p in P.items():
            ok=np.isfinite(p)&np.isfinite(b); W=1/(se**2+.1**2); w=W[ok]; a,c=p[ok],b[ok]; am,cm=(w*a).sum()/w.sum(),(w*c).sum()/w.sum(); r=(w*(a-0)*(c-0)).sum()/np.sqrt((w*a*a).sum()*(w*c*c).sum()); r2=(w*(a-am)*(c-cm)).sum()/np.sqrt((w*(a-am)**2).sum()*(w*(c-cm)**2).sum()); d,niv=mejora(X,q,p)
            top=np.where(ok,np.abs(p),-1); u=np.sort(top[ok])[-max(20,ok.sum()//20)]; T=top>=u; j=top.argmax(1); i=np.arange(len(j)); v=top[i,j]>0; R.append(dict(modelo=k,corr=r,corr_c=r2,signo=np.mean(np.sign(a)==np.sign(c)),mejora_top5=np.average(d[T]),mejora_1xregla=d[i[v],j[v]].mean(),azar=d[ok].mean()*0+np.mean(mejora(X,q,rng.choice([-1.,1.],p.shape))[0][ok])))
    return pd.DataFrame(R).groupby('modelo').mean()
if __name__=='__main__':
    D=pd.read_pickle(AQ+'/stats.pkl'); M_=D['mes']; ta=np.flatnonzero(~np.isin(M_,list(EXA))); X=D['real']; pd.set_option('display.width',200)
    for frio in(True,False):
        print('\n=== ','EN FRIO: familia que nunca se probo' if frio else 'CON MEDICION PROPIA'); print(pd.concat([examina(X,ta,frio,sem=s) for s in range(4)]).groupby(level=0).mean().round(4).to_string()); print('placebo (factores de otro dia)'); print(pd.concat([examina(Y,ta,frio,sem=s) for s,Y in enumerate(D['plac'])]).groupby(level=0).mean().round(4).to_string())
