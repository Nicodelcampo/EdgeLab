"""Seguir el movimiento desde las 18:00 en 15 futuros, según mercado comprimido o no. Uso: prediccion.py <matrices>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "metales_noche_picos_20261226")]
import noche as N
B, M0 = N.B, N.M0; HOR = ("Shanghái", "03:00", "05:00", "08:20", "09:30", "11:00"); GR = {"índices": ("ES", "NQ", "YM", "RTY", "EMD"), "metales": ("GC", "SI", "HG"), "energía": ("CL", "NG"), "bonos": ("ZN", "ZB"), "divisas": ("6E", "6B", "6J")}
t = lambda x: x.mean() / x.std() * len(x) ** .5 if len(x) > 15 else np.nan


def uno(a):
    s, d = a; M = B.Mkt(s, Path(d)); P = N.Panel(s, M.O, M.H, M.L, M.C, M.V, M.u, M.ses, M.ok & np.isfinite(M.u), M.cont, None); n = len(P.u); S = []; fin = 955 - M0; hi5, lo5 = P.prev(P.dH, 5, max), P.prev(P.dL, 5, min); r1 = np.r_[np.nan, (P.dH - P.dL)[:-1]] / P.u; r1[~P.cont] = np.nan
    sh = [pd.Timestamp(str(x)) + pd.Timedelta("15:05:00") for x in P.ses]; sh = pd.DatetimeIndex(sh).tz_localize("Asia/Shanghai").tz_convert("America/New_York"); sh = (sh.hour * 60 + sh.minute).to_numpy(); O0 = np.array([P.O[i, N.primera(P.O, i, 0, 30)] if N.primera(P.O, i, 0, 30) >= 0 else np.nan for i in range(n)])
    for h in HOR:
        j = (sh if h == "Shanghái" else np.full(n, N.m(h))) - M0; mv = (P.F[np.arange(n), j - 1] - O0) / P.u; f = np.flatnonzero(P.ok & P.cad & (np.abs(mv) >= .3)); g = np.sign(mv[f]).astype(np.int64); nada = np.full(len(f), np.nan)
        r = N.salir(P.O, P.H, P.L, P.C, P.u, f, j[f], g, fin, np.full(len(f), .75), nada, 0., 0); k = np.isfinite(r[:, 0]); f, g, r = f[k], g[k], r[k]; q = N.picos(P.h15, P.l15, P.u, P.cad, f, r[:, 1], r[:, 3], g, 8, .25); c, _ = B.costo(s, r[:, 1] + M0, r[:, 2] + M0)
        S.append(pd.DataFrame(dict(sym=s, hora=h, dia=P.ses[f], g=g, bruto=r[:, 0], costo=c / P.u[f], picos=q[:, 5], extremo=-np.maximum(np.where(g > 0, hi5[f] - r[:, 3], r[:, 3] - lo5[f]) / P.u[f], 0), ayer=-r1[f])))
    return pd.concat(S)


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    with Pool(3) as p: T = pd.concat(p.imap_unordered(uno, [(s, sys.argv[1]) for g in GR.values() for s in g]), ignore_index=True)
    T["grupo"] = T.sym.map({s: g for g, l in GR.items() for s in l}); ra = lambda c: T.groupby(["sym", "hora"])[c].rank(pct=True); T["comprimido"] = ra("picos") + ra("extremo") + ra("ayer"); L = []
    for c in ("picos", "extremo", "ayer", "comprimido"):
        k = T.groupby(["sym", "hora"])[c].rank(pct=True, method="first"); T["alto"] = np.where(k.isna(), np.nan, k > .5)
        for gn, q in [("sin metales (decide)", T.grupo != "metales"), *[(g, T.grupo == g) for g in GR]]:
            for h in ("todas", *HOR):
                z = T[q & T.alto.notna() & ((T.hora == h) if h != "todas" else True)]; D = z.groupby(["dia", "alto"]).bruto.mean().unstack(); a, b = D[1.0].dropna(), D[0.0].dropna(); w = (z.bruto - z.groupby(["sym", "hora"]).bruto.transform("mean")) * np.where(z.alto == 1, 1, -1); w = w.groupby(z.dia).mean(); L.append(dict(rasgo=c, grupo=gn, hora=h, ops=len(z), con=z.bruto[z.alto == 1].mean(), sin=z.bruto[z.alto == 0].mean(), dif=z.bruto[z.alto == 1].mean() - z.bruto[z.alto == 0].mean(), t=t(w), costo=z.costo.mean(), neto_con=(z.bruto - z.costo)[z.alto == 1].mean(), t_neto=t((z.bruto - z.costo)[z.alto == 1].groupby(z.dia[z.alto == 1]).mean())))
    L = pd.DataFrame(L); L.round(4).to_csv(AQ / "PREDICCION.csv", index=False); print(L[L.hora == "todas"].round(3).to_string(index=False)); print("\nPor hora, los que deciden"); print(L[(L.grupo == "sin metales (decide)") & (L.hora != "todas")].round(3).to_string(index=False)); print("\nComprimido por grupo y hora: neto con"); x = L[L.rasgo == "comprimido"]; print(x.pivot_table(index="grupo", columns="hora", values="neto_con").round(3).to_string()); print(x.pivot_table(index="grupo", columns="hora", values="t_neto").round(1).to_string())
    P = N.futuro("GC", Path(sys.argv[1])); f, j, l = N.madrugada(P); FIN = N.m("16:30") - M0; b = N.ops(P, f, j, l, FIN, .75); q = N.picos(P.h15, P.l15, P.u, P.cad, f, np.nan_to_num(b.ent.to_numpy()), b.pe.to_numpy(), l, 8, .25); u = P.u[f]; con = q[:, 5] > np.nanmedian(q[:, 5]); R = []
    for i in np.flatnonzero(con & np.isfinite(b.bruto)):           # oro: ¿la ganancia viene de cruzar el pico?
        nv = b.pe[i] + l[i] * q[i, 9] * u[i]; e = int(b.ent[i]); X = P.H[f[i]] * l[i] if l[i] > 0 else P.L[f[i]] * l[i]; w = np.flatnonzero(X[e:FIN - 5] > nv * l[i]); R.append((q[i, 9], w[0] + e if len(w) else -1, l[i] * (P.F[f[i], FIN] - nv) / u[i] if len(w) else np.nan, b.bruto[i]))
    R = pd.DataFrame(R, columns=["dist", "cruce", "desde_cruce", "todo"]); z = R.cruce > 0; print(f"\nOro con picos: {len(R)} operaciones; cruza el pico {z.mean():.2f}; distancia media {R.dist.mean():.3f}; hora mediana {int(R.cruce[z].median()) + M0} min; desde el cruce hasta 16:30 {R.desde_cruce[z].mean():+.3f} (t {t(R.desde_cruce[z]):.1f}); la regla entera {R.todo.mean():+.3f}; las que no cruzan {R.todo[~z].mean():+.3f}")
