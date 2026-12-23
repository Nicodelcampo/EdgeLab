"""Mas de 100 ideas. Cada una: mecanismo, canasta y variantes escritas antes de medir. La primera variante es la principal."""
from motor import *
IDX=['ES','NQ','YM','RTY']; I2=['ES','NQ']; FX=['6E','6B','6J']; MET=['GC','SI','HG']; EN=['CL','NG']; BO=['ZN','ZB']; EUI=['D_DEUIDXEUR','D_FRAIDXEUR','D_GBRIDXGBP']; ASI=['D_JPNIDXJPY','D_HKGIDXHKD']
FD=['D_EURUSD','D_GBPUSD','D_AUDUSD','D_NZDUSD','D_USDCAD','D_USDCHF']; MAC=['ES','NQ','ZN','6E','GC','6J']; F16=['ES','NQ','YM','RTY','EMD','NKD','GC','SI','HG','CL','NG','6E','6B','6J','ZN','ZB']; NOI=['GC','SI','HG','CL','NG','6E','6B','6J','ZN','ZB']
usd=lambda X:-1 if X.i in('D_USDCAD','D_USDCHF','D_USDMXN') else 1      # +1: comprar el instrumento es vender dolar
F=t('1555'); N=t('0930')
# A. DATOS MACRO -----------------------------------------------------------------
def dato(*n):
    def f(X,p):
        lag,sen,sal,u=p; e=ev(X,*n) if n[0]!='CLAIMS' else np.where(X.w==3,t('0830'),-1); m=X.mv(e,np.where(e>=0,e+lag,-1)); return dict(e=np.where(e>=0,e+lag,-1),s=sen*sg(m,u),x=t(sal))
    return f
P8=[(5,1,'1100',.05),(15,1,'1555',.05),(5,-1,'1100',.05),(15,-1,'1555',.05)]; P10=[(5,1,'1300',.05),(15,1,'1555',.05),(5,-1,'1300',.05),(15,-1,'1555',.05)]
for a,b in (('CPI','inflacion'),('NFP_EMPLOYMENT_SITUATION','empleo'),('PPI','precios mayoristas'),('RETAIL_SALES','ventas minoristas'),('PCE_PERSONAL_INCOME_OUTLAYS','gasto e ingreso')): I('macro',f'Tras el dato de {b}: seguir o ir contra el primer movimiento',MAC,P8,dato(a))
I('macro','Tras el PBI: seguir o ir contra el primer movimiento',MAC,P8,dato('GDP_RELEASE','GDP_ADVANCE','GDP_SECOND','GDP_THIRD'))
I('macro','Pedidos de desempleo (jueves): seguir o ir contra',MAC,P8,dato('CLAIMS'))
I('macro','ISM manufacturero: seguir o ir contra',MAC+['HG'],P10,dato('ISM_MANUFACTURING_PMI')); I('macro','ISM servicios: seguir o ir contra',MAC,P10,dato('ISM_SERVICES_PMI')); I('macro','JOLTS: seguir o ir contra',MAC,P10,dato('JOLTS'))
DAT=('CPI','NFP_EMPLOYMENT_SITUATION','PPI','RETAIL_SALES','PCE_PERSONAL_INCOME_OUTLAYS','GDP_RELEASE')
def f(X,p):
    e=ev(X,*DAT); e=np.where(e==t('0830'),e,-1); a=sg(de(X,'ES','mv|870|930'),.03); b=sg(de(X,'ZN','mv|870|930'),.03); q=(a*b==p[0])&(e>=0); return dict(e=N,s=np.where(q,a*p[1],0),x=t(p[2]))
I('macro','Dato de las 08:30: acciones y bonos van juntos (liquidez) o separados (crecimiento)',IDX,[(1,1,'1555'),(-1,1,'1555'),(1,-1,'1555'),(-1,-1,'1555')],f)
def f(X,p): e=ev(X,'CPI','NFP_EMPLOYMENT_SITUATION'); return dict(e=t(p[0]),s=si(e>=0,p[1]),x=t('0828'))
I('macro','Prima de incertidumbre antes de inflacion y empleo (comprar indices de noche)',IDX,[('1805',1),('0300',1)],f)
I('macro','Dolar antes de inflacion y empleo',FX,[('1805',1),('1805',-1),('0300',1),('0300',-1)],f)
I('macro','Oro y bonos antes de inflacion y empleo',['GC','SI','ZN','ZB'],[('1805',1),('1805',-1)],f)
def f(X,p): e=ev(X,'CPI','NFP_EMPLOYMENT_SITUATION','FOMC_DECISION'); v=cb(X,lambda v:v.vix_ivr_252_prev_close.shift(-1)); return dict(e=np.where(e>=0,e+p[0],-1),s=si(v>p[1]),x=F)
I('macro','Alivio: con miedo alto, comprar indices apenas sale el dato grande',IDX,[(2,.5),(15,.5),(2,.3)],f)
def f(X,p):
    e=ev(X,*DAT); e=np.where(e==t('0830'),e,-1); m=X.mv(t('0830'),t('0845')); h,l=X.ext(t('0830'),t('0845')); c=X.at(N); s=np.where(c>h,1,np.where(c<l,-1,0)); return dict(e=N,s=np.where(e>=0,s*p[0],0),x=t(p[1]))
