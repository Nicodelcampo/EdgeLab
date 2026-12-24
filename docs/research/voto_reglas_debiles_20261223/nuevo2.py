import pickle,sys,time,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.forja import conjunto as c,mando; from edgelab.forja.datos import vix,particion; from edgelab.forja.panel import FACTORES,Base,Panel
w=int(sys.argv[1]); D=pickle.load(open('duro.pkl','rb'))['D'].reset_index(drop=True); H=pickle.load(open('voto_real.pkl','rb'))['H']; HF=pickle.load(open('voto_falso.pkl','rb'))['H']; or_,ca='E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'
sg=lambda H:(lambda v:np.sign(v)*(np.abs(v)>=.5))(H[D.i,D.b]*D.lado.to_numpy())
def dif(s,y=None): 
    y=D.nm.to_numpy() if y is None else y; o=[]
    for p in (1,2): q=(D.p==p).to_numpy(); u=pd.Series(s[q]*y[q]).groupby(D.d.to_numpy()[q]).sum(); o.append(float(u.mean()/u.std()*len(u)**.5))
    return o
if w:
    z=c.Mesa(or_,ca,solo=('NQ',)); R=c.distintas(mando._lineas(mando.casa()/'conjunto.jsonl.gz'),3.)['real']; R=[r for r in R if r['t']>=3.772][:1500]; g=np.random.default_rng(900+w); t=time.time(); o=[]; n=len(z.Z['NQ'].P.B.ses)
    while time.time()-t<110: o.append(dif(sg(c.voto(z.Z['NQ'],R,int(g.integers(20,n-20))))))
    pickle.dump(o,open(f'giros_{w}.pkl','wb')); sys.exit()
BB={x:Base(x,or_,ca) for x in ('NQ','ES','RTY','YM','EMD','ZN','6E')}; P=Panel(BB['NQ'],186,BB,vix(or_)); F=dict(zip(FACTORES,P.F)); SI=[k for k in ('mov','vwap','osc','empuje','noche','ayer','clase','ruido') if k in F]; b1=np.maximum(D.b-1,0); X0=np.c_[[np.clip(np.nan_to_num(F[k][D.i,b1])/np.nanstd(F[k])*D.lado,-2,2) for k in SI]].T; v=sg(H)
print('correlacion voto con simples',{k:round(float(np.corrcoef(v,X0[:,j])[0,1]),2) for j,k in enumerate(SI)})
for p,n in ((1,'taller'),(2,'examen')):
    q=(D.p==p).to_numpy(); X=np.c_[v[q],X0[q]]; X=X-X.mean(0); y=D.nm.to_numpy()[q]; A=np.linalg.inv(X.T@X); co=A@X.T@y; U=pd.DataFrame(X*(y-X@co)[:,None]).groupby(D.d.to_numpy()[q]).sum().to_numpy(); print('regresion',n,'t:',dict(zip(['voto',*SI],(co/np.sqrt(np.diag(A@(U.T@U)@A))).round(2))),'coef voto',co[0].round(3))
for k,o in {'sin W':D['mod']!='W','sin T ni V':~D['mod'].isin(['T','V']),'solo W':D['mod']=='W'}.items(): print(k,np.round(dif(v*o.to_numpy()),2))
E=D[D.p==2].assign(v=v[D.p==2]); 
for n,m in (('todo',E.v>-9),('sin en contra',E.v>=0),('solo a favor',E.v>0)): u=(E.nz*m).groupby(E.d).sum(); print('canasta examen',n,'ops',int(m.sum()),'suma',round(u.sum(),1),'t',round(u.mean()/u.std()*len(u)**.5,2))
O=pd.read_pickle('ops_vorb.pkl'); ses=BB['NQ'].ses; I=pd.Series(np.arange(len(ses)),ses); ts=lambda x:round(x.mean()/x.std()*len(x)**.5,2) if len(x)>5 else None
for k,x in O.items():
    x=x[x.ses.isin(ses)].copy(); x['p']=particion(x.ses.to_numpy()); x['v']=H[I.reindex(x.ses).to_numpy(),((x.e-930)//5).to_numpy()]*x.lado.to_numpy()
    for n,y in (('2018+ examen',x[(x.p==2)&(x.ses>20180000)]),('2018+ taller',x[(x.p==1)&(x.ses>20180000)]),('vieja examen',x[(x.p==2)&(x.ses<20180000)])): print(k,n,*[f'{a} {len(u)} {u.n.mean():+.3f} ({ts(u.groupby("ses").n.sum())})' for a,u in (('favor',y[y.v>=.5]),('nada',y[y.v.abs()<.5]),('contra',y[y.v<=-.5])) if len(u)>7],sep=' | ')
