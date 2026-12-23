"""Razones economicas con signo fijado antes de medir. Cada una: vector por rueda en {-1,0,1}, conocido antes de las 18:05 NY de la vispera. V = ya vista en DESC en trabajos previos; N = nueva aca."""
import os,sys; AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../cien'); os.chdir(AQ+'/../cien')
from motor import *; import motor
AQ=os.path.dirname(os.path.abspath(__file__)); G=lambda q,l=1:np.where(np.asarray(q,bool),l,0)
VS=pd.read_parquet('E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet'); QQ=pd.read_parquet('E:/QQQ_espejo_publico/derivado_iv_qqq_diario.parquet')
def dia(X,s,max_=6):       # ultimo dato con fecha < rueda y no mas viejo que max_ dias
    s=s.dropna(); j=np.searchsorted(s.index.to_numpy(),X.q.to_numpy(),side='left')-1; o=s.to_numpy(float)[np.clip(j,0,None)]; v=(X.q-s.index[np.clip(j,0,None)]).days; return np.where((j<0)|(np.asarray(v)>max_),np.nan,o)
zs=lambda s,n=60:(s-s.rolling(n,min_periods=n//2).mean())/s.rolling(n,min_periods=n//2).std(); pct=lambda s,n=252:s.rolling(n,min_periods=120).rank(pct=True)
E=lambda k:_e(k)
@functools.lru_cache(None)
def _e(k): return motor._etf(k)
def rr(k,n=1): return _e(k).pct_change(n)
def rel(a,b,n=1): return zs((rr(a,n)-rr(b,n)).dropna())
@functools.lru_cache(None)
def fer():      # vispera de feriado: el dia habil siguiente no abre SPY
    d=_e('SPY').index; b=pd.bdate_range(d[0],d[-1]); f=b[~b.isin(d)]; return f
def tecn(X):
    c=pd.Series(X.P[:,-1]); r=pd.Series(X.r); a=pd.Series(X.atr); p=lambda s:pd.Series(s).shift(1).to_numpy(float); d=r.cumsum(); up=r.clip(lower=0).ewm(alpha=.5).mean(); dn=(-r).clip(lower=0).ewm(alpha=.5).mean()      # d = camino sin saltos de contrato
    return dict(ibs=p(X.ibs),r1=p(r),r3=p(r.rolling(3).sum()),r5=p(r.rolling(5).sum()),r20=p(r.rolling(20).sum()),r60=p(r.rolling(60).sum()),r200=p(r.rolling(200).sum()),min7=p(d<=d.rolling(7).min()),max7=p(d>=d.rolling(7).max()),max20=p(d>=d.rolling(20).max()),rsi2=p(100*up/(up+dn)),neg3=p((r<0).rolling(3).sum()),rg=p(X.rg/a),d10=p(d-d.rolling(10).mean()),nr=p(X.rg<=X.rg.rolling(7).min()))
def cal(X):
    n,f=nm(X),fm(X); s=pd.Series(X.q); vf=np.isin((X.q+pd.offsets.BDay(1)).to_numpy(),fer().to_numpy()); t3=((X.q.day>=15)&(X.q.day<=21)&(X.q.dayofweek==4)); op=X.q.to_period('W').isin(X.q[t3].to_period('W')); pos=X.q.to_period('W').isin((X.q[t3]+pd.Timedelta('7D')).to_period('W')); return n,f,np.asarray(vf),np.asarray(op),np.asarray(pos)
def fomc(X):
    d=motor._ev(); d=np.unique(d.s[d.evento=='FOMC_DECISION']); q=pd.to_datetime(d.astype(str)); j=np.searchsorted(q.to_numpy(),X.q.to_numpy(),side='right')-1; dd=np.array([np.busday_count(q[max(k,0)].date(),x.date()) for k,x in zip(j,X.q)]); return np.where(j<0,99,dd)
def indices(X):
    T=tecn(X); n,f,vf,op,pos=cal(X); v=lambda fn:cb(X,fn); s=lambda c:dia(X,c); up=T['r200']>0; q=lambda c:s(QQ[c]); dx=X.prev(cb(X,lambda v:pct(v.dix))); gx=X.prev(cb(X,lambda v:pct(v.gex))); fc=fomc(X); w=X.w
    vx=VS.VIX; B={}
    B['REV ibs bajo V']=G(T['ibs']<.15); B['REV caida 1 dia V']=G(T['r1']<-.7); B['REV caida 3 dias N']=G(T['r3']<-1.2); B['REV RSI2 bajo V']=G(T['rsi2']<15); B['REV minimo de 7 ruedas V']=G((T['min7']==1)); B['REV minimo de 7 en tendencia V']=G((T['min7']==1)&up); B['REV lejos de su media de 10 N']=G(T['d10']<-1.5); B['REV rueda ancha y bajista N']=G((T['rg']>1.5)&(T['r1']<0)); B['REV martes tras lunes bajista V']=G((w==1)&(T['r1']<-.2)); B['REV tres rojas N']=G(T['neg3']==3)
    B['TEN trimestre N']=sg(T['r60'],2.); B['TEN larga N']=G(up); B['TEN maximo de 20 N']=G(T['max20']==1); B['TEN mes N']=sg(T['r20'],1.5)
    B['VOL curva invertida V']=G(s(vx/VS.VIX3M)>1); B['VOL curva se normaliza V']=G(s(((VS.VIX9D/vx).rolling(5).max()>1.1)&(VS.VIX9D<vx)&True)>0); B['VOL VIX lejos de su media V']=G(s(vx/vx.rolling(10).mean())>1.1); B['VOL compresion V']=G(s(zs(vx,6))<-1); B['VOL VVIX en panico N']=G(s(pct(VS.VVIX))>.9); B['VOL VVIX baja con VIX alto N']=G((s(VS.VVIX.pct_change(3))<-.05)&(s(vx)>18)); B['VOL SKEW alto N']=G(s(pct(VS.SKEW))>.85); B['VOL prima paga V']=G(q('prima')>dia(X,QQ.prima.rolling(252,min_periods=120).quantile(.8))); B['VOL asimetria cara V']=G(q('asimetria')>dia(X,QQ.asimetria.rolling(252,min_periods=120).quantile(.8))); B['VOL calma barata N']=G(s(vx/VS.VIX3M)<.82); B['VOL pendiente empinada 3-6m N']=G(s(pct(VS.slope_3m_6m))>.85); B['VOL cierre del VIX en maximo N']=G(v(lambda v:(v.vix_close-v.vix_low)/(v.vix_high-v.vix_low))>.9)
    B['CRE HYG mejor que SPY V']=sg(s(rel('HYG','SPY')),1.); B['CRE HYG contra bonos semana N']=sg(s(rel('HYG','IEF',5)),1.); B['CRE LQD contra IEF semana N']=sg(s(rel('LQD','IEF',5)),1.); B['CRE bancos contra mercado N']=sg(s(rel('XLF','SPY',5)),1.); B['CRE ciclicas contra defensivas N']=sg(s(rel('XLY','XLP',5)),1.); B['CRE utilities lideran N']=-sg(s(rel('XLU','SPY',5)),1.); B['CRE emergentes N']=sg(s(rel('EEM','SPY',5)),1.); B['CRE cobre-oro N']=sg(s(rel('DBC','GLD',5)),1.)
    B['TAS tasas caen semana N']=sg(s(zs(rr('TLT',5).dropna())),1.); B['TAS salto de tasas N']=G(s(zs(rr('IEF').dropna()))<-1.5,-1); B['TAS dolar cae semana N']=sg(s(zs(rr('EURUSD',5).dropna())),1.); B['TAS yen sube (refugio) N']=-sg(s(zs(rr('JPYUSD',5).dropna())),1.); B['TAS refugio a la vez (bono y oro suben, SPY baja) N']=G((s(rr('TLT'))>0)&(s(rr('GLD'))>0)&(s(rr('SPY'))<-.005))
    B['CAL primeros dias V']=G(n<=3); B['CAL ultimo dia V']=G(f<=1); B['CAL vispera de feriado N']=G(vf); B['CAL semana de vencimiento N']=G(op); B['CAL semana tras vencimiento N']=G(pos,-1); B['CAL dia de la Fed V']=G(fc==0); B['CAL semanas pares del ciclo Fed N']=G(np.isin(fc//5,(2,4,6))&(fc<35)); B['CAL testimonio V']=G(ev(X,'FED_CHAIR_TESTIMONY')>=0); B['CAL minutas V']=G(ev(X,'FOMC_MINUTES')>=0); B['CAL empleo o inflacion N']=G((ev(X,'NFP_EMPLOYMENT_SITUATION')>=0)|(ev(X,'CPI')>=0)); B['CAL mediados de mes N']=G((n>=9)&(n<=11)); B['CAL noviembre a abril N']=G(np.isin(X.q.month,(11,12,1,2,3,4)))
    B['POS especuladores muy vendidos N']=G(cot(X,lambda d:((d.noncomm_positions_long_all.astype(float)-d.noncomm_positions_short_all.astype(float))/d.open_interest_all.astype(float)).rolling(156,min_periods=100).rank(pct=True))<.1); B['POS DIX alto V']=G(dx>.85); B['POS gamma baja N']=G(gx<.15); B['POS gamma alta N']=G(gx>.85)
    return B
def generico(X):          # metales, energia, bonos, divisas. lado USD: ret del mercado; signo economico por clase
    T=tecn(X); n,f,vf,op,pos=cal(X); s=lambda c:dia(X,c); m=X.i.replace('D_',''); c='METAL' if m in('GC','SI','HG') else 'ENER' if m in('CL','NG') else 'BONO' if m in('ZN','ZB') else 'FX'; B={}
    B['REV ibs extremo']=np.where(T['ibs']<.1,1,np.where(T['ibs']>.9,-1,0)); B['REV 3 dias']=-sg(T['r3'],1.5); B['REV RSI2']=np.where(T['rsi2']<10,1,np.where(T['rsi2']>90,-1,0)); B['TEN trimestre']=sg(T['r60'],2.); B['TEN mes']=sg(T['r20'],1.5); B['TEN larga']=sg(T['r200'],3.); B['TEN rompe 20']=np.where(T['max20']==1,1,0); B['TEN retroceso en tendencia']=np.where((T['r60']>2)&(T['r5']<-.8),1,np.where((T['r60']<-2)&(T['r5']>.8),-1,0))
    net=cot(X,lambda d:((d.noncomm_positions_long_all.astype(float)-d.noncomm_positions_short_all.astype(float))/d.open_interest_all.astype(float)).rolling(156,min_periods=100).rank(pct=True)); B['POS especuladores en extremo, ir contra']=np.where(net<.1,1,np.where(net>.9,-1,0))
    usd=-1 if m in('USDCAD','USDCHF') else 1; jp=m in('EURJPY','GBPJPY','AUDJPY'); rk=s(zs(rr('SPY',5).dropna())); vx=s(zs(VS.VIX,20)); tl=s(zs(rr('TLT',5).dropna())); eu=s(zs(rr('EURUSD',5).dropna())); hy=s(rel('HYG','IEF',5))
    if c=='METAL': B['MAC tasas caen']=sg(tl,1.); B['MAC dolar cae']=sg(eu,1.); B['MAC miedo sube']=sg(vx,1.)*(1 if m!='HG' else -1); B['MAC credito']=sg(hy,1.)*(-1 if m=='GC' else 1); B['CAL estacion (ene, feb, ago, sep)']=G(np.isin(X.q.month,(1,2,8,9))); B['CAL dia de la Fed']=G(fomc(X)==0); B['CAL empleo']=G(ev(X,'NFP_EMPLOYMENT_SITUATION')>=0)
    if c=='ENER': B['MAC dolar cae']=sg(eu,1.); B['MAC credito']=sg(hy,1.); B['MAC energeticas lideran']=sg(s(rel('XLE','DBC',5)),1.); B['CAL roll de indices']=G((n>=5)&(n<=9),-1); B['CAL verano de manejo']=G(np.isin(X.q.month,(2,3,4,5)))
    if c=='BONO': B['MAC acciones caen (refugio)']=-sg(rk,1.); B['MAC credito empeora']=-sg(hy,1.); B['MAC miedo sube']=sg(vx,1.); B['CAL fin de mes']=G(f<=3); B['CAL dia de la Fed']=G(fomc(X)==0); B['CAL vispera de subasta (concesion)']=G(np.r_[sub(X)[1:],False],-1); B['CAL tras subasta']=G(X.prev(sub(X).astype(float))==1); B['CAL vispera de feriado']=G(vf); B['CAL empleo o inflacion']=G((ev(X,'NFP_EMPLOYMENT_SITUATION')>=0)|(ev(X,'CPI')>=0))
    if c=='FX':
        ri=(1 if m in('AUDUSD','NZDUSD','6B') or jp else -1 if m in('6J',) else 1 if m=='USDCHF' else -1 if m=='USDCAD' else 0)
        a=pd.Series(de(X,'ES','r1')).fillna(0).groupby([X.q.year,X.q.month]).cumsum().to_numpy()
        if ri: B['MAC acciones suben (riesgo)']=ri*sg(rk,1.); B['MAC credito']=ri*sg(hy,1.); B['MAC miedo sube']=-ri*sg(vx,1.)
        if not jp and m!='6J': B['CAL cobertura de fin de mes']=np.where(f==1,usd*sg(a,1.),0); B['CAL dia de la Fed (dolar cae)']=G(fomc(X)==0,usd)
        if not jp: B['MAC tasas de EE.UU. caen']=sg(tl,1.)*usd
        B['CAL fin de trimestre']=G((f<=2)&np.isin(X.q.month,(3,6,9,12)),1 if m!='6J' else -1)*(usd if not jp else 1)
    return B
CL={'IND':['ES','NQ','YM','RTY'],'EUR':['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP'],'JAP':['NKD'],'METAL':['GC','SI','HG'],'ENER':['CL','NG'],'BONO':['ZN','ZB'],'FXUSD':['6E','6B','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF','6J'],'FXJPY':['D_EURJPY','D_GBPJPY','D_AUDJPY']}
if __name__=='__main__':
    O={}
    for c,ms in CL.items():
        for m in ms+(['EMD'] if c=='IND' else []):
            X=M(m); O[m]=pd.DataFrame({k:np.nan_to_num(np.asarray(v,float)) for k,v in (indices(X) if c in('IND','EUR','JAP') else generico(X)).items()},index=X.ses).astype('int8')
    pd.to_pickle(O,AQ+'/bloques.pkl'); x=O['ES']; x=x[x.index>=20120101]; print(len(x.columns),'razones de indices'); print((x!=0).mean().mul(21).round(1).sort_values().to_string()); print({m:v.shape[1] for m,v in O.items()})
