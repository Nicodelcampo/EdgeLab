"""La misma forma a cualquier hora: tramo previo en un sentido, tramo reciente en el contrario; se opera a favor del previo. 46 horas x 4 largos x 3 previos x 3 tenencias x 2 lados, por grupo. Control: igual tramo reciente sin el previo; placebo: condicion previa corrida de fecha."""
import io,contextlib,sys
from base import *
GR=dict(US=US,EUAS=EU+AS,MAT=['GC','SI','HG','CL','NG'],BONO=['ZN','ZB'],FX=['6E','6B','6J']+[m for m in X if m[0]=='D' and m not in EU+AS and m not in('D_EURUSD','D_GBPUSD')])
ND={**pd.read_pickle('n1.pkl'),**pd.read_pickle('n2.pkl'),**pd.read_pickle('n3.pkl')}; J=46; rg=np.random.default_rng(3); SH=[int(z) for z in rg.integers(60,N-60,20)]; O=[]
for gn in sys.argv[1:]:
    Z={}
    for m in GR[gn]:
        x=X[m]; q=ND[m]; i=np.searchsorted(FE,q['ses']); ok=(i<N)&(FE[np.minimum(i,N-1)]==q['ses']); c=np.full((N,J),np.nan); e=c.copy(); c[i[ok]]=q['c'][ok][:,:J]; e[i[ok]]=q['e'][ok][:,:J]
        s=x.e.salto.fillna(0).to_numpy(); mi=x.e.get('salto_min',pd.Series(0,x.e.index)).fillna(0).to_numpy(); acu=np.cumsum(s); of=np.where((np.arange(J)[None]*30<mi[:,None])&(s[:,None]!=0),(acu-s)[:,None],acu[:,None]); viv=x.ok[:,None]&np.isfinite(c); c=pd.Series((c-of).ravel()).ffill().to_numpy(); e=(e-of).ravel(); A=np.repeat(x.atr1,J); k=np.repeat(x.k,J); L=len(c)
        dif=lambda n:np.r_[np.full(n,np.nan),c[n:]-c[:-n]]
        def norm(z): z=(z/A).reshape(N,J); s_=pd.DataFrame(np.abs(z)).rolling(60,min_periods=30).mean().shift(1).to_numpy(); return z/np.maximum(s_,1e-3)
        dm=np.repeat(DES,J); fw={}
        for H in(6,13,46):
            f=np.full(L,np.nan); f[:-H]=c[H:]-e[:-H]; dd=np.zeros(L,bool); dd[:-H]=dm[H:]; f=np.where(dm&dd,f/A,np.nan).reshape(N,J); fw[H]=np.where(viv,f,np.nan)
        kk=(k/A).reshape(N,J)
        for b in(4,8,13,20):
            rb=norm(dif(b))
            for a in(8,15,31):
                pr=np.r_[np.full(b,np.nan),dif(a)[:-b]]; ra=norm(pr)
                for lado in(1,-1):
                    cae=lado*rb<-.7; sube=lado*ra>.7
                    for H in fw:
                        g=np.nan_to_num(lado*fw[H]-kk); y=np.isfinite(fw[H])
                        for nom,E in [('si',sube&cae),('no',~sube&cae)]+[(f'p{u}',np.roll(sube,u,0)&cae) for u in SH]:
                            w=E&y; r=np.zeros((len(U),J)); np.add.at(r,IU[DES],(g*w)[DES]); z=Z.setdefault((b,a,lado,H,nom),[np.zeros((len(U),J)),np.zeros(J),np.zeros(J)]); z[0]+=r; z[1]+=w[DES].sum(0); z[2]+=(g*w)[DES].sum(0)
    q=lambda M:M.mean(0)/(M.std(0,ddof=1)+1e-9)*12**.5
    for (b,a,l,H,nom),(M,n,su) in Z.items():
        if nom!='si': continue
        no=Z[(b,a,l,H,'no')]; pl=np.array([q(Z[(b,a,l,H,f'p{u}')][0]) for u in SH]); s=q(M); O.append(pd.DataFrame(dict(g=gn,b=b/2,a=a/2,lado=l,H=H/2,T=np.arange(J),sh=s,sh18=q(M[R18]),ta=q(M[ET]),ex=q(M[~ET]),neto=su/np.maximum(n,1),ops=n/len(U),neto_no=no[2]/np.maximum(no[1],1),sh_no=q(no[0]),pl=pl.mean(0),p=(pl>=s).mean(0))))
D=pd.concat(O); D.to_pickle('reloj_'+'_'.join(sys.argv[1:])+'.pkl')
for gn,d in D.groupby('g',sort=False):
    print('==',gn,'celdas',len(d),'| media Sh',d.sh.mean().round(3),'placebo',d.pl.mean().round(3),'sin previo',d.sh_no.mean().round(3),'| neto si-no',(d.neto-d.neto_no).mean().round(3),'| Sh>.8',(d.sh>.8).sum())
    for c in('lado','H','b','a'): print(c,(d.groupby(['lado',c]) if c!='lado' else d.groupby(c))[['sh','sh18','pl','sh_no','neto','neto_no','ops']].mean().round(3).to_string())
    k=d.assign(franja=pd.cut(d['T'],[-1,3,11,17,23,30,35,40,45],labels=['18-20','20-24','0-3','3-6','6-9:30','9:30-12','12-14:30','14:30-17'])); print(k.groupby(['lado','franja'],observed=True)[['sh','sh18','pl','sh_no','neto','neto_no']].mean().round(3).to_string())
