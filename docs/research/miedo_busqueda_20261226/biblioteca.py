"""Todas las señales de la biblioteca en índices, partidas por VIX de la víspera (22), en cuatro ventanas del día. Un resultado por día (promedio de los índices). Uso: PYTHONPATH=. python biblioteca.py"""
import warnings; warnings.filterwarnings("ignore")
import numpy as np,pandas as pd
from edgelab.sdk import senales as Q
from edgelab.sdk.fichas import costo_puntos
MIC=dict(NQ="MNQ",ES="MES",YM="MYM",RTY="M2K"); W=((571,955),(571,720),(720,955),(840,955)); vx=Q._cboe()["vix_close"].dropna(); A={}; V={}; mal=set(); MM={}
for m in MIC:
    M=Q.cargar(m); u=np.asarray(Q.ancho_sesion(M),float); c=costo_puntos(MIC[m],"base")/u; v=Q._de_la_vispera(M,vx); V.update(zip(M.ses,v))
    for n,s in Q.SENALES.items():
        if m not in s.mercados: continue
        try: d=s.funcion(M,**(s.parametros or {}))
        except Exception as e: mal.add((n,repr(e)[:60])); continue
        la=np.nan_to_num(np.asarray(d["lado"],float)*np.asarray(d["activa"])*np.asarray(d["valida"]))
        for a,b in W:
            if s.minuto_conocida()>a: continue
            g=la*(M.primera(M.O,b,5)-M.primera(M.O,a,5))/u-c; q=(la!=0)&np.isfinite(g); A.setdefault((n,a,b),[]).append(pd.Series(g[q],M.ses[q]))
v=pd.Series(V); t=lambda x:x.mean()/x.std()*len(x)**.5 if len(x)>9 and x.std()>0 else np.nan; F=[]
for k,L in A.items():
    d=pd.concat(L,axis=1).mean(axis=1); h=v.reindex(d.index)>22; a,b=d[h],d[~h]; z=(a.mean()-b.mean())/(a.var()/max(len(a),1)+b.var()/max(len(b),1))**.5 if min(len(a),len(b))>19 else np.nan; j=a.index>=20200000; F.append((*k,len(a),a.mean(),t(a),len(b),b.mean(),t(b),z,a[~j].mean(),a[j].mean()))
F=pd.DataFrame(F,columns="senal entra sale dias_miedo neto_miedo t_miedo dias_calma neto_calma t_calma t_dif miedo_antes20 miedo_desde20".split()); pd.set_option("display.width",220); print("señales",F.senal.nunique(),"filas",len(F),"sin correr",mal); q=F[F.dias_miedo>=60]; print("t de la diferencia: desvío",q.t_dif.std().round(2),"media",q.t_dif.mean().round(2)); print(q.sort_values("t_miedo",ascending=False).head(22).round(3).to_string(index=False)); print(F[F.dias_calma>=100].sort_values("t_calma",ascending=False).head(12).round(3).to_string(index=False))
