from base import *
def trato(x,ent,tope=5,sal=.5):
    """Entra 18:05 (apertura de d+1), sale 15:55 del primer dia con IBS>sal o a las `tope` sesiones. Devuelve neto en ATR por dia de entrada y tramo de 1 sesion."""
    g=np.full(N,np.nan); g1=g.copy(); s=np.flatnonzero(x.ok); pos=-1
    for a,d in enumerate(s[:-1]):
        if a<=pos or not ent[d] or not np.isfinite(x.atr[d]) or not DES[d]: continue
        q=s[a+1:a+1+tope]; q=q[DES[q]]
        if not len(q): continue
        j=np.flatnonzero(x.ibs[q]>sal); f=q[j[0]] if len(j) else q[-1]; g[d]=(x.c[f]-x.ap[q[0]]-x.k[d])/x.atr[d]; g1[d]=(x.c[q[0]]-x.ap[q[0]]-x.k[d])/x.atr[d]; pos=a+int(np.flatnonzero(q==f)[0])
    return g,g1
def rasgos(x):
    c,a=x.c,x.atr; r=lambda k:(c-prev(c,k))/a; vx=V.vix_close.to_numpy(); o=lambda m,k=1:(X[m].c-prev(X[m].c,k))/X[m].atr
    d=np.sign(c-prev(c)); rac=np.zeros(N); 
    for i in range(1,N): rac[i]=rac[i-1]+1 if d[i]<0 else 0
    F=dict(ibs=x.ibs,rango=(x.hd-x.ld)/a,r1=r(1),r2=r(2),r3=r(3),r5=r(5),r10=r(10),r20=r(20),max20=(c-mov(c,20,'max'))/a,max60=(c-mov(c,60,'max'))/a,m50=(c-mov(c,50))/a,m200=(c-mov(c,200))/a,r126=r(126),racha=rac,noche=(x.o-x.ap)/a,dia=(c-x.o)/a,tarde=(c-x.c1200)/a,fin25=(c-x.c1530)/a,vol=x.vol/mov(x.vol,20),atr_pct=pct(a/x.px),atr_cambio=a/mov(a,60),vix=pct(vx),vix_ma=vx/mov(vx,10),dvix=vx/prev(vx)-1,curva=V.vix9d_close.to_numpy()/vx,vxn_vix=pct(V.vxn_close.to_numpy()/vx) if 'vxn_close' in V else vx*np.nan,prima=pct(vx/(a/x.px*100)),bonos=o('ZN'),bonos5=o('ZN',5),oro=o('GC'),yen=o('6J'),euro=o('6E'),crudo=o('CL'),dax=o('D_DEUIDXEUR'),nq_es=o('NQ')-o('ES'),dsem=DIA.dayofweek.to_numpy()*1.,dmes=DIA.day.to_numpy()*1.)
    F['amplitud']=sum((np.nan_to_num(X[m].ibs,nan=1)<.2)*1. for m in US); return F
if __name__=='__main__':
    for nom,ms in (('EEUU',US),('Europa/Asia',EU+AS)):
        for u in (.1,.2):
            T=[trato(X[m],X[m].ibs<u) for m in ms]; g=np.nanmean([a for a,_ in T],0); g1=np.nanmean([a for _,a in T],0); print(nom,f'IBS<{u} dias {np.isfinite(g).sum()} neto trade {np.nanmean(g):+.3f} t {t(mes(g)):.1f} Sh {sh(g):.2f} 2018+ {sh(g,R18):.2f} | 1 sesion {np.nanmean(g1):+.3f} Sh {sh(g1):.2f} 2018+ {sh(g1,R18):.2f}')
    O=[]; rg=np.random.default_rng(1)
    for nom,ms in (('US',US),('EX',EU+AS)):
        T=[(X[m],*trato(X[m],X[m].ibs<.2)) for m in ms]; FF=[rasgos(x) for x,_,_ in T]
        for f in FF[0]:
            fila=dict(que=f,z=nom)
            for h,ih in (('tr',1),('s1',2)):
                r=[]
                for corr in [0]+list(rg.integers(60,2000,60)):
                    S=[[],[]]                                       # correlacion por rango dentro del mercado, acumulada por mes
                    z=np.zeros(N)
                    for (q,F) in zip(T,FF):
                        y=q[ih]; k=np.flatnonzero(np.isfinite(y)&np.isfinite(F[f])); 
                        if len(k)<60: continue
                        w=pd.Series(F[f][k]).rank(pct=True).to_numpy()-.5; w=np.roll(w,corr%len(k)) if corr else w; z[k]+=w*(y[k]-y[k].mean())
                    m=mes(z); r.append((t(m[ET]),t(m[~ET]),t(m),t(m[U[:]>=201800])))
                r=np.array(r); fila.update({h+'_ta':r[0,0],h+'_ex':r[0,1],h+'_t':r[0,2],h+'_18':r[0,3],h+'_p':np.mean(np.abs(r[1:,2])>=abs(r[0,2]))})
            O.append(fila)
    D=pd.DataFrame(O).round(2); W=D[D.z=='US'].drop(columns='z').merge(D[D.z=='EX'][['que','tr_t','tr_18','s1_t']],on='que',suffixes=('','_EX')); print(W.reindex(W.tr_t.abs().sort_values(ascending=False).index).to_string(index=False)); W.to_pickle('filtros.pkl')
