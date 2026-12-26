"""Pruebas del motor antes de mirar resultados: (1) rehace a mano, sin numba y con otro código, una muestra de operaciones; (2) borrar el futuro no cambia lo decidido; (3) en precio al azar el bruto es cero o apenas menos.

K68: excluye — usa los tramos de motor.velas."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor as M  # noqa: E402


def a_mano(B, F, w, alto, N, tick, fr):
    """Niveles, entradas y dos salidas de una fila, con numpy simple. Devuelve dict comparable."""
    f = F.iloc[w]; s = f.lado; j = int(f.j); t = B["tramo"]; o, c = s * B["o"], s * B["c"]; h, l = (B["h"], B["l"]) if s > 0 else (-B["l"], -B["h"]); ip, iq = j - int(f.v_aleja) - int(f.v_pierna), j - int(f.v_aleja)
    assert l[ip] == f.P and h[iq] == f.Q and l[ip:j + 1].min() == f.P and h[ip + 1:j + 1].max() == f.Q; D = f.Q - f.P; lo, hi = f.P - alto * D, f.Q + alto * D
    i = j; n = 0
    while i >= 0 and t[i] == t[j] and i >= j - M.TOPE:
        n += (l[i] >= lo) and (h[i] <= hi)
        if n == N: break
        i -= 1
    if n < N: return None
    K = int(min(100, max(20, round((hi - lo) / tick)))); g = np.linspace(lo, hi, K + 1); x0, x1 = l[i:j + 1, None] - tick / 2, h[i:j + 1, None] + tick / 2
    p = (np.clip(np.minimum(x1, g[1:]) - np.maximum(x0, g[:-1]), 0, None) / (x1 - x0) * B["v"][i:j + 1, None]).sum(0); u = np.arange(K); sd = .025 * K; W = np.exp(-.5 * ((u[:, None] - u) / sd) ** 2) * (np.abs(u[:, None] - u) <= int(3 * sd) + 1); p = (W @ p) / W.sum(1)
    R = {"suave": p, "lo": lo, "paso": (hi - lo) / K, "desde": i}
    for e in M.ENTRADAS:
        k = int(f[f"k{e}"])
        if k < 0: continue
        fin = np.flatnonzero((B["ses"] == B["ses"][j]) & (B["min"] >= 1315 - 955 % B.get("tf", 1))); fin = fin[0] if len(fin) else np.flatnonzero(B["ses"] == B["ses"][j])[-1]; pe = f[f"e{e}"]
        antes = slice(j + 1, k); assert not (h[antes] >= f.piso).any() and k - j <= M.ESPERA + 1 and B["ses"][k] == B["ses"][j]
        if e == "A": assert l[k] <= pe - tick + 1e-9 and not (l[antes] <= pe - tick - 1e-9).any() and not (h[antes] > f.Q).any()
        else: assert pe == o[k] and c[k - 1] > f.vahn and (l[iq + 1:k - 1] <= (f.vahf if e == "B1" else f.pf)).any()
        rk = max(.5 * D, M.STOP_MIN * fr); sal = None                # stop 0,5 D, objetivo la zona
        for q in range(k, fin):
            if l[q] <= pe - rk + 1e-12: sal = min(pe - rk, o[q]) if not (e == "A" and q == k) else pe - rk; break
            if h[q] >= f.piso + tick - 1e-12 and not (e == "A" and q == k): sal = f.piso; break
        R[e] = (o[fin] if sal is None else sal) - pe
    return R


def c_a_mano(B, F, G, w, T, x, tick, fr):
    """Primera vela que cumple la densidad, buscada con numpy simple, y salida con stop 0,5 D y objetivo la zona."""
    f = F.iloc[w]; s = f.lado; j = int(f.j); o, c = s * B["o"], s * B["c"]; h, l = (B["h"], B["l"]) if s > 0 else (-B["l"], -B["h"]); iq = j - int(f.v_aleja); ip = iq - int(f.v_pierna)
    ses = np.flatnonzero(B["ses"][j:j + 1500] == B["ses"][j]) + j; fin = next((q for q in ses if B["min"][q] >= 1315 - 955 % B.get("tf", 1)), ses[-1]); corte = next((q for q in ses if B["min"][q] >= 360 + 930), ses[-1]) - 1; k = -1
    for q in range(j + 1, min(j + M.ESPERA, fin, corte)):
        if h[q] >= f.piso or h[q] > f.Q: break
        if q - T < j: continue
        u = q - T + 1; antes = l[iq:u]; iR = iq + int(antes.argmin()); ref = (iR - ip + 1) / (f.D + f.Q - antes.min())
        if T / max(np.ptp(np.r_[h[u:q + 1], l[u:q + 1]]), tick) >= M.VECES * ref and f.piso - c[q] >= x * f.D and q + 1 < fin and o[q + 1] < f.piso: k = q + 1; break
    if k < 0: return int(f.kC) < 0
    pe, rk, sal = o[k], max(.5 * f.D, M.STOP_MIN * fr), None
    for q in range(k, fin):
        if l[q] <= pe - rk + 1e-12: sal = min(pe - rk, o[q]); break
        if h[q] >= f.piso + tick - 1e-12: sal = f.piso; break
    return k == f.kC and abs((o[fin] if sal is None else sal) - pe - G[w, 3, 0]) < 1e-5 * abs(pe) * .02 + 1e-3 * abs(G[w, 3, 0])


def azar(B, semilla):
    """Mismas velas (tamaño, mechas, volumen, horarios), pero el signo de cada una sorteado: sin ventaja posible."""
    g = np.random.default_rng(semilla); s = g.choice([-1., 1.], len(B["c"])); o, h, l, c, t = (B[k] for k in ("o", "h", "l", "c", "tramo")); nue = np.r_[True, t[1:] != t[:-1]]; sg = g.choice([-1., 1.], len(o)); salto = np.where(nue, 0, (o - np.r_[o[0], c[:-1]]) * sg)
    C = 1e4 + np.cumsum(salto + s * (c - o)); O = C - s * (c - o); up, dn = h - o, o - l; H = O + np.where(s > 0, up, dn); L = O - np.where(s > 0, dn, up); return {**B, "o": O, "h": H, "l": L, "c": C}


if __name__ == "__main__":
    sym = sys.argv[1]; tick, fr = M.costos.tick_size(sym), M.costos.friccion_rt_puntos(sym); B = M.agrupar(M.velas(sym), int(sys.argv[2]) if len(sys.argv) > 2 else 1); out = {}
    X = M.correr(sym, B, defs=[(0., 240, .1), (.5, 60, .25)]); g = np.random.default_rng(1); mal = n = 0
    for (alto, N, r), (F, G, K) in X.items():
        si = np.flatnonzero(F.pf.notna())
        for w in g.choice(si, min(150, len(si)), replace=False):
            R = a_mano(B, F, w, alto, N, tick, fr); f = F.iloc[w]; paso = R["paso"]; q = lambda k: int(round((f[k] - R["lo"]) / paso - .5)); a, b, v = q("pf"), q("pn"), q("valle"); s = R["suave"]
            assert b - a > .1 * len(s) and abs(s[v] - s[a:b + 1].min()) < 1e-6 * s.max() and s[v] <= .9 * min(s[a], s[b]) + 1e-9 and s[a] >= s[max(a - 1, 0)] and s[b] >= s[max(b - 1, 0)]
            for ie, e in enumerate(M.ENTRADAS):
                if e in R: n += 1; mal += abs(R[e] - G[w, ie, 3, 0]) > 1e-3 * max(1, abs(R[e])) * (1 if sym != "6J" else 1e-6)
    out["a_mano"] = dict(operaciones=n, distintas=int(mal))
    for (T, x, r), (F, G, K) in M.correr_c(sym, B).items():
        if r == .1: si, no = np.flatnonzero(F.kC >= 0), np.flatnonzero(F.kC < 0); w = np.r_[g.choice(si, min(60, len(si)), replace=False), g.choice(no, min(40, len(no)), replace=False)]; out[f"C_a_mano_{T}_{x}"] = dict(filas=len(w), distintas=int(sum(not c_a_mano(B, F, G, q, T, x, tick, fr) for q in w)))
    cut = int(len(B["c"]) * .6); B2 = {k: v[:cut] if isinstance(v, np.ndarray) else v for k, v in B.items()}; Y = M.correr(sym, B2, defs=[(0., 240, .1)])[(0., 240, .1)][0]; F = X[(0., 240, .1)][0]; a = F[F.j < cut - 2000].reset_index(drop=True); b = Y[Y.j < cut - 2000].reset_index(drop=True); cols = ["lado", "j", "P", "Q", "piso", "valle", "vahn", "pf", "juntas25", "kA", "eA", "kB1", "kB2"]
    a, b = (x.sort_values(["lado", "j", "toca", "piso"])[cols].to_numpy(float) for x in (a, b)); out["sin_futuro"] = dict(filas=len(a), iguales=bool(a.shape == b.shape and np.allclose(a, b, equal_nan=True, rtol=0, atol=1e-9)))
    Z = azar(B, 3); W = M.correr(sym, Z, tick, fr, defs=[(0., 240, .1)])[(0., 240, .1)]; Wc = M.correr_c(sym, Z, tick, fr); out["azar"] = {}
    for ie, e in enumerate((*M.ENTRADAS, "C20", "C60")):
        G, K = (W[1][:, ie], W[2][:, ie]) if ie < 3 else Wc[(M.TS[ie - 3], .25, .1)][1:]; x = (G / K[:, :, None])[:, 3, [0, 7, 9]]; out["azar"][e] = [dict(n=int(np.isfinite(v).sum()), bruto_R=round(float(np.nanmean(v)), 4), t=round(float(np.nanmean(v) / np.nanstd(v) * np.isfinite(v).sum() ** .5), 1)) for v in x.T]
    print(json.dumps(out, ensure_ascii=False))
