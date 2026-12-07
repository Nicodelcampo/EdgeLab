"""LUXIMB-REACCIONES (2026-12-06): secuencias de picos que reaccionan a zonas LUX-IMB, en tendencia. Target-free.

Idea de Nico (visor, S&P 500 CFD M1): en tendencia el precio va reaccionando a las zonas de LuxImb, pico tras pico. No se intenta
predecir en qué zona reacciona; se DETECTA la secuencia de reacciones para después medir qué versiones sirven (embudo).

Definiciones (todo en unidades de precio y velas; espejo exacto en `viewer/nt8_bridge/luximb_reacciones.js`, test de paridad):
- **Pico:** fractal de semiventana `w` (mínimo/máximo estricto a la izquierda, ≤ a la derecha). Se conoce en i + w.
- **Zona viva en la vela i:** nació antes de que abra la vela (`t0 <= t[i]`) y `t[i] - t0 <= vida` minutos.
- **Reacción alcista en un pico bajo i** (soporte; la bajista es el espejo con el borde inferior):
  - toque: `l[i] <= top + tol` (casi toque permitido) y penetración `top - l[i] <= pen` en puntos (las zonas del CFD son finas: ~0,24 pts);
  - ida: en las `L` velas previas hubo un máximo `>= top + ida`, y desde la última de esas velas ningún mínimo quedó por debajo de `l[i]`;
  - vuelta: en las `M` velas siguientes el máximo llega a `top + vuelta` antes de que algún mínimo perfore `l[i]`;
  - si varias zonas cumplen, se toma la de borde más cercano a `l[i]`;
  - detección (causal): vela `max(i + w, k)`, con k la vela donde se cumplió la vuelta.
- **Secuencia:** reacciones del mismo lado en orden; la siguiente se encadena si está a ≤ `gap` velas, y con `tendencia`, si su
  pico es más alto (bajos) / más bajo (altos) y entre medio el precio no rompió el pico anterior. Se publica con ≥ `n_min`
  reacciones; su detección es la de la reacción número `n_min`.

Justificación económica: si los huecos de liquidez (OG/VI) actúan como zonas donde vuelve a aparecer el flujo a favor de la
tendencia, las reacciones encadenadas deberían ser más frecuentes que con zonas al azar y tener continuación.
Cómo podría refutarse: con zonas desplazadas (placebo) o pivotes al azar se encuentran tantas secuencias como con las zonas
reales, o la continuación después de la detección no supera la de un pico cualquiera en tendencia.
"""
from __future__ import annotations

import itertools

import numpy as np

DEFAULT = dict(w=3, vida=240, pen=1.0, tol=0.5, ida=3.0, L=30, vuelta=3.0, M=30, n_min=2, gap=240, tendencia=1)

# Grilla de versiones (se mide después en el embudo; cada versión es una prueba que cuenta en el registro global).
GRILLA = dict(w=[2, 3, 5], vida=[60, 240, 500], pen=[0.25, 0.5, 1.0, 2.0], tol=[0.0, 0.5, 1.0], ida=[2.0, 3.0, 5.0],
              L=[30], vuelta=[2.0, 3.0, 5.0], M=[15, 30, 60], n_min=[2, 3], gap=[120, 240, 480], tendencia=[1])


def versiones(grilla: dict | None = None):
    grilla = GRILLA if grilla is None else grilla
    claves = list(grilla)
    for vals in itertools.product(*(grilla[k] for k in claves)):
        yield dict(zip(claves, vals))


def version_id(p: dict) -> str:
    return "LXR_" + "_".join(f"{k}{p[k]:g}" for k in DEFAULT)


def pivotes(h, l, w):
    n = len(h); hi, lo = [], []
    for i in range(w, n - w):
        if h[i] > h[i - w:i].max() and h[i] >= h[i + 1:i + w + 1].max(): hi.append(i)
        if l[i] < l[i - w:i].min() and l[i] <= l[i + 1:i + w + 1].min(): lo.append(i)
    return hi, lo


