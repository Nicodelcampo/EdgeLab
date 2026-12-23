"""Ideas intradia sobre los datos nuevos. Reglas escritas antes de medir. Todo por minuto, plano en el dia, costo = 1,25 x spread propio de esa hora + 0,6 pb.
Dos tipos: A) una pata, con el simulador de cien/; B) valor relativo de dos patas, muchas operaciones por dia (rel.py)."""
import os,sys,functools
AQ=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,AQ+'/../cien'); os.chdir(AQ+'/../cien')
from motor import *; import motor
AQ=os.path.dirname(os.path.abspath(__file__))
def junta(L):
    return pd.DataFrame(dict(s=np.concatenate([a for a,_,_ in L]),g=np.concatenate([b for _,b,_ in L]),c=np.concatenate([c for _,_,c in L]))) if L else None
G=AQ+'/g/'
class Dk(motor.Mer):
    def __init__(z,i):
        z.i='D_'+i; z.G=np.load(G+i+'.npy',mmap_mode='r'); z.ses=np.load(G+i+'_ses.npy'); k=pd.to_datetime(z.ses.astype(str)).dayofweek<5; z.ses=z.ses[k]; z.G=np.asarray(z.G[k]); z.A=z.G[:,:,:5].copy(); z.A[:,:,4]=np.nan_to_num(z.G[:,:,5])+np.nan_to_num(z.G[:,:,6]); z.n=len(z.ses); z.q=pd.to_datetime(z.ses.astype(str)); c=z.A[:,:,3]
        P=pd.DataFrame(c).ffill(axis=1).to_numpy(); o=pd.DataFrame(z.A[:,:,0]).bfill(axis=1).to_numpy()[:,0]; z.P=np.c_[o,P].astype('float64'); z.P[:,1:]=np.where(np.isnan(z.P[:,1:]),z.P[:,:1],z.P[:,1:])
        z.hi=np.nanmax(z.A[:,:,1],1); z.lo=np.nanmin(z.A[:,:,2],1); rg=pd.Series((z.hi-z.lo).astype(float)); z.rg=rg; z.atr=rg.shift(1).rolling(20).mean().to_numpy(); z.r=(z.P[:,-1]-z.P[:,0])/z.atr; z.ibs=(z.P[:,-1]-z.lo)/(z.hi-z.lo)
        z.desc=holdout.mascara_a5_desc(z.ses)&np.isfinite(z.atr); z.w=z.q.dayofweek.to_numpy(); z.tk=z.P[-1,0]*1e-5
        S=np.nanmedian(np.where(np.isfinite(z.G[:,:,4]),z.G[:,:,4],np.nan).reshape(z.n,92,15),2); z.sp=pd.DataFrame(S).rolling(20,min_periods=5).median().shift(1).to_numpy()      # spread tipico de esa hora en los 20 dias previos
        z.viv=np.isfinite(c).mean(0)>.5; w=np.where(z.viv)[0]; z.ini,z.fin=int(w[0]),int(w[-1])
