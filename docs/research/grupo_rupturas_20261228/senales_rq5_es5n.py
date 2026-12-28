"""K68: excluye — la sesión del empalme y la siguiente (`operaciones.limpiar`). RQ5 (NQ y ES) y ES5N (ES) de fábrica, sólo DESC; las señales salen del mismo código que dio sus números (`rq5_regimen.eventos`; ES5N, contrastada con `run_suite_estabilidad`).
RECORRIDO: las salidas son las de `variantes.camino`. Uso: senales_rq5_es5n.py CARPETA_LOCAL [paridad]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(Path(__file__).resolve().parents[1] / "combinaciones_intradia_20261227")]
from operaciones import limpiar, velas  # noqa: E402

from edgelab.research import rq5_regimen as Q  # noqa: E402
from edgelab.sdk import senales as S, variantes as V  # noqa: E402

D0, EJ = Q.DEF_FABRICA, Q.EJ_FABRICA; COLCHON = 130          # sesiones previas de cada tramo: 90 de historia de la banda y 20 de rango, con margen


def _tramo(a):
    s, desde, hasta = a; m = velas(s, f"{desde - 1}-05-01"); m = m[m.index < pd.Timestamp(f"{hasta + 1}-01-02")]; i = m.index if m.index.tz is None else m.index.tz_convert("UTC").tz_localize(None); ny = i.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); t = np.asarray((i - pd.Timestamp(0)) // pd.Timedelta("1s"), np.int64)
    c = dict(o=m.open.to_numpy(), h=m.high.to_numpy(), l=m.low.to_numpy(), c=m.close.to_numpy(), ses=ny.strftime("%Y%m%d").astype(int).to_numpy(), t=t); q = (ny.hour * 60 + ny.minute).to_numpy(); q = (q >= 570) & (q < 960); c = {k: v[q] for k, v in c.items()}; E = Q.eventos(c); E = E[E[D0]]; k = E.k.to_numpy(int); f = c["ses"][k]; x = pd.DataFrame(dict(fecha=f, m=ny[q].hour.to_numpy()[k] * 60 + ny[q].minute.to_numpy()[k] + 1, lado=E.lado.to_numpy(), stop=E[f"stop_{EJ}"].to_numpy(), obj=E[f"obj_{EJ}"].to_numpy(), riesgo=E.rg.to_numpy()))
    return x[(x.fecha // 10000 >= desde) & (x.fecha // 10000 <= hasta)]


def rq5(s):
    with ProcessPoolExecutor(4) as ex: x = pd.concat(ex.map(_tramo, [(s, a, min(a + 2, 2026)) for a in range(2006, 2027, 3)]), ignore_index=True)
    assert x.fecha.is_unique; return x


def es5n(M):
    """10:00: movimiento desde la apertura de al menos 0,12 rangos, con el RSI de 10 cierres previos entre 40 y 60; stop 0,45 rangos."""
    ab, cl = M.primera(M.O, 570, 5), M.ultimo(960); h, l = M.rango(570, 960); ok = np.isfinite(ab) & np.isfinite(cl) & np.isfinite(h); r = np.flatnonzero(ok); a20, F, pc, g, p, rsi = [], [], None, None, None, 50.0
    c10 = M.C[:, 599 - S.M0]
    for i in r:
        a = np.mean(a20[-20:]) if len(a20) >= 4 else np.nan; d = c10[i] - ab[i]
        if pc is not None and np.isfinite(a) and np.isfinite(d) and 40 <= rsi <= 60 and abs(d) >= .12 * a: z = np.sign(d); F.append((M.ses[i], 600, int(z), c10[i] - z * .45 * a, np.nan, .45 * a))
        tr = max(h[i] - l[i], abs(h[i] - pc), abs(l[i] - pc)) if pc is not None else h[i] - l[i]; a20.append(tr)
        if pc is not None: u = cl[i] - pc; up, dn = max(u, 0), max(-u, 0); g, p = (up, dn) if g is None else (.9 * g + .1 * up, .9 * p + .1 * dn); rsi = 100 * g / (g + p) if g + p > 1e-12 else 50.0
        pc = cl[i]
    return pd.DataFrame(F, columns=["fecha", "m", "lado", "stop", "obj", "riesgo"])


def resolver(M, x):
    """Entra en la apertura del minuto siguiente; stop y objetivo son precios fijos; si caben los dos en una vela, el stop; si no, último precio antes de las 16:00."""
    fila = pd.Series(np.arange(len(M.ses)), index=M.ses); x = x[x.fecha.isin(M.ses[M.pedidas()])].reset_index(drop=True); i = fila[x.fecha].to_numpy(); C = V.ultimo_conocido(M); fin = 960 - S.M0; F = []
    for n, (r, w) in enumerate(zip(i, x.itertuples())):
        a0 = w.m - S.M0; e = M.O[r, a0]; l = float(w.lado)
        if not np.isfinite(e): continue
        st, ob = l * (e - w.stop), l * (w.obj - e) if np.isfinite(w.obj) else 0.0
        if st <= 0 or (np.isfinite(w.obj) and ob <= 0): continue
        q = V.camino(M.H, M.L, M.O, r, a0, fin, l, e, 1.0, st, ob, np.inf); sale = fin
        if np.isfinite(q): z = (M.L[r, a0:fin] <= e - st + 1e-9) if l > 0 else (M.H[r, a0:fin] >= e + st - 1e-9); o = ((M.H[r, a0:fin] > e + ob + .25) if l > 0 else (M.L[r, a0:fin] < e - ob - .25)) if ob else np.zeros(fin - a0, bool); sale = a0 + int(np.argmax(z | o))
        else: q = l * (C[r, fin - 1] - e)
        F.append((w.fecha, w.m, sale + S.M0, w.lado, e, q, st))
    d = pd.DataFrame(F, columns=["fecha", "m", "y", "lado", "precio", "bruto", "riesgo"]); t = pd.to_datetime(d.fecha.astype(str)); return pd.DataFrame(dict(t_in=t + pd.to_timedelta(d.m, "m"), t_out=t + pd.to_timedelta(d.y, "m"), lado=d.lado, precio=d.precio, bruto=d.bruto, mae=np.nan, riesgo=d.riesgo))


def paridad(M, o):
    import run_suite_estabilidad_20261125 as R
    R._aplicar_veto_df = lambda d, *a: d; m = velas("ES", "2016-01-01"); m = m[m.index < pd.Timestamp("2020-01-01")].reset_index(); m.columns = ["datetime", *m.columns[1:]]; v = R._generar_es5n_es(m, None); v = v[(v.a5 == "DESC") & (v.fecha_int >= 20160701)]; a = v.set_index("fecha_int"); b = o.assign(f=o.fecha).set_index("f"); b = b[(b.index >= 20160701) & (b.index < 20200101)]
    j = a.join(b, how="inner"); print("ES5N original", len(a), "nueva (sin empalmes)", len(b), "comunes", len(j), "mismo lado", (j.side == j.lado).mean(), "resultado igual a 1 punto", (abs(j.pnl_pts - j.bruto) <= 1).mean().round(3), "medias", j.pnl_pts.mean().round(3), j.bruto.mean().round(3))


if __name__ == "__main__":
    D = Path(sys.argv[1])
    for s in ("NQ", "ES"):
        M = S.cargar_con_pasado(s, ("DESC",)); x = limpiar(resolver(M, rq5(s)), s); x.to_pickle(D / f"RQ5_{s}.pkl"); print("RQ5", s, len(x), x.fecha.min(), x.fecha.max(), flush=True)
    y = limpiar(resolver(M, es5n(M)), "ES"); y.to_pickle(D / "ES5N_ES.pkl"); print("ES5N", len(y))
    if len(sys.argv) > 2: paridad(M, y)
