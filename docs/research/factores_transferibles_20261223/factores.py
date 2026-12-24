"""Factores en la entrada de cada operacion de las reglas vivas; que factor paga en cada donante y si pasa a las demas."""
from pan5 import *
FI=dict(ext_R=('osc',1),lejos_apertura=('mv',1),lejos_vwap=('dvw',1),banda_ruido=('ru',1),eficiencia=('efi',0),rango_usado=('rng',0),vol_rel=('rv',0))
FD=dict(vol_propia=('atpr',0),toques_ayer=('toq',0),lado_ayer=('lpre',1),ret_ayer=('pre',1),rango_ayer=('prg',0),noche=('noche',1),vix=('vix',0),salto_vix=('dvix',0),gamma=('gex',0),curva_vix=('cur',0))
X_r=lambda z:np.nan_to_num(z.X.r)
def fac(d,i):
    z=PN(i); p=pd.Series(np.arange(z.X.n),z.X.ses).reindex(d.ses).astype(int).to_numpy(); k=(d.ent.to_numpy(int)-z.T0)//5-1; L=d.lado.to_numpy(float); r={}; v=(k>=0)&(k<NB); K=np.clip(k,0,NB-1)
    for n,(q,s) in FI.items(): x=getattr(z,q)[p,K]*(L if s else 1); r[n]=np.where(v,x,np.nan)
    a=acuerdo(i)[p,K]*L if i in IDX else np.nan*L; r['acuerdo_indices']=np.where(v,a,np.nan)
    for n,(q,s) in FD.items(): r[n]=getattr(z,q)[p]*(L if s else 1)
    u=np.where(L>0,z.ph[p]-z.c[p,K],z.c[p,K]-z.pl[p])/z.at[p]; r['aire_a_extremo_ayer']=np.where(v,u,np.nan)
    # --- factores nuevos, convencionales y no
    g=lambda x:np.where(v,x[p,K],np.nan)
    ld='NQ' if i in('ES','YM','RTY') else 'ES'; r['osc_lider']=g(otro(i,ld,'osc'))*L; r['bonos']=g(otro(i,'ZN','mv'))*L; r['dolar']=-g(otro(i,'6E','mv'))*L
    a=z.at[:,None]; c6=np.c_[np.repeat(z.op[:,None],6,1),z.c[:,:-6]]; r['empuje_30m']=g((z.c-c6)/a)*L; r['retroceso']=np.where(v,np.where(L>0,z.H[p,K]-z.c[p,K],z.c[p,K]-z.L[p,K])/z.at[p],np.nan)
    ra=(z.h-z.l)/a; m3=pd.DataFrame(ra).T.rolling(3).mean().T.to_numpy(); m12=pd.DataFrame(ra).T.rolling(12,min_periods=6).mean().T.to_numpy(); r['aceleracion']=g(m3/m12); vv=pd.DataFrame(z.v).T.rolling(3).sum().T.to_numpy(); r['vol_ahora']=g(vv/pd.DataFrame(vv).shift(1).rolling(20,min_periods=10).mean().to_numpy())
    r['ancho_apertura']=np.where(v,((z.H[:,2]-z.L[:,2])/z.at)[p],np.nan)*np.where(k>=2,1,np.nan); r['minuto']=np.where(v,k,np.nan)*1.
    dl=np.sign(z.c-z.o); r['velas_a_favor']=g(pd.DataFrame(dl).T.rolling(6,min_periods=1).sum().T.to_numpy())*L; r['cruces_vwap']=g(np.cumsum(np.c_[np.zeros(len(dl)),np.abs(np.diff(np.sign(z.dvw),axis=1))>1],1))
    r['costo_rel']=z.costo[p]; r['semana']=pd.Series(X_r(z)).rolling(5).sum().shift(1).to_numpy()[p]*L; r['cierre_ayer']=(z.ibs[p]-.5)*L
    f=pd.DataFrame(r,index=d.index); f.loc[np.array(d.ent<z.T0)&False]=np.nan; return f
if __name__=='__main__':
    d=pd.read_pickle('../equipo/patas.pkl').reset_index(drop=True); d=d[d.m.isin(IDX)&(d.ent>=t('0930'))]; d=d[d.regla!='RUPTURA_2H_MANANA'].reset_index(drop=True); d['net']=d.g-d.c; d['ex']=examen(d.ses)
    F=pd.concat([fac(d[d.m==i],i) for i in IDX]).sort_index(); d=pd.concat([d,F],axis=1); d.to_pickle(AQ+'/donantes.pkl'); T=d[~d.ex]; N=list(F); G=[r for r,q in T.groupby('regla') if len(q)>=60]
    E=pd.DataFrame({r:{n:(lambda q:np.nan if len(q)<50 or q[n].nunique()<3 else tt(((q[n].rank(pct=True)-.5)*(q.g-q.g.mean())).to_numpy()))(T[T.regla==r].dropna(subset=[n])) for n in N} for r in G}).T; pd.set_option('display.width',300); print(E.round(1).to_string()); E.to_pickle(AQ+'/efectos.pkl')
    print('\nsuma entre donantes (t combinado)'); print((E.sum()/E.notna().sum()**.5).sort_values().round(2).to_string())
    # paso a otras: para cada regla, puntaje con los efectos de TODAS LAS DEMAS (y con T,R,Z solos); queda la mitad con mejor puntaje
    def pasa(don,nom):
        res=[]
        for r in G:
            W=E.loc[[q for q in don if q!=r]]; w=(W.sum()/W.notna().sum()**.5).fillna(0); w=w.where(w.abs()>1,0)
            q=d[d.regla==r]; R=q[N].rank(pct=True).sub(.5).fillna(0); s=(R*w).sum(axis=1)
            if (w==0).all(): continue
            alto=s>s[~q.ex].median(); res.append((r,q.net[alto&q.ex].mean()-q.net[~alto&q.ex].mean(),(alto&q.ex).sum(),tt((np.where(alto,1,-1)*(q.net-q.net.mean()))[q.ex].to_numpy()),q.net[~q.ex&alto].mean()-q.net[~q.ex&~alto].mean()))
        a=pd.DataFrame(res,columns='regla dif_examen n t dif_taller'.split()); print(f'\n{nom}: reglas {len(a)}, mejora en examen en {(a.dif_examen>0).mean():.0%}, t junto {a.t.sum()/len(a)**.5:.2f}, dif media {a.dif_examen.mean():.4f} ATR'); return a
    a=pasa(G,'factores de todas las demas'); print(a.round(3).to_string()); pasa(['FS_T','FS_R','FS_Z'],'factores de T,R,Z'); pasa(['FS_T'],'solo T'); pasa(['FS_R'],'solo R'); pasa(['FS_Z'],'solo Z')