@functools.lru_cache(3)
def D(i): return Dk(i)
@functools.lru_cache(None)
def sd(i,a,b): X=D(i); return pd.Series(X.mv(a,b),X.ses)
def otro(X,i,a,b): return sd(i,a,b).reindex(X.ses).to_numpy()
ID=[]
def J(fam,nombre,mk,ps,fn): ID.append(dict(n=len(ID)+1,fam=fam,nombre=nombre,mk=mk,ps=ps,fn=fn))
EU=['DEUIDXEUR','FRAIDXEUR','EUSIDXEUR','CHEIDXCHF','ESPIDXEUR','NLDIDXEUR','GBRIDXGBP']; EN=['BRENTCMDUSD','LIGHTCMDUSD','DIESELCMDUSD']; ME=['XAUUSD','XAGUSD','XPTCMDUSD','XPDCMDUSD','COPPERCMDUSD']; AG=['SUGARCMDUSD','COFFEECMDUSX','COCOACMDUSD','COTTONCMDUSX']
RF=['BUNDTREUR','UKGILTTRGBP','USTBONDTRUSD']; FX=['EURUSD','GBPUSD','AUDUSD','NZDUSD','USDCAD','USDCHF','USDJPY','EURJPY','GBPJPY','AUDJPY','EURGBP','EURCHF','USDMXN']; TODOS=EU+EN+ME+AG+RF+FX+['DOLLARIDXUSD','JPNIDXJPY','HKGIDXHKD','AUSIDXAUD','USA500IDXUSD','USATECHIDXUSD']
ap={**{m:('Europe/Berlin',9,0) for m in EU},'GBRIDXGBP':('Europe/London',8,0),'BUNDTREUR':('Europe/Berlin',8,0),'UKGILTTRGBP':('Europe/London',8,0),**{m:('America/New_York',8,20) for m in ME[:1]},'XAGUSD':('America/New_York',8,25),'COPPERCMDUSD':('America/New_York',8,10),'XPTCMDUSD':('America/New_York',8,20),'XPDCMDUSD':('America/New_York',8,30),**{m:('America/New_York',9,0) for m in EN},'SUGARCMDUSD':('America/New_York',3,30),'COFFEECMDUSX':('America/New_York',4,15),'COCOACMDUSD':('America/New_York',4,45),'COTTONCMDUSX':('America/New_York',8,0),'USTBONDTRUSD':('America/New_York',8,20),**{m:('Europe/London',8,0) for m in FX+['DOLLARIDXUSD']},'JPNIDXJPY':('Asia/Tokyo',9,0),'HKGIDXHKD':('Asia/Hong_Kong',9,30),'AUSIDXAUD':('Australia/Sydney',10,0),'USA500IDXUSD':('America/New_York',9,30),'USATECHIDXUSD':('America/New_York',9,30)}
def A0(X): return hora(X,*ap[X.i[2:]])
def fin(X): return min(X.fin-3,t('1555'))
# -- 1. Apertura propia de cada mercado (los recien bajados nunca se midieron)
def f(X,p): a=A0(X); m=X.mv(a,a+p[0]); return dict(e=a+p[0],s=p[1]*sg(m,.08),x=np.minimum(a+p[0]+p[2],fin(X)),st=.5)
J('apertura','Primeros minutos de la apertura propia: seguir o ir contra',TODOS,[(15,1,120),(15,-1,120),(30,1,240),(30,-1,240),(5,1,30),(5,-1,30),(60,1,999),(60,-1,999)],f)
def f(X,p):
    a=A0(X); o=X.at(a); pc=X.prev(X.P[:,-1]); g=(o-pc)/X.atr; g=np.where(np.abs(g)<3,g,0); return dict(e=a+p[0],s=p[1]*sg(g,.25),x=np.minimum(a+p[2],fin(X)),st=.5)
J('apertura','Salto contra el cierre previo en la apertura: rellena o sigue',EU+AG+RF+EN,[(1,-1,60),(1,1,60),(1,-1,240),(15,-1,240),(15,1,240)],f)
def f(X,p):
    a=A0(X); a0=int(np.median(a)); h,l=X.ext(max(a0-p[0],0),a0); o=X.at(a+p[1]); s=np.where(o>h,1,np.where(o<l,-1,0)); return dict(e=a+p[1],s=p[2]*s,x=np.minimum(a+p[1]+180,fin(X)),st=.5)
J('apertura','Sale del rango previo a la apertura: ruptura o falsa salida',EU+EN+ME+FX+['USTBONDTRUSD'],[(180,15,1),(180,15,-1),(60,15,1),(60,15,-1),(180,60,1),(180,60,-1)],f)
# -- 2. Lider y rezagado entre mercados que comparten causa
LR=[('DEUIDXEUR',['FRAIDXEUR','EUSIDXEUR','CHEIDXCHF','ESPIDXEUR','NLDIDXEUR']),('EUSIDXEUR',['ESPIDXEUR','CHEIDXCHF','NLDIDXEUR']),('LIGHTCMDUSD',['DIESELCMDUSD','BRENTCMDUSD','USDCAD']),('XAUUSD',['XAGUSD','XPTCMDUSD','XPDCMDUSD']),('BUNDTREUR',['UKGILTTRGBP','USTBONDTRUSD']),('DOLLARIDXUSD',['XAUUSD','EURUSD','COPPERCMDUSD']),('COPPERCMDUSD',['AUDUSD','XPTCMDUSD']),('XAGUSD',['XPTCMDUSD','XPDCMDUSD']),('USA500IDXUSD',['DEUIDXEUR','FRAIDXEUR','EUSIDXEUR','ESPIDXEUR','CHEIDXCHF','NLDIDXEUR','GBRIDXGBP','JPNIDXJPY','AUDJPY','USDMXN']),('USATECHIDXUSD',['NLDIDXEUR','DEUIDXEUR'])]
for l,ms in LR:
    def f(X,p,l=l):
        o=[]; a,k,sen=p; e=t(a); m=otro(X,l,e-k,e)-X.mv(e-k,e); return dict(e=e,s=sen*sg(m,.1),x=min(e+90,fin(X)),st=.5)      # el rezagado alcanza al lider, o el lider se paso
    J('rezago',f'{l} se adelanta: el rezagado alcanza o la brecha sigue',ms,[(h,k,s) for h in('0400','0900','1000') for k in(15,60) for s in(1,-1)],f)
