"""Confirmación con n real acotado, calibrada con mundos sintéticos.

Método en docs/research/METODO_CONFIRMACION_SINTETICA.md. Idea: los mundos sintéticos no agregan información sobre
el mercado real; miden cuánto vale un resultado real del motor. Con la potencia del motor (mundos con ventaja del
tamaño mínimo útil, al mismo n que el real) y su tasa de falsos (mundos nulos al mismo n), un resultado real tiene una
razón de verosimilitud; con el prior de la familia sale la probabilidad de que la ventaja sea real.
Todo es conservador: potencia por su cota baja y falsos por su cota alta (Clopper-Pearson).
"""
from __future__ import annotations

import math


def _mu_real(mu_real):
    if mu_real is not None:
        return mu_real
    from edgelab.generador_prior.cartera_debil import MU_REAL
    return MU_REAL


def valor_esperado(p_real, fric, mu_real=None):
    """R neto esperado por operación de una pata con P(real) = p_real (mezcla de `cartera_debil`: real rinde
    MU_REAL, nula rinde −fricción)."""
    mu = _mu_real(mu_real)
    return p_real * mu - (1 - p_real) * fric


def objetivo_canasta(fric, mu_real=None, fraccion=.75):
    """Objetivos derivados de la investigación de canastas (`cartera_debil`, decide por valor esperado neto):
    - incluir: P(real) desde la que la pata tiene valor esperado neto positivo y entra chica y fraccional;
    - pleno: P(real) desde la que el valor esperado llega a `fraccion` del de una ventaja real (peso casi pleno)."""
    mu = _mu_real(mu_real)
    return dict(incluir=fric / (mu + fric), pleno=(fraccion * mu + fric) / (mu + fric), mu_real=mu, fric=fric)


def _cdf_binomial(k, n, p):
    """P(X <= k) para X ~ Bin(n, p), exacto en log."""
    if p <= 0:
        return 1.
    if p >= 1:
        return 1. if k >= n else 0.
    lp, lq = math.log(p), math.log1p(-p)
    t = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1) + i * lp + (n - i) * lq for i in range(k + 1)]
    m = max(t)
    return min(1., math.exp(m) * sum(math.exp(x - m) for x in t))


def cota(k, n, nivel=.95, lado="alta"):
    """Cota unilateral de Clopper-Pearson de una proporción k/n al `nivel` dado."""
    if not 0 <= k <= n or n <= 0:
        raise ValueError("k y n no válidos")
    a = 1 - nivel
    if lado == "alta":
        if k == n:
            return 1.
        f = lambda p: _cdf_binomial(k, n, p) - a          # baja con p; buscamos el p donde vale a
    elif lado == "baja":
        if k == 0:
            return 0.
        f = lambda p: a - (1 - _cdf_binomial(k - 1, n, p))  # P(X >= k) sube con p
    else:
        raise ValueError("lado es 'alta' o 'baja'")
    lo, hi = 0., 1.
    for _ in range(80):
        mid = (lo + hi) / 2
        if f(mid) > 0:                                     # en ambos lados f baja con p
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def razon(k_alt, n_alt, k_nulo, n_nulo, nivel=.95):
    """Razón de verosimilitud de «el motor confirma»: potencia / falsos, puntual y conservadora."""
    pot, alfa = k_alt / n_alt, k_nulo / n_nulo
    pot_baja, alfa_alta = cota(k_alt, n_alt, nivel, "baja"), cota(k_nulo, n_nulo, nivel, "alta")
    return dict(potencia=pot, falsos=alfa, potencia_baja=pot_baja, falsos_alta=alfa_alta,
                razon=pot / alfa if alfa > 0 else math.inf, razon_conservadora=pot_baja / alfa_alta)


def posterior(prior, lr):
    """P(ventaja real | el motor confirma) con prior de la familia y razón de verosimilitud."""
    if not 0 < prior < 1:
        raise ValueError("prior en (0, 1)")
    if math.isinf(lr):
        return 1.
    o = prior / (1 - prior) * lr
    return o / (1 + o)


def razon_necesaria(prior, objetivo):
    """Razón mínima para que la probabilidad posterior llegue a `objetivo`."""
    return objetivo / (1 - objetivo) * (1 - prior) / prior


def nulos_necesarios(falsos_max, nivel=.95, falsos_vistos=0):
    """Mundos nulos mínimos para que la cota alta de falsos quede en `falsos_max` con `falsos_vistos` confirmaciones."""
    n = max(1, falsos_vistos + 1)
    while cota(falsos_vistos, n, nivel, "alta") > falsos_max:
        n = int(n * 1.25) + 1
    lo, hi = max(1, n // 2), n
    while lo < hi:
        mid = (lo + hi) // 2
        if cota(falsos_vistos, mid, nivel, "alta") <= falsos_max:
            hi = mid
        else:
            lo = mid + 1
    return lo


def desempeno_necesario(prior, objetivo, potencia):
    """Tasa de falsos máxima (cota alta) que necesita el motor con esa potencia (cota baja) para llegar a `objetivo`."""
    return potencia / razon_necesaria(prior, objetivo)


def pareado(n_real, n_sint, tolerancia=.25):
    """El mundo sintético sólo informa sobre el real si el n de operaciones es comparable."""
    return abs(n_sint - n_real) <= tolerancia * n_real


def veredicto_canasta(prior, fric, k_alt, n_alt, k_nulo, n_nulo, confirma_real, compatible, placebo_real_ok,
                      nivel=.95, mu_real=None):
    """Como `veredicto`, con los dos objetivos de la canasta: CONFIRMA (peso pleno), INCLUIR_FRACCIONAL (valor
    esperado neto positivo, entra chica con el freno de futilidad del forward) o INSUFICIENTE."""
    obj = objetivo_canasta(fric, mu_real)
    v = veredicto(prior, obj["pleno"], k_alt, n_alt, k_nulo, n_nulo, confirma_real, compatible, placebo_real_ok, nivel)
    v["objetivos"] = obj
    if v["decision"] == "INSUFICIENTE" and v["posterior"] >= obj["incluir"]:
        v["decision"] = "INCLUIR_FRACCIONAL"
    if v.get("posterior") is not None:
        v["valor_esperado"] = valor_esperado(v["posterior"], fric, obj["mu_real"])
    return v


def veredicto(prior, objetivo, k_alt, n_alt, k_nulo, n_nulo, confirma_real, compatible, placebo_real_ok, nivel=.95):
    """Decisión sobre un resultado real. Exige la compuerta de compatibilidad y que los placebos reales no confirmen
    más que el nulo sintético; si no, el sintético no puede reemplazar potencia y se vuelve a la vía clásica."""
    r = razon(k_alt, n_alt, k_nulo, n_nulo, nivel)
    out = dict(**r, prior=prior, objetivo=objetivo, razon_necesaria=razon_necesaria(prior, objetivo))
    if not (compatible and placebo_real_ok):
        return dict(out, decision="NO_APLICA", motivo="sintético no transferible (compatibilidad o placebo real)")
    if not confirma_real:
        return dict(out, posterior=None, decision="NO_CONFIRMA")
    p = posterior(prior, r["razon_conservadora"])
    return dict(out, posterior=p, decision="CONFIRMA" if p >= objetivo else "INSUFICIENTE")