def reacciones(t, h, l, zonas, p):
    """zonas: lista de dicts con top, bottom, t0, id. Devuelve una lista de reacciones (dict) en orden de pico."""
    t = np.asarray(t, float); h = np.asarray(h, float); l = np.asarray(l, float); n = len(t)
    zt0 = np.array([z["t0"] for z in zonas], float); ztop = np.array([z["top"] for z in zonas], float)
    zbot = np.array([z["bottom"] for z in zonas], float)
    phi, plo = pivotes(h, l, int(p["w"])); out = []
    for lado, piv in ((1, plo), (-1, phi)):
        for i in piv:
            viva = (zt0 <= t[i]) & (t[i] - zt0 <= p["vida"] * 60)
            if not viva.any(): continue
            px = l[i] if lado == 1 else h[i]
            borde = ztop if lado == 1 else zbot
            prof = (borde - px) * lado                                   # cuánto entró el pico en la zona (desde el borde cercano)
            ok = viva & (prof >= -p["tol"]) & (prof <= p["pen"])
            best, bd = -1, np.inf
            for z in np.flatnonzero(ok):
                b = borde[z]
                # ida: la última vela de las L previas que estuvo a >= ida del borde, y desde ahí sin romper el pico
                j0 = max(0, i - int(p["L"])); seg = h[j0:i] if lado == 1 else l[j0:i]
                lej = np.flatnonzero((seg - b) * lado >= p["ida"])
                if not len(lej): continue
                j = j0 + lej[-1]
                medio = l[j + 1:i] if lado == 1 else h[j + 1:i]
                if len(medio) and ((medio - px) * lado < 0).any(): continue
                # vuelta: llega a vuelta del borde antes de romper el pico
                k = -1
                for m in range(i + 1, min(n, i + int(p["M"]) + 1)):
                    if ((l[m] if lado == 1 else h[m]) - px) * lado < 0: break
                    if ((h[m] if lado == 1 else l[m]) - b) * lado >= p["vuelta"]: k = m; break
                if k < 0: continue
                d = abs(b - px)
                if d < bd: best, bd, kbest = z, d, k
            if best < 0: continue
            out.append(dict(lado=lado, i=int(i), t=float(t[i]), precio=float(px), zona=zonas[best].get("id", int(best)),
                            borde=float(borde[best]), k=int(kbest), det_i=int(max(i + int(p["w"]), kbest))))
    out.sort(key=lambda r: (r["i"], r["lado"]))
    return out


def secuencias(h, l, reac, p):
    h = np.asarray(h, float); l = np.asarray(l, float); seqs = []
    for lado in (1, -1):
        cur = []
        for r in (x for x in reac if x["lado"] == lado):
            if cur:
                prev = cur[-1]; enc = r["i"] - prev["i"] <= p["gap"]
                if enc and p["tendencia"]:
                    medio = l[prev["i"] + 1:r["i"]] if lado == 1 else h[prev["i"] + 1:r["i"]]
                    enc = (r["precio"] - prev["precio"]) * lado > 0 and not (len(medio) and ((medio - prev["precio"]) * lado < 0).any())
                if not enc:
                    if len(cur) >= p["n_min"]: seqs.append(cur)
                    cur = []
            cur.append(r)
        if len(cur) >= p["n_min"]: seqs.append(cur)
    res = [dict(lado=s[0]["lado"], reacciones=s, det_i=s[int(p["n_min"]) - 1]["det_i"]) for s in seqs]
    res.sort(key=lambda s: s["reacciones"][0]["i"])
    return res


def detectar(t, h, l, zonas, p=None):
    p = dict(DEFAULT, **(p or {}))
    r = reacciones(t, h, l, zonas, p)
    return dict(version=version_id(p), reacciones=r, secuencias=secuencias(h, l, r, p))