# -- 3. Fijaciones y liquidaciones de los mercados nuevos
FJ=[('Brent: ventana de liquidacion (19:28-19:30 Londres)',['BRENTCMDUSD','DIESELCMDUSD'],('Europe/London',19,30)),('Brent: ventana Platts (16:00-16:30 Londres)',['BRENTCMDUSD','DIESELCMDUSD','LIGHTCMDUSD'],('Europe/London',16,30)),('Platino y paladio: fijacion de la manana (09:45 Londres)',['XPTCMDUSD','XPDCMDUSD'],('Europe/London',9,45)),('Platino y paladio: fijacion de la tarde (14:00 Londres)',['XPTCMDUSD','XPDCMDUSD'],('Europe/London',14,0)),('Bund y Gilt: cierre de la sesion de futuros (17:15 Frankfurt)',['BUNDTREUR','UKGILTTRGBP'],('Europe/Berlin',17,15)),('Subasta de cierre europea (17:30 Frankfurt)',EU,('Europe/Berlin',17,30)),('Subasta de mediodia del DAX (13:00 Frankfurt)',EU,('Europe/Berlin',13,0)),('Cobre: cierre oficial de la LME (12:35 Londres)',['COPPERCMDUSD'],('Europe/London',12,35)),('Cobre: segundo anillo LME (17:00 Londres)',['COPPERCMDUSD'],('Europe/London',17,0)),('Fixing WMR en cruces (16:00 Londres)',['EURGBP','EURCHF','EURJPY','GBPJPY','AUDJPY','DOLLARIDXUSD','USDMXN'],('Europe/London',16,0))]
for nom,ms,h in FJ:
    def f(X,p,h=h):
        a=hora(X,*h); pre,mod,sen,dur=p; m=X.mv(a-pre,a)
        if mod=='tras': return dict(e=a+1,s=sen*sg(m,.08),x=np.minimum(a+dur,fin(X)),st=.5)
        m=X.mv(a-pre-dur,a-pre); return dict(e=a-pre,s=sen*sg(m,.08),x=np.minimum(a,fin(X)),st=.5)     # empuje hacia la fijacion
    J('fijacion',nom,ms,[(30,'tras',-1,60),(30,'tras',1,60),(60,'tras',-1,120),(30,'antes',1,60),(30,'antes',-1,60)],f)
# -- 4. Puntas: volumen ofrecido a cada lado y spread (informacion nueva, nunca usada)
def des(X,a,b): B=np.nansum(X.G[:,a:b,5],1); S=np.nansum(X.G[:,a:b,6],1); return pd.Series((B-S)/np.maximum(B+S,1e-9))
def f(X,p):
    h,k,sen,dur=p; e=t(h); v=des(X,e-k,e); z=((v-v.shift(1).rolling(60,min_periods=20).mean())/v.shift(1).rolling(60,min_periods=20).std()).to_numpy(); return dict(e=e,s=sen*sg(z,1.),x=min(e+dur,fin(X)),st=.5)
VO=[m for m in TODOS if m not in('FRAIDXEUR','GBRIDXGBP','AUSIDXAUD','JPNIDXJPY','HKGIDXHKD')]
J('puntas','Desbalance de volumen ofrecido: seguir al lado con mas o ir contra',VO,[(h,k,s,d) for h in('0400','0900','1000') for k,d in((30,60),(120,240)) for s in(1,-1)],f)
def f(X,p):
    h,k,sen,dur=p; e=t(h); m=X.mv(e-k,e); v=des(X,e-k,e); z=((v-v.shift(1).rolling(60,min_periods=20).mean())/v.shift(1).rolling(60,min_periods=20).std()).to_numpy(); return dict(e=e,s=np.where(np.sign(m)*z<-.5,sen*sg(m,.1),0),x=min(e+dur,fin(X)),st=.5)
