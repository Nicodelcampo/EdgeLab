"""Por año, vecinos y control de entrada al azar de la regla del autor y del estiramiento con RSI extremo; traslado a 6B y 6J. Sólo DESC."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

import medir as V

REGLAS = {"autor_fuera_rsi": dict(lados=(-1,), ancla="03:00", k=0.75, g=4, d=(19, 23), tp=1.0, stop=2.0), "autor_giro_rsi": dict(lados=(-1,), ancla="03:00", k=0.75, g=2, d=(19, 23), tp=1.0, stop=2.0),
          "estirado_1.5": dict(lados=(-1, 1), ancla="03:00", k=1.5, g=5, d=(23, 35), tp=1.0, stop=0.0), "estirado_1.0": dict(lados=(-1, 1), ancla="03:00", k=1.0, g=5, d=(19, 27), tp=1.0, stop=0.0)}


def una(M, P, tick, r7, q):
    W, S = V.bandas(M, M.col((int(q["ancla"][:2]) + 1) * 60), tick); X = []
    for lado in q["lados"]:
        O, C = lado * P[0], lado * P[3]; H, L = (P[1], P[2]) if lado > 0 else (-P[2], -P[1])
        x = V.correr(O, H, L, C, lado * W, q["k"] * S, r7 if lado > 0 else 100 - r7, q["g"], M.col(420), M.col(840), M.col(995), *q["d"], q["tp"], q["stop"]); X.append(np.c_[x, np.full(len(x), lado)])
    return np.concatenate(X)


def azar(M, P, x, fin, reps=200):
    """Mismo minuto, lado, objetivo y stop inicial, en otra sesión de la misma época elegida al azar: media bruta de cada sorteo (sin mover el objetivo)."""
    rng = np.random.default_rng(7); m = []; viejo = M.ses < 20200101; G = {b: np.flatnonzero(viejo == b) for b in (True, False)}; O, H, L = P[:3]
    for _ in range(reps):
        b = []
        for i, e, d, _, ini, _, g in x:
            s = rng.choice(G[bool(viejo[int(i)])]); e = int(e); o = O[s, e:fin + 1]; ok = np.isfinite(o)
            if ok.sum() < 5: continue
            o, h, l = o[ok], H[s, e:fin + 1][ok], L[s, e:fin + 1][ok]; a = (h - o[0]) if g > 0 else (o[0] - l); t = a[:-1] > ini; b.append(ini if t.any() else g * (o[-1] - o[0]))
        m.append(np.mean(b))
    return np.array(m)


def main():
    S = {}
    for sym in ("6E", "6B", "6J"):
        M, tick, c = V.preparar(sym); P = [X / tick for X in (M.O, M.H, M.L, M.C)]; r7 = V.rsi(P[3], 7); h, l = M.rango(420, 995); amp = float(np.nanmedian((h - l)[M.ses >= 20200101]) / tick)
        if sym == "6E": ref = amp
        for n, q in REGLAS.items():
            q = {**q, "d": tuple(v * amp / ref for v in q["d"])}; x = una(M, P, tick, r7, q); f = M.ses[x[:, 0].astype(int)]; r = dict(d_ticks=[round(v, 1) for v in q["d"]])
            for era, ok in (("2006-2019", f < 20200101), ("2020-2026", f >= 20200101)):
                r[era] = V.resumen(x[ok], M.ses, c)
                if sym == "6E" and q["stop"] == 0 and ok.sum() >= 20: p = azar(M, P, x[ok], M.col(995)); r[era].update(azar=round(float(p.mean()), 2), p_azar=round(float((1 + (p >= x[ok, 3].mean()).sum()) / (len(p) + 1)), 3))
            if sym == "6E": r["por_anio"] = {int(k): [len(v), round(float(v.mean()), 1)] for k, v in pd.Series(x[:, 3]).groupby(f // 10000)}
            S[f"{sym}|{n}"] = r; print(sym, n, json.dumps(r))
    (Path(__file__).parent / "INDAGACION.json").write_text(json.dumps(S, indent=1) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