I('macro','Dia de dato: a las 09:30 el precio ya salio del rango 08:30-08:45',IDX+['ZN','GC','6E'],[(1,'1555'),(1,'1200'),(-1,'1555')],f)
def f(X,p): e=ev(X,'FOMC_DECISION'); m=X.mv(e,np.where(e>=0,e+p[0],-1)); return dict(e=np.where(e>=0,e+p[0],-1),s=p[1]*sg(m,.1),x=F)
I('macro','Fed: seguir o ir contra el movimiento tras el comunicado',MAC+['ZB','YM'],[(30,-1),(10,1),(60,1),(10,-1)],f)
def f(X,p): e=ev(X,'FOMC_DECISION'); m=X.prev(np.where(e>=0,X.mv(e,F),np.nan)); return dict(e=t(p[0]),s=p[1]*sg(m,.2),x=F)
I('macro','Dia despues de la Fed: sigue o se devuelve la reaccion',MAC+['YM'],[('0930',1),('0930',-1),('1805',1),('1805',-1)],f)
def f(X,p): e=ev(X,'FOMC_MINUTES'); m=X.mv(e,np.where(e>=0,e+p[0],-1)); return dict(e=np.where(e>=0,e+p[0],-1),s=p[1]*sg(m,.05),x=F)
I('macro','Minutas de la Fed: seguir o ir contra los primeros minutos',MAC+['YM'],[(10,-1),(10,1),(30,1)],f)
def f(X,p): e=ev(X,*p[0]); m=X.prev(np.where(e>=0,X.mv(t('0830'),F),np.nan)); return dict(e=N,s=p[1]*sg(m,.3),x=F)
I('macro','Dia siguiente a inflacion o empleo: sigue o se devuelve',MAC,[(('CPI','NFP_EMPLOYMENT_SITUATION'),1),(('CPI','NFP_EMPLOYMENT_SITUATION'),-1)],f)
def f(X,p): e=ev(X,'CPI','NFP_EMPLOYMENT_SITUATION','FOMC_DECISION'); man=np.r_[e[1:]>=0,False]; m=X.mv(N,t('1030')); return dict(e=t('1030'),s=np.where(man,p*sg(m,.1),0),x=F)   # la agenda se conoce de antes
I('macro','Vispera de dato grande: mercado quieto, ir contra la primera hora',IDX+['GC','6E'],[-1,1],f)
def f(X,p): e=ev(X,*DAT,'ISM_MANUFACTURING_PMI','ISM_SERVICES_PMI','JOLTS','FOMC_DECISION'); m=X.mv(N,t('1000')); return dict(e=t('1000'),s=np.where(e<0,p*sg(m,.1),0),x=F)
I('macro','Dia sin ningun dato: seguir o ir contra la primera media hora',IDX,[1,-1],f)
# B. FIXINGS Y FLUJOS CON HORA --------------------------------------------------------
def fix(tz,h,mi,pre,sal,filt=None):
    def f(X,p): k=hora(X,tz,h,mi); m=X.mv(k-pre,k); q=np.ones(X.n,bool) if filt is None else filt(X); return dict(e=k+p[1],s=np.where(q,p[0]*sg(m,p[2]),0),x=k+sal)
    return f
PF=[(-1,3,.1),(-1,3,.2),(1,3,.1)]
I('fixing','Fixing de Londres 16:00: se devuelve el empuje previo',FD+['GC'],PF,fix('Europe/London',16,0,30,120)); I('fixing','Fixing de Londres, ultimos dos dias del mes',FD+['6E','6B','6J'],PF,fix('Europe/London',16,0,60,180,lambda X:fm(X)<=2))
I('fixing','Fijacion del oro de la manana (10:30 Londres)',['GC','SI'],PF,fix('Europe/London',10,30,30,120)); I('fixing','Fijacion del oro de la tarde (15:00 Londres)',['GC','SI'],PF,fix('Europe/London',15,0,30,120)); I('fixing','Fijacion de la plata (12:00 Londres)',['SI'],PF,fix('Europe/London',12,0,30,120))
I('fixing','Fixing de Tokio 09:55: se devuelve',['6J','D_EURJPY','D_GBPJPY','D_AUDJPY'],PF,fix('Asia/Tokyo',9,55,55,240)); I('fixing','Referencia del BCE 14:15 Frankfurt',['6E','D_EURGBP','D_EURJPY'],PF,fix('Europe/Berlin',14,15,45,180))
I('fixing','Corte de opciones de divisas 10:00 NY',FD,PF,fix('America/New_York',10,0,60,180)); I('fixing','Liquidacion del petroleo y gas 14:30',EN,[(-1,2,.1),(-1,2,.2),(1,2,.1)],fix('America/New_York',14,30,30,120)); I('fixing','Liquidacion de metales 13:30',['GC','SI'],PF,fix('America/New_York',13,30,30,140))
I('fixing','Cierre de Europa 11:30 NY: los indices de EE.UU. sueltan el arrastre',IDX+['D_DEUIDXEUR'],[(-1,3,.15),(1,3,.15),(1,3,.3)],fix('America/New_York',11,30,120,265)); I('fixing','Cierre del bono 15:00 NY',BO,PF,fix('America/New_York',15,0,60,110))
def f(X,p): e=t('1030'); m=X.mv(e,e+p[0]); return dict(e=e+p[0],s=np.where(X.w==3,p[1]*sg(m,.08),0),x=t('1425'))
I('fixing','Inventario de gas (jueves 10:30): seguir o ir contra',['NG'],[(5,1),(5,-1),(15,1),(1,1)],f)
def f(X,p): m=X.mv(t('1030'),t('1100')); return dict(e=t('1100'),s=np.where(X.w==2,p*sg(m,.1),0),x=t('1425'))
I('fixing','Inventario de petroleo (miercoles): seguir la primera media hora',['CL','D_USDCAD'],[1,-1],f)
def f(X,p):
    d=nm(X); q=(d>=5)&(d<=9); return dict(e=t(p[0]),s=si(q,-1),x=t('1429'))
