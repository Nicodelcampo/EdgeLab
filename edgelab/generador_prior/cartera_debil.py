"""Cartera de ventajas débiles sin confirmación (pedido de Nico, 2026-12-12: «La mayoría no tendrá potencia y eso lo sabemos. Se
puede ser rentable igual»).

En vez de operar sólo lo que pasa una confirmación con potencia, decide por valor esperado NETO con un prior honesto, opera chico y
fraccional lo que tiene valor esperado positivo, reparte entre muchas ventajas poco correlacionadas y corta en el forward lo que no rinde.

  posterior_mezcla   prior = (1 − π)·{μ = −fricción} + π·N(μ_a, τ²): «nula» rinde −fricción neta; «real» rinde un efecto achicado.
                     Con la media m y su error se (agrupado por día) da P(real | datos), E[μ] y Var[μ] en forma cerrada.
                     La multiplicidad entra por π (tasa base por tipo de idea del asignador × deflactor), no por un umbral de p.
  pesos              Kelly fraccional w = κ·E[μ] / (s² + Var[μ]) (s² = varianza por operación), sólo E[μ] > 0; filtro voraz de correlación
                     |ρ| ≤ 0,5 entre sumas diarias; tope 0,25 por celda y Σw ≤ 1 (defectos de `edgelab.funnel.canasta`).
  freno              e-proceso de futilidad de `edgelab.funnel.secuencial.EProceso` (H0: E[x] ≥ 0, lado «menor») sobre las operaciones
                     netas del forward: corta cuando e ≥ 10 (α 0,10, Ville); además drawdown de la celda > 8 × |piso| y LIMITE_VIOLADO.

Medición en el banco plantado: `tools/cartera_debil_banco.py` (pre-registro `docs/research/cartera_debil_20261212/PREREGISTRO.md`).
Sólo numpy: scipy y numba no están en el entorno declarado (tests/test_dependencias_lock.py).
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np


def _secuencial():
    """`edgelab/funnel/secuencial.py` cargado por ruta: el `__init__` de `edgelab.funnel` importa numba (no está en este entorno)."""
    if "edgelab.funnel.secuencial" in sys.modules:
        return sys.modules["edgelab.funnel.secuencial"]
    nombre = "_edgelab_funnel_secuencial"
    if nombre not in sys.modules:
        ruta = Path(__file__).resolve().parents[1] / "funnel" / "secuencial.py"
        spec = importlib.util.spec_from_file_location(nombre, ruta)
        mod = importlib.util.module_from_spec(spec)
        sys.modules[nombre] = mod
        spec.loader.exec_module(mod)
    return sys.modules[nombre]


FRACCIONES = _secuencial().FRACCIONES

# Prior del efecto si la idea es real (R neto por operación): el efecto útil del repo (0,10 R, puerta MDE de la cadena) achicado por
# lo que cae fuera de muestra (McLean-Pontiff 2016: −26 %, `triage.ACHIQUE_FUERA_DE_MUESTRA`). τ = 0,05: deja 7 % de masa bajo cero.
MU_REAL = 0.10 * (1 - 0.26)
TAU_REAL = 0.05
PESO_MAX = 0.25          # canasta.DEFECTOS["peso_max"]
RHO_MAX = 0.5            # filtro de correlación (validador_proceso corr_max 0,5)
E_FUTILIDAD = 10.0       # 1 / alfa_futilidad 0,10 (canasta.DEFECTOS)
DD_MAX_PISOS = 8.0       # canasta.DEFECTOS["dd_max_r"]: 8 × pérdida máxima por operación
KAPPA = PESO_MAX / MU_REAL  # ver `escalar`
MARGEN_COTAS = 1.5       # cotas del e-proceso: 1,5 × el rango observado en muestra (declaradas antes del forward)


def _npdf(x, mu, var):
    return np.exp(-0.5 * (x - mu) ** 2 / var) / np.sqrt(2 * np.pi * var)


def posterior_mezcla(m, se, fric, pi, mu_a: float = MU_REAL, tau: float = TAU_REAL) -> dict:
    """Posterior de μ (R neto por operación) con prior (1−π)·δ(−fric) + π·N(mu_a, tau²) y verosimilitud m ~ N(μ, se²).
    Vectorizado sobre celdas. Devuelve p_real, media, var (arrays)."""
    m, se, fric, pi = (np.asarray(v, float) for v in (m, se, fric, pi))
    se2 = np.maximum(se, 1e-9) ** 2
    l0 = _npdf(m, -fric, se2)
    l1 = _npdf(m, mu_a, tau ** 2 + se2)
    num = pi * l1
    den = num + (1 - pi) * l0
    p1 = np.where(den > 0, num / np.where(den > 0, den, 1.0), pi)
    v1 = 1.0 / (1.0 / tau ** 2 + 1.0 / se2)
    m1 = v1 * (mu_a / tau ** 2 + m / se2)
    media = p1 * m1 + (1 - p1) * (-fric)
    var = p1 * (v1 + m1 ** 2) + (1 - p1) * fric ** 2 - media ** 2
    return dict(p_real=p1, media=media, var=np.maximum(var, 0.0), media_real=m1, var_real=v1)


def pi_aprendido(m, se, fric, n, n_min: int = 30, grilla: np.ndarray | None = None, mu_a: float = MU_REAL,
                 tau: float = TAU_REAL) -> float:
    """Prior aprendido de la tanda (Bayes empírico): el π que maximiza la verosimilitud marginal de la mezcla de `posterior_mezcla`
    sobre las ideas con n ≥ n_min. Grilla log entre 0,002 y 0,5 (fijada en PREREGISTRO_R5.md). Sin ideas con dato devuelve 0,10."""
    m, se, fric, n = (np.asarray(v, float) for v in (m, se, fric, n))
    ok = (n >= n_min) & np.isfinite(se)
    if not ok.any():
        return 0.10
    g = np.geomspace(0.002, 0.5, 60) if grilla is None else np.asarray(grilla, float)
    se2 = np.maximum(se[ok], 1e-9) ** 2
    l0 = _npdf(m[ok], -fric[ok], se2)
    l1 = _npdf(m[ok], mu_a, tau ** 2 + se2)
    ll = np.log(np.maximum((1 - g[:, None]) * l0[None] + g[:, None] * l1[None], 1e-300)).sum(1)
    return float(g[int(np.argmax(ll))])


def media_y_error(S_dia: np.ndarray, N_dia: np.ndarray):
    """Media por operación y su error agrupado por día (la t de `banco_plantado._t`): se = √Σ_d S_d² / n."""
    n = N_dia.sum(-1)
    m = np.where(n > 0, S_dia.sum(-1) / np.maximum(n, 1), 0.0)
    se = np.where(n > 0, np.sqrt((S_dia ** 2).sum(-1)) / np.maximum(n, 1), np.inf)
    return m, se, n


def escalar(raw: np.ndarray, tope: float = PESO_MAX, total: float = 1.0, kappa: float | None = None) -> np.ndarray:
    """Kelly fraccional ABSOLUTO: w = min(κ·raw, tope); si Σw > total, se achica todo en proporción. κ hace que una celda con
    E[μ] = MU_REAL y varianza por operación 1 R² reciba el tope (una ventaja débil sola no recibe el presupuesto entero)."""
    kappa = KAPPA if kappa is None else kappa
    w = np.minimum(np.clip(np.asarray(raw, float), 0, None) * kappa, tope)
    s = w.sum()
    return w * (total / s) if s > total else w


def filtro_correlacion(puntaje: np.ndarray, S_dia: np.ndarray, rho_max: float = RHO_MAX) -> np.ndarray:
    """Voraz por puntaje: admite una celda sólo si |ρ| de sus sumas diarias con cada admitida es ≤ rho_max. Devuelve máscara."""
    orden = np.argsort(-puntaje)
    ok = np.zeros(len(puntaje), bool)
    Z = S_dia - S_dia.mean(1, keepdims=True)
    nz = np.sqrt((Z ** 2).sum(1)); nz[nz == 0] = np.inf
    Z = Z / nz[:, None]
    for i in orden:
        if puntaje[i] <= 0:
            break
        adm = np.flatnonzero(ok)
        if len(adm) and np.abs(Z[adm] @ Z[i]).max() > rho_max:
            continue
        ok[i] = True
    return ok


def pesos(post: dict, s2: np.ndarray, S_dia: np.ndarray | None = None, igual: bool = False, tope: float = PESO_MAX,
          rho_max: float = RHO_MAX) -> np.ndarray:
    """Pesos de la cartera: Kelly fraccional por incertidumbre (o iguales con `igual`) sobre las celdas con E[μ] > 0."""
    E = np.asarray(post["media"], float)
    raw = np.where(E > 0, E / (np.asarray(s2, float) + post["var"]), 0.0)
    if S_dia is not None:
        raw = np.where(filtro_correlacion(raw, S_dia, rho_max), raw, 0.0)
    w = escalar(raw, tope)
    if igual:   # mismas celdas y misma exposición total, repartida en partes iguales (pregunta 2: ¿aporta el tamaño?)
        k = (w > 0).sum()
        w = np.where(w > 0, w.sum() / max(k, 1), 0.0)
    return w


def e_futilidad(x: np.ndarray, piso: float, techo: float, mu0: float = 0.0, fracciones=FRACCIONES) -> np.ndarray:
    """Trayectoria del e-valor de `EProceso(mu0, piso, techo, 'menor')` sobre la secuencia x (vectorizado; mismo cálculo)."""
    x = np.asarray(x, float)
    lam = np.asarray(fracciones, float)[:, None] / (techo - mu0)
    logk = np.cumsum(np.log1p(lam * (mu0 - x)[None, :]), axis=1)
    mx = logk.max(0)
    return np.exp(mx) * np.exp(logk - mx).mean(0)


def corte_freno(x: np.ndarray, piso: float, techo: float, e_umbral: float = E_FUTILIDAD, dd_pisos: float = DD_MAX_PISOS):
    """Índice de la operación tras la cual se corta la celda (las siguientes no se operan) y el motivo; (len(x), None) si no corta.
    Motivos: LIMITE_VIOLADO (x fuera de [piso, techo]), SUSPENDER_FUTILIDAD (e ≥ e_umbral), SUSPENDER_DRAWDOWN (> dd_pisos·|piso|)."""
    x = np.asarray(x, float)
    n = len(x)
    if n == 0:
        return 0, None
    cand = []
    fuera = np.flatnonzero((x < piso) | (x > techo))
    if len(fuera):
        cand.append((int(fuera[0]), "LIMITE_VIOLADO"))
    xc = np.clip(x, piso, techo)
    e = e_futilidad(xc, piso, techo)
    f = np.flatnonzero(e >= e_umbral)
    if len(f):
        cand.append((int(f[0]), "SUSPENDER_FUTILIDAD"))
    eq = np.cumsum(x)
    dd = np.maximum.accumulate(np.maximum(eq, 0)) - eq
    d = np.flatnonzero(dd > dd_pisos * abs(piso))
    if len(d):
        cand.append((int(d[0]), "SUSPENDER_DRAWDOWN"))
    if not cand:
        return n, None
    i, motivo = min(cand)
    return i + 1, motivo


def cotas(x_muestra: np.ndarray, margen: float = MARGEN_COTAS) -> tuple[float, float]:
    """Cotas del e-proceso declaradas con la muestra (antes del forward): margen × el mínimo y el máximo observados."""
    x = np.asarray(x_muestra, float)
    lo = float(min(x.min(), -1e-3)) if len(x) else -1.0
    hi = float(max(x.max(), 1e-3)) if len(x) else 1.0
    return margen * lo, margen * hi


def decision(m, se, n, fric, pi, s2, S_dia=None, n_min: int = 30, igual: bool = False) -> dict:
    """Decisión completa para un lote de ideas prefijadas: posterior, quién opera y con cuánto. n < n_min no opera (sin dato)."""
    post = posterior_mezcla(m, se, fric, pi)
    post["media"] = np.where(np.asarray(n) >= n_min, post["media"], -np.abs(np.asarray(fric, float)))
    w = pesos(post, s2, S_dia, igual=igual)
    return dict(post=post, pesos=w, opera=w > 0)


def valor_esperado_cartera(post: dict, w: np.ndarray, ops_por_mes: np.ndarray) -> float:
    """R neto esperado por mes de la cartera con pesos w: Σ w·E[μ]·operaciones por mes."""
    return float(np.sum(np.asarray(w) * np.asarray(post["media"]) * np.asarray(ops_por_mes)))
