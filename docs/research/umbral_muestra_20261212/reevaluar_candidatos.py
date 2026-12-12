import json, math, sys
from statistics import NormalDist
N=NormalDist(); zq=lambda q: N.inv_cdf(1-q)
REP_POR_DESC=2/7  # A5: 7 meses DESC y 2 REP por año
def pot(t,n_desc,rep=True,fw=0,q=0.10,recorte=1.0):
    m=(n_desc*REP_POR_DESC if rep else 0)+fw
    if m<=0 or t is None: return None
    te=t*recorte*math.sqrt(m/n_desc)
    return round(N.cdf(te-zq(q)),2)
C=[
 # id, nombre, t neto DESC, meses DESC, REP limpia, bruto/costo, hermanos sin probar, nota
 ("IBS_CLASE","IBS<0,10 canasta ES/YM/RTY/EMD (lote 6)",3.07,129,True,"5,3–13,6 (pasa)","DAX (IBS__DAX en T1); NQ bajo la regla nueva","ES/YM tienen REP leída por la regla hermana X1D (F-IBS-DIA-COMPLETO-B): declarar el linaje o confirmar sólo con RTY/EMD + forward"),
 ("IBS_ES","IBS ES",4.01,129,False,"7,7 (pasa)","—","REP con linaje X1D: sólo forward"),
 ("IBS_EMD","IBS EMD",2.08,129,True,"5,9 (pasa)","—",""),
 ("IBS_RTY","IBS RTY",1.90,129,True,"13,6 (pasa)","—",""),
 ("IBS_YM","IBS YM",1.60,129,False,"5,3 (pasa)","—","REP con linaje X1D: sólo forward"),
 ("GOTOBI","Gotobi USDJPY 03:00 JST (F15)",2.73,96,True,"2,3 a px 115; 1,7 a px 135; ≈1,8 a px 150 (no pasa hoy)","EURJPY, GBPJPY, AUDJPY (tablas en Kaggle); CHFJPY tiene costo alto","meses DESC estimados de 468 ops a ~34/año; el bruto en % es fijo y el costo crece con el precio"),
 ("DONCH_GC","Donchian oro con acierto (F-ATH-DONCHIAN-ORO-ACIERTO-REV)",1.88,129,False,"sin bruto separado en el factor","ninguno: SI/HG/CL y 23 futuros más ya medidos sin efecto (F-DONCH-SOLO-ORO)","REP ya leída (+0,146 R, p 0,07): LECTURA-A1 la mandó a forward"),
 ("RACHA_GC","Reversión de racha en oro K10 (lote 6)",0.78,129,True,"pasa (+0,161 R neto)","SI, HG en la misma familia del lote 6","t 0,78: aun con la regla nueva no hay potencia"),
 ("EXTR_GC","Extremo 10 con tendencia en oro K10 (lote 6)",0.77,129,True,"pasa (+0,158 R neto)","—","ídem"),
 ("SHOCK_MET","Reversión tras shock en metales y CL (lote 6)",-2.45,129,True,"pierde en neto","—","muerta en DESC"),
 ("CME_HUECO","Hueco de CME en cripto (CME_HUECO_K3__MAYORES)",-0.67,60,True,"bruto −0,69 %/evento","—","muerta en DESC: no se abre REP"),
 ("CFC3","Carry de funding en perpetuos (CFC3)",None,None,False,"—","—","NO_REPETIR: Sharpe 1,24 en DESC se cayó en REP"),
 ("CRIPTO_COMBO","CRIPTO_COMBO perpetuos (papel)",None,None,False,"pasa a 25 pb; con 40 pb Sharpe 1,0","—","ya confirmado en HOLDOUT A5 (Sharpe 1,47): no necesita confirmación nueva, sigue forward"),
 ("CARRIL2","Carril 2 (papel)",None,None,False,"pasa en micros; el swap de CFD come la mitad","ZN/ZF: bruto Sharpe 0,68 (t 3,36) pero neto 0,13 con 3 pb: no pasa","ya confirmado en HOLDOUT A5; FX, materias primas, índices extranjeros y ETFs sectoriales ya descartados"),
 ("PRE_FOMC_X","Pre-FOMC fuera de índices (8 futuros)",1.59,130,True,"neto +6,0 pb/fecha; bruto sin separar","la versión de índices ya está en papel","NO_CONCLUYENTE en DESC; sin REP abierta"),
 ("GAUSS_V137","Gaussian H4 V137 (externas)",None,None,False,"1,4 (+0,118 bruto, +0,032 neto): no pasa","—","REP sin potencia; muere en la puerta de costo"),
 ("LETF_CIERRE","Última media hora de ES/NQ (FF1 LETF)",None,None,False,"0,7–1,0 (3–4 pb bruto vs 4,2 pb de costo): no pasa","—","mecanismo real, sin edge neto"),
]
out=[]
for cid,nom,t,n,rep_limpia,costo,herm,nota in C:
    r=dict(id=cid,nombre=nom,t_desc=t,meses_desc=n,rep_limpia=rep_limpia,bruto_vs_costo=costo,hermanos=herm,nota=nota)
    if t is not None and t>0:
        r["pot_E0_q010"]=pot(t,n,rep=rep_limpia,q=0.10)
        r["pot_F24_q008"]=pot(t,n,rep=rep_limpia,fw=24,q=0.08)
        r["pot_F24_q008_recorte50"]=pot(t,n,rep=rep_limpia,fw=24,q=0.08,recorte=0.5)
    out.append(r)
json.dump(out,open(sys.argv[1],"w"),ensure_ascii=False,indent=1)
for r in out: print(r["id"],r.get("pot_E0_q010"),r.get("pot_F24_q008"),r.get("pot_F24_q008_recorte50"))