J('puntas','El precio va para un lado y el volumen ofrecido para el otro',VO,[(h,30,s,90) for h in('0400','0900','1000') for s in(1,-1)],f)
def f(X,p):
    h,k,u,sen=p; e=t(h); s_=pd.Series(np.nanmean(X.G[:,e-k:e,4],1)); z=(s_/s_.shift(1).rolling(20,min_periods=10).median()).to_numpy(); m=X.mv(e-k,e); return dict(e=e,s=np.where(z>u,sen*sg(m,.1),0),x=min(e+120,fin(X)),st=.5)
J('puntas','Spread mas ancho que lo normal (miedo de quien cotiza): devolver o seguir el movimiento',TODOS,[(h,30,1.25,s) for h in('0400','0900','1000') for s in(-1,1)],f)
def f(X,p):
    h,k,sen=p; e=t(h); n=pd.Series(np.nansum(X.A[:,e-k:e,4],1)); z=(n/n.shift(1).rolling(20,min_periods=10).median()).to_numpy(); m=X.mv(e-k,e); return dict(e=e,s=np.where(z>1.5,sen*sg(m,.1),0),x=min(e+120,fin(X)),st=.5)
J('puntas','Actividad muy arriba de lo normal en media hora: seguir o devolver',VO,[(h,30,s) for h in('0400','0900','1000') for s in(1,-1)],f)
# -- 5. Sesiones propias
def f(X,p):
    a=hora(X,*p[0]); b=hora(X,*p[1]); return dict(e=a,s=p[2],x=np.minimum(b,fin(X)))
