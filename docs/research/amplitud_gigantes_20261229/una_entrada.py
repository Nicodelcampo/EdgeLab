"""K68: no aplica, fondos sin contratos. Tercera tanda de IDEAS.md: BANDA, UNA_ENTRADA, EN_APALANCADO y LAS_DOS. La señal es la de medir.py, sin tocar.
Uso: una_entrada.py CARPETA (la de bajar_fondos.py) -> UNA_ENTRADA.csv"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir as M
from canastas import CAN, IND, dentro, fila
APAL = {"GDX": ("NUGT", "DUST"), "GDXJ": ("JNUG", "JDST")}; P = [f"p{i}" for i in range(100)]


def primera(p):
    """la primera señal del día se sostiene hasta el cierre."""
    h = p != 0; k = h.argmax(2); v = np.take_along_axis(p, k[..., None], 2); return np.where(np.arange(p.shape[2]) >= k[..., None], v, 0.) * h.any(2)[..., None]


def par(pos, sube, baja, w):
    """la misma posición comprando el fondo que sube 2 o 3 veces, o el que baja 2 o 3 veces."""
    b = c = 0
    for q, (px, cos) in ((np.maximum(pos, 0), sube), (np.maximum(-pos, 0), baja)): x = M.bandas(q, px, w, cos, None); b, c = b + x[0], c + x[1]
    return b, c


def uno(a):
    car, y, m = a; ant = M.anterior(y, m); F = [car / "m_{}{:02d}.npz".format(*x) for x in (ant, (y, m))]; out = []
    if not all(f.exists() for f in F): return out
    X, Y = (dict(np.load(f)) for f in F); n0 = X["A"].shape[2]; ses = Y["ses"]; d = np.arange(n0, n0 + len(ses)); rng = np.random.default_rng(y * 100 + m)
    junta = lambda s: np.concatenate([z["A"][:, z["tk"] == s] for z in (X, Y)], 2).astype("f8")
    for s in CAN + IND:
        if s not in X["tk"] or s not in Y["tk"]: continue
        esta = dentro(car, ant, s)
        if not esta and s not in APAL: continue
        o, c, dv, px, cf, o0, cl, pc, sp, g, S, rm, cos, H, dec = M.base(junta(s)); p, _ = M.senal(o0, pc, cf, c, dv, dec, S, H); w = 1 / rm; tarde = np.minimum(M.HORAS + 1, 389); V = {}
        for n, q in (("BANDA", p), ("UNA_ENTRADA", primera(p))):
            V[n] = [lambda z, t, w=w: M.bandas(z, px[:, :, t], w, cos, None)[:2], q]
            if s in APAL and all(k in z["tk"] for k in APAL[s] for z in (X, Y)):
                L = 3 if (y, m) < (2020, 4) else 2; B = [M.base(junta(k)) for k in APAL[s]]
                V[{"BANDA": "EN_APALANCADO"}.get(n, "LAS_DOS")] = [lambda z, t, B=B, L=L: par(z, (B[0][3][:, :, t], B[0][12]), (B[1][3][:, :, t], B[1][12]), w / L), q]
        for n, (f, q) in V.items():
            b, k = f(q, M.HORAS); bt = f(q, tarde)[0]; pl = []
            for _ in P: z = q.copy(); z[:, d] = np.roll(q[:, d], rng.integers(1, len(d)), 1); pl.append(f(z, M.HORAS)[0][0, d])
            v = np.isfinite(b[0, d]) & np.isfinite(k[0, d]) & np.isfinite(w[0, d]); out += [(n, s, int(ses[i]), b[0, d[i]], k[0, d[i]], bt[0, d[i]], (q[0, d[i]] != 0).any() * 1., esta, *(x[i] for x in pl)) for i in np.flatnonzero(v)]
    return out


def main():
    car = Path(sys.argv[1])
    with ProcessPoolExecutor(3) as ex: Z = [r for z in ex.map(uno, [(car, *x) for x in M.meses_desc()]) for r in z]
    T = pd.DataFrame(Z, columns=["v", "s", "fecha", "bruto", "costo", "tarde", "cambios", "esta"] + P); T.to_pickle(car / "una.pkl"); f = []
    for v in ("BANDA", "UNA_ENTRADA", "EN_APALANCADO", "LAS_DOS"):
        for n, l in (("MINERAS", ["GDX", "GDXJ"]), ("GDX", ["GDX"]), ("GDXJ", ["GDXJ"]), ("GDX TODO MES", ["GDX"]), ("GDXJ TODO MES", ["GDXJ"]), ("QQQ", ["QQQ"]), ("SPY", ["SPY"]), ("OTRAS 18", [k for k in CAN if k not in APAL])):
            for e, a, b in (("todo", 0, 3e7), ("hasta 2017", 0, 20179999), ("desde 2018", 2018e4, 3e7), ("desde 2022", 2022e4, 3e7)):
                k = T[(T.v == v) & T.s.isin(l) & (T.esta | n.endswith('TODO MES')) & (T.fecha > a) & (T.fecha < b)].groupby("fecha").mean(numeric_only=True)
                if len(k) > 60: r = fila(n, e, k); ne = k.bruto - 2 * k.costo; f.append(dict(version=v, **r, sharpe_costo_doble=ne.mean() / ne.std() * 252 ** .5, opera=k.cambios.mean()))
    F = pd.DataFrame(f).round(3); F.to_csv(Path(__file__).resolve().parent / "UNA_ENTRADA.csv", index=False); print(F.to_string())


if __name__ == "__main__": main()
