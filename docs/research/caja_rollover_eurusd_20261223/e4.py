"""Etapa 4: acuerdo del dolar SIN futuro. (a) al aceptar el EURUSD, cuantos pares ya aceptaron el mismo lado; (b) entrar cuando el k-esimo de 7 acepta. Contra las otras horas."""
from e1 import *
US={'EURUSD':1,'GBPUSD':1,'AUDUSD':1,'NZDUSD':1,'USDCHF':-1,'USDCAD':-1,'USDJPY':-1}
Z={p:Par(p) for p in US if p!='USDJPY' or True}; zs=list(US); E=Z['EURUSD']; O=[]; Q=[]
for h in range(24):
    t0,kk=E.cajas(h*60,vida=1140)
    if len(t0)<300: continue
    for d in ('15 min seguidos','60 min seguidos','vol afuera 2.0 caja'):
        TT=np.full((7,len(t0)),10**9); U=np.zeros((7,len(t0)),int); AT=np.full((7,len(t0)),np.nan)
        for j,p in enumerate(zs):
            z=Z[p]; q=np.searchsorted(z.dias,E.dias[kk]); q=np.minimum(q,len(z.dias)-1); ok=(z.dias[q]==E.dias[kk])&np.isfinite(z.atr[q]); cs=np.r_[0,np.cumsum(z.vivo)]; ok&=cs[t0+60]-cs[t0]>30
            T,S,_,_=acepta(z.A,t0,np.where(ok,z.atr[q],1.),60,360,*DEF[d]); g=ok&(T>=0); TT[j,g]=T[g]; U[j,g]=S[g]*US[p]; AT[j,ok]=z.atr[q][ok]
        val=np.isfinite(AT).sum(0)>=6; pa=E.parte[kk]
        g=(TT[0]<10**9)&val; ya=((TT<=TT[0])&(U==U[0])).sum(0)-1; no=((TT<=TT[0])&(U==-U[0])&(U!=0)).sum(0); fut=((TT<10**9)&(U==U[0])).sum(0)-1
        for hz in (180,720):
            T=np.where(g,TT[0],0); r=U[0]*(E.C[T+hz]-E.C[T])/E.atr[kk]
            for n,m in {'ya 0':(ya==0)&(no==0),'ya 1-2':(ya-no>=1)&(ya-no<=2),'ya 3+':ya-no>=3,'ya en contra':ya<no,'FUTURO 4+':fut>=4}.items(): x=r[g&m]; Q.append((h,d,hz,n,len(x),x.mean(),tt(x),r[g&m&(pa==1)].mean(),r[g&m&(pa==2)].mean()))
        for k in (3,5,6):
            ev=np.zeros(len(t0),int); te=np.full(len(t0),10**9)
            for s in (1,-1):
                x=np.sort(np.where(U==s,TT,10**9),0)[k-1]; m=x<te; te[m]=x[m]; ev[m]=s
            m=val&(te<10**9); te2=np.where(m,te,0)
            for hz in (180,720):
                R=np.array([US[p]*ev*(Z[p].C[te2+1+hz]-Z[p].C[te2+1])/AT[j] for j,p in enumerate(zs)]); co=np.array([(Z[p].A[te2+1,4]/2+Z[p].A[te2+1+hz,4]/2+(6e-3 if p=='USDJPY' else 6e-5))/AT[j] for j,p in enumerate(zs)])
                b=np.nanmean(R[:,m],0); c=np.nanmean(co[:,m],0); O.append((h,d,k,hz,m.sum(),b.mean(),tt(b),(b-c).mean(),b[pa[m]==1].mean(),b[pa[m]==2].mean(),R[0,m].mean(),tt(R[0,m])))
Q=pd.DataFrame(Q,columns='h d hz grupo n m t taller examen'.split()); O=pd.DataFrame(O,columns='h d k hz n bruto t neto taller examen eur t_eur'.split()); Q.to_pickle('e4q.pkl'); O.to_pickle('e4o.pkl'); pd.set_option('display.width',220)
print('(a) caja 17-18 NY, EURUSD segun acuerdo conocido'); x=Q[Q.h==0].set_index(['d','hz','grupo']); w=Q[Q.h!=0].groupby(['d','hz','grupo']).t; x['otras_t']=w.mean(); x['puesto']=[(w.get_group(i)>v).sum()+1 for i,v in x.t.items()]; print(x.drop(columns='h').round(3).to_string())
print('(b) canasta de dolar cuando acepta el k-esimo'); x=O[O.h==0].set_index(['d','k','hz']); w=O[O.h!=0].groupby(['d','k','hz']).t; x['otras_t']=w.mean(); x['puesto']=[(w.get_group(i)>v).sum()+1 for i,v in x.t.items()]; print(x.drop(columns='h').round(3).to_string())