J('sesion','Europa: comprar la noche previa, la manana, la tarde o el tramo tras el cierre',EU,[(('Europe/Berlin',9,1),('Europe/Berlin',12,0),1),(('Europe/Berlin',12,0),('Europe/Berlin',15,25),1),(('Europe/Berlin',15,30),('Europe/Berlin',17,30),1),(('Europe/Berlin',9,1),('Europe/Berlin',12,0),-1),(('Europe/Berlin',15,30),('Europe/Berlin',17,30),-1),(('Europe/Berlin',17,30),('Europe/Berlin',21,45),1)],f)
J('sesion','Metales industriales y preciosos: Londres contra Nueva York',ME,[(('Europe/London',8,0),('Europe/London',13,0),1),(('Europe/London',8,0),('Europe/London',13,0),-1),(('Europe/London',15,0),('Europe/London',20,0),1),(('Europe/London',15,0),('Europe/London',20,0),-1)],f)
J('sesion','Bonos europeos: manana (emisiones) contra tarde',RF,[(('Europe/London',8,5),('Europe/London',11,0),-1),(('Europe/London',8,5),('Europe/London',11,0),1),(('Europe/London',11,30),('Europe/London',16,30),1),(('Europe/London',11,30),('Europe/London',16,30),-1)],f)
J('sesion','Agro: primera mitad contra segunda mitad de la rueda',AG,[(('America/New_York',5,0),('America/New_York',9,0),1),(('America/New_York',5,0),('America/New_York',9,0),-1),(('America/New_York',9,30),('America/New_York',12,45),1),(('America/New_York',9,30),('America/New_York',12,45),-1)],f)
def f(X,p): m=X.mv(t('0330'),t('0930')); return dict(e=t('0930')+p[0],s=p[1]*sg(m,p[2]),x=min(t('1125'),fin(X)),st=.5)
J('sesion','Abre Nueva York: Europa sigue o devuelve su manana',EU,[(1,-1,.2),(1,1,.2),(30,-1,.2),(30,1,.2),(1,-1,.5),(1,1,.5)],f)
def f(X,p): m=X.prev(X.r); return dict(e=A0(X)+1,s=p[0]*sg(m,p[1]),x=np.minimum(A0(X)+p[2],fin(X)),st=1.)
J('sesion','Ayer fuerte: hoy sigue o devuelve desde la apertura propia',TODOS,[(1,.4,999),(-1,.4,999),(1,.4,120),(-1,.4,120)],f)
def f(X,p): b=X.prev(X.ibs); s=np.where(b<p[0],1,np.where(b>1-p[0],-1,0)); s=np.where(s==p[1],s,0) if p[1] else s; return dict(e=A0(X)+1,s=s,x=fin(X),st=1.)
J('sesion','Cerro pegado al minimo o al maximo: devolver en la rueda siguiente',TODOS,[(.15,0),(.1,1),(.1,-1)],f)
# -- 6. Energia y datos semanales
def f(X,p): a=t('1030'); m=X.mv(a,a+p[0]); return dict(e=a+p[0],s=np.where(X.w==2,p[1]*sg(m,.08),0),x=t(p[2]),st=.5)
J('energia','Inventario de crudo y destilados (miercoles 10:30) en Brent y diesel',EN,[(5,1,'1425'),(5,-1,'1425'),(15,1,'1425'),(15,-1,'1425'),(30,1,'1555')],f)
def f(X,p): m=otro(X,'DIESELCMDUSD',t('0300'),t('0930')) if X.i!='D_DIESELCMDUSD' else otro(X,'LIGHTCMDUSD',t('0300'),t('0930')); return dict(e=t('0930'),s=p*np.where(np.sign(m)!=np.sign(X.mv(t('0300'),t('0930'))),sg(m,.15),0),x=t('1425'),st=.5)
J('energia','Destilados y crudo se contradicen en la manana: manda el otro',EN,[1,-1],f)
# -- 7. Dolar, bonos y riesgo con las series nuevas
def f(X,p): m=otro(X,'DOLLARIDXUSD',t('0300'),t('0800')); return dict(e=t('0800'),s=p[0]*sg(m,.15),x=t(p[1]),st=.5)
J('cruzado','El indice dolar de la manana arrastra a metales, cobre y materias primas',ME+EN[:2]+['COFFEECMDUSX','SUGARCMDUSD'],[(-1,'1200'),(1,'1200')],f)
def f(X,p): m=otro(X,'BUNDTREUR',t('0200'),t('0400')); return dict(e=t('0400'),s=p[0]*sg(m,.15),x=t(p[1]),st=.5)
J('cruzado','El Bund temprano anticipa a indices europeos, euro y franco',EU+['EURUSD','EURCHF','EURJPY','XAUUSD'],[(1,'0900'),(-1,'0900'),(1,'1125'),(-1,'1125')],f)
def f(X,p): a=otro(X,'ESPIDXEUR',t('0300'),t('0500'))-otro(X,'CHEIDXCHF',t('0300'),t('0500')); return dict(e=t('0500'),s=p[0]*sg(a,.2),x=t(p[1]),st=.5)
J('cruzado','Riesgo europeo (Espania contra Suiza) marca a euro, franco y DAX',['EURUSD','EURCHF','DEUIDXEUR','EUSIDXEUR'],[(1,'1125'),(-1,'1125'),(1,'0900'),(-1,'0900')],f)
def f(X,p): v=motor._cb(); a=pd.read_parquet('E:/DatosNuevos_EdgeLab/cboe_vol_surface/vol_surface_daily_pre20261001.parquet'); y=(a[p[0]]-a[p[0]].rolling(60).mean())/a[p[0]].rolling(60).std(); j=np.searchsorted(y.index.to_numpy(),X.q.to_numpy(),side='left')-1; z=y.to_numpy()[np.clip(j,0,None)]; return dict(e=A0(X)+1,s=p[1]*np.where(z*p[2]>1,1,0),x=fin(X),st=1.)
J('cruzado','Curva de volatilidad, VVIX y SKEW de ayer en extremo: indices, oro y yen',['USA500IDXUSD','USATECHIDXUSD','DEUIDXEUR','EUSIDXEUR','XAUUSD','USDJPY','AUDJPY'],[(k,s,u) for k in('VVIX','SKEW','slope_3m_6m','ratio_vix_3m') for s in(1,-1) for u in(1,-1)],f)
KS=[int(k) for k in np.random.default_rng(7).choice(np.arange(7,300),16,replace=False)]
if __name__=='__main__':
    parte,de_=int(sys.argv[1]),int(sys.argv[2]); ACU={}; ms=sorted({m for q in ID for m in q['mk']})
    import time; T0=time.time()
    for m in ms[parte::de_]:
        X=D(m)
        for q in ID:
            if m not in q['mk']: continue
            for v,p in enumerate(q['ps']):
                try: o=q['fn'](X,p); ACU[(q['n'],v,m)]=[corre(X,o,k) for k in [0]+KS]
                except Exception as e: print('ERROR',q['n'],m,p,repr(e)[:140],flush=True)
        print(m,round(time.time()-T0),end=' ',flush=True)
    pd.to_pickle(ACU,f'{AQ}/acu_{parte}.pkl')
