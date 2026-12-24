"""Estados compuestos del mundo (cada uno = dos o mas motivos a la vez, contados sobre ES y series externas) x 26 mercados x 13 formas x 2 lados, y x reglas vivas x lado. Placebo: el estado corrido."""
from mide import *; from panico import MI,tt
X=B['ES']; d0=X.index.to_numpy(); g=lambda *n:(X[[c for c in X if any(k in c for k in n)]]>0).sum(1).to_numpy(); h=lambda *n:(X[[c for c in X if any(k in c for k in n)]]<0).sum(1).to_numpy()
rev=g('REV'); mie=(X[MI]>0).sum(1).to_numpy(); cre=g('CRE'); crm=h('CRE'); vis=X['TEN maximo de 20 N'].to_numpy()>0; cal=g('calma barata')>0; lar=X['TEN larga N'].to_numpy()>0; mes=X['TEN mes N'].to_numpy(); tl=X['TAS tasas caen semana N'].to_numpy(); us=X['TAS dolar cae semana N'].to_numpy(); flu=g('primeros dias','ultimo dia','vispera','pares del ciclo'); gb=g('gamma baja')>0; ga=g('gamma alta')>0; dx=g('DIX')>0
E_={'panico (caida 3+, miedo 2+)':(rev>=3)&(mie>=2),'panico leve (caida 1-2, miedo 1+)':(rev>=1)&(rev<3)&(mie>=1),'caida sin miedo':(rev>=2)&(mie==0),'panico en tendencia alcista':(rev>=3)&(mie>=1)&lar,'panico en tendencia bajista':(rev>=3)&(mie>=1)&~lar,'panico con credito firme':(rev>=2)&(mie>=1)&(cre>=2),'panico con credito roto':(rev>=2)&(mie>=1)&(crm>=3),'panico con tasas cayendo':(rev>=2)&(mie>=1)&(tl>0),'panico con tasas subiendo':(rev>=2)&(mie>=1)&(tl<0),
 'euforia (maximo y calma barata)':vis&cal,'euforia con credito debil':vis&(crm>=2),'maximo con credito firme':vis&(cre>=2),'maximo con dolar cayendo':vis&(us>0),'reflacion (ciclicas, dolar cae, tasas suben)':(cre>=2)&(us>0)&(tl<=0),'refugio (credito mal, tasas caen)':(crm>=2)&(tl>0),'apriete (dolar y tasas suben)':(us<0)&(tl<0),'aflojan (dolar y tasas caen)':(us>0)&(tl>0),'flujo con caida':(flu>=1)&(rev>=2),'flujo con fuerza':(flu>=1)&(mes>0),'gamma baja con caida':gb&(rev>=2),'gamma alta con maximo':ga&vis,'DIX alto con caida':dx&(rev>=2),'credito firme con caida':(cre>=3)&(rev>=1),'credito roto con mercado arriba':(crm>=3)&(mes>0)}
KP=KS[:20]
def corr(e,k): return np.roll(e,k)
if __name__=='__main__':
    R=[];MX=[]
    for c in CL:
        ms=CL[c]; T=[[L[m][(f,s)].reindex(d0) for f in FO for s in(1,-1)] for m in ms]; Yn=np.nansum(np.array([[x.n.to_numpy() for x in t] for t in T]),0); Yg=np.nansum(np.array([[x.g.to_numpy() for x in t] for t in T]),0); N=np.array([[x.g.notna().to_numpy() for x in t] for t in T]).sum(0)        # celdas x dias
        for n,e in E_.items():
            k=N[:,e].sum(1); br=Yg[:,e].sum(1)/np.maximum(k,1); z=np.array([Yg[:,corr(e,q)].sum(1)/np.maximum(N[:,corr(e,q)].sum(1),1) for q in KP]); zz=(br-z.mean(0))/z.std(0); a=d0//10000
            for i,(f,s) in enumerate((f,s) for f in FO for s in(1,-1)):
                u=e&(N[i]>0); 
                if u.sum()<60: continue
                y=Yn[i]; R.append((c,n,f,s,int(u.sum()),k[i]/max(len(np.unique(d0[N[i]>0]//100)),1),br[i],y[u].sum()/k[i],tt(y[u]),zz[i],tt(y[u&(a<2019)]),tt(y[u&(a>=2019)])))
    r=pd.DataFrame(R,columns='clase estado forma lado dias ops_mes bruto neto t z a18 d19'.split()); r.to_pickle('mundo.pkl'); pd.set_option('display.width',230)
    print('celdas',len(r),'z>2',(r.z>2).sum(),'esperable',round(.023*len(r)),'t neto>2',(r.t>2).sum(),'t>3',(r.t>3).sum()); x=r[(r.t>1.7)&(r.z>2)&(r.a18>.5)&(r.d19>.5)].sort_values('t',ascending=False).drop_duplicates(['clase','estado','lado']); print(x.round(3).head(45).to_string(index=False))
    d=pd.read_pickle('../equipo/patas.pkl'); d['y']=d.g-d.c; R=[]
    for (q,s),v in d.groupby(['regla','lado']):
        y=v.groupby('ses').y.sum().reindex(d0); ok=y.notna().to_numpy(); y=y.fillna(0).to_numpy(); a=d0//10000; nn=v.groupby('ses').size().reindex(d0).fillna(0).to_numpy()
        for n,e in E_.items():
            u=e&ok
            if u.sum()<40: continue
            z=[y[np.roll(e,k)&ok].mean() for k in KP if (np.roll(e,k)&ok).sum()>10]; R.append((q,s,n,int(u.sum()),y[u].mean(),(y[u].mean()-np.mean(z))/np.std(z),tt(y[u]),tt(y[ok]),tt(y[ok&~e]),tt(y[u&(a<2021)]),tt(y[u&(a>=2021)])))
    r=pd.DataFrame(R,columns='regla lado estado dias neto z t t_regla t_resto a20 d21'.split()); r.to_pickle('mundo_reglas.pkl'); print('\nREGLAS celdas',len(r),'z>2',(r.z>2).sum(),'esp',round(.023*len(r)),'z<-2',(r.z<-2).sum()); print(r[(r.z>2)&(r.t>2)].sort_values('t',ascending=False).round(2).head(30).to_string(index=False)); print('--- donde pierden'); print(r[(r.z<-1.8)&(r.t<-1)].sort_values('t').round(2).head(15).to_string(index=False))
