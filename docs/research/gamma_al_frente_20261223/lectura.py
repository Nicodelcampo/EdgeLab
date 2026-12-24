"""Ver PLAN_LECTURA.md."""
import sys,numpy as np,pandas as pd; sys.path.insert(0,'E:/EdgeLab-sistema'); from edgelab.holdout import a5_bloque; from edgelab.forja.panel import Base; g=np.random.default_rng(11)
A=sys.argv[1]; W=pd.read_csv(A+'/walls_02/NQ_support.csv',parse_dates=['d','t']).dropna(subset=['gl','gh']); W['ses']=W.t.dt.strftime('%Y%m%d').astype(int); W=W.sort_values('ses').reset_index(drop=True); assert W.ses.is_unique and all(a5_bloque(s)=='DESC' for s in W.ses)
x=pd.read_csv(A+'/walls_03/NQ_exposure.csv',parse_dates=['t']); x['ses']=x.t.dt.strftime('%Y%m%d').astype(int); sh=x.pivot(index='ses',columns='side',values='share').reindex(W.ses); SH=sh[[-1,1]].to_numpy()
b=Base('NQ','E:/EdgeLab-fabrica/data/m1nt8','E:/EdgeLab-turnos/forja/velas'); atr=pd.Series(b.atr,b.ses); L=[]
for k in 'A1 A20 C E F N P Q R S T V W Z'.split():
    y=pd.read_pickle(f'E:/EdgeLab-turnos/modulos/{k}.pkl'); y['fecha']=y.fecha.astype(int); y=y[(y.fecha<20261001)&y.fecha.map(lambda f:a5_bloque(int(f))=='DESC')]; ny=pd.to_datetime(y.entry_time_utc,utc=True).dt.tz_convert('America/New_York'); y=y[(ny.dt.hour*60+ny.dt.minute).between(570,959)&y.fecha.isin(W.ses)]; L.append(pd.DataFrame(dict(m=k,ses=y.fecha.to_numpy(),s=y.side.to_numpy(float),px=y.entry_price.to_numpy(float),n=y.neto.to_numpy(float),br=y.bruto.to_numpy(float))))
D=pd.concat(L,ignore_index=True); D['atr']=atr.reindex(D.ses).to_numpy(); D=D[D.atr>0].reset_index(drop=True); D['z']=D.n/D.groupby('m').n.transform('std'); D['zb']=D.br/D.groupby('m').n.transform('std'); D['y']=D.z-D.groupby('m').z.transform('mean')
i=np.searchsorted(W.ses,D.ses); N=len(W); mod=D['m'].astype('category').cat.codes.to_numpy(); ref=W.ref.to_numpy(); w=W.w.to_numpy(); RH=(W.gh.to_numpy()/ref-1)/w; RL=(W.gl.to_numpy()/ref-1)/w; y=D.y.to_numpy(); s=D.s.to_numpy(); px=D.px.to_numpy(); at=D.atr.to_numpy()
def dist(k,atras=False): j=(i+k)%N; h=ref[i]*(1+RH[j]*w[i]); l=ref[i]*(1+RL[j]*w[i]); lado=-s if atras else s; return np.where(lado>0,h-px,px-l)/at,np.where(lado>0,SH[j,1],SH[j,0])
def fila(k,u=.4,peso=False,atras=False,sel=None):
    d,c=dist(k,atras); q=((d>0)&(d<=u)).astype(float)*(c if peso else 1); q=np.where(np.isfinite(q),q,0); o=np.ones(len(q),bool) if sel is None else sel; a=np.bincount(mod[o],q[o],mod.max()+1)/np.maximum(np.bincount(mod[o],minlength=mod.max()+1),1); return np.bincount(i[o],((q-a[mod])*y)[o],N),q
tt=lambda v:v.sum(-1)/np.sqrt((v**2).sum(-1)); K=np.r_[0,np.arange(10,N-9)]
def prueba(nm,cal=False,**k):
    M=np.stack([fila(r,**k)[0] for r in K]); t=tt(M); p=(1+(np.abs(t[1:])>=abs(t[0])).sum())/len(t); q=fila(0,**k)[1]; q=q>0; o=k.get('sel'); o=np.ones(len(q),bool) if o is None else o; dif=y[q&o].mean()-y[~q&o].mean(); print(f'{nm:34s} cerca {int((q&o).sum()):5d} en {len(np.unique(i[q&o]))} fechas | dif {dif:+.3f} desvios | t {t[0]:+.2f} | placebo media {t[1:].mean():+.2f} desvio {t[1:].std():.2f} | p {p:.3f}',flush=True)
    if cal:
        for et,bl in (('fecha',np.arange(N)),('semana',pd.factorize(pd.to_datetime(W.ses.astype(str)).dt.strftime('%G%V'))[0])):
            c=0; den=np.sqrt((M**2).sum(1))
            for _ in range(10): e=g.choice([-1.,1.],(1000,bl.max()+1))[:,bl]; T=np.abs(e@M.T/den); c+=(((T[:,1:]>=T[:,:1]).sum(1)+1)/len(t)<.05).sum()
            print(f'   calibracion por {et}: {c/100:.2f} % de falsos en 10.000')
    return p
print('operaciones',len(D),'fechas',D.ses.nunique()); nw=(D['m']!='W').to_numpy(); prueba('PRINCIPAL 0,4 ATR',cal=True); prueba('PRINCIPAL sin W',sel=nw)
print('--- secundarios'); prueba('0,2 ATR',u=.2); prueba('0,7 ATR',u=.7); prueba('0,4 por concentracion',peso=True); prueba('pared atras 0,4',atras=True); f=pd.to_datetime(D.ses.astype(str)); prueba('sin cambio de contrato',sel=~(f.dt.month.isin([3,6,9,12])&f.dt.day.between(8,21)).to_numpy())
q=fila(0)[1]>0; D['q']=q; Y=D.ses//10000; r=D.groupby([Y,'q']).z.agg(['size','mean']).unstack().round(3); print('por anio (neto en desvios)\n',r.to_string()); print('por modulo\n',D.groupby(['m','q']).z.agg(['size','mean']).unstack().round(3).to_string())
print('neto y bruto medios: cerca',round(D.z[q].mean(),3),round(D.zb[q].mean(),3),'resto',round(D.z[~q].mean(),3),round(D.zb[~q].mean(),3))
for et,o in (('todas',np.ones(len(D),bool)),('sin las cercanas',~q),('solo cercanas',q)):
    v=np.bincount(i[o],D.z[o],N); print(f'canasta {et}: ops {o.sum()} total {v.sum():+.1f} por anio {v.sum()/(N/252):+.1f} Sharpe {v.mean()/v.std()*252**.5:.2f}')
D.to_pickle('lectura.pkl')
