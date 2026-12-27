"""«Paraguas»: un solo contrato chico de índice, comprado de 18:30 a 15:55 si avisa cualquiera de las reglas del catálogo que compran índices de noche. Uso: paraguas.py → PARAGUAS.csv, PARAGUAS_CUENTA.csv. Sólo DESC.

K68: excluye — `fichas.operar` no opera la sesión de empalme ni la siguiente a un hueco; acá tampoco."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "segunda_pata_orb_20261227")]
import importlib.util as iu  # noqa: E402

sp = iu.spec_from_file_location("cuenta_dos", DIR.parent / "segunda_pata_orb_20261227/medir.py"); Q = iu.module_from_spec(sp); sp.loader.exec_module(Q)
from edgelab import costos  # noqa: E402
from edgelab.sdk import estrategias as E, fichas as F, senales as S  # noqa: E402

REGLAS = ("IBS_SESION", "PANICO", "SKEW25", "PCR30", "PRIMA_QQQ", "TESTIMONIO", "PRE_FOMC", "C2VZ"); CHICO = {"ES": "MES", "YM": "MYM", "RTY": "M2K"}


def t(x): return x.mean() / x.std(ddof=1) * len(x) ** .5


def main() -> None:
    C = E.catalogo(); d, _u = Q.CU.dias(); d = d[d.index >= Q.DESDE]; dias = d.index.to_numpy(); op = d.R.notna().to_numpy(); media = d.R.mean(); d = d.fillna(0.0); base = (d.R * d.usd).to_numpy(); c0 = np.where(op, base[op].mean() * (1 - .092 / media) + 2.0 * d.ops, 0.0); p0, l0 = base - c0, (d.lo * d.usd).to_numpy() - c0
    g = np.random.default_rng(5); n = len(dias); J = ((g.integers(0, n, (Q.N, Q.H // Q.BL + 1))[:, :, None] + np.arange(Q.BL)) % n).reshape(Q.N, -1)[:, :Q.H]; b = Q.correr(p0, l0, J)[:, 1]; f, h = [], [dict(contrato="", regla="ORB sola", nivel="", usd_dia=np.nan, usd_mes=0, neto12=b.mean(), pierde=(b < 0).mean())]
    for m, ch in CHICO.items():
        M = S.cargar_con_pasado(m, ("DESC",)); at = np.asarray(S.ancho_sesion(M), float); a = M.primera(M.O, -330, 9); z = M.primera(M.O, 955, 9); lo = np.nanmin(M.L[:, 30:955 - S.M0], 1); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at + a + z); pv = costos.tick_value_usd(ch) / costos.tick_size(ch); px = a[ok][-1]; co = costos.friccion_rt_usd(ch, "base")
        X = pd.DataFrame(dict(usd=(z - a) / a * px * pv - co, mal=(lo - a) / a * px * pv - co, atr=(z - a) / at - co / pv / px * a / at), index=M.ses)[ok]; V = pd.DataFrame({k: X.index.isin((lambda o: o[o.clase == "EVENTO"].fecha)(F.operar(M, C[k]["ficha"]))) for k in REGLAS}, index=X.index); del M
        for nom, q in {"paraguas": V.any(axis=1), "dos o más": V.sum(axis=1) >= 2, "sin avisos": ~V.any(axis=1), "todos los días": V.any(axis=1) | True}.items():
            for desde in (20110101, 20200101):
                w = X[q & (X.index >= desde)]; y = w.index // 10000; todo = X[X.index >= desde]; v = todo.atr.to_numpy(); s = q[X.index >= desde].to_numpy(); r = np.array([v[np.roll(s, int(k))].mean() for k in g.integers(40, len(v) - 40, 1000)]); f.append(dict(contrato=ch, regla=nom, desde=desde, dias=len(w), dias_mes=len(w) / len(todo) * 21, neto_atr=w.atr.mean(), t=t(w.atr), p_fechas=float((r >= w.atr.mean()).mean()), usd_dia=w.usd.mean(), desvio=w.usd.std(), peor=w.usd.min(), peor_momento=w.mal.min(), par=w.usd[y % 2 == 0].mean(), impar=w.usd[y % 2 == 1].mean()))
            w = X[q].reindex(dias); on = w.usd.notna().to_numpy(); hist = X[q & (X.index >= 20110101)].usd.mean(); cr = np.corrcoef(np.where(on, w.usd.fillna(0), 0), base)[0, 1]
            for niv, fr in (("DESC", 1.0), ("mitad", .5), ("cuarto", .25), ("cero", 0.0)):
                s = np.where(on, hist * fr - w.usd[on].mean(), 0.0); x = Q.correr(p0 + w.usd.fillna(0).to_numpy() + s, np.minimum(l0, 0) + np.minimum(w.mal.fillna(0).to_numpy() + s, 0), J)[:, 1]; h.append(dict(contrato=ch, regla=nom, nivel=niv, usd_dia=hist * fr, usd_mes=hist * fr * on.mean() * 21, corr_orb=cr, neto12=x.mean(), pierde=(x < 0).mean()))
    A, B = pd.DataFrame(f), pd.DataFrame(h); A.round(4).to_csv(DIR / "PARAGUAS.csv", index=False, lineterminator="\n"); B.round(3).to_csv(DIR / "PARAGUAS_CUENTA.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 250); print(A.round(3).to_string()); print(B.round(2).to_string())


if __name__ == "__main__": main()
