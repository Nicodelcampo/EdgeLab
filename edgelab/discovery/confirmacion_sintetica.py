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


def alfa_minimo(sorteos):
    """El p familiar más chico que puede dar el nulo de signos con `sorteos` sorteos: 1 / (sorteos + 1)."""
    return 1. / (sorteos + 1)


def alcanzable(alfa, sorteos):
    return alfa >= alfa_minimo(sorteos) * (1 - 1e-9)


def confirma_con(detalle, alfa, t_mitad):
    """Confirmación del motor con umbrales más exigentes, desde el detalle guardado de cada mundo
    (`recuperacion_dr.detalle_completo`): p familiar <= alfa y t > t_mitad en cada mitad."""
    if detalle is None or detalle.get("columna") is None:
        return False
    return bool(detalle["p"] <= alfa and detalle["m1_t"] > t_mitad and detalle["m2_t"] > t_mitad)


def curva_umbral(filas, efecto_min, umbrales, detector="completo_ambos", ancho=(.8, 1.25), nivel=.95):
    """Para cada (alfa, t_mitad): falsos en los nulos, potencia en los plantados cuyo efecto verdadero cae en
    [ancho[0]·efecto_min, ancho[1]·efecto_min] (recupera = confirma el mecanismo plantado) y razón conservadora."""
    nulos = [f[detector]["detalle"] for f in filas if not f["mecanismo"]]
    alt = [(f[detector]["detalle"], f["mecanismo"]) for f in filas if f["mecanismo"] and f.get("efecto") is not None
           and ancho[0] * efecto_min <= f["efecto"] <= ancho[1] * efecto_min]
    out = []
    sorteos = min([d.get("sorteos", 399) for d in nulos + [x for x, _ in alt] if d] or [399])
    for alfa, t in umbrales:
        if not alcanzable(alfa, sorteos):
            out.append(dict(alfa=alfa, t_mitad=t, inalcanzable=True, sorteos=sorteos))
            continue
        kn = sum(confirma_con(d, alfa, t) for d in nulos)
        ka = sum(confirma_con(d, alfa, t) and d.get("mecanismo_obj_ok", False) for d, _ in alt)
        fila = dict(alfa=alfa, t_mitad=t, nulos=len(nulos), k_falsos=kn, plantados=len(alt), k_recupera=ka)
        if nulos and alt:
            fila.update(razon(ka, len(alt), kn, len(nulos), nivel))
        out.append(fila)
    return out


def marcar_objetivo(filas, objetivos, detector="completo_ambos"):
    """Anota en el detalle si la columna de máximo z es del mecanismo plantado (`objetivos`: mecanismo → nombre)."""
    for f in filas:
        d = f[detector].get("detalle")
        if d is not None:
            d["mecanismo_obj_ok"] = bool(f["mecanismo"] and d.get("mecanismo_max") == objetivos[f["mecanismo"]])
    return filas


def mejor_umbral(curva, prior, fric, mu_real=None):
    """El umbral que da mayor P(real | confirma) conservadora; desempata por potencia. Con los objetivos de la canasta."""
    obj = objetivo_canasta(fric, mu_real)
    ok = [dict(c, posterior=posterior(prior, c["razon_conservadora"])) for c in curva if "razon_conservadora" in c]
    if not ok:
        return None
    m = max(ok, key=lambda c: (round(c["posterior"], 3), c["potencia_baja"]))
    m["decision_si_confirma"] = ("CONFIRMA" if m["posterior"] >= obj["pleno"] else
                                 "INCLUIR_FRACCIONAL" if m["posterior"] >= obj["incluir"] else "INSUFICIENTE")
    m["objetivos"] = obj
    return m


def centrar(M, N):
    """Le quita la ventaja a cada columna: resta su media por operación a cada operación (sesiones sin operaciones
    quedan en cero). Conserva colas, rachas, autocorrelación y correlación entre columnas del dato real."""
    import numpy as np
    n = N.sum(0)
    media = np.where(n > 0, M.sum(0) / np.where(n > 0, n, 1), 0.)
    return M - N * media[None, :]


def falsos_reales(M, N, alfa, t_mitad, reps, semilla, bloque=20, sorteos=399):
    """V1: el motor sobre el dato real sin ventaja (centrado) y remuestreado por bloques de sesiones contiguas.
    Devuelve confirmaciones, repeticiones y la cota alta de falsos. Si supera a la de los nulos sintéticos, el
    sintético es demasiado benévolo; el método usa la mayor de las dos."""
    import numpy as np
    from edgelab.discovery import recuperacion_dr as R
    Mc = centrar(M, N)
    D = len(M)
    rng = np.random.default_rng(semilla)
    k = 0
    detalles = []
    for b in range(reps):
        arr = rng.integers(0, D, int(np.ceil(D / bloque)))
        idx = np.concatenate([np.arange(a, a + bloque) % D for a in arr])[:D]
        Mb, Nb = Mc[idx], N[idx]
        mitad = D // 2
        W = np.ones(D)
        e = R.detalle_completo((Mb[:mitad], Nb[:mitad], W[:mitad]), (Mb[mitad:], Nb[mitad:], W[mitad:]),
                               [semilla, b], sorteos=sorteos)
        detalles.append(e)
        k += confirma_con(e, alfa, t_mitad)
    if not alcanzable(alfa, sorteos):
        raise ValueError(f"alfa {alfa} inalcanzable con {sorteos} sorteos (mínimo {alfa_minimo(sorteos):.4f})")
    return dict(confirmaciones=int(k), reps=reps, falsos=k / reps, falsos_alta=cota(k, reps, .95, "alta"),
                sorteos=sorteos, detalles=detalles)


