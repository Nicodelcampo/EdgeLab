"""Escenarios sintéticos más realistas para el banco (delegación de Astra, punto 6). No se mezclan con la corrida
de frontera V2: son un experimento aparte, que se preregistra antes de correr.

Cada escenario toma un mundo `z` (activo × sesión × minuto × OHLC) y devuelve otro mundo. Las etiquetas quedan en
el dict que devuelve `aplicar`, nunca en `z`: el detector sólo ve precios.

Ventajas (con la misma maquinaria de `recuperacion_dr.plantar`, con intensidad por sesión):
- persistente: control positivo, igual intensidad todos los días;
- intermitente: cada sesión activa con probabilidad 1/2, sin patrón;
- regimen_vol: activa sólo en sesiones cuya volatilidad previa al corte supera la mediana del mundo;
- franja_desplazada: el horario se corre hasta ±120 minutos respecto de las plantillas;
- deterioro: la intensidad baja linealmente de 1,5 a 0 a lo largo del tiempo;
- bloques: tramos de 40 a 120 sesiones que se encienden y apagan al azar;
- compartida: plena en un índice y al 40 % en el otro;
- condicionada: activa sólo si la sesión anterior cerró al alza (una variable observable antes del evento).

Nulos adversariales (sin ventaja direccional esperada):
- vol_alta: choques de volatilidad del doble de tamaño;
- ganancias_concentradas: dentro de un bloque de 40 sesiones, el mismo choque plantado con signo al azar por sesión;
- tendencia_espuria: tendencia de varios días por saltos de nivel entre sesiones (AR(1), media cero), sin deriva
  dentro del día (una deriva intradía sería una ventaja de continuación real, no un nulo);
- correlacion_transitoria: en un bloque de 60 sesiones, el camino de NQ copia el de ES (escalado);
- cambio_regimen: la primera mitad sale de un mundo calmo y la segunda de uno amplio, sin ventaja."""
from __future__ import annotations

import numpy as np

from edgelab.discovery import banco_dr as D, recuperacion_dr as R, recuperacion_dr2 as X

VENTAJAS = ("persistente", "intermitente", "regimen_vol", "franja_desplazada", "deterioro", "bloques", "compartida",
            "condicionada")
ADVERSARIOS = ("vol_alta", "ganancias_concentradas", "tendencia_espuria", "correlacion_transitoria", "cambio_regimen")


def _vol_previa(z, a, desde, corte):
    dc = np.diff(z[a][:, :, 3], axis=1, prepend=z[a][:, :1, 0])
    return np.nanstd(dc[:, desde:corte], axis=1)


def _bloques(n, rng, largo=(40, 120)):
    w, i, on = np.zeros(n), 0, bool(rng.integers(2))
    while i < n:
        k = int(rng.integers(*largo))
        w[i:i + k] = float(on)
        i, on = i + k, not on
    return w


def pesos(nombre, z, cfg, activos, rng):
    """Intensidad relativa por sesión (vector de largo = sesiones) para cada escenario de ventaja."""
    n = z.shape[1]
    if nombre in ("persistente", "franja_desplazada", "compartida"):
        return np.ones(n)
    if nombre == "intermitente":
        return (rng.random(n) < .5).astype(float)
    if nombre == "regimen_vol":
        v = _vol_previa(z, activos[0], cfg["desde"], cfg["corte"])
        return (v > np.nanmedian(v)).astype(float)
    if nombre == "deterioro":
        return np.linspace(1.5, 0., n)
    if nombre == "bloques":
        return _bloques(n, rng)
    if nombre == "condicionada":
        c = z[activos[0]][:, -1, 3]
        o = z[activos[0]][:, 0, 0]
        prev = np.r_[0., (c - o)[:-1]]
        return (prev > 0).astype(float)
    raise ValueError(nombre)


