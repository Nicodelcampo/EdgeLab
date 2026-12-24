"""La carrera: cada estrategia base corre por etapas de meses y se corta apenas deja de prometer; cada brazo (mercado, ventana, familia) compite contra su doble falso.

Doble falso: la misma fábrica, con las señales y los factores tomados de otra sesión. Pasa por las mismas etapas y la misma selección, así que mide cuánto
"descubre" la fábrica cuando no hay nada. Un brazo sólo sigue si lo real le gana a lo falso en meses que no eligieron. El examen se lee una sola vez por
estrategia terminada, se guarda aparte y nunca decide qué se genera.
"""
from __future__ import annotations

import json
import time
import zlib
from pathlib import Path

import numpy as np

from .datos import MERCADOS, presentes, vix
from .panel import FACTORES, FAMILIAS, VENTANAS, Base, Panel, jugar, senales, sortear

# etapa: (fracción de los meses de taller, t mínimo del mejor par neto para seguir)
ETAPAS = ((.25, 1.8), (.5, 2.2), (1., 0.))
MIN_OPS_MES = 4.
NF = len(FACTORES)


def condiciones(p: np.ndarray) -> np.ndarray:
    """[operación, 1 + 4 por factor]: siempre, arriba de la mitad, abajo, tercio de arriba, tercio de abajo."""
    v = p < 255; return np.concatenate([np.ones((1, p.shape[1]), bool), (p > 50) & v, (p <= 50) & v, (p > 67) & v, (p <= 33) & v]).T.astype("float32")


def nombre(j: int) -> str:
    if j == 0: return ""
    c, f = divmod(j - 1, NF); return list(FACTORES)[f] + (">.5", "<=.5", ">.67", "<=.33")[c]


def mensual(C: np.ndarray, n: np.ndarray, m: np.ndarray, M: int) -> tuple[np.ndarray, np.ndarray]:
    """Neto mensual y cantidad de operaciones de todos los pares de condiciones: [M, c, c], [c, c]."""
    W = np.zeros((M, C.shape[1], C.shape[1]), "float32"); o = np.argsort(m, kind="stable"); C, n, m = C[o], n[o].astype("float32"), m[o]; b = np.searchsorted(m, np.arange(M + 1))
    for i in range(M):
        if b[i + 1] > b[i]: c = C[b[i]:b[i + 1]]; W[i] = (c * n[b[i]:b[i + 1], None]).T @ c
    return W, C.T @ C


def ajustada(t, meses: int):
    """Lleva la t de pocos meses a la escala normal: con 16 meses una t de 3 vale 2,5. Sin esto, la poca historia pasa más fácil."""
    v = max(meses - 1, 1); return t * (1 - 1 / (4 * v)) / np.sqrt(1 + t * t / (2 * v))


def tes(W: np.ndarray, N: np.ndarray, meses: int, minimo: float | None = None) -> np.ndarray:
    minimo = MIN_OPS_MES if minimo is None else minimo
    s = W.std(0, ddof=1); t = np.where(s > 0, W.mean(0) / np.maximum(s, 1e-9) * len(W) ** .5, -9.); return np.where(N >= minimo * meses, ajustada(t, len(W)), -9.)


