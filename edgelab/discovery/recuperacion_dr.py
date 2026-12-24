"""Recuperación de ventajas plantadas en mundos del banco DR (M1_V5).

Cada mundo es A4 con aleatorización de dominio sobre el calendario DESC real de ES (el signo por minuto
borra cualquier ventaja direccional real: el mundo sin plantar es nulo). Se planta la presión de inventario
de banco_m1 (la noche empuja, el día devuelve) con intensidad dada, y se corre el detector existente
(banco_m1.panel + elegir: máximo z, nulo de signos, réplica en la otra mitad). Mide: nominaciones,
confirmaciones y recuperaciones del mecanismo correcto. No usa REP ni HOLDOUT ni resultados reales.
"""
import sys, json
import numpy as np
from edgelab.discovery.scan import cell_z, normal_p, benjamini_hochberg
from edgelab.discovery import banco_dr as D, banco_m1 as B, regimen_v3 as V3, regimen_v4 as V4, forma_m1 as F

ESCENARIOS = dict(nulo=0., debil=.16, medio=.30, fuerte=.55)
AMPLIO = dict(cola=(.3, 2.), rho=(0., .95), sigma=(0., .3), p_salto=(0., .08), salto=(.3, 1.2))
CALMO = dict(cola=(.1, .6), rho=(0., .95), sigma=(0., .05), p_salto=(0., 0.), salto=(0., 0.))


def plantar(z, intensidad, rng, corte=885, desde=0, retraso=(30, 110), duracion=(130, 280), signo=-1,
            activos=(0,), largo=None):
    """Presión plantada, como banco_m1.mercado: el movimiento entre `desde` y `corte` (índices de minuto; 0 = 18:01 NY,
    885 = 08:45) define un choque latente; desde un inicio aleatorio posterior se descarga una presión en el sentido
    `signo` (−1 revierte, +1 continúa) con decaimiento exponencial. Magnitud: intensidad × desvío por minuto ×
    sqrt(largo) (por defecto, los minutos que quedan del día). Cada activo usa su propio choque."""
    if np.all(np.asarray(intensidad) == 0):   # escalar, o un valor por sesión (escenarios_realistas)
        return z
    out = z.copy()
    largo = F.MIN - corte if largo is None else largo
    for a in activos:
        x = z[a]
        n = x.shape[0]
        dc = np.diff(x[:, :, 3], axis=1, prepend=x[:, :1, 0])
        sd = np.nanstd(dc[:, desde:corte], axis=1) + 1e-9
        shock = np.nansum(dc[:, desde:corte], axis=1) / (sd * np.sqrt(corte - desde))
        inicio = corte + rng.integers(*retraso, n)
        dur = rng.uniform(*duracion, n)
        edad = np.arange(F.MIN)[None, :] - inicio[:, None]
        k = np.exp(-np.maximum(edad, 0) / dur[:, None]) * (edad >= 0)
        k /= k.sum(1, keepdims=True)
        mag = signo * np.asarray(intensidad, float) * np.tanh(shock) * sd * np.sqrt(largo)
        desp = np.rint(np.cumsum(k * mag[:, None], axis=1) * 4) / 4
        previo = np.concatenate([np.zeros((n, 1)), desp[:, :-1]], axis=1)
        o, c = x[:, :, 0] + previo, x[:, :, 3] + desp
        out[a, :, :, 0], out[a, :, :, 3] = o, c
        out[a, :, :, 1] = np.maximum(x[:, :, 1] + np.maximum(previo, desp), np.maximum(o, c))
        out[a, :, :, 2] = np.minimum(x[:, :, 2] + np.minimum(previo, desp), np.minimum(o, c))
    return out


def contexto(g, x):
    ctx = F.contexto(g, x)
    o, h, l, c = (ctx[k] for k in "ohlc")
    sube = c >= o
    ctx.update(m1_sintetico=True, tick=.25, tstart=np.arange(len(o) + 1) * 4,
               tpx=np.column_stack([o, np.where(sube, l, h), np.where(sube, h, l), c]).ravel())
    return ctx