I('fixing','Dias 5 a 9 del mes: fondos indexados venden el contrato cercano',['CL','NG','HG','GC','SI'],[('1300',),('0900',),('1400',)],lambda X,p:f0(X,p))
f0=f
def f(X,p): b=fm(X)==1; r=X.P[:,-1]; ini=pd.Series(np.nan_to_num(X.r)).groupby([X.q.year,X.q.month]).cumsum().to_numpy(); es=pd.Series(de(X,'ES','r1')).fillna(0).groupby([X.q.year,X.q.month]).cumsum().to_numpy(); return dict(e=t(p[0]),s=np.where(fm(X)<=p[1],usd(X)*sg(es,1.),0),x=t('1100'))
I('fixing','Fin de mes: si las acciones subieron, extranjeros venden dolar en el fixing',FD+['6E','6B'],[('0800',1),('0300',1),('0800',2)],f)
def f(X,p): return dict(e=t(p[0]),s=si(np.isin(nm(X),p[1])),x=F)
I('fixing','Aportes de jubilacion: comprar indices el primer dia habil del mes',IDX,[('0930',[1]),('1805',[1]),('0930',[1,2]),('0930',[11])],f)
def f(X,p): q=(X.q.day>=15)&(X.q.day<=21)&(X.w==4); return dict(e=t(p[0]),s=np.where(q,p[2]*sg(X.mv(N,t(p[0])),.1),0),x=t(p[1]))
I('fixing','Viernes de vencimiento mensual: el precio queda clavado, ir contra la manana',IDX,[('1030','1555',-1),('1200','1555',-1),('1030','1555',1)],f)
def f(X,p): k=(X.q-pd.to_timedelta(X.w,unit='D')); q=(k.day>=18)&(k.day<=24); m=X.mv(N,t('1000')); return dict(e=t('1000'),s=np.where(q,p*sg(m,.1),0),x=F)
I('fixing','Semana posterior al vencimiento: sin freno de gamma, seguir la apertura',IDX,[1,-1],f)
def f(X,p): q=(X.q.day>=15)&(X.q.day<=21)&(X.w==2); return dict(e=N,s=np.where(q,p*sg(X.mv(t('0800'),N),.05),0),x=t('1200'))
I('fixing','Vencimiento del VIX (miercoles): se devuelve el empuje previo a la apertura',IDX,[-1,1],f)
def f(X,p): return dict(e=t(p[0]),s=si(sub(X,*p[3]),p[2]),x=t(p[1]))
I('fixing','Subasta del Tesoro: vender antes (concesion)',BO,[('0830','1255',-1,(0,99)),('1000','1255',-1,(0,99)),('0830','1255',-1,(9,31))],f); I('fixing','Subasta del Tesoro: comprar despues',BO,[('1303','1500',1,(0,99)),('1303','1555',1,(0,99)),('1303','1500',1,(9,31))],f)
def f(X,p): m=de(X,'ZN',f"mv|{t('1258')}|{t('1310')}"); return dict(e=t('1310'),s=np.where(sub(X),p*sg(m,.05),0),x=F)
I('fixing','Resultado de la subasta: la sorpresa arrastra a indices y oro',IDX+['GC'],[1,-1],f)
def f(X,p): return dict(e=t(p[0]),s=np.where(sub(X),p[1]*sg(X.mv(t('1258'),t(p[0])),.05),0),x=t('1555'))
I('fixing','Resultado de la subasta: el bono sigue o se devuelve',BO,[('1310',1),('1310',-1),('1330',1)],f)
# C. VOLATILIDAD Y OPCIONES -------------------------------------------------------------
dv=lambda v:v.vix_close.pct_change()
def f(X,p): return dict(e=t(p[1]),s=si(cb(X,lambda v:v.vix9d_close/v.vix_close)>p[0]),x=F)
I('opciones','Curva del VIX invertida: comprar indices en la sesion',IDX,[(1.,'0930'),(1.05,'0930'),(1.,'1805')],f)
def f(X,p): a=cb(X,dv); r=X.prev(X.r); return dict(e=N,s=np.where((r>.2)&(a>p[0]),-1,np.where((r<-.2)&(a<-p[0]),1,0)),x=F)
I('opciones','El miedo contradice al precio (sube con indices en alza, baja con caida)',IDX,[(.0,),(.02,)],f)
def f(X,p): a=cb(X,lambda v:(v.vxn_close/v.vix_close).pipe(lambda x:(x-x.rolling(60).mean())/x.rolling(60).std())); return dict(e=N,s=p[1]*np.where(a>p[0],1,np.where(a<-p[0],-1,0)),x=F)
I('opciones','Nasdaq con miedo relativo extremo contra el S&P',['NQ'],[(1.,1),(1.,-1),(1.5,1)],f)
def f(X,p): a=cb(X,lambda v:(v.rvx_close/v.vix_close).pipe(lambda x:(x-x.rolling(60).mean())/x.rolling(60).std())); return dict(e=N,s=p[1]*np.where(a>p[0],1,np.where(a<-p[0],-1,0)),x=F)
I('opciones','Russell con miedo relativo extremo contra el S&P',['RTY','EMD'],[(1.,1),(1.,-1)],f)
def f(X,p): a=cb(X,lambda v:v.gvz_close.pct_change()); r=X.prev(X.r); return dict(e=t(p[1]),s=np.where(a>p[0],p[2]*sg(r,.2),0),x=F)
I('opciones','Salto del miedo en oro (GVZ): seguir o ir contra',['GC','SI'],[(.05,'0300',-1),(.05,'0300',1),(.05,'0930',-1)],f)
def f(X,p): a=X.z_(cb(X,lambda v:v.dix),120); return dict(e=N,s=si(a>p[0],1)+si(a<-p[1],-1),x=F)
I('opciones','Compras en mercados ocultos (DIX) altas: comprar indices',IDX,[(1.,9),(1.,1.),(.5,9)],f)
def f(X,p): a=cb(X,lambda v:v.gex.rolling(250,min_periods=100).rank(pct=True)); m=X.mv(N,t(p[2])); return dict(e=t(p[2]),s=np.where((a<p[0]) if p[1]>0 else (a>p[0]),p[1]*sg(m,.1),0),x=F)
I('opciones','Gamma baja: seguir la apertura; gamma alta: ir contra',IDX,[(.33,1,'1000'),(.67,-1,'1030'),(.2,1,'1030')],f)
def f(X,p): a=cb(X,lambda v:v.vix1d_close/v.vix9d_close); return dict(e=t('1000'),s=si(a>p),x=F)
I('opciones','Opciones de un dia caras: cobrar la prima comprando indices',IDX,[1.,1.1],f)
def f(X,p): a=cb(X,lambda v:v.vix_open/v.vix_close.shift(1)-1,True); g=(X.at(N)-X.prev(X.at(F)))/X.atr; b=a+.12*np.nan_to_num(g); return dict(e=t('0935'),s=p[1]*np.where(b>p[0],-1,np.where(b<-p[0],1,0)),x=F)
I('opciones','Apertura del VIX distinta a la que pide el salto del indice',['ES','NQ'],[(.03,1),(.03,-1),(.05,1)],f)
def f(X,p): a=cb(X,lambda v:v.vix_close/v.vix_close.shift(5)-1); m=X.mv(0,N); return dict(e=N,s=np.where(a<-.1,p*sg(m,.1),0),x=F)
I('opciones','Miedo en baja una semana: seguir o ir contra la noche',IDX,[1,-1],f)
def f(X,p): a=cb(X,lambda v:v.vix_close.rolling(252).rank(pct=True)); r=X.prev(X.r); return dict(e=N,s=np.where((a>.8)&(r<-p),1,0),x=F)
I('opciones','Miedo extremo mas caida ayer: rebote en la sesion',IDX,[.3,.6],f)
def f(X,p): a=cb(X,dv); return dict(e=t(p[1]),s=np.where(a>p[0],1,0),x=F)
I('opciones','Salto del VIX: comprar refugio (yen, oro, bonos) la sesion siguiente',['6J','GC','ZN','ZB'],[(.08,'1805'),(.08,'0930'),(.15,'1805')],f)
def f(X,p): v=cb(X,lambda v:v.vix_close/16/100); q=X.prev(X.rg/X.P[:,0]); a=X.rel(v/np.where(q>0,q,np.nan)); m=X.mv(N,t('1030')); return dict(e=t('1030'),s=np.where(a>1.2,-1,np.where(a<.8,1,0))*sg(m,.1)*p,x=F)
I('opciones','Volatilidad pagada contra realizada: cara, ir contra; barata, seguir',IDX,[1,-1],f)
# D. POSICIONES -------------------------------------------------------------------------
net=lambda d:(d.noncomm_positions_long_all-d.noncomm_positions_short_all)/d.open_interest_all
com=lambda d:(d.comm_positions_long_all-d.comm_positions_short_all)/d.open_interest_all
def f(X,p): a=cot(X,lambda d:net(d).rolling(156,min_periods=52).rank(pct=True)); return dict(e=t(p[1]),s=p[0]*np.where(a>.85,-1,np.where(a<.15,1,0)),x=F)
I('posiciones','Especuladores en extremo: ir contra todos los dias de la semana',NOI,[(1,'0930'),(1,'1805'),(-1,'0930')],f)
def f(X,p): a=cot(X,lambda d:net(d).diff().pipe(lambda x:x/x.rolling(52,min_periods=26).std())); return dict(e=t('0930') if p[1] else t('1805'),s=p[0]*np.where(a>1,1,np.where(a<-1,-1,0)),x=F)
I('posiciones','Cambio fuerte de especuladores: seguir o ir contra',NOI,[(1,1),(-1,1),(1,0)],f)
def f(X,p): a=cot(X,lambda d:com(d).rolling(52,min_periods=26).rank(pct=True)); m=pd.Series(X.r).rolling(20).sum().shift(1).to_numpy(); return dict(e=t('0800'),s=np.where((a>.7)&(m>0),1,np.where((a<.3)&(m<0),-1,0))*p,x=F)
I('posiciones','Comerciales acompanan la tendencia del mes',NOI,[1,-1],f)
def f(X,p): a=cot(X,lambda d:d.open_interest_all/d.open_interest_all.rolling(13).mean()-1); m=pd.Series(X.r).rolling(10).sum().shift(1).to_numpy(); return dict(e=t('0800'),s=np.where(a>.05 if p[0] else a<-.05,sg(m,.5)*p[1],0),x=F)
I('posiciones','Interes abierto que crece o cae con la tendencia',NOI,[(1,1),(0,-1),(1,-1)],f)
# E. ENTRE MERCADOS ------------------------------------------------------------------------
def lid(l,a,b,u=.25):
    def f(X,p): m=de(X,l,f'mv|{t(a) if a!="0" else 0}|{t(b)}'); return dict(e=t(b),s=p[0]*sg(m,p[2] if len(p)>2 else u)*(p[3] if len(p)>3 else 1),x=t(p[1]))
    return f
