"""Rehace RUPTURA_PREVIA día por día desde las velas de un minuto, sin usar el SDK de señales ni el ejecutor, y la compara con OPS_LECTURA. Misma regla, sin variantes.
Del repo toma sólo el lector de velas y la lista de cambios de contrato. Escribe VERIFICACION.json.
Uso: verificar.py [carpeta de la campaña] [bloque]; sin nada, la de HOLDOUT.

K68: excluye — la sesión con cambio de contrato, la siguiente y la que sigue a un hueco de más de 5 días."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk.datos import leer_m1nt8, sesiones_y_velas_nt8  # noqa: E402


def dia(v: pd.DataFrame, u: float, puede: dict[int, bool]) -> list[tuple[float, float, float]]:
    """(lado, bruto en R, 1 si tocó el stop) de cada operación del día. `v`: velas indexadas por minuto NY, sólo con minutos que existieron."""
    z = v.loc[540:955]; q = [z.loc[m:m + 14] for m in range(540, 945, 15)]; hl, vw, pv, vol, c = [], [], 0.0, 0.0, np.nan
    prev = v.c.loc[:539]; c = prev.iloc[-1] if len(prev) else np.nan
    for x in q:
        if len(x): c = x.c.iloc[-1]
        h, l = max([c, *x.h]), min([c, *x.l]); w = x.v.sum(); pv += (h + l + c) / 3 * w; vol += w; hl.append((h, l, c)); vw.append(np.sign(c - pv / max(vol, 1)))
    alto, bajo = hl[0][:2]; fuera = [0] + [1 if a[2] > alto else -1 if a[2] < bajo else 0 for a in hl[1:]]; ops = []; disparo = None
    for k in range(1, len(q)):                            # la vela k cierra al empezar el minuto 540 + 15 (k + 1)
        cierre = 555 + 15 * k
        if cierre < 570 or cierre > 900 or not fuera[k]: continue
        if cierre > 570 and fuera[k] == fuera[k - 1]: continue
        disparo = (max(cierre, 571), fuera[k]); break     # `veces` 1: sólo la primera
    if disparo is None or not puede[disparo[1]]: return ops
    t, g = disparo; w = z.loc[t:954]
    if not len(w) or w.index[0] > t + 15: return ops
    pe = w.o.iloc[0]; r = 0.15 * u; sp = pe - g * r; fin = v.o.loc[955:].iloc[0] if len(v.o.loc[955:1019]) else z.c.iloc[-1]
    for i, (m, a) in enumerate(w.iterrows()):
        if i and any(vw[k] == -g and vw[k - 1] == -g and w.index[0] < 555 + 15 * k <= m for k in range(1, len(q))): return [(g, g * (a.o - pe) / r, 0)]
        peor = a.l if g > 0 else a.h
        if g * (peor - sp) <= 1e-9 * r: return [(g, g * ((a.o if i and g * (a.o - sp) < 0 else sp) - pe) / r, 1)]
    return [(g, g * (fin - pe) / r, 0)]


def main(carpeta: Path, bloque: str) -> None:
    M = leer_m1nt8(ROOT / "data/m1nt8/NQ_M1_nonadj_utc.parquet"); t = pd.DatetimeIndex(M.index)
    M = pd.DataFrame(dict(f=(t + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(int), m=np.asarray(t.hour * 60 + t.minute), o=M.o.to_numpy(float), h=M.h.to_numpy(float), l=M.l.to_numpy(float), c=M.c.to_numpy(float), v=M.v.to_numpy(float)))
    M = M[(M.f >= 20180101) & (M.f < 20261001)]; M = M[(M.m < 1020) | (M.m >= 1080)]; S, _ = sesiones_y_velas_nt8("NQ", ("DESC", "REP", "HOLDOUT", "EMBARGO")); empalme = S.empalme
    G = {d: x for d, x in M.groupby("f") if d in S.index}; F = sorted(G); vix = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet").vix_close.dropna().pct_change(); vd = vix.index.strftime("%Y%m%d").astype(int).to_numpy()
    fe = pd.to_datetime(pd.Series(F).astype(str)); corrido = (fe.diff().dt.days <= 5).to_numpy(); ancho, toques, noche, cambio = [], [], [], []
    for d in F:
        x = G[d].set_index("m"); ancho.append(x.h.max() - x.l.min()); y = G[d].assign(k=((G[d].m - 1080) % 1440) // 15).groupby("k").agg(h=("h", "max"), l=("l", "min"), c=("c", "last")).reindex(range(92))
        e = y.c.ffill().ewm(span=20, adjust=False).mean(); toques.append(((y.h >= e) & (y.l <= e)).loc[62:87].sum()); n = x[(x.index >= 1080) | (x.index < 570)]; noche.append(n.c.iloc[-1] - n.o.iloc[0] if len(n) else np.nan)
        i = np.searchsorted(vd, d) - 1; cambio.append(vix.iloc[i])
    g = np.cumsum(~corrido); u = pd.Series(ancho).groupby(g).transform(lambda s: s.rolling(20, min_periods=10).mean().shift(1)).to_numpy(); pct = lambda s: pd.Series(s).rolling(250, min_periods=60).rank(pct=True).to_numpy()
    ay = pd.Series(toques, dtype=float).shift(1).where(corrido); ayer, vx = pct(ay), pct(np.where(corrido, cambio, np.nan)); r = np.array(noche) / u; out = []
    for i, d in enumerate(F):
        if d < 20200101 or a5_bloque(d) != bloque or not corrido[i] or empalme[d] or empalme[F[i - 1]] or not np.isfinite([u[i], ayer[i], vx[i], r[i]]).all(): continue
        k = int(ayer[i] > .5) + int(vx[i] < .6); out += [(d, *o) for o in dia(G[d].set_index("m").sort_index(), u[i], {1: k + (r[i] > .1) >= 2, -1: k + (r[i] < -.1) >= 2})]
    A = pd.DataFrame(out, columns=["fecha", "lado", "bruto", "stop"]); B = pd.read_csv(carpeta / "OPS_LECTURA.csv.gz"); J = A.merge(B, on="fecha", how="outer", suffixes=("_a", "_b"), indicator=True); T = J[J._merge == "both"]
    R = dict(propias=len(A), publicadas=len(B), dias_comunes=len(T), mismo_lado=int((T.lado_a == T.lado_b).sum()), bruto_propio=round(float(A.bruto.mean()), 4), bruto_publicado=round(float(B.bruto.mean()), 4), dif_max=round(float((T.bruto_a - T.bruto_b).abs().max()), 6), dif_mayor_a_un_centesimo=int(((T.bruto_a - T.bruto_b).abs() > .01).sum()))
    (carpeta / "VERIFICACION.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8"); print(R); X = J[(J._merge != "both") | ((J.bruto_a - J.bruto_b).abs() > .01)]; print(X[["fecha", "lado_a", "bruto_a", "stop_a", "bruto_b", "stop_b"]].assign(ultimo=[int(G[d].m[G[d].m < 1020].max()) for d in X.fecha], velas=[len(G[d]) for d in X.fecha]).to_string())


if __name__ == "__main__": main(*((ROOT / sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else (DIR, "HOLDOUT")))
