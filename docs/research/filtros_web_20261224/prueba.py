"""Cada filtro contra si mismo corrido a otras fechas; p de familia = maximo entre todos los filtros. Solo DESC, NQ 2018+, entradas 09:30-15:59."""
from filtros import *; from edgelab.holdout import mascara_a5_desc
MODS='A1 A20 C E F N P Q R S T V W Z'.split()
def modulos():
    z=PN('NQ'); ses=z.X.ses; L=[]
    for k in MODS:
        y=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); s=y.fecha.astype(int).to_numpy(); y=y[mascara_a5_desc(s)&(s<20261001)&(s>=20180000)]; ny=pd.to_datetime(y.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); mi=(ny.dt.hour*60+ny.dt.minute)-1; q=mi.between(570,959); y=y[q]; e=((mi[q]-1080)%1440).to_numpy(); L.append(pd.DataFrame(dict(m=k,ses=y.fecha.astype(int).to_numpy(),s=y.side.to_numpy(float),e=e,y=(y.neto/y.neto.std()).to_numpy())))
    D=pd.concat(L,ignore_index=True); D=D[D.ses.isin(ses[z.ok])].reset_index(drop=True); i=np.searchsorted(ses,D.ses); D['mov']=D.s*(z.X.P[i,D.e]-z.op[i])/z.at[i]; return D
def tendencia(m,desde,hasta):     # disparos de tendencia que salen al cierre, un voto por regla
    d=pd.read_pickle(f'E:/EdgeLab-turnos/flujo_20261222/transfer/gen_{m}.pkl')[['regla','ses','g','c','lado','e','ex']]; a=d.regla.str.split('|',expand=True); d=d[(a[1]=='cierre')&a[0].isin(['orb15','orb60','ext1.0','banda1.5','canal60','ruido_de_otros','ext_del_lider','vwap0.0'])&(d.ses>=desde)&(d.ses<hasta)]; d=d[mascara_a5_desc(d.ses.to_numpy())]; n=d.g-d.c; return pd.DataFrame(dict(m=d.regla.str.split('|').str[0],ses=d.ses,s=d.lado.astype(float),e=d.e,y=n/n.groupby(d.regla).transform('std'))).reset_index(drop=True)
def mide(D,m,nom,desde=20180000,hasta=20261001,npl=300,solo=None,sal=True):
    z=PN(m); ses=z.X.ses; F=filtros(m); F={k:v for k,v in F.items() if solo is None or k in solo}; R={k:(pd.Series(np.where(np.isfinite(v),v,np.nan)).rolling(250,min_periods=60).rank(pct=True).to_numpy()-.5 if len(np.unique(v[np.isfinite(v)]))>9 and s==0 else v) for k,(v,s) in F.items()}
    for k,(v,s) in F.items():
        if s: a=pd.Series(np.abs(np.where(np.isfinite(v),v,np.nan))); R[k]=np.sign(v)*a.rolling(250,min_periods=60).rank(pct=True).to_numpy()     # signo por tamano relativo
    I=np.flatnonzero(z.ok&(ses>=desde)&(ses<hasta)); D=D[D.ses.isin(ses[I])]; N=len(I); i=np.searchsorted(ses[I],D.ses); s=D.s.to_numpy(); g=pd.factorize(D.m+D.s.astype(str))[0]; ng=g.max()+1; ct=np.maximum(np.bincount(g,minlength=ng),1); y=D.y.to_numpy(); yc=y-(np.bincount(g,y,ng)/ct)[g]
    def T(X,k):
        x=X[(i+k)%N]*1.; x=x-(np.bincount(g,x,ng)/ct)[g]; w=np.bincount(i,x*yc,N); q=np.sqrt((w*w).sum()); return w.sum()/q if q>0 else 0.
    rng=np.random.default_rng(7); K=np.sort(rng.choice(np.arange(15,N-15),min(npl,N-30),replace=False)); o={}; PL={}
    for k,(v,sg_) in F.items():
        X=np.nan_to_num(R[k][I]); X=X
        f=(lambda j:(X[(i+j)%N]*s)) if sg_ else (lambda j:X[(i+j)%N])
        def TT(j): x=f(j); x=x-(np.bincount(g,x,ng)/ct)[g]; w=np.bincount(i,x*yc,N); q=np.sqrt((w*w).sum()); return w.sum()/q if q>0 else 0.
        t0=TT(0); p=np.array([TT(j) for j in K]); PL[k]=(p-p.mean())/p.std(); x=f(0); sg=np.sign(t0); md=np.median(x); b=(x*sg>md*sg) if len(np.unique(x))>6 else (x*sg>x.mean()*sg); ex=examen(D.ses.to_numpy()); mt=lambda q:round(float(y[q].mean()),3) if q.sum()>30 else np.nan; S=lambda q:(lambda u:round(u.mean()/u.std()*252**.5,2) if u.std()>0 else np.nan)(np.bincount(i[q],y[q],N))
        o[k]=dict(t=t0,z=(t0-p.mean())/p.std(),p=(1+(np.abs(p-p.mean())>=abs(t0-p.mean())).sum())/(len(p)+1),ops=int(b.sum()),bueno=mt(b),resto=mt(~b),taller=mt(b&~ex),taller_r=mt(~b&~ex),examen=mt(b&ex),examen_r=mt(~b&ex),suma_b=round(float(y[b].sum())),suma=round(float(y.sum())),sh_b=S(b),sh=S(b|True))
    o=pd.DataFrame(o).T; M=np.abs(np.stack([*PL.values()])).max(0); o['p_fam']=[(1+(M>=abs(q)).sum())/(len(M)+1) for q in o.z]; o=o.sort_values('p')
    if sal: print(f'\n== {nom}: {len(D)} operaciones, {N} fechas, {len(o)} filtros'); print(o.round(3).to_string())
    return o
if __name__=='__main__':
    pd.set_option('display.width',260); w=sys.argv[1]
    if w=='mod':
        D=modulos(); q=D.groupby('m').mov.mean(); tr=q.index[q>0]; print('empuje a favor al entrar',q.round(2).to_dict()); o=mide(D,'NQ','14 modulos'); o.to_pickle('mod.pkl')
    if w=='modT': D=modulos(); q=D.groupby('m').mov.mean(); mide(D[D.m.isin(q.index[q>.05])],'NQ','modulos de tendencia '+','.join(q.index[q>.05])).to_pickle('modT.pkl')
    if w=='modR': D=modulos(); q=D.groupby('m').mov.mean(); mide(D[D.m.isin(q.index[q<=.05])],'NQ','modulos de vuelta '+','.join(q.index[q<=.05])).to_pickle('modR.pkl')
    if w=='ten': mide(tendencia('NQ',20180000,20261001),'NQ','8 disparos de tendencia al cierre').to_pickle('ten.pkl')
