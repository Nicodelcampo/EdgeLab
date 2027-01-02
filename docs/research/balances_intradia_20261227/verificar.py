"""Recalcula las reglas 3 y 4 vela por vela, sin usar el simulador, y revisa la hora de presentación y el futuro. Uso: verificar.py <tmp>."""
# K68: no aplica — acciones al contado.
import json, sys
import numpy as np, pandas as pd
import lados as Z
M = Z.M; tmp = sys.argv[1]; c = json.loads((Z.AQ / "CONGELADO.json").read_text()); e = pd.read_parquet(f"{tmp}/f/earn.parquet"); a = pd.to_datetime(e.accepted_et); d8 = a.dt.strftime("%Y%m%d").astype(int); w = a.dt.hour < 10; w930 = (a.dt.hour * 60 + a.dt.minute) < 570; h10, h930 = (set(zip(e.ticker[q], d8[q])) for q in (w, w930)); tot = {}


def mano(p, at, s, ssr):
    """Entra a la apertura del minuto 5; stop de 1 ATR o el salto; sale al último cierre."""
    if not np.isfinite(p[0, 5]) or s == 0 or (s < 0 and np.nanmin(p[2, :5]) <= ssr): return np.nan
    en = p[0, 5]; st = en - s * at
    for i in range(5, 390):
        o, h, l = p[:3, i]
        if not np.isfinite(o): continue
        if s * (o - st) <= 0 and i > 5: return 1e4 * s * (o / en - 1)
        if (l <= st if s > 0 else h >= st): return 1e4 * s * (st / en - 1)
    return 1e4 * s * (p[3][np.isfinite(p[3])][-1] / en - 1)


for g in ("eleccion", "reserva", "tercero"):
    G = Z.abrir(tmp, g); x = G["x"]; R = Z.reglas(G); b = (x.bal == 1).to_numpy(); k10, k930 = (np.array([(t, d) not in h for t, d in zip(x.tk, x.dia)]) for h in (h10, h930)); s = np.sign(x.salto.to_numpy()); gr = np.abs(x.salto.to_numpy()) > c["grande"]
    ve = np.sign(G["p"][:, 3, 4] - G["p"][:, 0, 0]); I = dict(P=G["p"].copy()); G2 = {**G, "p": G["p"].copy()}; G2["p"][:, :, 6:] *= 1.07; R2 = Z.reglas({**G2, "vw": G["vw"]})
    for n, nm, lado, q in (("3", "sigue el salto 09:35", s, b & gr), ("4", "sigue lo hecho 09:35", ve, b & k10), ("4 con el corte a las 09:30", "sigue lo hecho 09:35", ve, b & k930)):
        T = M.simular(G, ent=Z.entrada(G, *R[nm]))[0]; i = np.flatnonzero(q); y = np.array([mano(G["p"][j], x["at"].iat[j], lado[j], x.ssr.iat[j]) for j in i]); r = T.r.to_numpy()[i]; tot.setdefault(n, []).append(pd.DataFrame(dict(dia=x.dia.to_numpy()[i], r=r, y=y, costo=x.costo.to_numpy()[i], cambia=np.nan_to_num(R[nm][0][i]) != np.nan_to_num(R2[nm][0][i]))))
for n, L in tot.items():
    z = pd.concat(L); f = np.isfinite(z.r); m = (z.y - z.costo).groupby(z.dia).mean().dropna(); o = (z.r - z.costo).groupby(z.dia).mean().dropna(); print(f"regla {n}: motor {f.sum()} ops, a mano {np.isfinite(z.y).sum()}; distintas en más de 1 pb {(np.abs(z.r - z.y) > 1).sum()}; neto motor {o.mean():+.2f} (t {M.t(o):.2f}), a mano {m.mean():+.2f} (t {M.t(m):.2f}); señales que cambian al alterar lo posterior {int(z.cambia.sum())}")
