"""¿Conviene sumar la regla de concentración de Nullius («sin el 5 % mejor no gana → frágil») a la lectura de EdgeLab?

Simulación sintética (sin datos de mercado, no cuenta en el registro). Operaciones en R con cuatro formas de pago y un efecto plantado
de 0 a 0,15 R por operación. Se comparan cinco reglas de decisión, todas a nivel 0,05 contra el control con la misma forma (lo que
Nullius llama «random con los mismos stops/targets»; en EdgeLab, el placebo de momento con el mismo lado):

  media            media > p95 de la media del control (equivale al percentil 95 de Nullius)
  media+top5       lo anterior y además la media sin el 5 % mejor de las operaciones > 0  (la regla de Nullius tal cual)
  media+top5ctrl   lo anterior, pero «sin el 5 % mejor» se compara con el p50 del control recortado igual
  recortada        la media sin el 5 % mejor > p95 del control recortado igual (prueba robusta, una sola)
  media+5dias      media > p95 y además sin los 5 mejores días > 0

Mundos nulos además del de efecto cero: «noticias», donde un 1 % de los días trae un salto de ±6 R de signo al azar que pega a todas
las operaciones del día (la concentración por días de noticia que Nullius encuentra en Previous-Day Sweep y Noise-Area).

  python3 tools/sim_concentracion_20261211.py salida.json [--reps 2000]
"""
import argparse
import json
import time

import numpy as np

FORMAS = ("normal", "t3", "bracket_1_3", "bracket_1_1")


def pagos(forma, n, rng):
    if forma == "normal":
        return rng.standard_normal(n)
    if forma == "t3":
        return rng.standard_t(3, n) / np.sqrt(3.0)
    if forma == "bracket_1_3":                       # stop 1 R, objetivo 3 R, sin ventaja: P(gana) = 1/4
        return np.where(rng.random(n) < 0.25, 3.0, -1.0)
    if forma == "bracket_1_1":
        return np.where(rng.random(n) < 0.5, 1.0, -1.0)
    raise ValueError(forma)


def mundo(forma, n, efecto, rng, noticias=False, ops_dia=2):
    y = pagos(forma, n, rng) + efecto
    dia = np.arange(n) // ops_dia
    if noticias:
        nd = dia.max() + 1
        salto = np.where(rng.random(nd) < 0.01, rng.choice([-6.0, 6.0], nd), 0.0)
        y = y + salto[dia]
    return y, dia


def sin_top(y, q=0.05):
    k = max(1, int(np.ceil(q * len(y))))
    return np.sort(y)[:-k].mean()


def sin_dias(y, dia, k=5):
    s = np.bincount(dia, weights=y)
    malos = np.argsort(s)[-k:]
    return y[~np.isin(dia, malos)].mean()


def control(forma, n, rng, reps, noticias):
    m, t, d = [], [], []
    for _ in range(reps):
        y, dia = mundo(forma, n, 0.0, rng, noticias)
        m.append(y.mean()); t.append(sin_top(y)); d.append(sin_dias(y, dia))
    return np.array(m), np.array(t), np.array(d)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("salida")
    ap.add_argument("--reps", type=int, default=2000)
    ap.add_argument("--n", type=int, default=600)
    a = ap.parse_args(argv)
    rng = np.random.default_rng(20261211)
    t0 = time.time(); filas = []
    for forma in FORMAS:
        for noticias in (False, True):
            cm, ct, cd = control(forma, a.n, rng, a.reps, noticias)
            u_m, u_t, med_t = np.quantile(cm, 0.95), np.quantile(ct, 0.95), np.quantile(ct, 0.5)
            for efecto in (0.0, 0.05, 0.10, 0.15):
                cuenta = dict(media=0, media_top5=0, media_top5ctrl=0, recortada=0, media_5dias=0)
                for _ in range(a.reps):
                    y, dia = mundo(forma, a.n, efecto, rng, noticias)
                    m, t, d = y.mean(), sin_top(y), sin_dias(y, dia)
                    pasa = m > u_m
                    cuenta["media"] += pasa
                    cuenta["media_top5"] += pasa and t > 0
                    cuenta["media_top5ctrl"] += pasa and t > med_t
                    cuenta["recortada"] += t > u_t
                    cuenta["media_5dias"] += pasa and d > 0
                filas.append(dict(forma=forma, noticias=noticias, efecto=efecto, n=a.n,
                                  **{k: round(v / a.reps, 4) for k, v in cuenta.items()}))
                print(filas[-1], flush=True)
    json.dump(dict(filas=filas, reps=a.reps, segundos=round(time.time() - t0, 1)), open(a.salida, "w"), indent=1)


if __name__ == "__main__":
    main()
