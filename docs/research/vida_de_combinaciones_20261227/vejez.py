"""K68: sin futuros. ¿Lo que agregan las condiciones envejece más rápido con más factores? Cociente lejos (más de 2 años) sobre cerca (hasta 1 año), y el azar repartiendo la cantidad de factores entre reglas de la misma tesis. Uso: vejez.py"""
import numpy as np
import analiza as Z
def main():
    g = np.random.default_rng(3)
    for pl in (1, 3):
        d = Z.Datos(pl, True); act = d.act.astype(float); PS, QS = [], []
        A, B, a, b = d.X @ d.G[0], d.X @ d.G[1], act @ d.G[0], act @ d.G[1]; dist = abs(d.S[:, None] - d.S[None]); oa, ob = a >= 3, b >= 3
        for t in ((dist <= 2) & (dist >= (0 if pl == 1 else 1)), dist >= 4): PS.append(np.einsum("ri,ij,rj->r", A * oa, t.astype(float), B * ob)); QS.append(np.einsum("ri,ij,rj->r", a * oa, t.astype(float), b * ob))
        P, Q = np.array(PS), np.array(QS); f = d.F.factores.to_numpy(); te = d.F.tesis.to_numpy(); C = lambda q: P[:, q].sum(1) / Q[:, q].sum(1); coc = lambda q: (lambda c: c[1] / c[0])(C(q)); cor, lar = f == 2, f >= 4
        real = coc(cor) - coc(lar); nu = []
        for _ in range(3000):
            h = f.copy()
            for t in np.unique(te): q = np.flatnonzero(te == t); h[q] = g.permutation(h[q])
            nu.append(coc(h == 2) - coc(h >= 4))
        print("plazo", pl, "queda después de 2 años (en fuerza):", {n: round(float(np.sqrt(max(coc(q), 0))), 2) for n, q in (("2 factores", cor), ("3", f == 3), ("4 y 5", lar))}, "diferencia", round(real, 3), "p", np.mean(np.array(nu) >= real))
        for t in np.unique(te): q = te == t; c = C(q); print("   ", t, "cerca", round(Z.raiz(c[0]), 3), "lejos", round(Z.raiz(c[1]), 3))
if __name__ == "__main__": main()
