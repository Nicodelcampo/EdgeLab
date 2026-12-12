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


def posterior_mezcla(m, se, fric, pi, mu_a: float | None = None, tau: float | None = None) -> dict:
    """Posterior de μ (R neto por operación) con prior (1−π)·δ(−fric) + π·N(mu_a, tau²) y verosimilitud m ~ N(μ, se²).
    Vectorizado sobre celdas. Devuelve p_real, media, var (arrays)."""
    mu_a = MU_REAL if mu_a is None else mu_a
    tau = TAU_REAL if tau is None else tau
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


def pi_aprendido(m, se, fric, n, n_min: int = 30, grilla: np.ndarray | None = None, mu_a: float | None = None,
                 tau: float | None = None) -> float:
    """Prior aprendido de la tanda (Bayes empírico): el π que maximiza la verosimilitud marginal de la mezcla de `posterior_mezcla`
    sobre las ideas con n ≥ n_min. Grilla log entre 0,002 y 0,5 (fijada en PREREGISTRO_R5.md). Sin ideas con dato devuelve 0,10."""
    mu_a = MU_REAL if mu_a is None else mu_a
    tau = TAU_REAL if tau is None else tau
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


def escalar(raw: np.ndarray, tope: float | None = None, total: float = 1.0, kappa: float | None = None) -> np.ndarray:
    """Kelly fraccional ABSOLUTO: w = min(κ·raw, tope); si Σw > total, se achica todo en proporción. κ hace que una celda con
    E[μ] = MU_REAL y varianza por operación 1 R² reciba el tope (una ventaja débil sola no recibe el presupuesto entero)."""
    tope = PESO_MAX if tope is None else tope
    kappa = KAPPA if kappa is None else kappa
    w = np.minimum(np.clip(np.asarray(raw, float), 0, None) * kappa, tope)
    s = w.sum()
    return w * (total / s) if s > total else w


def filtro_correlacion(puntaje: np.ndarray, S_dia: np.ndarray, rho_max: float | None = None) -> np.ndarray:
    """Voraz por puntaje: admite una celda sólo si |ρ| de sus sumas diarias con cada admitida es ≤ rho_max. Devuelve máscara."""
    rho_max = RHO_MAX if rho_max is None else rho_max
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


def pesos(post: dict, s2: np.ndarray, S_dia: np.ndarray | None = None, igual: bool = False, tope: float | None = None,
          rho_max: float | None = None) -> np.ndarray:
    """Pesos de la cartera: Kelly fraccional por incertidumbre (o iguales con `igual`) sobre las celdas con E[μ] > 0."""
    tope = PESO_MAX if tope is None else tope
    rho_max = RHO_MAX if rho_max is None else rho_max
    E = np.asarray(post["media"], float)
    raw = np.where(E > 0, E / (np.asarray(s2, float) + post["var"]), 0.0)
    if S_dia is not None:
        raw = np.where(filtro_correlacion(raw, S_dia, rho_max), raw, 0.0)
    w = escalar(raw, tope)
    if igual:   # mismas celdas y misma exposición total, repartida en partes iguales (pregunta 2: ¿aporta el tamaño?)
        k = (w > 0).sum()
        w = np.where(w > 0, w.sum() / max(k, 1), 0.0)
    return w


def e_futilidad(x: np.ndarray, piso: float, techo: float, mu0: float = 0.0, fracciones=None) -> np.ndarray:
    """Trayectoria del e-valor de `EProceso(mu0, piso, techo, 'menor')` sobre la secuencia x (vectorizado; mismo cálculo)."""
    fracciones = FRACCIONES if fracciones is None else fracciones
    x = np.asarray(x, float)
    lam = np.asarray(fracciones, float)[:, None] / (techo - mu0)
    logk = np.cumsum(np.log1p(lam * (mu0 - x)[None, :]), axis=1)
    mx = logk.max(0)
    return np.exp(mx) * np.exp(logk - mx).mean(0)


def corte_freno(x: np.ndarray, piso: float, techo: float, e_umbral: float | None = None, dd_pisos: float | None = None):
    """Índice de la operación tras la cual se corta la celda (las siguientes no se operan) y el motivo; (len(x), None) si no corta.
    Motivos: LIMITE_VIOLADO (x fuera de [piso, techo]), SUSPENDER_FUTILIDAD (e ≥ e_umbral), SUSPENDER_DRAWDOWN (> dd_pisos·|piso|)."""
    e_umbral = E_FUTILIDAD if e_umbral is None else e_umbral
    dd_pisos = DD_MAX_PISOS if dd_pisos is None else dd_pisos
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


def cotas(x_muestra: np.ndarray, margen: float | None = None) -> tuple[float, float]:
    """Cotas del e-proceso declaradas con la muestra (antes del forward): margen × el mínimo y el máximo observados."""
    margen = MARGEN_COTAS if margen is None else margen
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


# --- Regla por tamaño de tanda y tope de riesgo total (RESULTADO_R5.md y PREREGISTRO_R6.md) ---------------------------------------
TANDA_CONFIRMA = 40       # RESULTADO_R5: con 40 ideas o más gana (o empata con menos capital) confirmar con toda la muestra
Q_CONFIRMA = 0.10         # BH sobre la tanda
BLOQUES_MIN = 4           # de 5 bloques de días con operaciones, con suma positiva
DD_MAX_R = 8.0            # config/cartera/cartera.json reglas.dd_max_r (decisión humana, propuesta 2026-10-31)
# Multiplicador del tope por tamaño de tanda: percentil 95 de caída del forward / (σ diaria en muestra · √sesiones) de la regla final
# sin tope, mundo FACTOR del banco, 1.000 rondas por tanda, semilla 20261219 (calibracion_r6.json; vista antes de PREREGISTRO_R6.md).
K_DD_TANDA = {20: 1.689, 40: 1.276, 80: 1.132, 160: 1.016}
HORIZONTE_SESIONES = 742  # sesiones del pseudo-forward del banco (35 meses) con el que se calibró K_DD_TANDA
HOLGURA_TOPE = 1.0        # objetivo del tope = HOLGURA_TOPE × dd_max (ronda 7, PREREGISTRO_R7.md: 1,44 si T16 y T17 pasan)