class Pista:
    """Un mercado en una ventana: panel listo, meses de taller en orden de carrera y costo."""

    def __init__(z, panel: Panel, costo: float, semilla: int = 0, planta: tuple[int, float] | None = None):
        """`planta` = (condición, ATR por operación): ventaja inventada, sólo para comprobar que la fábrica la encuentra."""
        z.planta = planta; z.P = panel; B = panel.B; z.ym = B.ses // 100; z.costo = costo / B.atr; g = np.random.default_rng(semilla); t = np.unique(z.ym[B.parte == 1]); z.meses = t
        bloque = np.arange(len(t)) // 4; z.et = np.concatenate([g.permutation(np.flatnonzero(bloque == b)) for b in np.unique(bloque)]); vuelta = np.concatenate([np.arange((bloque == b).sum()) for b in np.unique(bloque)])
        z.turno = np.empty(len(t), int); z.turno[z.et] = vuelta     # 0..3: en qué cuarto entra cada mes, parejo en el tiempo
        z.lado_ab = np.arange(len(t)) % 2; z.pos = np.full(B.n, -1); s = B.parte == 1; z.pos[s] = np.searchsorted(t, z.ym[s]); z.ex = B.parte == 2; z.desc = np.flatnonzero(B.parte > 0); z.vistas = {}

    def fuente(z, r: int):
        if not r: return None
        f = np.arange(z.P.B.n); f[z.desc] = np.roll(z.desc, r); return f

    def _jugar(z, q, usa, S, f):
        d, k, s, g, p = jugar(z.P, q, usa, S, f)
        if z.planta and f is None: g = g + z.planta[1] * condiciones(p)[:, z.planta[0]]
        return d, k, s, g, p

    def correr(z, q: dict, r: int = 0, cortar: bool = True, unica: bool = False) -> dict:
        """Corre una base. Devuelve etapa alcanzada, t elegida en la mitad A y medida en la B, y la estrategia final si llegó.

        `unica`: si sus operaciones del primer cuarto ya se vieron (dos fichas distintas pueden operar igual), corta con `repetida`."""
        S = senales(z.P, q); f = z.fuente(r); turno = np.where(z.pos >= 0, z.turno[z.pos], 9); W = N = None; ini = 0.; out = dict(etapa=0, ops=0)
        L = []
        for e, (fr, minimo) in enumerate(ETAPAS):
            usa = (turno >= ini * 4) & (turno < fr * 4); d, k, s, g, p = z._jugar(q, usa, S, f); n = g - z.costo[d]; w, c = mensual(condiciones(p), n, z.pos[d], len(z.meses)); W, N = (w, c) if W is None else (W + w, N + c); L.append((d, s, g, n)); ini = fr
            if e == 0:
                h = zlib.crc32(np.ascontiguousarray(d).tobytes() + np.ascontiguousarray(s).tobytes() + np.round(g, 4).tobytes()); out["huella"] = h
                if unica and h in z.vistas.setdefault(r, set()): out["repetida"] = True; return out
                z.vistas.setdefault(r, set()).add(h)
            hechos = np.flatnonzero(z.turno < fr * 4); t = tes(W[hechos], N, len(hechos)); out.update(etapa=e + 1, ops=int(N[0, 0])); out[f"t{e + 1}"] = round(float(t.max()), 2)
            if t.max() < minimo and cortar: return out
        A, B = z.lado_ab == 0, z.lado_ab == 1; ta = tes(W[A], N, len(z.meses)); i = np.unravel_index(ta.argmax(), ta.shape); wb = W[B][:, i[0], i[1]]; out["tA"], out["tB"] = round(float(ta[i]), 2), round(float(ajustada(wb.mean() / max(wb.std(ddof=1), 1e-9) * len(wb) ** .5, len(wb))), 2)
        tb = tes(W[B], N, len(z.meses)); fin = np.where((ta > .8) & (tb > .8), t, -9.); i = np.unravel_index(fin.argmax(), fin.shape)
        if fin[i] < 3.: return out
        i = sorted(int(v) for v in i); d, k, s, g, p = z._jugar(q, z.P.B.parte > 0, S, f); C = condiciones(p); v = (C[:, i[0]] * C[:, i[1]]) > 0; d, g = d[v], g[v]; n = g - z.costo[d]; e = z.ex[d]; mx = len(np.unique(z.ym[z.ex])); pm = np.bincount(np.searchsorted(np.unique(z.ym[z.ex]), z.ym[d[e]]), n[e], mx)
        dias, inv = np.unique(d, return_inverse=True); out.update(final=dict(cond=[nombre(j) for j in i if j], t=round(float(fin[i[0], i[1]]), 2), padres=round(float(min(t[k, k] for k in i)), 2), ops_mes=round(float((~e).sum() / len(z.meses)), 1), bruto=round(float(g[~e].mean()), 4), neto=round(float(n[~e].mean()), 4)),
            examen=dict(ops=int(e.sum()), bruto=round(float(g[e].mean()), 4) if e.any() else None, neto=round(float(n[e].mean()), 4) if e.any() else None, t=round(float(ajustada(pm.mean() / max(pm.std(ddof=1), 1e-9) * mx ** .5, mx)), 2)), serie=[z.P.B.ses[dias].tolist(), np.round(np.bincount(inv, n), 3).tolist()])
        return out


