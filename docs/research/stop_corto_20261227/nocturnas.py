"""Un solo micro comprado de noche si avisa alguna de las ocho reglas, con stop corto. Uso: nocturnas.py → NOCHE_STOP.csv, NOCHE_CUENTA.csv, OPS_NQ_025.csv. Sólo DESC.

K68: excluye — ni la sesión del empalme ni la siguiente a un hueco se operan."""
import importlib.util as iu
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "momentum_con_motivo_20261226"), str(DIR.parent / "segunda_pata_orb_20261227")]
import base as B  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

CHICO = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K"}; STOPS = (.10, .15, .20, .25, .30, .40, 9.0); FICHAS = json.loads((DIR.parent / "avisos_nocturnos_rep_holdout_20261227/FICHAS.json").read_text(encoding="utf-8"))


def mercado(s):
    M = S.cargar_con_pasado(s, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at + M.primera(M.O, -330, 9) + M.primera(M.O, 955, 9)) & (M.ses >= 20110101); i = np.flatnonzero(ok); assert all(a5_bloque(int(d)) == "DESC" for d in M.ses[i]); av = np.zeros(len(M.ses), int)
    for f in FICHAS.values(): o = F.operar(M, f); av += np.isin(M.ses, o[o.clase == "EVENTO"].fecha)
    X = [np.asarray(x, np.float64) for x in (M.O, M.H, M.L, M.C)]; e, z = -330 - B.M0, 955 - B.M0; ch = CHICO[s]; pv = costos.tick_value_usd(ch) / costos.tick_size(ch); c, ca = (costos.friccion_rt_puntos(ch, k) for k in ("base", "adverso")); px = M.S.c16.to_numpy(float)[ok]; hoy = px[np.isfinite(px)][-1]; L = []
    for d in STOPS:
        n = len(i); R = B._ejecutar(*X, i, np.full(n, e), np.full(n, z), np.ones(n), d * at[i], 9); p = R[:, 0]; g1 = (R[:, 1] - p) / p; malo = np.fmin.reduce(X[2][i][:, e:z], 1) / p - 1; salto = R[:, 3] < z; r2 = salto & (R[:, 3] + 61 < z - 60); e2 = np.where(r2, R[:, 3] + 60, e).astype(np.int64); Q = B._ejecutar(*X, i, e2, np.full(n, z), np.ones(n), d * at[i], 9); g2 = np.where(r2, (Q[:, 1] - Q[:, 0]) / Q[:, 0], 0.0)
        for re in (0, 1):
            k = 1 + re * r2; g = g1 + re * np.nan_to_num(g2); u = g * hoy * pv; L.append(pd.DataFrame(dict(mercado=s, stop=d, reentra=re, fecha=M.ses[i], avisos=av[i], riesgo=d * at[i] / p * hoy * pv, bruto=u, neto=u - k * c * pv, adverso=u - k * ca * pv, atr=(g * p - k * c * p / hoy) / at[i], malo=np.maximum(malo, -d * at[i] / p) * hoy * pv * k - k * c * pv, saltado=salto, g=g)))
    return pd.concat(L)


def t(x): return x.mean() / x.std(ddof=1) * len(x) ** .5


def main() -> None:
    with Pool(4) as p: T = pd.concat(p.map(mercado, CHICO, chunksize=1), ignore_index=True)
    g = np.random.default_rng(6); f = []; T[(T.mercado == "NQ") & (T.stop == .25) & (T.reentra == 0) & (T.avisos > 0)][["fecha", "g", "saltado"]].to_csv(DIR / "OPS_NQ_025.csv", index=False, lineterminator="\n")
    for (s, d, re), v in T.groupby(["mercado", "stop", "reentra"], sort=False):
        a = v.avisos.to_numpy() > 0; w, q = v[a], v[~a]; y = w.fecha // 10000; x = v.atr.to_numpy(); r = np.array([x[np.roll(a, int(k))].mean() for k in g.integers(40, len(x) - 40, 1000)]); f.append(dict(mercado=s, stop=d, reentra=re, noches=len(w), noches_mes=len(w) / v.fecha.floordiv(100).nunique(), riesgo_usd=w.riesgo.mean(), usd=w.neto.mean(), por_dolar=w.neto.mean() / w.riesgo.mean() if d < 9 else np.nan, atr=w.atr.mean(), t=t(w.atr), saltan=w.saltado.mean(), sin_aviso=q.atr.mean(), t_dif=(w.atr.mean() - q.atr.mean()) / (w.atr.var() / len(w) + q.atr.var() / len(q)) ** .5, p_fechas=(r >= w.atr.mean()).mean(), par=w.atr[y % 2 == 0].mean(), impar=w.atr[y % 2 == 1].mean(), antes_2018=w.atr[y < 2018].mean(), desde_2018=w.atr[y >= 2018].mean(), desde_2020=w.atr[y >= 2020].mean(), adverso=w.adverso.mean(), peor=w.neto.min(), desvio=w.neto.std()))
    K = pd.DataFrame(f); K.round(4).to_csv(DIR / "NOCHE_STOP.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 280); print(K.round(3).to_string())
    sp = iu.spec_from_file_location("cuenta_dos", DIR.parent / "segunda_pata_orb_20261227/medir.py"); C = iu.module_from_spec(sp); sp.loader.exec_module(C); d, _u = C.CU.dias(); d = d[d.index >= C.DESDE]; dias = d.index.to_numpy(); op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); h = []; n = len(dias); J = ((g.integers(0, n, (C.N, C.H // C.BL + 1))[:, :, None] + np.arange(C.BL)) % n).reshape(C.N, -1)[:, :C.H]
    for niv in (.092, .021):
        c0 = np.where(op, base[op].mean() * (1 - niv / media) + 2.0 * d.ops, 0.0); p0, l0 = base - c0, np.minimum((d.lo * d.usd).to_numpy() - c0, 0); x = C.correr(p0, l0, J)[:, 1]; h.append(dict(orb=niv, mercado="ORB sola", stop=np.nan, reentra=0, nivel="", usd_mes=0, neto12=x.mean(), pierde=(x < 0).mean()))
        for (s, st, re), v in T[(T.avisos > 0) & T.mercado.isin(["NQ", "ES", "RTY"]) & T.stop.between(.14, .41) & (T.reentra == 0)].groupby(["mercado", "stop", "reentra"], sort=False):
            hist = v.neto.mean(); w = v.set_index("fecha").reindex(dias); on = w.neto.notna().to_numpy(); cr = np.corrcoef(w.neto.fillna(0), base)[0, 1]
            for nom, fr in (("DESC", 1.0), ("mitad", .5), ("cuarto", .25), ("cero", 0.0)):
                k = np.where(on, hist * fr - w.neto[on].mean(), 0.0); x = C.correr(p0 + w.neto.fillna(0).to_numpy() + k, l0 + np.minimum(w.malo.fillna(0).to_numpy() + k, 0), J)[:, 1]; h.append(dict(orb=niv, mercado=s, stop=st, reentra=re, nivel=nom, usd_mes=hist * fr * on.mean() * 21, corr=cr, neto12=x.mean(), pierde=(x < 0).mean()))
    H = pd.DataFrame(h).round(3); H.to_csv(DIR / "NOCHE_CUENTA.csv", index=False, lineterminator="\n"); print(H[(H.orb == .092)].to_string())


if __name__ == "__main__": main()
