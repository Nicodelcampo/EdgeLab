"""Ocho descartes por costo, reconstruidos con sus umbrales originales y partidos por la volatilidad propia (percentil 0,70). Sólo DESC. Uso: PYTHONPATH=. python partir.py HG,ES,NQ,YM ; … RTY,GC,SI,CL ; … NG,6E,6B,ZN ; … leer (HG primero: el cobre se guarda)"""
import sys,glob,warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
from edgelab.calendario_fomc import anuncios
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K",GC="MGC",SI="SIL",CL="MCL"); IDX=["ES","NQ","YM","RTY"]; R={}; sg=lambda x,u:np.where(np.abs(np.nan_to_num(x))>u,np.sign(np.nan_to_num(x)),0.); FED=anuncios(); COBRE=None
def guarda(k,M,u,c,vol,s,a,b,stop=None):
    e=M.primera(M.O,a,5); x=M.primera(M.O,b,5); g=s*(x-e)/u
    if stop:
        h,l=M.rango(a,b); toca=np.where(s>0,l<=e-stop*u,h>=e+stop*u); g=np.where(toca,-stop,g)
    q=(s!=0)&np.isfinite(g)&np.isfinite(c/u)&vol["valida"]; R.setdefault(k,[]).append(pd.DataFrame(dict(m=M.sym,ses=M.ses[q],i=np.flatnonzero(q),g=g[q],c=(c/u)[q],alta=vol["activa"][q],lado=s[q]))); MASK[M.sym]=(vol["activa"]&vol["valida"],vol["valida"])
MASK={}
ME=sys.argv[1].split(","); TMP="/tmp/claude-0/-home-user-EdgeLab/c1d99ed7-90f8-5ca5-8a93-7e5ff1aefe21/scratchpad/ag/descartes_por_regimen/"
for m in [] if ME==["leer"] else ME:
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); c=costo_puntos(MIC.get(m,m),"base"); vol=Q.volatilidad_propia(M,.7); n=len(u); P=lambda t:M.primera(M.O,t,5); pv=M.previo; G=lambda k,s,a,b,st=None:guarda(k,M,u,c,vol,s,a,b,st)
    ini=P(-355); noche=(M.ultimo(569)-ini)/u; dia=(M.ultimo(955)-P(570))/u
    if m=="HG": pd.Series(noche,M.ses).to_pickle(TMP+"cobre.pk")
    COBRE=pd.read_pickle(TMP+"cobre.pk")
    V=np.nansum(M.V[:,:1380],1); V[V==0]=np.nan; rel=V/pd.Series(V).rolling(20,min_periods=10).mean().shift(1).to_numpy(); ret=(M.ultimo(955)-ini)/u
    G("volumen_extremo_contra",np.where(np.nan_to_num(pv(rel))>1.6,-sg(pv(ret),.3),0),571,955)
    if m in IDX:
        r=pv(dia); G("apertura_europea_tras_venta",np.where(Q._rango_previo(r,250)<=1/3,1.,0),90,210); G("_control_apertura_europea_otros",np.where(Q._rango_previo(r,250)>1/3,1.,0),90,210)
        G("cobre_noche_a_indices",sg(COBRE.reindex(M.ses).to_numpy(),.25),571,955); G("_control_cobre_al_reves_de_hora",sg(pv(COBRE.reindex(M.ses).to_numpy()),.25),571,955)
    if m in("ES","NQ","YM","GC","6E","ZN"):
        for h in (840,855):  # hora real del comunicado
            f=np.isin(M.ses,[k for k in FED if FED[k]==h]); mv=(M.ultimo(h+10)-P(h))/u; G("fed_sigue_10min",np.where(f,sg(mv,.1),0),h+11,955)
            if h==840: G("_control_fed_otros_dias",np.where(~np.isin(M.ses,list(FED)),sg(mv,.1),0),851,955)
    if m=="GC": G("oro_corto_a_fix_pm",-np.ones(n),420,600); G("_control_fix_3h_antes",-np.ones(n),240,420)
    if m in("GC","SI"): L=805 if m=="SI" else 810; G("metal_hacia_liquidacion",sg((M.ultimo(L-64)-pv(M.ultimo(L)))/u,.5),L-60,L); G("_control_liquidacion_2h_antes",sg((M.ultimo(L-184)-pv(M.ultimo(L)))/u,.5),L-180,L-120)
    if m=="NG":
        w=pd.to_datetime(M.ses.astype(str)).weekday.to_numpy(); mv=(M.ultimo(645)-P(630))/u; G("gas_inventario_sigue",np.where(w==3,sg(mv,.15),0),646,865,.5); G("_control_gas_otros_dias",np.where((w!=3),sg(mv,.15),0),646,865,.5)
    if m in("CL","HG","SI"):
        asia=(lambda h,l:(h-l)/u)(*M.rango(-360,180)); lon=(M.ultimo(480)-P(180))/u; G("relevo_londres",np.where(Q._rango_previo(asia,120)<=1/3,sg(lon,0),0),485,870)
    if m in("6E","6B"): a=(M.ultimo(180)-P(-355))/u; G("londres_revierte_asia",np.where(Q._rango_previo(np.abs(a),120)>=2/3,-sg(a,0),0),185,570)
    print(m,n,"sesiones; vol alta",round((vol["activa"]&vol["valida"]).sum()/vol["valida"].sum(),2),flush=True); del M
    pd.to_pickle((R,MASK),TMP+m+".pkl"); R={}; MASK={}
if ME!=["leer"]: sys.exit()
for f in sorted(glob.glob(TMP+"*.pkl")):
    r,k=pd.read_pickle(f); MASK.update(k); [R.setdefault(a,[]).extend(b) for a,b in r.items()]
rng=np.random.default_rng(1); F=[]; di=lambda d,z:(z*1.).groupby(d.ses).mean(); t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 else np.nan; T=[]
for k,L in R.items():
    d=pd.concat(L); d["y"]=d.g-d.c; T.append(d.assign(regla=k)); f=dict(regla=k)
    for nm,q in(("todo",d.alta|True),("alta",d.alta),("baja",~d.alta)): z=d[q]; x=di(z,z.y); f.update({nm+"_n":len(z),nm+"_bruto":z.g.mean(),nm+"_neto":z.y.mean(),nm+"_t":t(x)})
    a=d[d.alta]; x=di(a,a.y); f["alta_hasta19"]=a.y[a.ses<20200000].mean(); f["alta_desde20"]=a.y[a.ses>=20200000].mean(); f["alta_t20"]=t(x[x.index>=20200000]); f["sin10"]=x.sort_values().iloc[:-10].mean()
    o=[]
    for _ in range(1000):  # mismas rachas de volatilidad corridas en el tiempo
        s=0;c0=0; r=rng.random()
        for m,z in d.groupby("m"): b,va=MASK[m]; j=np.roll(b,int(60+r*(len(b)-120)))[z.i.to_numpy()]; s+=z.y.to_numpy()[j].sum(); c0+=j.sum()
        o.append(s/max(c0,1))
    f["p_rachas"]=(np.array(o)>=a.y.mean()).mean(); F.append(f)
F=pd.DataFrame(F).round(3); F.to_csv(__file__.replace("partir.py","PARTIR.csv"),index=False); pd.set_option("display.width",260,"display.max_columns",40); print(F.to_string(index=False)); pd.concat(T).to_pickle(TMP+"ops.pk")
