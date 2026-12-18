"""Recuperación de ventajas plantadas en mundos del banco DR (M1_V5).

Cada mundo es A4 con aleatorización de dominio sobre el calendario DESC real de ES (el signo por minuto
borra cualquier ventaja direccional real: el mundo sin plantar es nulo). Se planta la presión de inventario
de banco_m1 (la noche empuja, el día devuelve) con intensidad dada, y se corre el detector existente
(banco_m1.panel + elegir: máximo z, nulo de signos, réplica en la otra mitad). Mide: nominaciones,
confirmaciones y recuperaciones del mecanismo correcto. No usa REP ni HOLDOUT ni resultados reales.
"""
import sys, json
import numpy as np
from edgelab.discovery import banco_dr as D, banco_m1 as B, regimen_v3 as V3, regimen_v4 as V4, forma_m1 as F

ESCENARIOS = dict(nulo=0., debil=.16, medio=.30, fuerte=.55)
AMPLIO = dict(cola=(.3, 2.), rho=(0., .95), sigma=(0., .3), p_salto=(0., .08), salto=(.3, 1.2))
CALMO = dict(cola=(.1, .6), rho=(0., .95), sigma=(0., .05), p_salto=(0., 0.), salto=(0., 0.))


def plantar(z, intensidad, rng, corte=885):
    """Presión de inventario sobre ES (índice 0), como banco_m1.mercado: el movimiento hasta `corte`
    (08:45 NY) define un choque latente; desde un inicio aleatorio posterior se descarga una presión
    contraria con decaimiento exponencial. Magnitud: intensidad × desvío típico del resto del día."""
    if intensidad == 0:
        return z
    x = z[0]
    n = x.shape[0]
    dc = np.diff(x[:, :, 3], axis=1, prepend=x[:, :1, 0])
    sd = np.nanstd(dc[:, :corte], axis=1) + 1e-9
    shock = np.nansum(dc[:, :corte], axis=1) / (sd * np.sqrt(corte))
    inicio = corte + rng.integers(30, 110, n)
    dur = rng.uniform(130, 280, n)
    edad = np.arange(F.MIN)[None, :] - inicio[:, None]
    k = np.exp(-np.maximum(edad, 0) / dur[:, None]) * (edad >= 0)
    k /= k.sum(1, keepdims=True)
    mag = -intensidad * np.tanh(shock) * sd * np.sqrt(F.MIN - corte)
    desp = np.cumsum(k * mag[:, None], axis=1)
    desp = np.rint(desp * 4) / 4
    previo = np.concatenate([np.zeros((n, 1)), desp[:, :-1]], axis=1)
    out = z.copy()
    out[0, :, :, 0] += previo
    out[0, :, :, 3] += desp
    out[0, :, :, 1] = np.maximum(out[0, :, :, 1] + np.maximum(previo, desp), np.maximum(out[0, :, :, 0], out[0, :, :, 3]))
    out[0, :, :, 2] = np.minimum(out[0, :, :, 2] + np.minimum(previo, desp), np.minimum(out[0, :, :, 0], out[0, :, :, 3]))
    return out


def contexto(g, x):
    ctx = F.contexto(g, x)
    o, h, l, c = (ctx[k] for k in "ohlc")
    sube = c >= o
    ctx.update(m1_sintetico=True, tick=.25, tstart=np.arange(len(o) + 1) * 4,
               tpx=np.column_stack([o, np.where(sube, l, h), np.where(sube, h, l), c]).ravel())
    return ctx


def ensayo(g, z, rs, seed):
    mitad = len(g) // 2
    d = B.panel(contexto(g[:mitad], z[0, :mitad]), rs, B.costo())
    r = B.panel(contexto(g[mitad:], z[0, mitad:]), rs, B.costo())
    j = B.elegir(d, False, [seed, 4])
    rep = j is not None and B.elegir(r, False, [seed, 5], j) == j
    return dict(nomina=j is not None, confirma=rep, id=None if j is None else rs[j]["id"],
                recupera=bool(rep and rs[j]["mecanismo"] == B.INVENTARIO),
                ops_inventario=[int(sum(v[1][:, k].sum() for k, x in enumerate(rs) if x["mecanismo"] == B.INVENTARIO))
                                for v in (d, r)])


def preparar(root, desde=2019, hasta=2025):
    datos = F.fuente(root, 2016, hasta)
    fl, xl, _ = F.muestra(datos, 2016, hasta)
    g, y, _ = F.muestra(datos, desde, hasta)
    fl, xl, y = fl, xl[:1], y[:1]
    e = V4.escalas(g, y)
    for k, (a, b) in enumerate(((0, V4.NOCHE), (V4.NOCHE, F.MIN))):
        e[k][:, ~np.isfinite(e[k][0])] = np.nanmedian(V4.rangos_seg(xl, a, b), axis=1)[:, None]
    return fl, xl, g, e


def correr(root, salida, mundos, semilla):
    fl, xl, g, e = preparar(root)
    rs = B.reglas()
    out = {}
    for esc, inten in ESCENARIOS.items():
        filas = []
        for i in range(mundos):
            rng = np.random.default_rng([semilla, list(ESCENARIOS).index(esc), i])
            tipo = "calmo" if i % 3 == 0 else "amplio"
            prm = D.sortear(rng, CALMO if tipo == "calmo" else AMPLIO)
            z = plantar(D.mundo(fl, xl, e, prm, rng), inten, rng)
            filas.append(dict(tipo=tipo, prm=prm, **ensayo(g, z, rs, [semilla, i])))
        out[esc] = filas
        n = len(filas)
        print(esc, "nomina", sum(f["nomina"] for f in filas), "confirma", sum(f["confirma"] for f in filas),
              "recupera", sum(f["recupera"] for f in filas), "/", n, flush=True)
    with open(salida, "x", encoding="utf8") as fh:
        json.dump(dict(semilla=semilla, sesiones=len(g), reglas=[r["id"] for r in rs], mundos=out), fh, allow_nan=False)


if __name__ == "__main__":
    correr(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
