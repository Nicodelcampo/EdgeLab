"""Cuatro usos nuevos de la ruptura del Nasdaq con contexto. Uso: medir.py → FILAS.csv, DIAS.csv. Sólo DESC.

K68: excluye — `fichas` no opera la sesión del empalme ni la siguiente; las cuentas son diferencias dentro del día."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "momentum_con_motivo_20261226")]
import base as B  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import estrategias as E, fichas as F, senales as S  # noqa: E402

CHICO = {"NQ": "MNQ", "ES": "MES", "YM": "MYM", "RTY": "M2K"}; M0 = B.M0; CIERRE = 955 - M0


def pesos(s): c = CHICO[s]; return costos.tick_value_usd(c) / costos.tick_size(c), costos.friccion_rt_usd(c, "base")


def t(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 20 else np.nan


def main() -> None:
    ms = {s: S.cargar_con_pasado(s, ("DESC",)) for s in CHICO}; f = E.catalogo()["ORB_NQ"]["ficha"]; M = ms["NQ"]; o = F.operar(M, f, detalle=True); o = o[(o.fecha >= 20080101)].reset_index(drop=True); assert all(a5_bloque(int(x)) == "DESC" for x in o.fecha.unique())
    X = {s: [np.asarray(v, np.float64) for v in (m.O, m.H, m.L, m.C)] for s, m in ms.items()}; pos = {s: pd.Series(np.arange(len(m.ses)), index=m.ses) for s, m in ms.items()}; ok = {s: ~m.empalme & m.contigua for s, m in ms.items()}; hoy = {}
    for s, m in ms.items(): c = m.S.c16.to_numpy(float)[m.pedidas()]; hoy[s] = c[np.isfinite(c)][-1]
    i = pos["NQ"].loc[o.fecha].to_numpy(); ctx = S.contexto_ruptura(M, 1); ev = (o.clase == "EVENTO").to_numpy(); L = o.lado.to_numpy(); u = o.unidad.to_numpy(); e, z = o.m_ent.to_numpy(int) - M0, o.m_sal.to_numpy(int) - M0; pq, cq = pesos("NQ"); ref = hoy["NQ"]; filas = {}
    usd = lambda g, p, s: g / p * hoy[s] * pesos(s)[0]
    orb = pd.DataFrame(dict(fecha=o.fecha, bruto=usd(L * (o.p_sal - o.p_ent), o.p_ent, "NQ"), costo=cq))[ev]; filas["ORB_NQ"] = orb
    # 1. giro: la ruptura con contexto pidió salir (no fue stop ni cierre) antes de las 14:30 y perdía
    q = ev & (o.stop == 0) & (o.m_sal < 870) & (L * (o.p_sal - o.p_ent) < 0); k = np.flatnonzero(q); r = B._ejecutar(*X["NQ"], i[k], z[k], np.full(len(k), CIERRE), -L[k], .4 * u[k], 5); filas["1 giro"] = pd.DataFrame(dict(fecha=o.fecha.to_numpy()[k], bruto=usd(-L[k] * (r[:, 1] - r[:, 0]), r[:, 0], "NQ"), costo=cq))
    # control del giro: misma hora y lado en otras sesiones de la misma época
    g = np.random.default_rng(7); val = np.flatnonzero(ok["NQ"] & M.pedidas() & (M.ses >= 20180101) & np.isfinite(np.asarray(S.ancho_sesion(M), float))); an = np.asarray(S.ancho_sesion(M), float); kk = k[o.fecha.to_numpy()[k] >= 20180101]; cc = []
    for _ in range(300): w = g.choice(val, len(kk)); a = B._ejecutar(*X["NQ"], w, z[kk], np.full(len(kk), CIERRE), -L[kk], .4 * an[w], 5); cc.append(np.nanmean(usd(-L[kk] * (a[:, 1] - a[:, 0]), a[:, 0], "NQ")))
    # 2. contra la ruptura sin contexto
    n = np.flatnonzero(~ev); r = B._ejecutar(*X["NQ"], i[n], e[n], np.full(len(n), CIERRE), -L[n], .4 * u[n], 5); C = pd.DataFrame(dict(fecha=o.fecha.to_numpy()[n], bruto=usd(-L[n] * (r[:, 1] - r[:, 0]), r[:, 0], "NQ"), costo=cq)); una = ctx["lados"][i[n], np.where(L[n] > 0, 0, 1)]; filas["2 contra, sin contexto"] = C; filas["2a contra, 1 de 3"] = C[una]; filas["2b contra, 0 de 3"] = C[~una]
    filas["ruptura sin contexto (a favor)"] = pd.DataFrame(dict(fecha=o.fecha, bruto=usd(L * (o.p_sal - o.p_ent), o.p_ent, "NQ"), costo=cq))[~ev]
    # 3 y 4: las mismas horas y salidas del NQ en los otros índices
    v = o[ev].reset_index(drop=True); lad = v.lado.to_numpy()
    for s in ("ES", "YM", "RTY"):
        j = pos[s].reindex(v.fecha).to_numpy(); hay = np.isfinite(j); jj = np.where(hay, j, 0).astype(int); hay &= ok[s][jj]; O = X[s][0]; Fi = pd.DataFrame(X[s][3]).ffill(axis=1).to_numpy(); a, b = v.m_ent.to_numpy(int) - M0, v.m_sal.to_numpy(int) - M0; pa = np.where(np.isfinite(O[jj, a]), O[jj, a], Fi[jj, a - 1]); pb = np.where(np.isfinite(O[jj, b]), O[jj, b], Fi[jj, b - 1]); m = np.where(hay, usd(lad * (pb - pa), pa, s), np.nan); c = pesos(s)[1]
        filas[f"4 señal NQ con {CHICO[s]}"] = pd.DataFrame(dict(fecha=v.fecha, bruto=m, costo=c)).dropna()
        if s == "ES":
            base = filas["ORB_NQ"].bruto.to_numpy()
            for x in (1, 2): filas[f"3 par 1 MNQ contra {x} MES"] = pd.DataFrame(dict(fecha=v.fecha, bruto=base - x * m, costo=cq + x * c)).dropna()
            y = np.isfinite(m) & (v.fecha >= 20180101); be = np.polyfit(m[y], base[y], 1)[0]; print("beta MNQ sobre MES en la señal", round(be, 2))
    T, dias = [], {}; ses = M.ses[M.pedidas() & (M.ses >= 20180101)]
    for nom, d in filas.items():
        d = d.assign(neto=d.bruto - d.costo); a = d[d.fecha >= 20180101]; h = a.groupby("fecha").neto.sum(); w = h.reindex(ses).fillna(0.0); dias[nom] = h; yy = h.index // 10000; viejo = d[d.fecha < 20180101]; T.append(dict(regla=nom, ops=len(a), dias_mes=len(h) / len(ses) * 21, bruto=a.bruto.mean(), costo=a.costo.mean(), bruto_costo=a.bruto.mean() / a.costo.mean(), neto=a.neto.mean(), desvio_dia=h.std(), t=t(h), sharpe=w.mean() / w.std() * 252 ** .5, par=h[yy % 2 == 0].mean(), impar=h[yy % 2 == 1].mean(), hasta_2021=h[yy < 2022].mean(), desde_2022=h[yy >= 2022].mean(), desde_2025=h[yy >= 2025].mean(), peor=h.min(), bruto_2008_17=viejo.bruto.mean() if len(viejo) > 20 else np.nan, t_2008_17=t(viejo.bruto)))
    Z = pd.DataFrame(dias).reindex(ses); T = pd.DataFrame(T); T["corr_orb"] = [Z.fillna(0).corr().ORB_NQ[k] for k in T.regla]; T.round(3).to_csv(DIR / "FILAS.csv", index=False, lineterminator="\n"); Z.round(2).to_csv(DIR / "DIAS.csv", index_label="fecha", lineterminator="\n"); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40); print(T.round(2).to_string()); x = filas["1 giro"]; print("control del giro (bruto)", np.mean(cc).round(1), "p", (np.array(cc) >= x[x.fecha >= 20180101].bruto.mean()).mean())


if __name__ == "__main__": main()
