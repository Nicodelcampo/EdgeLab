"""La ruptura del Nasdaq con contexto, operada con distintos micros, en la cuenta Lucid Flex 50K. Uso: cuenta.py → CUENTA.csv, SENAL_EN_CHICOS.csv. Sólo DESC; de los otros tramos, sólo la proporción ya publicada.

K68: excluye — ni la sesión del empalme ni la siguiente a un hueco se operan."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR), str(DIR.parents[2]), str(DIR.parent / "momentum_con_motivo_20261226"), str(DIR.parent / "canon_props_intradia_20261225")]
import medir as ME  # noqa: E402
import rotacion as RT  # noqa: E402
from edgelab.sdk import estrategias as E, fichas as F, senales as S  # noqa: E402

PLAN = RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2); N, BL = 4000, 10; M0 = ME.M0; TICKS = 4   # deslizamiento extra medido en MNQ, 4 ticks por operación; en los otros, el mismo por ciento del precio
ARMADOS = {"1 MNQ": dict(NQ=1), "2 MNQ": dict(NQ=2), "1 MES": dict(ES=1), "2 MES": dict(ES=2), "3 MES": dict(ES=3), "1 MYM": dict(YM=1), "2 MYM": dict(YM=2), "1 MES + 1 MYM": dict(ES=1, YM=1), "1 M2K": dict(RTY=1), "1 MNQ + 1 MES": dict(NQ=1, ES=1)}


def operaciones(sin_bloque=("DESC",)) -> tuple[pd.DataFrame, np.ndarray]:
    """Cada operación del NQ con contexto, llevada a cada micro: ganancia bruta y peor momento en dólares de hoy. Sale con el NQ; si el NQ saltó el stop, un minuto después."""
    M = S.cargar_con_pasado("NQ", sin_bloque); f = E.catalogo()["ORB_NQ"]["ficha"]; o = F.operar(M, f, detalle=True); o = o[(o.fecha >= 20180101) & (o.clase == "EVENTO")].reset_index(drop=True); ses = M.ses[M.pedidas() & (M.ses >= 20180101)]; R = o[["fecha", "m_ent", "m_sal", "lado", "stop"]].copy(); g = o.lado.to_numpy()
    for s in ("NQ", "ES", "YM", "RTY"):
        m = M if s == "NQ" else S.cargar_con_pasado(s, sin_bloque); c = m.S.c16.to_numpy(float)[m.pedidas()]; hoy = c[np.isfinite(c)][-1]; pv, costo = ME.pesos(s); j = pd.Series(np.arange(len(m.ses)), index=m.ses).reindex(o.fecha).to_numpy(); hay = np.isfinite(j); jj = np.where(hay, j, 0).astype(int); hay &= (~m.empalme & m.contigua)[jj]
        O, H, L, C = (np.asarray(x, np.float64) for x in (m.O, m.H, m.L, m.C)); Fi = pd.DataFrame(C).ffill(axis=1).to_numpy(); a = o.m_ent.to_numpy(int) - M0; b = o.m_sal.to_numpy(int) - M0 + (o.stop.to_numpy() > 0); p = np.where(np.isfinite(O[jj, a]), O[jj, a], Fi[jj, a - 1]); q = np.where(np.isfinite(O[jj, b]), O[jj, b], Fi[jj, b - 1])
        if s == "NQ": p, q = o.p_ent.to_numpy(), o.p_sal.to_numpy()
        peor = np.array([np.nanmin(np.r_[0.0, (L[y, u:v] - w) if k > 0 else (w - H[y, u:v])]) for y, u, v, w, k in zip(jj, a, b, p, g)]); x = hoy * pv / p
        if s == "NQ": peor = np.maximum(peor, np.minimum(g * (q - p), -.4 * o.unidad.to_numpy()))
        R[s] = np.where(hay, g * (q - p) * x, np.nan); R[s + "_peor"] = np.where(hay, peor * x, np.nan); R[s + "_costo"] = costo; R[s + "_desliza"] = TICKS * .5 * (hoy * pv) / (29000 * 2)
    return R, ses


def armar(R, ses, arm, parte, desliza=True):
    """Ganancia y peor momento por día; `parte` es la fracción del bruto por operación de DESC que se supone que queda."""
    p = np.zeros(len(R)); lo = np.zeros(len(R))
    for s, n in arm.items():
        b = R[s].fillna(0).to_numpy(); k = R[s].notna().to_numpy(); c = R[s + "_costo"].to_numpy() + (R[s + "_desliza"].to_numpy() if desliza else 0); neto = b - np.where(k, c, 0); quita = np.where(k, neto[k].mean() * (1 - parte), 0); p += n * (neto - quita); lo += n * (R[s + "_peor"].fillna(0).to_numpy() - np.where(k, c, 0) - quita)
    d = pd.DataFrame(dict(f=R.fecha, p=p, lo=np.minimum(lo, np.minimum(p, 0)))); d["previo"] = d.groupby("f").p.cumsum() - d.p; d["lo"] = d.previo + d.lo; z = d.groupby("f").agg(p=("p", "sum"), lo=("lo", "min")).reindex(ses).fillna(0.0); return z.p.to_numpy(), np.minimum(np.minimum(z.lo, z.p), 0).to_numpy()


def main() -> None:
    R, ses = operaciones(); f = []
    for s in ("NQ", "ES", "YM", "RTY"):
        x = R[s] - R[s + "_costo"]; d = x.groupby(R.fecha).sum(); w = d.reindex(ses).fillna(0); y = d.index // 10000; f.append(dict(contrato=ME.CHICO[s], ops=x.notna().sum(), bruto=R[s].mean(), costo=R[s + "_costo"].mean(), desliza=R[s + "_desliza"].mean(), neto=x.mean(), t=ME.t(d), sharpe=w.mean() / w.std() * 252 ** .5, desvio_dia=d.std(), por_riesgo=d.mean() / d.std(), par=d[y % 2 == 0].mean(), impar=d[y % 2 == 1].mean(), hasta_2021=d[y < 2022].mean(), desde_2022=d[y >= 2022].mean(), desde_2025=d[y >= 2025].mean(), peor_dia=d.min(), peor_momento=R[s + "_peor"].min()))
    T = pd.DataFrame(f); T.round(3).to_csv(DIR / "SENAL_EN_CHICOS.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 260); print(T.round(2).to_string()); g = np.random.default_rng(5); out = []; n = len(ses); H = 504; J = ((g.integers(0, n, (N, H // BL + 1))[:, :, None] + np.arange(BL)) % n).reshape(N, -1)[:, :H]
    for nom, arm in ARMADOS.items():
        for niv, parte in (("DESC", 1.0), ("0,092 (2025-26, todo)", .575), ("un tercio", .33), ("0,021 (2025-26, fuera de DESC)", .13), ("cero", 0.0)):
            p, lo = armar(R, ses, arm, parte)
            for h in (252, 504):
                for bol in (500.0,):
                    r = RT.rotar(J[:, :h], np.stack([p, p]), np.stack([lo, lo]), np.stack([PLAN]), np.zeros(1, np.int64), np.ones(1), np.ones(1), bol, 1.0, 1, 10, 10, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); x = r[:, 1]; out.append(dict(armado=nom, nivel=niv, meses=h // 21, usd_mes=p.mean() * 21, neto=x.mean(), mediana=np.median(x), pierde=(x < 0).mean(), cobra=(r[:, 7] >= 0).mean(), gastado=r[:, 10].mean()))
    C = pd.DataFrame(out); C.round(3).to_csv(DIR / "CUENTA.csv", index=False, lineterminator="\n")
    for h in (12, 24):
        v = C[C.meses == h]; print(h, "meses, neto medio (pierde)"); print((v.neto.round(0).astype(int).astype(str) + " (" + (v.pierde * 100).round(0).astype(int).astype(str) + "%)").to_frame("x").assign(a=v.armado, n=v.nivel).pivot(index="a", columns="n", values="x").reindex(ARMADOS).to_string())


if __name__ == "__main__": main()
