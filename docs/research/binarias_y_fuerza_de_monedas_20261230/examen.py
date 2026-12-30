"""Examen de la pista: contra la moneda más fuerte de 24 horas, 4 horas, sin el cierre y con demora. DESC. Uso: examen.py

K68: no aplica — Forex al contado. RECORRIDO: no aplica — sólo precios medios."""
import numpy as np
import pandas as pd
from medir import ACA, cargar

from edgelab.sdk.tanda import exigir_subido


def main():
    exigir_subido(ACA); q, por = [], []
    for nom, mon in (("cinco", ["EUR", "GBP", "AUD", "CHF"]), ("con_yen", ["EUR", "GBP", "AUD", "CHF", "JPY"])):
        P, S, t, dia, si = cargar(mon); P = np.c_[P, np.where(np.isfinite(P).all(1), 0., np.nan)]; S = np.c_[S, np.zeros(len(S))]; hora = t.hour.to_numpy(); k = np.flatnonzero(t.minute == 0); k = k[(k >= 1440) & (k + 242 < len(P))]; az = np.random.default_rng(5)
        r = P[k] - P[k - 1440]; r = r - r.mean(1, keepdims=True); ok = np.isfinite(r).all(1); k, r = k[ok], r[ok]; dif = r.max(1) - r.min(1); alto = dif > pd.Series(dif).rolling(1440, min_periods=500).quantile(.8).shift(1).to_numpy()
        k, r = k[alto], r[alto]; x, y = r.argmax(1), r.argmin(1); u = si[k] & si[k + 241]; k, x, y = k[u], x[u], y[u]; calma = ~np.isin(hora[k], (16, 17, 18, 19)) & ~np.isin(hora[k + 241], (16, 17, 18, 19))
        def neto(x, y, d): f = (P[k + d + 240, y] - P[k + d, y]) - (P[k + d + 240, x] - P[k + d, x]); c = (S[k + d, x] + S[k + d, y] + S[k + d + 240, x] + S[k + d + 240, y]) / 2; return f * 1e4, c * 1e4
        for d in (0, 1):
            f, c = neto(x, y, d)
            for h, v in (("todas", np.ones(len(k), bool)), ("sin cierre", calma)):
                g = pd.DataFrame(dict(b=f, c=c, n=f - c, d=dia[k]))[v].dropna(); m = g.groupby("d")[["b", "c", "n"]].mean(); te = lambda z: z.mean() / z.std() * len(z) ** .5; az_ = []
                for _ in range(200 if d and h != "todas" else 0): o = az.permuted(np.tile(np.arange(P.shape[1]), (len(k), 1)), axis=1); fa, _c = neto(o[:, 0], o[:, 1], d); az_.append(pd.Series(fa[v]).groupby(dia[k][v]).mean().mean())
                q.append(dict(monedas=nom, tarde=d, horas=h, n=len(g), dias=len(m), bruto=m.b.mean(), costo=m.c.mean(), neto=m.n.mean(), t_bruto=te(m.b), t_neto=te(m.n), sin_10_mejores=m.n.sort_values()[:-10].mean(), azar_95=np.quantile(az_, .95) if az_ else np.nan))
                if d and h != "todas": por += [dict(monedas=nom, corte=str(i), dias=len(z), neto=z.mean(), t=te(z)) for i, z in m.n.groupby(m.index // 10000)] + [dict(monedas=nom, corte=f"hora {i}", dias=z.d.nunique(), neto=z.groupby("d").n.mean().mean(), t=te(z.groupby("d").n.mean())) for i, z in g.assign(h=hora[k][v][np.isfinite(f - c)[v]]).groupby("h")]
    T, A = pd.DataFrame(q).round(3), pd.DataFrame(por).round(3); T.to_csv(ACA / "examen.csv", index=False); A.to_csv(ACA / "examen_cortes.csv", index=False); print(T.to_string(index=False)); print(A.to_string(index=False))


if __name__ == "__main__": main()