PL=[(1,'1555'),(-1,'1555'),(1,'1200')]
I('entre mercados','Asia (Nikkei) arrastra a la apertura europea',EUI,[(1,'0800'),(-1,'0800'),(1,'1130')],lid('D_JPNIDXJPY','2000','0300')); I('entre mercados','Hong Kong arrastra a Europa',EUI,[(1,'0800'),(-1,'0800'),(1,'1130')],lid('D_HKGIDXHKD','2115','0300'))
I('entre mercados','La manana del DAX arrastra a EE.UU.',IDX,PL,lid('D_DEUIDXEUR','0300','0930')); I('entre mercados','El cobre de noche anticipa a los indices',IDX,PL,lid('HG','0','0930')); I('entre mercados','El cobre de noche anticipa al dolar australiano',['D_AUDUSD','D_NZDUSD','D_AUDJPY'],PL,lid('HG','0','0800'))
def f(X,p): m=de(X,'CL',f"mv|{t('0900')}|{t('1030')}"); return dict(e=t('1030'),s=-p[0]*sg(m,p[2]),x=t(p[1]))
I('entre mercados','El petroleo de la manana arrastra al dolar canadiense',['D_USDCAD'],[(1,'1555',.2),(-1,'1555',.2),(1,'1300',.4)],f)
I('entre mercados','El bono antes de la apertura anticipa a los indices',IDX,PL,lid('ZN','0800','0930',.15)); I('entre mercados','El yen de la noche anticipa a los indices',IDX+['NKD'],PL,lid('6J','0','0930')); I('entre mercados','La apertura de EE.UU. arrastra al Nikkei de Chicago',['NKD'],PL,lid('ES','0930','1030',.2))
I('entre mercados','El oro de la manana arrastra a la plata y al franco',['SI','D_AUDUSD'],PL,lid('GC','0300','0930')); I('entre mercados','El gas y el petroleo: la manana de uno arrastra al otro',['NG'],PL,lid('CL','0','0900'))
def f(X,p): m=de(X,'D_USDMXN',f"mv|0|{t('0930')}"); return dict(e=N,s=-p[0]*sg(m,.3),x=t(p[1]))
I('entre mercados','El peso mexicano de noche mide el apetito de riesgo',IDX,PL,f)
def f(X,p): a=de(X,'ES',f"mv|{N}|{t('1100')}"); b=de(X,'ZN',f"mv|{N}|{t('1100')}"); q=sg(a,.15)*sg(b,.15); return dict(e=t('1100'),s=np.where(q==p[0],p[1]*sg(a,.15),0),x=F)
I('entre mercados','Manana de liquidez (indices y bonos juntos) o de crecimiento (opuestos)',IDX,[(-1,1),(1,1),(1,-1),(-1,-1)],f)
def f(X,p): m=X.mv(N,t('1000')); L=np.array([sg(de(X,j,f"mv|{N}|{t('1000')}"),.05) for j in('ES','NQ','YM')]).sum(0); return dict(e=t('1000'),s=np.where(np.abs(L)==3,np.sign(L)*p[0],0),x=t(p[1]))
I('entre mercados','Los tres indices abren para el mismo lado',IDX,[(1,'1555'),(-1,'1555'),(1,'1200')],f)
def f(X,p): L=np.array([de(X,j,f"mv|{N}|{t('1030')}") for j in('ES','NQ','YM')]); m=L.mean(0); own=X.mv(N,t('1030')); return dict(e=t('1030'),s=np.where((np.abs(m)>.2)&(own*np.sign(m)<np.abs(m)*.5),np.sign(m)*p,0),x=F)
I('entre mercados','Indice rezagado: ponerse al dia con los otros',IDX,[1,-1],f)
def f(X,p): m=sum(np.nan_to_num(de(X,j,f"mv|0|{t('0800')}"))*(-1 if j in('D_USDCAD','D_USDCHF') else 1) for j in FD)/6; return dict(e=t('0800'),s=usd(X)*p[0]*sg(m,p[1]),x=t(p[2]))
I('entre mercados','El dolar se mueve en bloque de noche: seguir o ir contra',FD,[(1,.2,'1200'),(-1,.2,'1200'),(1,.35,'1555')],f)
I('entre mercados','El dolar en bloque arrastra al oro y al cobre',['GC','HG','SI'],[(1,.2,'1200'),(-1,.2,'1200')],f)
def et(fn,*k):
    def f(X,p): a=etf(X,fn,*k); return dict(e=t(p[1]),s=p[0]*sg(np.where(np.isfinite(a),a,0),p[2]),x=F)
    return f