def k_dd_tanda(k: int) -> float:
    """Multiplicador del tope para una tanda de k ideas: interpolación lineal en log2(k) entre las tandas calibradas, fija fuera de ellas."""
    ks = np.array(sorted(K_DD_TANDA), float)
    return float(np.interp(np.log2(max(int(k), 1)), np.log2(ks), [K_DD_TANDA[int(v)] for v in ks]))


def regla_por_tanda(k: int) -> str:
    """Qué regla usa el generador para una tanda de k ideas prefijadas: BAYES con prior aprendido de la tanda si k < 40; si no, CONFIRMA."""
    return "CONFIRMA" if int(k) >= TANDA_CONFIRMA else "BAYES_APRENDIDO"


def _bh(ps: np.ndarray, q: float) -> np.ndarray:
    """Benjamini-Hochberg: delega en `edgelab.discovery.banco_plantado._bh` (la misma cuenta que usa el banco)."""
    from edgelab.discovery.banco_plantado import _bh as bh_banco
    return bh_banco(ps, q)


def confirma(m, se, S_dia: np.ndarray, N_dia: np.ndarray, q: float | None = None, n_min: int = 30, bloques_min: int | None = None):
    """Confirmación con toda la muestra, idéntica a la regla CONFIRMA del banco: p unilateral normal de m/se, BH q sobre la tanda,
    media > 0, ≥ n_min sesiones con operaciones y ≥ bloques_min de 5 bloques (de días con operaciones) con suma positiva."""
    q = Q_CONFIRMA if q is None else q
    bloques_min = BLOQUES_MIN if bloques_min is None else bloques_min
    from math import erf, sqrt
    m, se = np.asarray(m, float), np.asarray(se, float)
    t = np.where(np.isfinite(se) & (se > 0), m / np.where(se > 0, se, 1), 0.0)
    ps = np.array([0.5 * (1 - erf(v / sqrt(2))) for v in t])
    nom = _bh(ps, q)
    ok = np.zeros(len(m), bool)
    for i in range(len(m)):
        dias = np.flatnonzero(N_dia[i] > 0)
        if not (nom[i] and m[i] > 0 and len(dias) >= n_min):
            continue
        sd = S_dia[i, dias]
        ok[i] = sum(b.sum() > 0 for b in np.array_split(sd, min(5, len(sd))) if len(b)) >= bloques_min
    return ok


def pesos_confirma(m, se, fric, s2, S_dia: np.ndarray, N_dia: np.ndarray) -> np.ndarray:
    """Pesos de CONFIRMA: Kelly fraccional con π = 1 sobre las celdas que confirman (sin filtro de correlación, como se midió)."""
    conf = confirma(m, se, S_dia, N_dia)
    post1 = posterior_mezcla(m, se, fric, 1.0)
    raw = np.where(conf & (post1["media"] > 0), post1["media"] / (np.asarray(s2, float) + post1["var"]), 0.0)
    return escalar(raw)


def sd_diaria(w: np.ndarray, S_dia: np.ndarray, sesiones: int | None = None) -> float:
    """Desvío del P&L diario de la cartera en la muestra (incluye la correlación entre celdas). `sesiones`: sesiones de la muestra,
    contando las que ninguna celda operó (P&L 0); por defecto, las columnas de S_dia."""
    P = np.asarray(w, float) @ np.asarray(S_dia, float)
    D = max(int(sesiones or P.shape[0]), 1)
    return float(np.sqrt(max((P ** 2).sum() / D - (P.sum() / D) ** 2, 0.0)))


def tope_riesgo(w: np.ndarray, S_dia: np.ndarray, sesiones: int | None = None, dd_max: float | None = None,
                horizonte: int | None = None, k_dd: float | None = None, tanda: int | None = None,
                holgura: float | None = None) -> tuple[np.ndarray, float]:
    """Tope de riesgo total: achica toda la cartera (en proporción) para que la caída prevista con 95 %, k_dd·σ_diaria·√horizonte, no
    pase de dd_max R. La caída de la cartera es lineal en la escala de los pesos (el freno corta por celda, no por peso). k_dd por
    defecto: `k_dd_tanda(tanda)` (tanda = filas de S_dia si no se da). `holgura`: el objetivo es holgura × dd_max (dd_max sigue siendo
    el límite de la cuenta contra el que se mide la caída); por defecto HOLGURA_TOPE. Devuelve (pesos, escala)."""
    dd_max = DD_MAX_R if dd_max is None else dd_max
    horizonte = HORIZONTE_SESIONES if horizonte is None else horizonte
    k = k_dd_tanda(len(S_dia) if tanda is None else tanda) if k_dd is None else k_dd
    s = sd_diaria(w, S_dia, sesiones)
    objetivo = dd_max * (HOLGURA_TOPE if holgura is None else holgura)
    pred = k * s * np.sqrt(horizonte)
    esc = 1.0 if pred <= objetivo or pred == 0 else objetivo / pred
    return np.asarray(w, float) * esc, float(esc)
