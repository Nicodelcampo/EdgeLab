"""Banco M1 con aleatorización de dominio sobre el motor A4 y compuerta de compatibilidad.

Idea (M1_V4_DIAGNOSTICO): el mercado real no tiene que ser idéntico al sintético; tiene que caer
dentro de lo que el banco produce. Cada mundo sortea cola, persistencia de choques y fricción.
La compuerta no usa un discriminador: corre las reglas sonda del generador (las mismas de
banco_m1) en el mercado real y en cada mundo y pide que tasa de disparo, dispersión del
resultado por operación y erosión por costo del real caigan dentro de la banda del banco.
No mira la media del resultado (eso sería la ventaja); sólo forma operativa.
"""
import numpy as np
from edgelab.discovery import regimen_v3 as V3, regimen_v4 as V4, forma_m1 as F, banco_m1 as B


def sortear(rng, rangos):
    """rangos: dict nombre -> (min, max). Devuelve un dict de parámetros del mundo."""
    return {k: float(rng.uniform(a, b)) for k, (a, b) in rangos.items()}


def choques(n, rho, sigma, rng, p_salto=0., salto=0.):
    """Log-multiplicador diario AR(1) centrado: choques de volatilidad que duran varios días.
    p_salto/salto: con probabilidad p_salto por día entra un choque de tamaño salto que decae con rho (crisis)."""
    e = rng.normal(scale=sigma * np.sqrt(max(1 - rho ** 2, 1e-6)), size=n)
    e = e + (rng.random(n) < p_salto) * salto
    u = np.empty(n)
    u[0] = rng.normal(scale=sigma)
    for i in range(1, n):
        u[i] = rho * u[i - 1] + e[i]
    return u - np.median(u)


def mundo(fl, xl, esc, prm, rng):
    ext = choques(esc.shape[2], prm["rho"], prm["sigma"], rng, prm.get("p_salto", 0.), prm.get("salto", 0.))
    return V4.remuestrear(fl, xl, esc, rng, cola=prm["cola"], extra=ext)


def validos(g, u, ventana=20):
    """Días cuya escala propia y las de sus `ventana` días previos (mismo tramo) vienen del pasado real,
    no del relleno: en ellos la medida sintética de sorpresa no mezcla dos niveles de escala."""
    bl = F.bloques_contiguos(g, ["DESC"] * len(g))
    out = np.zeros(len(g), bool)
    for i in range(ventana, len(g)):
        out[i] = u[i] and bl[i] == bl[i - ventana] and u[i - ventana:i].all()
    return out


def resumen(g, v, u):
    """Resúmenes sin escala ni dirección, una sola cifra por rasgo y activo."""
    r = V3.rangos(v)
    q = (r / V3.previos(g, v))[:, u]
    gr = F.bloques_contiguos(g, ["DESC"] * len(g))[u]
    ad = np.diff(gr) == 0
    lr = np.log(r[:, u])
    c = (v[..., 3] - v[..., 0])[:, u]
    w = (v[..., 1] - v[..., 2])[:, u]
    out = {}
    for i, s in enumerate(F.HUELLAS):
        out[f"q50_{s}"], out[f"q95_{s}"], out[f"q99_{s}"] = np.nanpercentile(q[i], [50, 95, 99]).tolist()
        out[f"pers_{s}"] = float(np.corrcoef(lr[i][:-1][ad], lr[i][1:][ad])[0, 1])
        out[f"cero_{s}"] = float(np.nanmean(c[i] == 0))
        out[f"noche_{s}"] = float(np.nanmean(w[i, :, :V4.NOCHE]) / np.nanmean(w[i]))
    return out


def sondas(g, v, friccion_mult=1.):
    """Forma operativa de las reglas sonda por activo: disparos por 100 sesiones, desvío del neto por
    operación y erosión media por costo (fricción / riesgo), en R. Sin la media del neto."""
    out = {}
    for s, x in zip(F.HUELLAS, v):
        ctx = F.contexto(g, x)
        o, h, l, c = (ctx[k] for k in "ohlc")
        sube = c >= o
        # mismo recorrido de pseudo-ticks M1 para real y sintético (comparación justa)
        ctx.update(m1_sintetico=True, tick=.25, tstart=np.arange(len(o) + 1) * 4,
                   tpx=np.column_stack([o, np.where(sube, l, h), np.where(sube, h, l), c]).ravel())
        rs = F.reglas(s)
        fr = B.G._friccion(s) * friccion_mult
        E = B.G.eventos_de(rs, ctx, solo_bloques=("DESC",))
        ns = len(np.unique(ctx["ses"]))
        if not len(E):
            continue
        spec, = B.G.EJECUCIONES
        D = B.EJ.desenlaces(E, ctx, [spec])
        col = B.EJ.nombre(spec)
        riesgo = D["k_" + col].to_numpy()
        bruto = D["r_" + col].to_numpy()
        ok = np.isfinite(bruto) & (riesgo > 0)
        j = E[[r["id"] for r in rs]].to_numpy().argmax(axis=1)
        for k, r in enumerate(rs):
            m = ok & (j == k)
            if m.sum() < 5:
                continue
            out[f"{s}|{r['id']}"] = dict(tasa=100 * m.sum() / ns, sd=float(np.std(bruto[m])),
                                       erosion=float(np.mean(fr / riesgo[m])))
    return out


def banda(real, mundos, bajo=5, alto=95):
    """Para cada clave y métrica: ¿el real cae dentro del percentil bajo–alto de los mundos?"""
    res = {}
    for k, v in real.items():
        if isinstance(v, dict):
            for m, val in v.items():
                xs = [w[k][m] for w in mundos if k in w]
                if len(xs) >= 10:
                    lo, hi = np.percentile(xs, [bajo, alto])
                    res[f"{k}|{m}"] = bool(lo <= val <= hi)
        else:
            xs = [w[k] for w in mundos if k in w]
            if len(xs) >= 10:
                lo, hi = np.percentile(xs, [bajo, alto])
                res[k] = bool(lo <= v <= hi)
    return res