zz=lambda x:x/x.rolling(60).std()
PE=[(1,'0930',.7),(-1,'0930',.7),(1,'1805',.7)]
I('entre mercados','El credito (HYG) contradice a las acciones',IDX,PE,et(lambda d:zz(d.HYG.pct_change())-zz(d.SPY.pct_change()),'HYG','SPY')); I('entre mercados','Sectores ciclicos contra defensivos ayer',IDX,PE,et(lambda d:zz(d.XLY.pct_change()+d.XLI.pct_change()-d.XLP.pct_change()-d.XLU.pct_change()),'XLY','XLI','XLP','XLU'))
I('entre mercados','Bancos contra el mercado ayer',['YM','RTY','EMD'],PE,et(lambda d:zz(d.XLF.pct_change()-d.SPY.pct_change()),'XLF','SPY')); I('entre mercados','Emergentes contra EE.UU. ayer',['HG','D_AUDUSD','ES'],PE,et(lambda d:zz(d.EEM.pct_change()-d.SPY.pct_change()),'EEM','SPY'))
I('entre mercados','Bonos largos ayer anticipan al Nasdaq',['NQ','ES'],PE,et(lambda d:zz(d.TLT.pct_change()),'TLT')); I('entre mercados','Energeticas contra petroleo ayer',['CL'],PE,et(lambda d:zz(d.XLE.pct_change())-zz(d.DBC.pct_change()),'XLE','DBC'))
def f(X,p): b=btc(X,-7-48,-6); return dict(e=t(p[1]),s=np.where(X.w==0,p[0]*sg(b,p[2]),0),x=F)
I('entre mercados','Bitcoin del fin de semana anticipa el lunes',I2+['NKD'],[(1,'1805',.02),(1,'0930',.02),(-1,'0930',.02)],f)
def f(X,p): b=btc(X,-6,9.5); return dict(e=N,s=p[0]*sg(b,p[1]),x=F)
I('entre mercados','Bitcoin de la noche anticipa al Nasdaq',I2,[(1,.02),(-1,.02),(1,.01)],f)
# F. ORDEN LIMITE ------------------------------------------------------------------------------
ten=lambda X,k=20:pd.Series(X.r).rolling(k).sum().shift(1).to_numpy()
def f(X,p): return dict(e=N,s=sg(ten(X),1),x=F,lim=p[0],ex=t('1300'),st=p[1])
I('limite','Retroceso desde la apertura a favor de la tendencia del mes',IDX+['GC','CL'],[(.2,.5),(.3,.5),(.2,99.)],f); I('limite','Retroceso desde la apertura a favor de la tendencia, divisas y bonos',FX+BO,[(.2,.5),(.3,.5)],f)
def f(X,p): c=X.prev(X.at(F)); o=X.at(N); g=(o-c)/X.atr; s=np.sign(g)*(np.abs(g)>.15); return dict(e=N,s=s,x=F,lim=np.abs(g)*p[0],ex=t('1200'),st=p[1])
I('limite','Salto de apertura: entrar a favor cuando rellena hasta el cierre previo',IDX,[(1.,.3),(.5,.3),(1.,99.)],f)
def f(X,p): h,l=X.ext(0,N); o=X.at(N); m=ten(X,p[1]); s=sg(m,.5); d=np.where(s>0,(o-l),(h-o))/X.atr; return dict(e=N,s=np.where(d>.05,s,0),x=F,lim=d,ex=t('1200'),st=p[0])
I('limite','Comprar en el minimo de la noche dentro de una tendencia',IDX+['GC'],[(.2,20),(.3,5),(.2,5)],f)
def f(X,p): m=X.mv(N,t('1030')); return dict(e=t('1030'),s=sg(m,.3),x=F,lim=np.abs(m)*p[0],ex=t('1330'),st=p[1])
I('limite','Manana con fuerza: entrar en el retroceso de la primera hora',IDX+['GC','CL'],[(.5,.3),(.33,.3),(.5,99.)],f)
def f(X,p): h,l=X.prev(X.hi),X.prev(X.lo); o=X.at(t('1000')); s=np.where(o>h,1,np.where(o<l,-1,0)); d=np.where(s>0,o-h,l-o)/X.atr; return dict(e=t('1000'),s=np.where(d>.05,s,0),x=F,lim=d+p[0],ex=t('1400'),st=.25)
I('limite','Rompio el maximo de ayer: entrar cuando vuelve a tocarlo',IDX+MET+['CL']+FX,[(0.,),(.05,)],f)
def f(X,p): e=t(p[0]); return dict(e=e,s=np.where(np.arange(X.n)>=0,p[3],0),x=t('0200'),lim=p[1],ex=t('0100'),st=.3,tg=p[2])
AQ=['D_EURUSD','D_GBPUSD','D_USDCHF','D_EURGBP','D_USDCAD']
I('limite','Asia tranquila: comprar barato con limite en divisas europeas',AQ,[('1900',.12,.12,1),('1900',.2,.15,1)],f); I('limite','Asia tranquila: vender caro con limite en divisas europeas',AQ,[('1900',.12,.12,-1),('1900',.2,.15,-1)],f)
def f(X,p): v=cb(X,lambda v:v.gex.rolling(250,min_periods=100).rank(pct=True)); return dict(e=N,s=si(v>.6,p[1]),x=F,lim=p[0],ex=t('1430'),st=.35,tg=p[0])
I('limite','Gamma alta: comprar la baja con limite',IDX,[(.25,1),(.4,1)],f); I('limite','Gamma alta: vender la suba con limite',IDX,[(.25,-1),(.4,-1)],f)
def f(X,p):
    c=X.at(t('0300')); paso=.005 if X.P[-1,0]<20 else .5; d=(c/paso-np.floor(c/paso))*paso; dn,up=d/X.atr,(paso-d)/X.atr; s=np.where(dn<up,1,-1)*p[0]
    if p[0]<0: s=np.where(up<dn,1,-1)*0
    return dict(e=t('0300'),s=np.where(np.minimum(dn,up)>.08,np.where(dn<up,1,-1),0),x=t('1200'),lim=np.minimum(dn,up)+p[1],ex=t('1000'),st=.15,tg=p[2])
