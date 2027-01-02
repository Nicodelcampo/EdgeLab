"""K68: excluye — `movimiento` saltea sesiones de empalme. Cuánto bruto (en rangos de la sesión) necesita una ruptura por mercado y ventana para servir al lado de ORB_NQ. No mira ninguna regla."""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import en_cuenta as Q, senales as S
V={"ES NQ YM RTY":["03:00-09:25","12:00-15:55"],"EMD":["09:30-15:55"],"NKD":["19:00-02:00","20:00-02:00","03:00-09:25"],"GC SI HG":["20:00-02:55","03:00-08:15","08:20-13:25"],"CL NG":["03:00-08:55","09:00-14:25"],"6E 6B":["03:00-10:55","08:20-14:55"],"6J":["19:00-02:55","20:00-02:55"],"ZN ZB":["08:20-14:55"]}
def uno(s):
    M=S.cargar_con_pasado(s,("DESC",)); w=S.ancho_sesion(M); r=[]
    c=pd.Series(M.ultimo(955),index=M.ses); ok=M.pedidas()&(M.ses>=20250101)&np.isfinite(w); hoy=c[M.pedidas()].dropna().iloc[-1]; q=Q.contrato(s); k=costos.tick_value_usd(q)/costos.tick_size(q); co=costos.friccion_rt_usd(q,"base"); atr=float(np.nanmedian((w/c)[ok])*hoy*k)
    for g,vs in V.items():
        if s not in g.split(): continue
        for v in vs:
            x=Q.movimiento(s,v); sd=x[0] if isinstance(x,tuple) else x
            for d in (5,10):
                e=Q.exigencia(d,sd*.85,co,"rupturas")["al_lado"]; r.append(dict(sym=s,ventana=v,dias=d,mov_usd=round(sd),rango_usd=round(atr),costo_usd=round(co,1),costo_rango=round(co/atr,3),bruto_usd=e and e["bruto_desc"],bruto_rango=e and round(e["bruto_desc"]/atr,3),sharpe=e and e["sharpe_desc"]))
    return r
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex: T=pd.DataFrame(sum(ex.map(uno,"NQ ES YM RTY EMD NKD GC SI HG CL NG 6E 6B 6J ZN ZB".split()),[]))
    T.to_csv(sys.argv[1],index=False); print(T.to_string())