def detalle_completo(d, r, seed, sorteos=399):
    """Lo que hace falta para recorrer umbrales sin volver a simular: columna de máximo z sobre todo el período,
    su z y p familiares, su n, y suma, n y t de cada mitad."""
    full = tuple(np.concatenate(v) for v in zip(d, r))
    e = B.elegir(full, False, [*seed, 6], detalle=True, sorteos=sorteos)
    j = e["columna"]
    for nombre, (M, N, _) in (("m1", d), ("m2", r)):
        if j is None:
            e.update({f"{nombre}_suma": 0., f"{nombre}_n": 0, f"{nombre}_t": 0.})
            continue
        x = M[:, j]
        v = float((x ** 2).sum())
        e.update({f"{nombre}_suma": float(x.sum()), f"{nombre}_n": int(N[:, j].sum()),
                  f"{nombre}_t": float(x.sum() / np.sqrt(v)) if v > 0 else 0.})
    return e


def _completo(d, r, seed):
    """Todo el período: máximo z con nulo familiar sobre ambas mitades juntas; confirma si la regla
    elegida tiene suma neta positiva en cada mitad (consistencia, no otra prueba)."""
    full = tuple(np.concatenate(v) for v in zip(d, r))
    j = B.elegir(full, False, [*seed, 6])
    ok = j is not None and d[0][:, j].sum() > 0 and r[0][:, j].sum() > 0
    return j, ok


def _bh(d, r, seed, q=.20):
    """Dos etapas: en búsqueda, candidatos por BH (q) con p normal unilateral; en réplica, cada candidato con
    su propio nulo de signos a 0,05 / candidatos. Confirma el de mayor z que pase."""
    M, N, _ = d
    z, _, cols, _ = cell_z(M, N, 30)
    pos = z > 0
    if not pos.any():
        return None, False
    p1 = normal_p(z) / 2
    p1[~pos] = 1.
    cand = cols[benjamini_hochberg(p1) <= q]
    if not len(cand):
        return None, False
    pasan = [int(j) for j in cand if B.elegir(r, False, [*seed, 7, int(j)], int(j)) is not None
             and _p_cand(r, int(j), [*seed, 8, int(j)]) <= .05 / len(cand)]
    if not pasan:
        return int(cand[np.argmax(z[np.isin(cols, cand)])]), False
    zz = {int(c): v for c, v in zip(cols, z)}
    return max(pasan, key=lambda j: zz[j]), True


def _p_cand(datos, j, seed):
    M, N, _ = datos
    z, _, cols, pz = cell_z(M, N, 30)
    keep = cols == j
    if not keep.any() or z[keep][0] <= 0:
        return 1.
    nulo = B.max_null(pz[:, keep], 399, seed, one_sided=True)
    return B.p_value(z[keep][0], nulo)


DETECTORES = ("base", "pond", "completo", "bh")


def ensayo(g, z, rs, seed):
    mitad = len(g) // 2
    d = B.panel(contexto(g[:mitad], z[0, :mitad]), rs, B.costo())
    r = B.panel(contexto(g[mitad:], z[0, mitad:]), rs, B.costo())
    out = dict(ops_inventario=[int(sum(v[1][:, k].sum() for k, x in enumerate(rs) if x["mecanismo"] == B.INVENTARIO))
                               for v in (d, r)])
    for nombre in DETECTORES:
        if nombre in ("base", "pond"):
            j = B.elegir(d, nombre == "pond", [*seed, 4])
            ok = j is not None and B.elegir(r, nombre == "pond", [*seed, 5], j) == j
        elif nombre == "completo":
            j, ok = _completo(d, r, seed)
        else:
            j, ok = _bh(d, r, seed)
        out[nombre] = dict(nomina=j is not None, confirma=bool(ok), id=None if j is None else rs[j]["id"],
                           recupera=bool(ok and rs[j]["mecanismo"] == B.INVENTARIO))
    return out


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
            filas.append(dict(tipo=tipo, prm=prm, **ensayo(g, z, rs, [semilla, list(ESCENARIOS).index(esc), i])))
        out[esc] = filas
        n = len(filas)
        for det in DETECTORES:
            print(esc, det, "nomina", sum(f[det]["nomina"] for f in filas), "confirma", sum(f[det]["confirma"] for f in filas),
                  "recupera", sum(f[det]["recupera"] for f in filas), "/", n, flush=True)
    with open(salida, "x", encoding="utf8") as fh:
        json.dump(dict(semilla=semilla, sesiones=len(g), reglas=[r["id"] for r in rs], mundos=out), fh, allow_nan=False)


if __name__ == "__main__":
    correr(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
