import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): from rbase import *; from filtros import trato
import pandas as pd
D=pd.read_pickle('reloj_US_MAT.pkl'); d=D[(D.g=='US')&(D.lado==1)&(D.b==6.5)&(D.a==15.5)&(D.H==23)]; print(d[d['T'].isin([0,1,40,41,42,43,44,45])][['T','sh','sh18','pl','sh_no','neto','neto_no','ops']].round(3).to_string())
no=matriz(lambda x:(x.o-x.ap)/x.atr); di=matriz(lambda x:(x.c-x.o)/x.atr)
def S(E,tp,desde='ap'):
    g=[]
    for m in IND:
        x=X[m]; a,_=trato(x,E[MS.index(m)],tp,9); 
        if desde=='c': 
            k=np.flatnonzero(np.isfinite(a)); s=np.flatnonzero(x.ok); nx=s[np.minimum(np.searchsorted(s,k)+1,len(s)-1)]; a[k]+=(x.ap[nx]-x.c[k])/x.atr[k]
        g.append(a)
    g=np.array(g); return np.nansum(g,0),np.nanmean(g),np.isfinite(g).sum()/len(U)
for tp in(1,2,3):
    for de in('ap','c'):
        for n,E in(('noche arriba',(no>.3)&(di<-.3)),('sin noche',(no<=.3)&(di<-.3))):
            z,me,o=S(E,tp,de); print(tp,'ses',de,n,f'neto {me:+.3f} ops/mes {o:.1f} Sh {sh(z):.2f} 18+ {sh(z,R18):.2f} ta {t(mes(z)[ET]):.1f} ex {t(mes(z)[~ET]):.1f}')
s=pd.DataFrame(np.abs(no)).T.rolling(60).mean().mean().mean(); print('media |noche| ATR',np.nanmean(np.abs(no[i_(IND)])).round(3),'|dia|',np.nanmean(np.abs(di[i_(IND)])).round(3))