def mutar(q: dict, fam: str, g: np.random.Generator) -> dict:
    """Hija: conserva cada gen con probabilidad 0,7 y sortea el resto."""
    n = sortear(fam, g); r = {k: (q[k] if g.random() < .7 else n[k]) for k in q}; r["p"] = {k: (q["p"][k] if g.random() < .7 else n["p"][k]) for k in q["p"]}; r["fam"] = fam; return r


def veredicto(real: list, falso: list, minimo: int) -> tuple[bool, float, float]:
    """(seguir, ventaja, error): ventaja = t en meses que no eligieron, real menos falso; una base cortada cuenta cero en los dos lados."""
    a, b = np.array(real, float), np.array(falso, float)
    if len(a) < minimo: return True, 0., 9.
    v = float(a.mean() - b.mean()); e = float((a.var() / len(a) + b.var() / len(b)) ** .5); return v + .5 * e > .05, round(v, 3), round(e, 3)


def tanda(origen, cache, salida: Path, mercado: str, ventana: str, familias, costo: float, semilla: int, hasta: float, tam: int = 12, minimo: int = 36, tope: int = 120, p_sin_corte: float = .08, bases=None, semillas: dict | None = None) -> dict:
    """Corre los brazos de un mercado y ventana hasta que todos cierren, lleguen al tope o se acabe el tiempo. Escribe una línea por base."""
    bases = bases if bases is not None else {}
    for m in presentes(origen):
        if m not in bases: bases[m] = Base(m, origen, cache)
    pista = Pista(Panel(bases[mercado], VENTANAS[ventana], bases, vix(origen)), costo, semilla); se = semillas or {}; arm = {f: dict(r=[], f=[], pr=list(se.get(f, {}).get("r", [])), pf=list(se.get(f, {}).get("f", [])), abierto=True) for f in familias}; ro = (47, 109, 151, 211, 307, 401, 503); n = 0; t0 = time.time()
    with Path(salida).open("a", encoding="utf8") as fh:
        while any(a["abierto"] for a in arm.values()) and time.time() < hasta:
            for fam in [f for f, a in arm.items() if a["abierto"]]:
                a = arm[fam]
                for _ in range(tam):
                    g = np.random.default_rng([semilla, MERCADOS.index(mercado), list(VENTANAS).index(ventana), FAMILIAS.index(fam), n]); n += 1; libre = bool(g.random() < p_sin_corte)
                    for lado, pool, r in (("r", a["pr"], 0), ("f", a["pf"], int(ro[int(g.integers(len(ro)))]))):
                        h = np.random.default_rng([semilla, n, 7]); hija = bool(pool) and h.random() < .35; q = mutar(pool[int(h.integers(len(pool)))], fam, h) if hija else sortear(fam, h); ti = time.time(); o = pista.correr(q, r, cortar=not libre, unica=True)
                        if "repetida" in o: continue
                        paso = all(o.get(f"t{i + 1}", -9) >= c for i, (_, c) in enumerate(ETAPAS)) and "tB" in o
                        if not hija: a[lado].append(o["tB"] if paso else 0.)      # una hija hereda la suerte de su madre: no es evidencia del brazo
                        if "final" in o and paso: pool.append(q)
                        fh.write(json.dumps(dict(m=mercado, v=ventana, fam=fam, falso=r, libre=libre, hija=hija, paso=paso, seg=round(time.time() - ti, 3), q=q, **o)) + "\n")
                    if time.time() > hasta: break
                sigue, v, e = veredicto(a["r"], a["f"], minimo); a["abierto"] = sigue and len(a["r"]) < tope; a.update(ventaja=v, error=e)
                fh.flush()
    return dict(m=mercado, v=ventana, seg=round(time.time() - t0, 1), brazos={f: dict(bases=len(a["r"]), ventaja=a.get("ventaja", 0.), error=a.get("error", 9.), abierto=a["abierto"], reales=len(a["pr"]), falsas=len(a["pf"])) for f, a in arm.items()})
