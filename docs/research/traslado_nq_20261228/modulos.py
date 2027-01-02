"""K68: excluye — descarta la operación cuya sesión de entrada o de salida es la de un empalme o la siguiente. Corre los módulos de FundedSync, Som y Franklin sin tocarles nada
sobre otro futuro, con su reloj propio y el precio llevado a la escala de NQ. Las operaciones quedan sólo en local; se publica el resumen.
Uso: modulos.py SALIDA MERCADO [MERCADO ...]. RECORRIDO: no recorre velas, sólo se las entrega a los módulos."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).resolve().parent; sys.path.insert(0, str(AQUI.parent / "combinaciones_intradia_20261227")); sys.path.insert(0, str(AQUI.parents[2]))
import operaciones as OP
from edgelab import costos
from edgelab.sdk import senales as S, traslado as T
from edgelab.sdk.en_cuenta import CHICO
MODULOS = "Z,R,V,T,O,N,C,F,A20,E,P,S,Q".split(",")

SIN = {(n, "NKD"): "exige una vela en cada minuto y el Nikkei no la tiene en horario de Nueva York" for n in ("Z", "T")}


def escala(M, nq):
    """Mediana del cociente de rangos medios en las sesiones que comparten: sólo cambia la unidad, no el orden ni el tamaño relativo de los días."""
    a = pd.Series(np.asarray(S.ancho_sesion(M), float), M.ses); j = pd.concat([nq, a], axis=1, join="inner").dropna(); return float((j.iloc[:, 0] / j.iloc[:, 1]).median())


def como_velas(M, k):
    """Las matrices de sesión por minuto otra vez como velas con hora UTC, a escala `k`."""
    i, j = np.nonzero(np.isfinite(M.C)); t = pd.to_datetime(M.ses.astype(str), format="%Y%m%d").to_numpy()[i] + (j + S.M0) * np.timedelta64(60, "s"); u = pd.DatetimeIndex(t).tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT").tz_convert("UTC"); ok = ~u.isna()
    return pd.DataFrame({n: X[i, j][ok] * (1.0 if n == "volume" else k) for n, X in dict(open=M.O, high=M.H, low=M.L, close=M.C, volume=M.V).items()}, index=u[ok].tz_localize(None))


def main():
    sale, syms = Path(sys.argv[1]), sys.argv[2:]; sale.mkdir(parents=True, exist_ok=True); N = S.cargar_con_pasado("NQ", ("DESC",)); nq = pd.Series(np.asarray(S.ancho_sesion(N), float), N.ses); del N; limpia = OP.limpiar
    for sym in syms:
        t0 = time.time(); M = T.reloj_propio(S.cargar_con_pasado(sym, ("DESC",))); k = escala(M, nq); at = pd.Series(np.asarray(S.ancho_sesion(M), float), M.ses); c = costos.friccion_rt_puntos(CHICO.get(sym, sym), "base"); OP.limpiar = lambda o, _: limpia(o, sym)
        def guarda(n, o):
            if (n, sym) in SIN: print(n, sym, "no aplica:", SIN[n, sym], flush=True); return
            if not len(o): raise ValueError(f"{n} no opera nunca en {sym}: algo del traslado lo apagó")
            o = o.assign(unidad=o.fecha.map(at)); o["b"] = o.bruto / k / o.unidad; o["R"] = o.b - c / o.unidad; o[np.isfinite(o.R)].to_pickle(sale / f"{n}_{sym}.pkl")
        D = como_velas(T.sin_hueco(M), k); del M; OP.velas = lambda _, desde: D[D.index >= pd.Timestamp(desde)]; guarda("FRANKLIN", OP.franklin(sym, "2006-01-01")); guarda("SOM", OP.som("2006-01-01"))
        for n, o in OP.modulos(MODULOS, "2010-01-01"): guarda(n, o)
        print(sym, f"escala {k:.3f}, {time.time() - t0:.0f} s", flush=True)


if __name__ == "__main__": main()