def rep_esperado(p_real, potencia_rep, falsos_rep):
    """Probabilidad de que la réplica (REP u HOLDOUT) confirme, si el método acertó con P(real) = p_real."""
    return p_real * potencia_rep + (1 - p_real) * falsos_rep


def calibracion(casos, cortes=(0., .3, .6, .85, 1.0001)):
    """V3, validación retrospectiva. `casos`: dicts con p_real (lo que dio el método sobre DESC), potencia_rep y
    falsos_rep (de la lectura de réplica de ese caso) y confirma_rep (lo que pasó). Por tramo de p_real compara las
    confirmaciones observadas con las esperadas y da la probabilidad de ver tan pocas (cola baja exacta, suma de
    Bernoulli por convolución): si es chica, el método prometía más de lo que el mercado devolvió."""
    out = []
    for a, b in zip(cortes[:-1], cortes[1:]):
        cs = [c for c in casos if a <= c["p_real"] < b]
        if not cs:
            continue
        ps = [rep_esperado(c["p_real"], c["potencia_rep"], c["falsos_rep"]) for c in cs]
        obs = sum(bool(c["confirma_rep"]) for c in cs)
        dist = [1.]
        for p in ps:                                   # distribución exacta de la suma de Bernoulli
            nueva = [0.] * (len(dist) + 1)
            for k, q in enumerate(dist):
                nueva[k] += q * (1 - p)
                nueva[k + 1] += q * p
            dist = nueva
        out.append(dict(desde=a, hasta=min(b, 1.), casos=len(cs), esperadas=sum(ps), observadas=obs,
                        p_cola_baja=sum(dist[:obs + 1]), p_cola_alta=sum(dist[obs:])))
    return out


def requisito(prior, fric, potencia, mu_real=None, nivel=.95):
    """Qué desempeño necesita el motor en sintético para confirmar (peso pleno) o incluir con este prior y fricción."""
    obj = objetivo_canasta(fric, mu_real)
    out = dict(objetivos=obj, prior=prior, potencia=potencia)
    for nombre in ("pleno", "incluir"):
        lr = razon_necesaria(prior, obj[nombre])
        fmax = potencia / lr
        out[nombre] = dict(p_real=obj[nombre], razon_necesaria=lr, falsos_max=fmax,
                           nulos_sin_falsos=nulos_necesarios(fmax, nivel) if fmax > 0 else None)
    return out


def _filas(rutas):
    import json
    filas = []
    for r in rutas:
        with open(r, encoding="utf-8") as fh:
            filas += json.load(fh)["filas"]
    return filas


def veredicto_desde_archivos(rutas_sim, matriz_real, alfa, t_mitad, prior, fric, compatible, objetivos,
                             reps_placebo=2000, semilla=20261223, mu_real=None):
    """Todo el método de una vez:
    1) falsos y potencia del motor al umbral (alfa, t_mitad), desde los mundos sintéticos guardados;
    2) V1: falsos del motor sobre el dato real centrado (placebo); se usa el peor de los dos;
    3) el motor sobre el dato real (npz con M y N, sesiones × columnas);
    4) P(real | resultado) y decisión con los objetivos de la canasta."""
    import numpy as np
    from edgelab.discovery import recuperacion_dr as R
    filas = marcar_objetivo(_filas(rutas_sim), objetivos)
    mu = objetivo_canasta(fric, mu_real)["mu_real"]
    c = curva_umbral(filas, mu, [(alfa, t_mitad)])[0]
    z = np.load(matriz_real)
    M, N = z["M"], z["N"]
    v1 = falsos_reales(M, N, alfa, t_mitad, reps_placebo, semilla)
    mitad = len(M) // 2
    W = np.ones(len(M))
    real = R.detalle_completo((M[:mitad], N[:mitad], W[:mitad]), (M[mitad:], N[mitad:], W[mitad:]), [semilla, 10 ** 6])
    confirma = confirma_con(real, alfa, t_mitad)
    k_nulo, n_nulo, usado = c["k_falsos"], c["nulos"], "sintetico"
    if v1["falsos_alta"] > c.get("falsos_alta", 1.):              # el real es peor: manda el placebo real
        k_nulo, n_nulo, usado = v1["confirmaciones"], v1["reps"], "placebo_real"
    v = veredicto_canasta(prior, fric, c["k_recupera"], c["plantados"], k_nulo, n_nulo, confirma, compatible,
                          True, mu_real=mu_real)
    v1.pop("detalles")
    return dict(v, umbral=dict(alfa=alfa, t_mitad=t_mitad), sintetico=c, placebo_real=v1, real=real,
                confirma_real=confirma, nulo_usado=usado)


