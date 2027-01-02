"""Lógicas compuestas de lectura de cinta sobre cada operación, minuto a minuto y con ejecución en la apertura siguiente. Sólo DESC. Uso: logicas_tick.py <carpeta de módulos> <rasgos.npz> [veces]
Placebo exigente: el precio de la operación es el verdadero y sólo la lectura de ticks se toma de otra sesión a la misma hora. Así se mide qué agregan los ticks sobre la misma lógica hecha con precio.
K68: excluye — ticks sin roll y operaciones dentro de la sesión."""
import sys

import numpy as np
import pandas as pd
from examen_tick import FIN, RUPT, cargar, t

VENT = 90          # minutos que se mira cada decisión


def medir(T, M, X, nom, mapa, corte):
    i, e, x, s, u, c0, y, pe, px = (T[c].to_numpy() for c in ("i", "ce", "cx", "s", "U", "costo", "y", "pe", "px")); O = pd.DataFrame(M.O).bfill(axis=1).to_numpy(); C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); n = len(T); J = np.arange(VENT + 1); B = np.minimum(e[:, None] + J, M.O.shape[1] - 1); k = mapa[T.k.to_numpy()]; I = i[:, None]; viva = B < x[:, None]
    L = lambda a: s[:, None] * X[k[:, None], nom.index(a), B] / corte[a]          # 1 = percentil 80 de su valor absoluto
    U_ = lambda a: X[k[:, None], nom.index(a), B] / corte[a]; gan = s[:, None] * (C[I, B - 1] - pe[:, None]) / u[:, None]; r = lambda m: s[:, None] * (C[I, B - 1] - C[I, np.maximum(B - 1 - m, 0)]) / u[:, None]; O2 = O[I, B]; falta = s[:, None] * (px[:, None] - O2) / u[:, None]; mfe = np.maximum.accumulate(gan, 1); R = {}
    def primera(q, desde=1): q = q & viva & (J >= desde); return np.where(q.any(1), q.argmax(1), -1)
    f = np.arange(n)
    def salir(n_, q, desde=5): j = primera(q, desde); R["salir: " + n_] = np.where(j >= 0, -falta[f, j], 0.)
    def sumar(n_, q, desde=5): j = primera(q, desde); R["sumar: " + n_] = np.where(j >= 0, falta[f, j] - c0, 0.)
    def esperar(n_, q, tope, obligada): j = primera(q & (J <= tope), 0); z = np.where((j < 0) & obligada, np.minimum(tope, VENT), j); ok = (z >= 0) & viva[f, np.maximum(z, 0)]; R["entrar: " + n_] = np.where(ok, falta[f, np.maximum(z, 0)] - c0, 0.) - y
    ab15, ab60, gr, fl, dv, pu, ne, ba, im = (L(a) for a in ("absorcion_15m", "absorcion_60m", "grandes_menos_chicas_15m", "flujo_15m", "divergencia_15m", "puntas_15m", "no_explicado_15m", "barridas_5m", "impacto_asimetrico_15m")); inten, tox, sp = U_("u_intensidad"), U_("u_toxicidad"), U_("u_spread")
    salir("empuje a favor absorbido (gano ≥ 0,10)", (gan > .10) & (ab15 < -1)); salir("mucho agresor a favor y el precio no responde", (fl > 1) & (r(15) < .02)); salir("agotamiento: gano ≥ 0,20 con ráfaga y divergencia", (gan > .20) & (inten > 1) & (dv < -1)); salir("grandes en contra mientras gano ≥ 0,10", (gan > .10) & (gr < -1)); salir("pierdo y los grandes empujan en contra", (gan < -.05) & (gr < -1)); salir("pierdo con barridas en contra", (gan < -.05) & (ba < -1)); salir("devolví la mitad y el flujo se dio vuelta", (mfe > .15) & (gan < mfe / 2) & (fl < -1)); salir("libro se corre en contra (puntas) y pierdo", (gan < 0) & (pu < -1)); salir("cuesta menos moverlo en contra", (im < -1) & (gan < 0)); salir("flujo tóxico en contra", (tox > 1) & (fl < -1) & (gan < 0))
    sumar("retroceso absorbido (pierdo o empato)", (gan < .02) & (ab15 > 1)); sumar("vendedores atrapados: mucho agresor en contra y el precio no cede", (fl < -1) & (r(15) > -.02)); sumar("grandes a favor y gano", (gan > .05) & (gr > 1)); sumar("avance con aire: el precio va más que el flujo", (gan > .05) & (ne > 1)); sumar("barrida a favor y gano", (gan > .05) & (ba > 1)); sumar("absorción de una hora a favor", ab60 > 1)
    for tope in (15, 45): esperar(f"retroceso con absorción (hasta {tope}m, después igual)", (r(5) < 0) & (ab15 > .5), tope, True); esperar(f"sólo si llega un retroceso absorbido (hasta {tope}m)", (r(5) < 0) & (ab15 > .5), tope, False); esperar(f"cuando los grandes acompañan (hasta {tope}m, si no, no)", gr > .5, tope, False); esperar(f"cuando se calma: spread e intensidad normales (hasta {tope}m, después igual)", (sp < .85) & (inten < .7), tope, True)
    p = T.regla.to_numpy(); z = lambda a: a[:, 0]
    no = lambda q: np.where(q, -y, 0.); R["no operar: compra en el tope absorbida"] = no(z(ab15) < -1); R["no operar: grandes en contra"] = no(z(gr) < -1); R["no operar: divergencia y agotamiento"] = no((z(dv) < -1) & (z(inten) > 1)); R["no operar: ruptura sin apoyo de grandes ni puntas"] = no((z(gr) < 0) & (z(pu) < 0)); R["doble: grandes y puntas a favor"] = np.where((z(gr) > .5) & (z(pu) > .5), y, 0.); R["doble: absorción a favor"] = np.where(z(ab15) > 1, y, 0.); return R


