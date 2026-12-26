"""Mide todas las variantes de DISENO.md en un mercado, en DESC: reales, valle falso y zona falsa. Uso: medir.py SYM carpeta [minutos por vela].

K68: excluye — ver motor.velas."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor as M  # noqa: E402


def celdas(F, G, K, ke, fr, base):
    """Una fila por (toca, stop, objetivo): neto y bruto en R, costo, t con días como unidad y tramo desde 2020."""
    out = []
    for t in (False, True):
        q = ((F[ke] >= 0) & (F.toca == t)).to_numpy()
        if q.sum() < 30: continue
        R, k = G[q].astype(float), K[q].astype(float)[:, :, None]; dia = pd.factorize(F.fecha[q], sort=True)[0]; rec = F.fecha[q].to_numpy() >= 20200101; meses = F.fecha[q].to_numpy() // 100
        with np.errstate(all="ignore"):
            br, co = R / k, np.where(np.isfinite(R), fr / k, np.nan); ne = br - co; n = np.isfinite(ne).sum(0); s = np.zeros((dia.max() + 1, *ne.shape[1:])); np.add.at(s, dia, np.nan_to_num(ne - np.nanmean(ne, 0))); se = np.sqrt((s ** 2).sum(0)) / n
            v = dict(n=n, bruto=np.nanmean(br, 0), costo=np.nanmean(co, 0), neto=np.nanmean(ne, 0), t=np.nanmean(ne, 0) / se, veces=np.nanmean(R, 0) / fr, neto20=np.nanmean(np.where(rec[:, None, None], ne, np.nan), 0), acierto=np.nanmean(np.where(np.isfinite(ne), ne > 0, np.nan), 0), neto_pts=np.nanmean(R, 0) - fr)
        for a, st in enumerate(M.STOPS):
            for b, tp in enumerate(M.TPS):
                if n[a, b] >= 30: out.append({**base, "toca": t, "stop": st, "tp": tp, **{x: y[a, b] for x, y in v.items()}, "meses_con": len(np.unique(meses))})
    return out


if __name__ == "__main__":
    sym, dest = sys.argv[1], Path(sys.argv[2]); B = M.agrupar(M.velas(sym), int(sys.argv[3]) if len(sys.argv) > 3 else 1); tick, fr = M.costos.tick_size(sym), M.costos.friccion_rt_puntos(sym); meses = len(np.unique(B["fecha"][B["desc"]] // 100)); T = []
    for caso, kw in (("real", {}), ("valle_falso", dict(azar=True)), ("zona_falsa", dict(zona_falsa=11))):
        for (alto, N, r), (F, G, K) in M.correr(sym, B, **kw).items():
            for i, e in enumerate(M.ENTRADAS):
                if caso == "valle_falso" and e != "A": continue
                T += celdas(F, G[:, i], K[:, i], f"k{e}", fr, dict(sym=sym, caso=caso, entrada=e, alto=alto, N=N, r=r, T=0, x=0.))
        if caso != "valle_falso":
            for (Tv, x, r), (F, G, K) in M.correr_c(sym, B, zona_falsa=kw.get("zona_falsa")).items(): T += celdas(F, G, K, "kC", fr, dict(sym=sym, caso=caso, entrada="C", alto=0., N=0, r=r, T=Tv, x=x))
    T = pd.DataFrame(T); T["ops_mes"] = T.n / meses; T.to_parquet(dest / f"{sym}.parquet"); print(sym, len(T), flush=True)
