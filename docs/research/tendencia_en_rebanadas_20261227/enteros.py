"""Las seis de momentum con contratos enteros y chicos, sumadas a la cuenta de ORB_NQ. Uso: enteros.py MATRICES (carpeta que arma `momentum_con_motivo_20261226/base.py`) → ENTEROS.csv, ENTEROS_REGLAS.csv. Sólo DESC.

K68: ajusta — hereda las matrices sin escalones de contrato; la sesión de empalme y la siguiente no se operan."""
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "momentum_con_motivo_20261226")]
import segunda as V  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

SEIS = ("STOPS_FRESCOS", "ACUERDO_FRESCO", "NOCHE_ATRAPADA_FRESCA", "CIERRE_CONFIRMADO", "SQUEEZE_FRESCO", "IMAN_DE_STOPS"); CHICO = {"ES": "MES", "YM": "MYM", "RTY": "M2K", "HG": "MHG", "CL": "MCL"}; ORDEN = {"ES": 0, "YM": 1, "RTY": 2, "HG": 3, "CL": 4}


def una(x): n, s = x; T = V.V2[n][0](V.R.mk(s)); return T[T.clase == 1].assign(regla=n)


def elegir(T, tope=2):
    T = T.assign(ind=T.sym.isin(["ES", "YM", "RTY"]), o=T.sym.map(ORDEN)).sort_values(["fecha", "regla", "o"]); T = pd.concat([T[T.ind].drop_duplicates(["fecha", "regla"]), T[~T.ind]]); return T.sort_values(["fecha", "ent", "o", "regla"]).groupby("fecha").head(tope)


def linea(T, nom):
    d = T.groupby("fecha").usd.sum(); y = d.index // 10000; return dict(que=nom, ops=len(T), dias=len(d), usd_op=T.usd.mean(), usd_dia=d.mean(), t=d.mean() / d.std() * len(d) ** .5, par=d[y % 2 == 0].mean(), impar=d[y % 2 == 1].mean(), hasta_2017=d[y < 2018].mean(), de_2018_a_2024=d[(y >= 2018) & (y < 2025)].mean(), desde_2025=d[y >= 2025].mean(), sin_10=np.sort(d)[:-10].mean(), peor=d.min(), desvio=d.std())


def main() -> None:
    with Pool(4) as p: T = pd.concat(p.map(una, [(n, s) for n in SEIS for s in V.V2[n][1] if s in CHICO], chunksize=1), ignore_index=True)
    assert all(a5_bloque(int(x)) == "DESC" for x in T.fecha.unique()); L = []
    for s, q in T.groupby("sym"): pv = costos.tick_value_usd(CHICO[s]) / costos.tick_size(CHICO[s]); z = q.sort_values("fecha"); ref = np.median(z.pe.tail(5)); L.append(q.assign(usd=q.bruto * q.u / q.pe * ref * pv - costos.friccion_rt_usd(CHICO[s], "base"), riesgo=.5 * q.u / q.pe * ref * pv))
    T = pd.concat(L); print(T.groupby("sym").riesgo.agg(["median", "size"]).round(0).T.to_string()); W = elegir(T); f = [linea(W, "las seis, hasta dos por día"), linea(elegir(T, 1), "las seis, una por día")] + [linea(elegir(T[T.regla != n]), "sin " + n) for n in SEIS] + [linea(elegir(T[T.regla == n]), "sólo " + n) for n in SEIS if (T.regla == n).any()]; F = pd.DataFrame(f); F.round(2).to_csv(DIR / "ENTEROS_REGLAS.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 260); print(F.round(1).to_string())
    import importlib.util as iu; sys.path.insert(0, str(DIR.parent / "segunda_pata_orb_20261227")); sp = iu.spec_from_file_location("cuenta_dos", DIR.parent / "segunda_pata_orb_20261227/medir.py"); Q = iu.module_from_spec(sp); sp.loader.exec_module(Q)
    d, _u = Q.CU.dias(); d = d[d.index >= Q.DESDE]; dias = d.index.to_numpy(); op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); h = []; g = np.random.default_rng(5); n = len(dias); J = ((g.integers(0, n, (Q.N, Q.H // Q.BL + 1))[:, :, None] + np.arange(Q.BL)) % n).reshape(Q.N, -1)[:, :Q.H]
    for tope in (1, 2):
        w = elegir(T, tope); hist = w.groupby("fecha").usd.sum(); s, r = hist.reindex(dias), w.groupby("fecha").riesgo.sum().reindex(dias).fillna(0).to_numpy(); on = s.notna().to_numpy(); print(tope, "por día: días por mes", round(on.mean() * 21, 1), "relación con ORB", round(np.corrcoef(s.fillna(0), base)[0, 1], 2), "USD por día 2020+", round(s.mean(), 1), "historia", round(hist.mean(), 1))
        for niv in (.092, .021):
            c0 = np.where(op, base[op].mean() * (1 - niv / media) + 2.0 * d.ops, 0.0); p0, l0 = base - c0, np.minimum((d.lo * d.usd).to_numpy() - c0, 0); x = Q.correr(p0, l0, J)[:, 1]; h.append(dict(orb=niv, por_dia=0, nivel="ORB sola", usd_mes=0, neto12=x.mean(), pierde=(x < 0).mean()))
            for nom, fr in (("DESC", 1.0), ("mitad", .5), ("cuarto", .25), ("cero", 0.0)):
                v = np.where(on, s.fillna(0) - s.mean() + hist.mean() * fr, 0.0); x = Q.correr(p0 + v, l0 + np.where(on, np.minimum(v, -r), 0), J)[:, 1]; h.append(dict(orb=niv, por_dia=tope, nivel=nom, usd_mes=hist.mean() * fr * on.mean() * 21, neto12=x.mean(), pierde=(x < 0).mean()))
    B = pd.DataFrame(h).drop_duplicates().round(3); B.to_csv(DIR / "ENTEROS.csv", index=False, lineterminator="\n"); print(B.to_string())


if __name__ == "__main__": main()
