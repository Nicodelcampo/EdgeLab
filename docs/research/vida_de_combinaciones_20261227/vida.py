"""K68: sin futuros. ¿Las reglas con más factores son azar, o son ciertas y duran menos? Ocho tesis en acciones, cada una con un hecho y cuatro condiciones, contra las demás acciones del mismo día. Uso: vida.py PANEL.npz"""
import itertools, sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "bnf_desviacion_20261227"))
import acciones as A
REP = 400; g = np.random.default_rng(11)
def rodar(x, n, tramo, f="sum", minimo=None):
    y = np.full(x.shape, np.nan, np.float32)
    for t in np.unique(tramo): q = tramo == t; y[q] = getattr(pd.DataFrame(x[q]).rolling(n, min_periods=minimo or n), f)().to_numpy(np.float32)
    return y
def piezas(S, UF, UC):
    S.R.clear(); S.noche = S.mnoche = S.e = S.s = S.dev0 = None
    T = S.tramo; c, o, h, l = S.c, S.o, S.h, S.l; a = A.corre(c[::-1], 1)[::-1]; a[np.r_[True, T[1:] != T[:-1]]] = np.nan; r = c / a - 1; nv = S.dv / S.dvp; pos = S.pos; r5, r20, r60 = (np.expm1(rodar(np.log1p(r), n, T)) for n in (5, 20, 60)); u = np.where(S.uni, 1.0, np.nan).astype(np.float32); m = np.nanmean(np.clip(r, -.3, .3) * u, 1); mm = pd.Series(np.cumsum(np.nan_to_num(m))); arr = (mm > mm.rolling(60, min_periods=40).mean()).to_numpy()[:, None]; m5 = pd.Series(m).rolling(5).sum().to_numpy()[:, None]; hun = S.hund[-.1][:, None]; salto = o / a - 1; vol = rodar(r, 20, T, "std", 15)
    pct = lambda x: pd.DataFrame(np.where(S.uni, x, np.nan)).rank(axis=1, pct=True).to_numpy(np.float32); pr60, pvol = pct(r60), pct(vol); rng10 = rodar(h, 10, T, "max") / rodar(l, 10, T, "min") - 1; ang = pct(rng10 / (vol * 10 ** .5)); max20 = c >= rodar(c, 20, T, "max"); techo = rodar((pos > 2 / 3).astype(np.float32), 5, T); v5 = rodar(nv, 5, T, "mean"); t = np.ones_like(S.uni)
    hechos = {"Venta obligada": (1, S.z <= -2), "Mala noticia propia": (-1, r <= -.05), "Pausa en tendencia": (1, pr60 > 2 / 3), "Euforia agotada": (-1, S.dev >= .2), "Salida de la calma": (1, max20), "Comprador callado": (1, techo >= 4), "Rezagada que alcanza": (1, (m5 >= .02) & (r5 <= 0)), "Rebote sin comprador": (-1, (r >= .03) & (S.dev < 0))}
    cond = {"muchas hundidas": (hun > .1) & t, "pocas hundidas": (hun < .05) & t, "volumen x2": nv > 2, "volumen x3": nv > 3, "volumen x1,5": nv > 1.5, "poco volumen": nv < .9, "cierra en mitad alta": pos > .5, "cierra en mitad baja": pos < .5, "cierra cerca del piso": pos < .2, "cierra cerca del techo": pos > .8, "abre sin salto": salto > -.02, "abre con salto abajo": salto < -.02, "cayó en 5 días": r5 < -.03, "mercado en alza": arr & t, "mercado en baja": ~arr & t, "volatilidad baja": pvol < .4, "volatilidad alta": pvol > .7, "subió 30 % en 20": r20 > .3, "cayó 15 % en 20": r20 < -.15, "rango angosto": ang < .33, "quieta en 5 días": abs(r5) < .02, "volumen de 5 alto": v5 > 1.1, "tendencia de 60": r60 > .1, "no hundida": S.dev > -.05}
    razon = {"Venta obligada": ("muchas hundidas", "volumen x2", "cierra en mitad alta", "abre sin salto"), "Mala noticia propia": ("abre con salto abajo", "volumen x3", "cierra cerca del piso", "pocas hundidas"), "Pausa en tendencia": ("cayó en 5 días", "poco volumen", "mercado en alza", "volatilidad baja"), "Euforia agotada": ("volumen x3", "cierra cerca del piso", "subió 30 % en 20", "volatilidad alta"), "Salida de la calma": ("rango angosto", "volumen x1,5", "cierra cerca del techo", "mercado en alza"), "Comprador callado": ("quieta en 5 días", "volumen de 5 alto", "mercado en baja", "volatilidad baja"), "Rezagada que alcanza": ("tendencia de 60", "poco volumen", "cierra cerca del techo", "no hundida"), "Rebote sin comprador": ("cayó 15 % en 20", "poco volumen", "cierra en mitad baja", "pocas hundidas")}
    return {k: (sg, np.asarray(v)[UF, UC]) for k, (sg, v) in hechos.items()}, {k: np.asarray(v)[UF, UC] for k, v in cond.items()}, razon
def series(S, plazo, RR, PZ, UF, UC):
    """Una fila por regla: media diaria del exceso (con signo de la tesis). Cada operación se acota a ±30 % para que una sola no mande."""
    H, K, Z = PZ; R = np.clip(RR[plazo] - S.MR[plazo][:, None], -.3, .3); ok = np.isfinite(R[UF, UC]); f, R = UF[ok], R[UF[ok], UC[ok]]; T = len(S.dias); K = {k: v[ok] for k, v in K.items()}; F, D, N = [], [], []; nom = list(K)
    for te, (sg, h) in H.items():
        b = np.flatnonzero(h[ok]); fb, rb = f[b], R[b] * sg
        otros = [k for k in nom if k not in Z[te]]; juegos = [("con razón", Z[te])] + [("al azar", tuple(g.choice(otros, 4, replace=False))) for _ in range(6)]; visto = set()
        for tipo, js in juegos:
            M = [K[k][b] for k in js]
            for n in range(5):
                for sub in itertools.combinations(range(4), n):
                    cl = frozenset(js[i] for i in sub)
                    if cl in visto: continue
                    visto.add(cl); m = np.ones(len(b), bool)
                    for i in sub: m &= M[i]
                    cu = np.bincount(fb[m], minlength=T); F.append((te, tipo if n else "con razón", n + 1, " + ".join(sorted(cl)), int(cu.sum()))); D.append(np.divide(np.bincount(fb[m], rb[m], T), cu, out=np.full(T, np.nan), where=cu > 0)); N.append(cu)
    return pd.DataFrame(F, columns=["tesis", "tipo", "factores", "condiciones", "ops"]), np.array(D, np.float32), np.array(N, np.int32)
def main():
    S = A.Panel(sys.argv[1]); RR = {p: S.R[p] for p in (1, 3)}; UF, UC = np.nonzero(S.uni); PZ = piezas(S, UF, UC); fe = pd.to_datetime(pd.Series(S.dias).astype(str))
    for p in (1, 3):
        F, D, N = series(S, p, RR, PZ, UF, UC); print("plazo", p, F.groupby(["tipo", "factores"]).agg(reglas=("ops", "size"), ops=("ops", "median")).T.to_string()); np.savez(f"/dev/shm/bnf/VIDA{p}.npz", D=D, N=N, dias=S.dias, semana=((fe - pd.Timestamp("2003-01-06")).dt.days // 7).to_numpy(), desc=S.desc); F.to_csv(f"/dev/shm/bnf/VIDA{p}.csv", index=False)
if __name__ == "__main__": main()