I('limite','Rebote en numeros redondos de divisas',['D_EURUSD','D_GBPUSD','D_AUDUSD','D_USDCAD','D_EURJPY','D_GBPJPY'],[(1,0.,.15),(1,.03,.2)],f)
def f(X,p): h,l=X.ext(t('0300'),N); o=X.at(N); c=(h+l)/2; g=(o-c)/X.atr; return dict(e=N,s=sg(g,.1),x=F,lim=np.abs(g)*p[0],ex=t('1300'),st=p[1])
I('limite','Volver al medio del rango de Londres y seguir',IDX+['GC']+FX,[(1.,.3),(.6,.3)],f)
def f(X,p): e=ev(X,'CPI','NFP_EMPLOYMENT_SITUATION','PPI','RETAIL_SALES'); m=X.mv(e,np.where(e>=0,e+10,-1)); return dict(e=np.where(e>=0,e+10,-1),s=sg(m,.15)*p[1],x=t('1300'),lim=np.abs(m)*p[0],ex=t('1000'),st=.3)
I('limite','Dato de las 08:30: entrar en el retroceso del salto',MAC,[(.5,1),(.33,1)],f)
def f(X,p): b=X.prev(X.ibs); return dict(e=t(p[2]),s=si(b<.2) if p[1]>0 else si(b>.8,-1),x=F,lim=p[0],ex=t('1200'),st=1.)
I('limite','Cierre debil ayer: comprar mas abajo, fuera de los indices',['GC','SI','HG','CL','6E','6B','6J','ZN'],[(.2,1,'1805'),(.2,1,'0800'),(.2,-1,'0800')],f)
# G. MAS RECORRIDO Y TENDENCIA ---------------------------------------------------------------------
def f(X,p): return dict(e=t(p[1]),s=p[2]*sg(ten(X,p[0]),np.sqrt(p[0])*.2),x=F)
I('recorrido','Tendencia de un trimestre, sesion entera',F16,[(60,'1805',1),(120,'1805',1),(250,'1805',1)],f); I('recorrido','Tendencia de una semana, sesion entera',F16,[(5,'1805',1),(5,'1805',-1),(10,'1805',1)],f); I('recorrido','Reversion de ayer, sesion entera, fuera de indices',NOI,[(1,'1805',-1),(1,'1805',1),(2,'1805',-1)],f)
def f(X,p): a,b=ten(X,60),X.prev(X.r); return dict(e=t('1805'),s=np.where(np.sign(a)*np.sign(b)<0,sg(a,1.5),0)*np.where(np.abs(b)>p,1,0),x=F)
I('recorrido','Tendencia larga con ayer en contra',F16,[.3,.6],f)
def f(X,p):
    a=pd.Series(X.r); g=pd.DataFrame(dict(r=np.nan_to_num(X.r),y=X.q.year,m=X.q.month)).groupby(['m','y']).r.mean().unstack('m'); h=g.shift(1).rolling(p,min_periods=5).mean()/ (g.shift(1).rolling(p,min_periods=5).std()/np.sqrt(p)); v=np.array([h.loc[y,m] if y in h.index else np.nan for y,m in zip(X.q.year,X.q.month)]); return dict(e=t('1805'),s=sg(np.nan_to_num(v),1.),x=F)
