"""Ejecución real del ORB_NQ con contexto: cada operación DESC con ticks se rehace contra las puntas (compra al ask, vende al bid) con demora, y se compara con el precio de vela.
Uso: ticks_orb.py → OPS_TICKS.csv | ticks_orb.py parecidas → PARECIDAS.csv: todo cierre de 5 minutos que rompe el rango de 15, 30, 60, 90 o 120 minutos, hasta 6 veces por rango; sólo mide la ejecución.
     ticks_orb.py micro <carpeta> → OPS_TICKS_MNQ.csv: lo mismo contra las puntas del MNQ (archivos `<MM-AA>.parquet` del conjunto privado `edgelab-ticks-nt8-canonical`).
     ticks_orb.py resumen → EJECUCION.csv, lo único que se publica.

K68: excluye — `edgelab.sdk.ticks` saca la sesión del cambio de contrato y la siguiente; la regla, además, las que siguen a un hueco."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, ticks as T  # noqa: E402
from edgelab.sdk.senales import cargar_con_pasado  # noqa: E402

DEMORAS = (0.0, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0, 15.0, 60.0); TICK = 0.25; PRIV = ROOT / "data/ticks_crudos"      # salen de ticks privados: por operación no van al repo


def operaciones() -> pd.DataFrame:
    """Operaciones de la regla con minuto y precio de cada punta, sólo DESC. NADA = la misma ruptura sin contexto: suma muestra de ejecución, no de ganancia."""
    f = json.loads((DIR.parent / "orb_contexto_nq_holdout_20261226/FICHA.json").read_text(encoding="utf-8")) | dict(contrato="micro"); M = cargar_con_pasado("NQ", ("DESC",)); return F.operar(M, f, detalle=True)


def llenar(X: dict, t: int, g: int) -> tuple[float, float, float]:
    """Orden a mercado que llega en `t`: punta vigente, primer negocio agresor del mismo lado y promedio de los 10 contratos siguientes de ese lado (ticks)."""
    i = np.searchsorted(X["t"], t, side="right") - 1; q = X["a"] if g > 0 else X["b"]
    while i >= 0 and not np.isfinite(q[i]): i -= 1
    k = np.searchsorted(X["t"], t, side="left"); s = slice(k, k + 3000); m = X["g"][s] == g; p, v = X["p"][s][m], X["v"][s][m]
    if not len(p): return q[i], np.nan, np.nan
    w = np.minimum(v, np.maximum(0, 10 - (np.cumsum(v) - v))); return q[i], float(p[0]), float((p * w).sum() / w.sum())


def leer_micro(carpeta: Path):
    """Sesiones DESC del MNQ entre 09:25 y 16:05, con el contrato del catálogo del NQ. Mira la hora en los metadatos: los grupos de otras sesiones no se abren."""
    import pyarrow.parquet as pq
    abierto: dict = {}
    for r in T.sesiones("NQ", ("DESC",)).query("usable").itertuples():
        c = str(r.contract).split()[-1]; ruta = carpeta / f"{c}.parquet"
        if not ruta.exists(): continue
        if c not in abierto: f = pq.ParquetFile(ruta); abierto = {c: (f, [f.metadata.row_group(k).column(0).statistics for k in range(f.num_row_groups)])}
        f, st = abierto[c]; s = str(r.ses); b = pd.Timestamp(f"{s[:4]}-{s[4:6]}-{s[6:]}", tz="America/New_York").value; ini, fin = b + int(565 * 60e9), b + int(965 * 60e9); gs = [k for k, x in enumerate(st) if x.min <= fin and x.max >= ini]
        if not gs: continue
        d = f.read_row_groups(gs, columns=["ts_utc_ns", "price_ticks", "bid_ticks", "ask_ticks", "volume", "aggressor", "contract"]).to_pandas(); d = d[(d.ts_utc_ns >= ini) & (d.ts_utc_ns <= fin)]
        if len(d) < 50_000: continue
        d["aggressor"] = d.aggressor.map({"buy": 1, "sell": -1}).fillna(0).astype(int); X, n = T.limpiar(d.assign(outside_regular=False), str(d.contract.iloc[0])); yield int(r.ses), X, n


def parecidas() -> None:
    from edgelab.sdk import disparadores as DI
    M = cargar_con_pasado("NQ", ("DESC",)); q = (M.ses >= 20250801) & (M.bloque == "DESC"); i0 = M.col(570); w = M.col(955); s = DI.Sesion(M.O[q][:, :w], M.H[q][:, :w], M.L[q][:, :w], M.C[q][:, :w], M.V[q][:, :w], i0, np.ones(int(q.sum())))
    D, S = DI.ruptura_rango(s, rangos=(15, 30, 60, 90, 120), veces=6); S = np.where((S != 0) & (S != np.roll(S, 5, 1)), S, 0); S[:, :i0 + 15] = 0; ses = M.ses[q]; por = {int(x): i for i, x in enumerate(ses)}; O = M.O[q]; filas = []      # S: primer par de cierres del otro lado del VWAP
    for d, X, _ in T.leer("NQ", ("DESC",)):
        if d not in por: continue
        t = str(d); base = pd.Timestamp(f"{t[:4]}-{t[4:6]}-{t[6:]}", tz="America/New_York").value
        for que, Y in (("ruptura", D), ("salida_vwap", S)):
            for j in np.flatnonzero(Y[por[d]]):
                m = j + 1 - i0 + 570; pv = O[por[d], j + 1] if j + 1 < w else np.nan
                k = np.searchsorted(X["t"], int(base + m * 60e9))
                if not np.isfinite(pv) or abs(X["p"][k] * TICK - pv) > 1e-6: continue      # la vela tiene que ser del mismo contrato (16-mar-2026 no lo es)
                g = int(Y[por[d], j]); filas.append(dict(fecha=d, que=que, m=m, lado=g) | {f"d_{x}": g * (llenar(X, int(base + (m * 60 + x) * 1e9), g)[0] - pv / TICK) for x in DEMORAS})
    Z = pd.DataFrame(filas); Z.to_csv(PRIV / "PARECIDAS.csv", index=False, lineterminator="\n"); print(len(Z), Z.que.value_counts().to_dict())


def resumen() -> None:
    f = []; ee = lambda x, g: float(((x.groupby(g).sum() - x.mean() * x.groupby(g).size()) ** 2).sum() ** .5 / len(x))
    for con, ar in (("NQ", "OPS_TICKS.csv"), ("MNQ", "OPS_TICKS_MNQ.csv")):
        z = pd.read_csv(PRIV / ar)
        for que, q in (("todas", z), ("con contexto", z[z.clase == "EVENTO"])):
            for d in DEMORAS:
                x = q[f"ent_{d}"] + q[f"sal_{d}"]; f.append(dict(contrato=con, muestra=que, operaciones=len(q), demora_s=d, entrada=q[f"ent_{d}"].mean(), salida=q[f"sal_{d}"].mean(), ida_y_vuelta=x.mean(), error=ee(x, q.fecha), mediana=x.median(), cambio_R=(q[f"R_{d}"] - q.bruto).mean()))
    p = pd.read_csv(PRIV / "PARECIDAS.csv")
    for que, q in p.groupby("que"):
        for d in DEMORAS: f.append(dict(contrato="NQ", muestra=f"parecidas: {que}", operaciones=len(q), demora_s=d, ida_y_vuelta=q[f"d_{d}"].mean(), error=ee(q[f"d_{d}"], q.fecha), mediana=q[f"d_{d}"].median()))
    pd.DataFrame(f).round(4).to_csv(DIR / "EJECUCION.csv", index=False, lineterminator="\n")


def main(lector=None, salida: str = "OPS_TICKS.csv") -> None:
    o = operaciones(); o = o[o.fecha >= 20250801]; por = dict(list(o.groupby("fecha"))); filas = []; dias = 0
    for ses, X, _ in lector or T.leer("NQ", ("DESC",)):
        if ses not in por: continue
        dias += 1; s = str(ses); base = pd.Timestamp(f"{s[:4]}-{s[4:6]}-{s[6:]}", tz="America/New_York").value; seg = lambda m, d=0.0: int(base + (m * 60 + d) * 1e9)
        for r in por[ses].itertuples():
            g = int(r.lado); a = np.searchsorted(X["t"], seg(r.m_ent)); b = np.searchsorted(X["t"], seg(r.m_sal))
            y = dict(fecha=ses, clase=r.clase, lado=g, m_ent=r.m_ent, m_sal=r.m_sal, stop=r.stop, riesgo=r.riesgo_pts, bruto=r.bruto, costo=r.costo, p_ent=r.p_ent, p_sal=r.p_sal, abre_tick=X["p"][a] * TICK, espera_ms=(X["t"][a] - seg(r.m_ent)) / 1e6, spread_ent=X["a"][a] - X["b"][a])
            for d in DEMORAS:
                e, e2, e10 = llenar(X, seg(r.m_ent, d), g); sp = e * TICK - g * r.riesgo_pts; i0 = np.searchsorted(X["t"], seg(r.m_ent, d), side="right"); i1 = np.searchsorted(X["t"], seg(r.m_sal + 1 if r.stop else r.m_sal))
                toca = np.flatnonzero(g * (X["p"][i0:i1] * TICK - sp) <= 0); hit = len(toca) > 0; t = X["t"][i0 + toca[0]] + int(d * 1e9) if hit else seg(r.m_sal, d); x, x2, x10 = llenar(X, t, -g)
                y |= {f"ent_{d}": g * (e - r.p_ent / TICK), f"entneg_{d}": g * (e2 - r.p_ent / TICK), f"ent10_{d}": g * (e10 - r.p_ent / TICK), f"sal_{d}": -g * (x - r.p_sal / TICK), f"salneg_{d}": -g * (x2 - r.p_sal / TICK), f"sal10_{d}": -g * (x10 - r.p_sal / TICK), f"R_{d}": g * (x - e) * TICK / r.riesgo_pts, f"toca_{d}": hit}
            filas.append(y)
    Z = pd.DataFrame(filas).round(5); Z.to_csv(PRIV / salida, index=False, lineterminator="\n"); print(dias, len(Z), Z.clase.value_counts().to_dict())


if __name__ == "__main__": resumen() if sys.argv[1:] == ["resumen"] else parecidas() if sys.argv[1:] == ["parecidas"] else main(leer_micro(Path(sys.argv[2])), "OPS_TICKS_MNQ.csv") if sys.argv[1:2] == ["micro"] else main()