def aplicar_ventaja(nombre, z, mecanismo, intensidad, activos, rng):
    cfg = {c: v for c, v in X.MECANISMOS[mecanismo].items() if c != "objetivo"}
    cfg = X.desalinear(cfg, rng, corrimiento=120 if nombre == "franja_desplazada" else 60)
    w = pesos(nombre, z, cfg, activos, rng)
    if nombre == "compartida" and len(activos) == 1:
        otro = 1 - activos[0]
        z = R.plantar(z, intensidad * .4 * w, rng, activos=(otro,), **cfg)
    z = R.plantar(z, intensidad * w, rng, activos=activos, **cfg)
    return z, dict(escenario=nombre, mecanismo=mecanismo, objetivo=X.MECANISMOS[mecanismo]["objetivo"],
                   intensidad=intensidad, activos=list(activos), cfg=cfg, fraccion_activa=float(np.mean(w > 0)),
                   peso_medio=float(np.mean(w)))


def _deriva(z, d):
    """Suma a cada sesión una recta de pendiente d[s] por minuto (en precio), redondeada al tick."""
    out = z.copy()
    m = z.shape[2]
    for a in range(z.shape[0]):
        paso = d[:, None] * np.arange(1, m + 1)[None, :]
        desp = np.rint(paso * 4) / 4
        previo = np.concatenate([np.zeros((len(d), 1)), desp[:, :-1]], 1)
        o, c = z[a, :, :, 0] + previo, z[a, :, :, 3] + desp
        out[a, :, :, 0], out[a, :, :, 3] = o, c
        out[a, :, :, 1] = np.maximum(z[a, :, :, 1] + np.maximum(previo, desp), np.maximum(o, c))
        out[a, :, :, 2] = np.minimum(z[a, :, :, 2] + np.minimum(previo, desp), np.minimum(o, c))
    return out


def aplicar_adversario(nombre, datos, prm, rng):
    """Devuelve un mundo nulo adversarial y su etiqueta. `datos` = (fl, xl, g, e) de recuperacion_dr2.preparar."""
    fl, xl, g, e = datos
    if nombre == "vol_alta":
        p = dict(prm, sigma=prm["sigma"] * 2)
        return D.mundo(fl, xl, e, p, rng), dict(escenario=nombre)
    if nombre == "cambio_regimen":
        prm = D.sortear(rng, R.CALMO)
    z = D.mundo(fl, xl, e, prm, rng)
    n = z.shape[1]
    if nombre == "ganancias_concentradas":
        m = str(rng.choice(list(X.MECANISMOS)))
        cfg = {c: v for c, v in X.MECANISMOS[m].items() if c != "objetivo"}
        ini = int(rng.integers(0, max(1, n - 40)))
        w = np.zeros(n)
        w[ini:ini + 40] = rng.choice([-1., 1.], size=min(40, n - ini))
        return R.plantar(z, .8 * w, rng, activos=(0, 1), **cfg), dict(escenario=nombre, mecanismo_parecido=m, bloque=ini)
    if nombre == "tendencia_espuria":
        # tendencia de varios días entre sesiones (saltos de nivel AR(1) de media cero), sin deriva dentro del día:
        # una deriva intradía sería una ventaja de continuación real, no un nulo
        sd = np.nanstd(z[0][:, -1, 3] - z[0][:, 0, 0]) * .5
        d = np.zeros(n)
        for s in range(1, n):
            d[s] = .97 * d[s - 1] + rng.normal(0, sd * np.sqrt(1 - .97 ** 2))
        nivel = np.rint(np.cumsum(d - d.mean()) * 4) / 4
        return z + nivel[None, :, None, None], dict(escenario=nombre)
    if nombre == "correlacion_transitoria":
        ini = int(rng.integers(0, max(1, n - 60)))
        out = z.copy()
        bl = slice(ini, ini + 60)
        es, nq = z[0][bl], z[1][bl]
        ratio = (nq[:, :1, 0] / es[:, :1, 0])[:, :, None]
        out[1][bl] = np.rint(es * ratio * 4) / 4
        return out, dict(escenario=nombre, bloque=ini)
    if nombre == "cambio_regimen":
        p2 = D.sortear(rng, R.AMPLIO)
        z2 = D.mundo(fl, xl, e, p2, rng)
        mitad = n // 2
        out = np.concatenate([z[:, :mitad], z2[:, mitad:]], 1)
        return out, dict(escenario=nombre, prm2=p2)
    raise ValueError(nombre)
