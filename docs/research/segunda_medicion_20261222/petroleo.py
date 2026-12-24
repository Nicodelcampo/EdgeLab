import sys,re,json,glob; sys.path.insert(0,'../iterar')
from base import *
from pandas.tseries.holiday import USFederalHolidayCalendar
T='C:/Users/Usuario/.claude/projects/E--EdgeLab/bca86ec8-ff18-4b22-8e23-4e7333f9a0c8/tool-results/'; I={}
for k,n in dict(crudo='1x63nn',nafta='gueq6r',dest='xofi3z').items():
    m=json.load(open(glob.glob(T+f'*{n}.json')[0],encoding='utf-8'))['markdown']; d={}
    for l in m.splitlines():
        q=re.match(r'\|\s*(\d{4})-([A-Z][a-z]{2})\s*\|',l)
        if q:
            for md,v in re.findall(r'(\d\d/\d\d)\s*\|\s*([\d,]+)',l): d[pd.Timestamp(f'{q[1]}-{md[:2]}-{md[3:]}')]=float(v.replace(',',''))
    I[k]=pd.Series(d).sort_index()
I=pd.DataFrame(I).loc['2000':'2026-09-18']; print('semanas',len(I),I.index.min().date(),I.index.max().date(),'días de la semana',I.index.dayofweek.value_counts().to_dict(),'faltan',I.isna().sum().to_dict())
I['total']=I[['crudo','nafta','dest']].sum(axis=1,min_count=3)
def sorp(x):
    c=x.diff().where(x.index.to_series().diff().dt.days==7); w=c.index.isocalendar().week.clip(upper=52).to_numpy(); y=c.index.isocalendar().year.to_numpy(); s=c.copy()
    for i in range(len(c)): q=(w==w[i])&(y<y[i])&(y>=y[i]-5); s.iloc[i]=c.iloc[i]-c[q].mean() if c[q].notna().sum()>=3 else np.nan
    return s/s.rolling(52,min_periods=30).std().shift(1)
Q=pd.DataFrame({k:sorp(I[k]) for k in ('crudo','total')}); fer=set(USFederalHolidayCalendar().holidays('2000','2027'))
Q=Q[[not any(d+pd.Timedelta(days=k) in fer for k in (3,4,5)) for d in Q.index]]; Q['f']=(Q.index+pd.Timedelta(days=5)).strftime('%Y%m%d').astype(int)
M=cargar('CL'); px=lambda h: M.primera(M.O,h,3); a,b,e,z=px(629),px(632),px(633),px(865)
P=pd.DataFrame(dict(f=M.ses,salto=(b/a-1)*1e4,r=(z/e-1)*1e4,co=fr('CL')/e*1e4,vol=M.H[:,M.col(629):M.col(633)].max(1))).merge(Q,on='f').dropna(subset=['salto','r','crudo','total'])
print('informes DESC',len(P),P.f.min(),P.f.max()); rec=P.f>=20180101
for k in ('crudo','total'):
    for nm,q in (('todo',P.f>0),('18-26',rec)): c=np.corrcoef(P[k][q],P.salto[q])[0,1]; print('CONTROL',k,nm,'corr S-salto',round(c,3),'t',round(c*np.sqrt(q.sum()/(1-c*c)),1),'| corr S-después',round(np.corrcoef(P[k][q],P.r[q])[0,1],3))
print('salto absoluto medio pb',round(P.salto.abs().mean(),1),'corr salto-después',round(np.corrcoef(P.salto,P.r)[0,1],3))
um=P.salto.abs().rolling(52,min_periods=20).quantile(2/3).shift(1)
def reglas(P,k):
    s,j=np.sign(P[k]),np.sign(P.salto); return dict(A=-s,B=-s.where(P[k].abs()>1,0),C=j.where(j==-s,0),D=j.where(j==s,0),E=j.where(P.salto.abs()>um,0))
def ops(l): q=l!=0; return pd.DataFrame(dict(f=P.f[q],bruto=(l*P.r)[q],neto=(l*P.r-P.co)[q]))
rng=np.random.default_rng(1); an=(P.f//10000).to_numpy()
for k in ('crudo','total'):
    for n,l in reglas(P,k).items():
        if n=='E' and k=='total': continue
        o=ops(l); print(k,n,fila(o))
        if n!='E':
            pl=[]
            for _ in range(500):
                X=P.copy(); X[k]=pd.Series(P[k].to_numpy(),index=P.index).groupby(an).transform(lambda v:rng.permutation(v.to_numpy())); pl.append(ops(reglas(X,k)[n]).bruto.mean())
            print('      placebo bruto',round(np.mean(pl),1),'p',round((np.sum(np.array(pl)>=o.bruto.mean())+1)/501,3))
P.to_pickle('petroleo.pkl')