I('recorrido','Mismo mes de anios anteriores',NOI,[10,6],f)
def f(X,p): return dict(e=t(p[0]),s=p[2]*usd(X)*np.ones(X.n),x=t(p[1]))
I('recorrido','Las monedas europeas caen en su propio horario y suben en el de EE.UU.',['D_EURUSD','D_GBPUSD','D_USDCHF','6E','6B'],[('0200','1000',-1),('1100','1600',1)],f); I('recorrido','El yen cae en horario de Tokio y sube despues',['6J'],[('1900','0200',-1),('0300','1200',1)],f); I('recorrido','El dolar australiano cae en su propio horario',['D_AUDUSD','D_NZDUSD'],[('1900','0200',-1),('0300','1200',1)],f)
def f(X,p): return dict(e=t(p[0]),s=p[2]*np.ones(X.n),x=t(p[1]))
I('recorrido','El oro sube en Asia y cae en Londres',['GC','SI'],[('1805','0300',1),('0300','1030',-1),('1030','1555',1)],f); I('recorrido','Los indices ganan de noche',IDX+['NKD'],[('1805','0925',1),('0200','0925',1),('1805','0300',1)],f); I('recorrido','El bono de noche contra el dia',BO,[('1805','0800',1),('0830','1500',1),('0830','1500',-1)],f)
def f(X,p): return dict(e=t('0930') if p[2] else t('1805'),s=np.where(X.w==p[0],p[1]*sg(X.prev(X.r),.0),0) if p[1]<0 else si(X.w==p[0]),x=F)
I('recorrido','Lunes: devolver el viernes; martes: comprar',IDX+['D_DEUIDXEUR','NKD'],[(0,-1,1),(1,1,1),(1,1,0)],f)
def f(X,p): w=pd.Series(X.rg/X.atr); q=X.prev(w)<p[0]; m=X.mv(0,t('0800')); return dict(e=t('0800'),s=np.where(q,p[1]*sg(m,.15),0),x=F)
I('recorrido','Ayer muy angosto: la manana marca la salida',F16,[(.6,1),(.6,-1),(.75,1)],f)
# H. VOLUMEN ----------------------------------------------------------------------------------------
FV=['ES','NQ','YM','RTY','GC','SI','HG','CL','NG','6E','6B','6J','ZN']
def f(X,p): v=X.rel(X.vol(0,N)); m=X.mv(0,N); return dict(e=N,s=np.where(v<p[0] if p[1]<0 else v>p[0],p[1]*sg(m,.2),0),x=F)
I('volumen','Noche con poco volumen se devuelve; con mucho, sigue',FV,[(.75,-1),(1.3,1)],f)
def f(X,p): v=X.rel(X.vol(N,t('1000'))); m=X.mv(N,t('1000')); return dict(e=t('1000'),s=np.where(v>p[0] if p[2] else v<p[0],p[1]*sg(m,.15),0),x=F)
I('volumen','Primera media hora con volumen alto: seguir',FV,[(1.4,1,1),(1.4,-1,1),(.75,-1,0)],f)
def f(X,p): a,b=X.vol(N,t('1200')),X.vol(t('1200'),t('1330')); v=X.rel(b/np.maximum(a,1)); m=X.mv(N,t('1330')); return dict(e=t('1330'),s=np.where(v>p[0] if p[1]>0 else v<p[0],p[1]*sg(m,.2),0),x=F)
I('volumen','El mediodia activo confirma la tendencia del dia',FV,[(1.3,1),(.75,-1)],f)
def f(X,p):
    A=X.A[:,N:t('1530')]; v=pd.Series(X.vol(N,t('1530'))/360).shift(1).rolling(20).mean().to_numpy(); q=A[:,:,4]>p[0]*v[:,None]; q[:,:15]=False; k=q.argmax(1); ok=q.any(1); e=np.where(ok,N+k+1,-1); m=X.mv(np.where(ok,e-5,-1),e); return dict(e=e,s=p[1]*sg(m,.08),x=np.where(ok,e+p[2],0))
I('volumen','Pico de volumen en un minuto: agotamiento o arranque',FV,[(8,-1,60),(8,1,60),(12,-1,60)],f)
def f(X,p):
    d=np.abs(X.r); v=X.vol(0,1380); q=X.z_(d/np.maximum(X.rel(v),.2)); a=X.prev(q); r=X.prev(X.r); return dict(e=t(p[1]),s=np.where(a>1.2,p[0]*sg(r,.3),0),x=F)
I('volumen','Ayer se movio mucho con poco volumen: se devuelve',FV,[(-1,'0930'),(-1,'1805'),(1,'0930')],f)
def f(X,p): v=X.rel(X.vol(0,1380)); a=X.prev(v); r=X.prev(X.r); return dict(e=t(p[2]),s=np.where(a>p[0],p[1]*sg(r,.3),0),x=F)
I('volumen','Ayer con volumen extremo: sigue o se agota',FV,[(1.6,1,'0930'),(1.6,-1,'0930'),(1.6,1,'1805')],f)
if __name__=='__main__': 
    print(len(IDEAS),'ideas',sum(len(q['ps']) for q in IDEAS),'variantes'); print(pd.Series([q['fam'] for q in IDEAS]).value_counts().to_dict())
