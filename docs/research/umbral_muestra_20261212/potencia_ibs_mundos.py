"""Chance real de confirmar la familia IBS con la regla del PR 225 (forward de 24 meses, BH q 0,08), en mundos con el efecto medido.

Reconcilia dos cifras: la del PR 221 (cartera débil, 26 %, aproximación z con la posterior de la mezcla) y la de
REEVALUACION_CANDIDATOS (0,64 → 0,76, aproximación con el t mensual de DESC del lote 6 y una REP limpia). Aquí no se aproxima la
prueba: cada mundo genera sesiones con operaciones y se le aplica la misma cuenta que `analizar_tabla.confirmar` (inversión de signo
por sesión como `banco_eventos.estabilidad`, 5 bloques cronológicos, BH con k = 1, puerta de MDE80 contra el efecto de desarrollo).

Momentos tomados de la cartera (PR 221, `cartera_provisional_r2_desc_rep.json`, familia IBS DESC+REP): n 958, media +0,1246 R/op,
error agrupado por día 0,0498, P(real) 0,9625 con π 0,3776 y fricción 0,022 → media si es real 0,0994, var 0,00125.
Supuestos declarados: 1,5 operaciones por sesión con correlación 0,5 dentro de la sesión (la familia son cuatro índices que disparan
juntos); colas t con 4 grados. La varianza por operación se fija para reproducir el error agrupado de la cartera.
Uso: python potencia_ibs_mundos.py salida.json
"""
import json, sys
import numpy as np

N_DESC_REP, MEDIA, SE = 958, 0.12458, 0.049819
P_REAL, M1, V1, FRIC = 0.9625, 0.09938, 0.00125, 0.022
R_SES, RHO = 1.5, 0.5
SIG = float(np.sqrt(SE ** 2 * N_DESC_REP / (1 + (R_SES - 1) * RHO)))
Q, N_PERM, N_BLOQUES = 0.08, 2000, 5


def _t4(rng, size):
    return rng.standard_t(4, size) / np.sqrt(2.0)          # varianza 1


def mundo(rng, n_ops, mu):
    """Sumas por sesión en orden cronológico: sesiones con 1 o 2 operaciones (media 1,5)."""
    k = rng.choice([1, 2], int(round(n_ops / R_SES)))
    var = SIG ** 2 * k * (1 + (k - 1) * RHO)
    s = k * mu + np.sqrt(var) * _t4(rng, k.size)
    return s, k


def prueba(s, k, efecto_desarrollo, rng):
    n = k.sum(); m0 = s.sum() / n
    F = rng.choice([-1.0, 1.0], (N_PERM, s.size))
    p = (1 + ((F @ s) / n >= m0).sum()) / (N_PERM + 1)
    B = np.array_split(np.arange(s.size), N_BLOQUES); pos = sum(s[b].sum() > 0 for b in B)
    se = s.std(ddof=1) * np.sqrt(s.size) / n; mde80 = 2.49 * se
    pasa = (p <= Q) and pos >= 4 and m0 > 0 and s.size >= 30
    return dict(p_ok=p <= Q, pasa=pasa, confirmada=pasa and mde80 <= abs(efecto_desarrollo), mde80=mde80)


def escenario(nombre, n_ops, mu_fn, efecto_desarrollo, W, seed):
    rng = np.random.default_rng(seed); R = [prueba(*mundo(rng, n_ops, mu_fn(rng)), efecto_desarrollo, rng) for _ in range(W)]
    f = lambda c: float(np.mean([r[c] for r in R]))
    return dict(escenario=nombre, ops=n_ops, mundos=W, semilla=seed, p_menor_q=round(f("p_ok"), 3), pasa_prueba=round(f("pasa"), 3),
                confirmada_con_puerta_mde=round(f("confirmada"), 3), mde80_mediana=round(float(np.median([r["mde80"] for r in R])), 3))


def posterior(rng):
    return rng.normal(M1, np.sqrt(V1)) if rng.random() < P_REAL else -FRIC


if __name__ == "__main__":
    W = 4000
    out = dict(sigma_op=round(SIG, 3), escenarios=[
        escenario("A. PR 221: sólo forward 24 m (145 ops), μ de la posterior", 145, posterior, MEDIA, W, 20261215),
        escenario("B. sólo forward 24 m, μ = media de muestra DESC+REP (+0,1246, sin achicar)", 145, lambda r: MEDIA, MEDIA, W, 20261216),
        escenario("C. REEVALUACION: REP limpia (~210 ops) + forward (145), μ = DESC lote 6 (+0,140)", 355, lambda r: 0.140, 0.140, W, 20261217),
        escenario("D. REP limpia + forward (355 ops), μ de la posterior", 355, posterior, MEDIA, W, 20261218),
    ])
    json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1); print(json.dumps(out, ensure_ascii=False, indent=1))