if __name__ == "__main__":
    M, T, nom, X, ses = cargar(sys.argv[1], sys.argv[2]); B = int(sys.argv[3]) if len(sys.argv) > 3 else 150; K = len(ses); rng = np.random.default_rng(11); d = T.k.to_numpy(); g = T.regla.to_numpy(); corte = {n: np.nanquantile(np.abs(X[:, a, 935:1290]), .8) for a, n in enumerate(nom)}          # sólo la escala; no mira resultados
    gr = {"todas": np.ones(len(T), bool), "rupturas": np.isin(g, RUPT), "resto": ~np.isin(g, RUPT)}; V = medir(T, M, X, nom, np.arange(K), corte); W = [medir(T, M, X, nom, rng.permutation(K), corte) for _ in range(B)]; F = []
    h = d < np.median(d)
    for a, v in V.items():
        for b, q in gr.items():
            w = np.array([x[a][q].mean() for x in W]); F.append(dict(logica=a, grupo=b, cambia=int((v[q] != 0).sum()), por_op=v[q].mean(), t=t(v[q], d[q])[1], m1=v[q & h].mean(), m2=v[q & ~h].mean(), placebo=w.mean(), z=(v[q].mean() - w.mean()) / max(w.std(), 1e-9), p=np.mean(w >= v[q].mean())))
    F = pd.DataFrame(F); m, sd = {}, {}; mx = []
    A = np.array([[x[a][q].mean() for a in V for q in gr.values()] for x in W]); mx = ((A - A.mean(0)) / np.maximum(A.std(0), 1e-9)).max(1); F["p_del_mejor"] = [np.mean(mx >= z) for z in F.z]
    pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 90); print("operaciones", len(T), "lógicas", len(V), "× grupos", len(F), "| listón 5 % del mejor (z):", round(np.quantile(mx, .95), 2), "| ganan contra la original en las dos mitades y al placebo p<5 %:", int(((F.m1 > 0) & (F.m2 > 0) & (F.p < .05)).sum()), "esperable por azar ≈", round(len(F) * .05 / 2, 1)); print(F.sort_values("z", ascending=False).round(3).to_string(index=False))
