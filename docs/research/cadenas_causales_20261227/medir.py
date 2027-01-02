"""K68: usa `senales.cargar_con_pasado` (excluye empalmes de contrato). Tabla por día y lado de cada mercado, y encima las cadenas, sus versiones de dos factores y las fechas corridas.
Uso: medir.py SERIES.csv.gz SALIDA.pkl"""
import sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E, fichas as F, senales as S

INDICES = ("NQ", "ES", "RTY", "YM"); PROPIO = dict(NQ="xlk", ES="spy", RTY="mdy", YM="dia"); CORTO = dict(NQ="qqq", ES="spy", RTY="iwm", YM="dia"); USD_PUNTO = dict(NQ=20, ES=50, RTY=50, YM=5)
VENTANAS = dict(dia=("09:31", "15:55"), tarde=("15:00", "15:55"))

def siempre(M, lado=1): n = len(M.ses); return dict(activa=np.ones(n, bool), valida=np.ones(n, bool), lado=np.full(n, float(lado)))
S.SENALES["_SIEMPRE"] = S.Senal(siempre, INDICES, S.M0, "auxiliar de este estudio", parametros=dict(lado=1))

def puesto(x, memoria=250): return pd.Series(x).rolling(memoria, min_periods=120).rank(pct=True).to_numpy()

def factores(M, X, atraso=0):
    """Un renglón por sesión; lo diario es de la víspera (`atraso` lo corre más días)."""
    s, v = M.sym, lambda c: S._de_la_vispera(M, (X[c] if isinstance(c, str) else c).dropna().shift(atraso)); a = S.ancho_sesion(M); p = M.previo
    ab, ci, c1530 = M.primera(M.O, 570, 5), M.ultimo(960), M.ultimo(930); vol = np.nansum(np.where(np.isfinite(M.V), M.V, 0), 1) * ci * USD_PUNTO[s]
    d = dict(obligado=v("obligado_" + s) / S.media_previa(vol, M.contigua, 20, 10), publico=v("publico_" + s), contado=v("contado_" + PROPIO[s]), contado5=v(X["contado_" + PROPIO[s]].fillna(0).rolling(5).sum()),
             proteccion=v("proteccion"), seguro=v("seguro"), seguro_cambio=v(X.seguro.dropna().diff()), abierto_vx=v(X.vx_abierto.dropna().pct_change(5)), corto=v("corto_" + CORTO[s]), corto_gigantes=v("corto_gigantes"), corto_palanca=v(X.corto_tqqq - X.corto_sqqq),
             ayer=p(ci - ab) / a, cierre_ayer=p(ci - c1530) / a, salto=(ab - p(ci)) / a, tendencia=p(ci) / S.media_previa(ci, M.contigua, 20, 15) - 1, tamano=v("tamano_" + s) / S.media_previa(vol, M.contigua, 20, 10), hoy=(M.ultimo(900) - ab) / a)
    return pd.DataFrame(d, index=M.ses)

def mercado(a):
    s, ruta = a; X = pd.read_csv(ruta, parse_dates=["fecha"], index_col=0); M = S.cargar_con_pasado(s, ("DESC",)); T = []
    for v, w in VENTANAS.items():
        for l in (1, -1):
            f = F.completar(dict(id=v, senal="_SIEMPRE", ventana=list(w), unidad="sesion20", mercados=[s], stop_atr=.4 if v == "dia" else None, parametros=dict(lado=l))); o = E.en_dolares(M, f, F.operar(M, f)); o = o[o.clase == "EVENTO"].set_index("fecha")
            T.append(pd.DataFrame({f"{v}_{'c' if l > 0 else 'v'}_{k}": (o[k] * (o.usd if k in ("bruto", "mae") else 1)) for k in ("bruto", "costo_usd", "mae") if k in o}))
    return s, pd.concat(T, axis=1), factores(M, X), factores(M, X, 1)

if __name__ == "__main__":
    with ProcessPoolExecutor(4) as ex: R = {s: (t, f, g) for s, t, f, g in ex.map(mercado, [(s, sys.argv[1]) for s in INDICES])}
    pd.to_pickle(R, sys.argv[2])
    for s, (t, f, g) in R.items(): print(s, t.shape, t.index.min(), t.index.max(), t.columns.tolist() if s == "NQ" else "", f.notna().loc[20190101:].mean().round(2).to_dict() if s == "NQ" else "")
