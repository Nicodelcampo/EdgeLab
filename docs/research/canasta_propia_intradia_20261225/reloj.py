"""Dos comprobaciones: (1) el ORB con el reloj publicado (un minuto tarde) contra el reloj real, con los mismos contextos calculados sólo con sesiones DESC;
(2) si la canasta le gana de verdad a ORB sola o a T+R+Z: remuestreo pareado de bloques de 21 días. Uso: INTA=<panel> python reloj.py <series.npz>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ)]
import patas as P  # noqa: E402

p = P.B.P("NQ"); A0 = P.A0; pct = lambda x: pd.Series(x).rolling(250, min_periods=60).rank(pct=True).to_numpy(); co = P.friccion_rt_puntos("NQ")
V = pd.read_parquet(P.B.ROOT / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_close"]).vix_close; V = V[V.index < "2026-09-30"]; j = np.searchsorted(V.index.to_numpy(), p.dt.to_numpy(), side="left") - 1; calma = pct(V.pct_change().to_numpy()[j]) < .6
vol = np.nan_to_num(p.V)
print("Volumen mediano por minuto rotulado 09:29, 09:30, 09:31:", [int(np.median(vol[p.fe > 20180000][:, A0 + k])) for k in (-1, 0, 1)])
for rel in (0, 1):
    O, H, L, C, W = (np.roll(getattr(p, k).astype(float), -rel, axis=1) for k in "OHLCV"); Cf = np.roll(p.Cf.astype(float), -rel, axis=1); ini = pd.DataFrame(O[:, :60]).bfill(axis=1).to_numpy()[:, 0]; noche = (Cf[:, A0 - 1] - ini) / p.atr
    e = pd.DataFrame(Cf[:, 14:1380:15]).T.ewm(span=20, adjust=False).mean().T.to_numpy(); w = slice(62, 88); toca = (np.nanmax(H[:, :1380].reshape(-1, 92, 15)[:, w], 2) >= e[:, w]) & (np.nanmin(L[:, :1380].reshape(-1, 92, 15)[:, w], 2) <= e[:, w]); ayer = pct(p.prev(toca.sum(1))) > .5; R = []
    for d in np.flatnonzero((p.fe >= 20180101) & np.isfinite(p.atr) & ~p.emp & p.entera):
        b = lambda x: x[d, A0:A0 + 390].reshape(78, 5); c = pd.Series(np.r_[Cf[d, A0 - 1], C[d, A0:A0 + 390]]).ffill().to_numpy()[5::5]; hh, ll, v = np.fmax(np.nanmax(b(H), 1), c), np.fmin(np.nanmin(b(L), 1), c), np.nansum(b(W), 1); lv = np.sign(c - np.cumsum((hh + ll + c) / 3 * v) / np.maximum(np.cumsum(v), 1)); se = []
        for n in (3, 12):
            f = np.flatnonzero((c[n:] > hh[:n].max()) | (c[n:] < ll[:n].min()))
            if len(f) and f[0] + n < 66: se.append((f[0] + n, 1 if c[f[0] + n] > hh[:n].max() else -1))
        libre = {True: -1, False: -1}
        for k, s in sorted(se, key=lambda q: q[0]):
            m = A0 + 5 * (k + 1); ev = int(ayer[d]) + int(calma[d]) + int(s * noche[d] > .1) >= 2
            if m < libre[ev] or not np.isfinite(C[d, m]): continue
            x = O[d, m]; st = .4 * p.atr[d]; niv = x - s * st; g, u, r = None, x, m
            for r in range(m, P.FIN):
                if C[d, r] != C[d, r]: continue
                i = (r - A0) // 5 - 1
                if r > m and (r - A0) % 5 == 0 and lv[i] == -s and lv[i - 1] == -s: g = s * (O[d, r] - x); break
                if (L[d, r] <= niv) if s > 0 else (H[d, r] >= niv): g = s * ((niv if r == m or s * (O[d, r] - niv) > 0 else O[d, r]) - x); r += 1; break
                u = C[d, r]
            else: r = P.FIN
            libre[ev] = r; g = s * (u - x) if g is None else g; R.append((int(p.fe[d]), ev, g / st, (g - co) / st))
    R = pd.DataFrame(R, columns=["f", "ev", "bruto", "R"])
    for ev, t in ((True, "con contexto"), (False, "sin contexto (placebo)")): z = R[R.ev == ev]; q = z.groupby("f").R.sum(); print("reloj", "real 09:30" if rel == 0 else "publicado (09:31)", "|", t, "| ops", len(z), "bruto", round(z.bruto.mean(), 4), "neto R", round(z.R.mean(), 4), "t por día", round(q.mean() / q.std() * len(q) ** .5, 2))

S = np.load(sys.argv[1]); X = {k: pd.read_csv(AQ / f"SERIE_DIARIA_{k}.csv").neto.to_numpy() for k in ("ORB", "B", "C")}; X["TRZ"] = sum(S[k + "_p"] for k in "TRZ"); n = len(X["B"]); g = np.random.default_rng(5); I = (g.integers(0, n, (4000, n // 21 + 1))[:, :, None] + np.arange(21)).reshape(4000, -1)[:, :n] % n; sh = lambda v: v.mean(-1) / v.std(-1) * 252 ** .5
for a, b in (("B", "ORB"), ("C", "ORB"), ("B", "TRZ"), ("C", "TRZ"), ("ORB", "TRZ")): d = sh(X[a][I]) - sh(X[b][I]); print(f"Sharpe {a} - {b}: {sh(X[a]) - sh(X[b]):+.2f}, intervalo 90 % [{np.quantile(d, .05):+.2f}, {np.quantile(d, .95):+.2f}], P(mayor que cero) {(d > 0).mean():.2f}")