def prior_desde_replica(k_confirmadas, n_lecturas, potencia_rep, falsos_rep, nivel=.95):
    """Prior de la etapa despejado del historial de réplicas: tasa observada = π·potencia + (1 − π)·falsos.
    Devuelve el puntual (recortado a [0, 1]) y la cota alta (con la cota alta de la tasa y falsos en cero),
    que es la que conviene usar: un prior alto infla la probabilidad posterior."""
    tasa = k_confirmadas / n_lecturas
    alta = cota(k_confirmadas, n_lecturas, nivel, "alta")
    puntual = min(1., max(0., (tasa - falsos_rep) / (potencia_rep - falsos_rep)))
    return dict(tasa=tasa, tasa_alta=alta, prior=puntual, prior_alto=min(1., alta / potencia_rep))


def matriz_desde_ops(ops, bloque):
    """Matriz sesión × regla (suma de R neto y cantidad) desde el OPS.csv.gz que guarda `edgelab.sdk.regla_fija.correr`."""
    import numpy as np
    x = ops[ops["bloque"] == bloque]
    reglas = sorted(x["regla"].unique())
    dias = np.sort(x["fecha"].unique())
    M = np.zeros((len(dias), len(reglas)))
    N = np.zeros_like(M)
    fi = np.searchsorted(dias, x["fecha"].to_numpy())
    ci = np.searchsorted(reglas, x["regla"].to_numpy())
    np.add.at(M, (fi, ci), x["R"].to_numpy(float))
    np.add.at(N, (fi, ci), 1.)
    return dias, M, N, reglas


def casos_regla_fija(raiz, umbrales, semilla=20261223):
    """V3 con lo que ya existe: para cada campaña de regla fija con OPS.csv.gz, el motor sobre su DESC (familia =
    sus reglas) y, si la regla elegida tiene REP guardado, lo que pasó en REP. No lee datos nuevos: DESC y REP ya
    leídos por la campaña."""
    from pathlib import Path
    import numpy as np
    import pandas as pd
    from edgelab.discovery import recuperacion_dr as R
    out = []
    for ruta in sorted(Path(raiz).rglob("OPS.csv.gz")):
        ops = pd.read_csv(ruta)
        if not {"fecha", "bloque", "regla", "R"} <= set(ops.columns) or "DESC" not in set(ops["bloque"]):
            continue
        dias, M, N, reglas = matriz_desde_ops(ops, "DESC")
        mitad = len(M) // 2
        W = np.ones(len(M))
        e = R.detalle_completo((M[:mitad], N[:mitad], W[:mitad]), (M[mitad:], N[mitad:], W[mitad:]), [semilla])
        regla = None if e["columna"] is None else reglas[e["columna"]]
        caso = dict(campana=ruta.parent.name, reglas=len(reglas), regla=regla, z=e["z"], p=e["p"], n=e["n"],
                    m1_t=e["m1_t"], m2_t=e["m2_t"],
                    confirma={f"{a}_{t}": confirma_con(e, a, t) for a, t in umbrales})
        rep = ops[(ops["bloque"] == "REP") & (ops["regla"] == regla)] if regla else ops.iloc[:0]
        if len(rep):
            x = rep["R"].to_numpy(float)
            caso["rep"] = dict(n=len(x), media=float(x.mean()), t=float(x.mean() / x.std(ddof=1) * len(x) ** .5))
        out.append(caso)
    return out


def elegir_y_reportar(filas_eleccion, filas_reporte, umbrales, efecto_min, prior, fric, priors_reporte, mu_real=None):
    """Plan M1_V5_CALIBRACION_MOTOR_PLAN: elige el umbral con unos mundos y reporta sus cifras con otros, para que
    la elección no infle la razón. Devuelve el elegido, su curva de elección y su lectura en los mundos de reporte."""
    ce = curva_umbral(filas_eleccion, efecto_min, umbrales)
    m = mejor_umbral(ce, prior, fric, mu_real)
    if m is None:
        return dict(elegido=None, curva_eleccion=ce)
    cr = curva_umbral(filas_reporte, efecto_min, [(m["alfa"], m["t_mitad"])])[0]
    obj = objetivo_canasta(fric, mu_real)
    lectura = {}
    for pr in priors_reporte:
        p = posterior(pr, cr["razon_conservadora"]) if "razon_conservadora" in cr else None
        lectura[str(pr)] = dict(p_real=p, decision=None if p is None else
                                ("CONFIRMA" if p >= obj["pleno"] else "INCLUIR_FRACCIONAL" if p >= obj["incluir"] else "INSUFICIENTE"),
                                requisito=requisito(pr, fric, cr.get("potencia_baja", 0.) or 1e-9, mu_real)["pleno"])
    return dict(elegido=dict(alfa=m["alfa"], t_mitad=m["t_mitad"]), curva_eleccion=ce, reporte=cr, lectura=lectura,
                objetivos=obj)
