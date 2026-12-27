"""Balances intradía sin ruptura. Uso: lados.py <tmp> <eleccion|reserva|tercero> [salida.csv]. Entradas a la apertura del minuto siguiente a la señal."""
# K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`.
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ.parent / "acciones_rupturas_picos_20261226"))
import congelar as K
M = K.M; HOR = {"09:35": 5, "10:00": 30, "10:30": 60, "11:30": 120, "13:30": 240}


def abrir(tmp, cual):
    G = K.abrir(tmp, cual); x = G["x"]; q = ((x.pos <= 40) & (x.dia >= 20040901)).to_numpy(); G["x"] = x[q].reset_index(drop=True); [G.__setitem__(k, G[k][q]) for k in ("p", "v", "pic")]; x = G["x"]; x["bal"], cap, _ = K.W.fundamentales(tmp, x); x["cap"] = cap; x["salto"] = (x.base / x.ay - 1) / x.atr; tp = np.nan_to_num(G["p"][:, 1:4].mean(1), nan=1.); v = G["v"] + 1e-9; G["vw"] = (tp * v).cumsum(1) / v.cumsum(1); return G


def entrada(G, lado, j, tarde=0):
    """lado -1/0/1 y minuto de entrada por acción; saca los cortos que la SSR no deja."""
    n = len(lado); j = np.minimum(np.where(np.isfinite(j), j, 0).astype(int) + tarde, 388); lm = np.minimum.accumulate(G["p"][:, 2], 1)[np.arange(n), np.maximum(j - 1, 0)]; mal = (lado == 0) | ~np.isfinite(lado) | ((lado < 0) & (lm <= G["x"].ssr.to_numpy())); e = np.full((n, 3), np.nan); k = ~mal; e[k, 0] = lado[k]; e[k, 1] = j[k]; e[k, 2] = G["p"][k, 0, j[k]]; return e


def reglas(G):
    """nombre -> (lado, minuto). Todo con velas cerradas antes del minuto de entrada."""
    x, p, vw = G["x"], G["p"], G["vw"]; n = len(x); at = x["at"].to_numpy(); s = np.sign(x.salto.to_numpy()); c = p[:, 3]; R = {}
    for h, j in HOR.items():
        d = np.sign(c[:, j - 1] - p[:, 0, 0]); jj = np.full(n, float(j)); R[f"sigue el salto {h}"] = (s, jj); R[f"sigue lo hecho {h}"] = (d, jj)
        if j in (30, 60, 120): R[f"salto confirmado {h}"] = (np.where(d == s, s, 0), jj); R[f"salto fallado, hacia donde va {h}"] = (np.where(d == -s, d, 0), jj)
    dv = (c - vw) / at[:, None]; w = s[:, None] * dv; lejos = np.maximum.accumulate(w, 1) >= .25; toca = lejos & (w <= 0); toca[:, :5] = False; toca[:, 330:] = False; R["retroceso al VWAP, a favor del salto"] = (np.where(toca.any(1), s, 0), toca.argmax(1) + 1.)
    for z in (.5, 1.): f = np.abs(dv) >= z; f[:, :30] = False; f[:, 270:] = False; k = f.argmax(1); R[f"estirón {z} ATR del VWAP, a favor"] = (np.where(f.any(1), np.sign(dv[np.arange(n), k]), 0), k + 1.)
    for h, j in (("15:00", 330), ("15:30", 360)): R[f"último tramo {h}, sigue el día"] = (np.sign(c[:, j - 1] - p[:, 0, 0]), np.full(n, float(j))); R[f"último tramo {h}, sigue el salto"] = (s, np.full(n, float(j)))
    return R


def filtros(G, lado):
    x = G["x"]; r = lambda c: x[c].where(x.bal == 1).rank(pct=True); a = np.abs(x.salto); H = {}
    for nm, v in (("salto", a), ("volumen de apertura", x.rv5), ("volumen previo", x.rvpre), ("tamaño", x.dv14), ("costo", x.costo)): q = v.where(x.bal == 1).rank(pct=True).to_numpy(); H |= {f"{nm}: bajo": q <= 1 / 3, f"{nm}: medio": (q > 1 / 3) & (q <= 2 / 3), f"{nm}: alto": q > 2 / 3}
    s = np.sign(x.salto).to_numpy(); H |= {"salto a favor de los 20 días": s * x.r20.to_numpy() > 0, "salto en contra de los 20 días": s * x.r20.to_numpy() < 0, "compra": lado > 0, "venta": lado < 0, "salto arriba": s > 0, "salto abajo": s < 0}; return H


def fila(G, T, q, n, T1=None):
    """Por día. neto contra 1 lado y, aparte, exceso contra el S&P."""
    x = G["x"]; k = q & np.isfinite(T.r).to_numpy(); d = pd.DataFrame(dict(d=x.dia[k], r=T.r[k], n=T.r[k] - x.costo[k], e=T.r[k] - T.mk[k] - x.costo[k], n1=(T1.r - x.costo)[k] if T1 is not None else np.nan)).groupby("d").mean()
    if len(d) < 30: return dict(regla=n, ops=int(k.sum()), dias=len(d))
    y = d.index // 100 % 2 == 1; return dict(regla=n, ops=int(k.sum()), dias=len(d), bruto=d.r.mean(), neto=d.n.mean(), t=M.t(d.n), sin_sp=d.e.mean(), t_sp=M.t(d.e), tarde=d.n1.mean(), sin10=np.sort(d.n)[:-10].mean(), impar=d.n[y].mean(), par=d.n[~y].mean(), desde17=d.n[d.index > 20170101].mean())


if __name__ == "__main__":
    tmp, cual = sys.argv[1:3]; G = abrir(tmp, cual); x = G["x"]; b = (x.bal == 1).to_numpy(); o = (x.bal == 0).to_numpy(); L = []; pd.set_option("display.width", 240); pd.set_option("display.max_rows", 200); print(cual, "acciones-día con balance", b.sum(), "días", x.dia[b].nunique(), "costo", x.costo[b].mean().round(1))
    for nm, (s, j) in reglas(G).items():
        for sg, sn in ((1, ""), (-1, " AL REVÉS")):
            e, e1 = entrada(G, sg * s, j), entrada(G, sg * s, j, 1)
            for sal, kw in (("cierre", {}), ("cierre sin stop", dict(st=99.)), ("12:00", dict(fin=150))):
                if sal == "12:00" and not (np.nanmax(j) < 150): continue
                T, T1 = M.simular(G, ent=e, **kw)[0], M.simular(G, ent=e1, **kw)[0]; r = fila(G, T, b, nm + sn, T1); z = fila(G, T, o, ""); L.append(dict(salida=sal, **r, sin_balance=z.get("neto"), t_sin_bal=z.get("t")))
    L = pd.DataFrame(L).sort_values("t", ascending=False); L.round(2).to_csv(sys.argv[3], index=False); print(len(L), "variantes"); print(L.head(28).round(1).to_string(index=False)); print(L[L.regla.str.contains("sigue|confirmado|fallado") & (L.salida == "cierre")].sort_values("regla")[["regla", "ops", "bruto", "neto", "t", "sin_sp", "t_sp", "sin_balance"]].round(1).to_string(index=False))
