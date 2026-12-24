"""Filtros nuevos (web y Substack) conocidos antes de las 09:30 NY. Los que llevan lado se multiplican por el lado de la operacion."""
import sys; sys.path[:0]=['E:/EdgeLab-turnos/flujo_20261222/tres','E:/EdgeLab-sistema']
from base3 import *; import json,csv,functools
pr=lambda x,k=1:pd.Series(np.asarray(x,float)).shift(k).to_numpy(); ro=lambda x,n,f='mean':getattr(pd.Series(np.asarray(x,float)).rolling(n,min_periods=max(2,n//2)),f)().to_numpy()
def tramo(m,a,b): X=PN(m).X; return (X.P[:,t(b)].astype(float)-X.P[:,t(a)] if a else X.P[:,t(b)].astype(float)-X.P[:,0])/X.atr
def pone(m,x,ses): return pd.Series(np.asarray(x,float),PN(m).X.ses).reindex(ses).to_numpy()
def filtros(m):
    z=PN(m); X=z.X; P=X.P.astype(float); ses=X.ses; at=X.atr; n=X.n; LD={}; SL={}
    r=(P[:,-1]-P[:,0])/P[:,0]; r=np.nan_to_num(r); niv=np.cumsum(r); nv=pr(niv)      # nivel sin salto de contrato
    for k in(10,20,50,200): LD[f'sobre_media{k}']=nv-pr(ro(niv,k))
    LD['ret20']=pr(ro(r,20,'sum')); LD['ret60']=pr(ro(r,60,'sum'))
    s=pd.Series(r); u=s.clip(lower=0).ewm(alpha=1/5).mean(); d=(-s.clip(upper=0)).ewm(alpha=1/5).mean(); LD['rsi5']=pr(u/(u+d)-.5)
    g=np.sign(r); c=np.zeros(n); 
    for i in range(n): c[i]=g[i]*(abs(c[i-1])+1) if i and g[i]==g[i-1] else g[i]
    LD['racha']=pr(c)
    hi,lo,rg=X.hi.astype(float),X.lo.astype(float),(X.hi-X.lo).astype(float); ra=rg/at
    SL['nr7']=pr(pd.Series(ra).rolling(7).rank(pct=True)); SL['dentro_de_anteayer']=pr((hi<=pr(hi))&(lo>=pr(lo))); SL['vol5_sobre_60']=pr(ro(ra*at/P[:,-1],5)/ro(ra*at/P[:,-1],60)); SL['eficiencia_ayer']=pr(np.abs(P[:,-1]-P[:,0])/rg); SL['eficiencia_5d']=ro(SL['eficiencia_ayer'],5); SL['bajo_maximo_250']=pr(ro(niv,250,'max')-niv)
    c16=P[:,t('1600')]; LD['gap']=z.noche+pr((P[:,-1]-c16)/at); op_=pr((P[:,-1]-lo)/rg)+z.noche*at/pr(rg); LD['apertura_en_rango_ayer']=op_-.5; SL['abre_dentro_ayer']=((op_>0)&(op_<1)).astype(float)
    hn,ln=z.hn.astype(float),z.ln.astype(float); SL['rango_noche']=(hn-ln)/at; SL['eficiencia_noche']=np.abs(z.op-P[:,0])/(hn-ln); LD['lugar_en_noche']=(z.op-ln)/(hn-ln)-.5
    LD['asia']=tramo(m,None,'0300'); LD['europa']=tramo(m,'0300','0830'); LD['previa_0830']=tramo(m,'0830','0930'); LD['noche_contra_ayer']=-z.noche*np.sign(pr(P[:,t('1600')]-P[:,t('0930')]))*np.sign(z.noche)
    LD['noche_sigue_ayer']=np.sign(z.noche)*(z.noche*pr(P[:,t('1600')]-P[:,t('0930')])>0); LD.pop('noche_contra_ayer')
    LD['ultima_hora_ayer']=pr((c16-P[:,t('1500')])/at); LD['tarde_ayer']=pr((c16-P[:,t('1330')])/at); LD['dia_rth_ayer']=pr((c16-P[:,t('0930')])/at)
    B=X.A[:,t('0930'):t('1600')]; H=B[...,1]; L=B[...,2]; hu=np.nanargmax(np.where(np.isfinite(H),H,-1e9),1)>=330; lu=np.nanargmin(np.where(np.isfinite(L),L,1e9),1)>=330; LD['extremo_tarde_ayer']=pr(lu*1.-hu*1.)
    x=np.diff(z.c,axis=1); a,b=x[:,:-1],x[:,1:]; SL['autocorr_5m_ayer']=pr(np.nanmean((a-np.nanmean(a,1)[:,None])*(b-np.nanmean(b,1)[:,None]),1)/np.nanstd(x,axis=1)**2); SL['autocorr_5m_5d']=ro(SL['autocorr_5m_ayer'],5)
    vn=np.nansum(X.A[:,:t('0930'),4],1).astype(float); SL['volumen_noche']=vn/pr(ro(vn,20)); vd=np.nansum(B[...,4],1).astype(float); SL['volumen_ayer']=pr(vd/pr(ro(vd,20))); SL['noche_sobre_dia_vol']=vn/pr(vd)
    for j in('ZN','6E','CL','GC','6J'):
        try: LD['noche_'+j]=pone(j,tramo(j,None,'0930'),ses)
        except Exception as e: print('sin',j,repr(e)[:80])
    o=[j for j in IDX if j!=m]; N={j:pone(j,tramo(j,None,'0930'),ses) for j in o}; LD['fuerza_noche_vs_otros']=z.noche-np.nanmean(np.stack([N[j] for j in o]),0); LD['acuerdo_noche4']=np.sign(z.noche)+sum(np.nan_to_num(np.sign(N[j])) for j in o)
    rr={j:pone(j,(lambda q:(q[:,-1]-q[:,0])/q[:,0])(PN(j).X.P.astype(float)),ses) for j in o}; LD['fuerza_20d_vs_otros']=pr(ro(r-np.nanmean(np.stack([rr[j] for j in o]),0),20,'sum')); SL['dispersion_ayer']=pr(np.nanstd(np.stack([r,*rr.values()]),0)); SL['dispersion_5d']=ro(SL['dispersion_ayer'],5)
    try: SL['vix_sobre_realizada']=cb(X,lambda v:v.vix_close)/pr(ro(r,20,'std')*1590); LD['vix_5d']=-cb(X,lambda v:v.vix_close.pct_change(5)); SL['vix_vs_media20']=cb(X,lambda v:v.vix_close/v.vix_close.rolling(20).mean())
    except Exception as e: print('vix',repr(e)[:90])
    f=pd.to_datetime(pd.Series(ses).astype(str)); wd=f.dt.weekday.to_numpy(); 
    for i,q in enumerate(('lunes','martes','miercoles','jueves','viernes')): SL[q]=(wd==i)*1.
    ym=(ses//100); k=pd.Series(ym).groupby(ym).cumcount().to_numpy(); q=pd.Series(ym).groupby(ym).cumcount(ascending=False).to_numpy(); SL['inicio_mes']=(k<3)*1.; SL['fin_mes']=(q<3)*1.   # calendario de sesiones, conocido de antemano
    dd=f.dt.day.to_numpy(); SL['semana_opex']=((dd-wd+4>=15)&(dd-wd+4<=21))*1.
    j=json.dumps(json.load(open('E:/EdgeLab-sistema/config/calendarios/fomc.json',encoding='utf-8'))); import re; F={int(a+b+c) for a,b,c in re.findall(r'(20\d\d)-?(\d\d)-?(\d\d)',j)}; SL['fomc']=np.isin(ses,list(F))*1.; SL['dia_tras_fomc']=pr(SL['fomc'])
    R=list(csv.DictReader(open('E:/EdgeLab-sistema/config/noticias/calendario_usd_tier1.csv',encoding='utf-8-sig'))); T={}
    for w in R: e=' '.join(w.values()); mm=re.search(r'(20\d\d)-(\d\d)-(\d\d)',e); T.setdefault('x',set()).add(int(''.join(mm.groups()))) if mm else 0
    SL['noticia_tier1']=np.where((ses>=min(T['x']))&(ses<=max(T['x'])),np.isin(ses,list(T['x']))*1.,np.nan)
    return {**{k:(np.asarray(v,float),1) for k,v in LD.items()},**{k:(np.asarray(v,float),0) for k,v in SL.items()}}
