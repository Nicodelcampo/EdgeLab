"""Detectores que combinan evidencia entre reglas emparentadas, con la interfaz común del evaluador de fuentes:
f(M, N, familias) -> dict(cols, z, p, elegibles, ...).

Idea (propuesta de Astra, 2026-12-18): cada regla conserva su evidencia y recibe apoyo parcial de sus hermanas
(misma exposición, sentido y régimen en otro instrumento). El apoyo ayuda cuando la ventaja es compartida y estorba
cuando es aislada. El detector adaptativo no elige entre «individual» y «apoyo» mirando el p: busca el máximo
sobre la unión de los paneles con varios pesos de apoyo λ y calibra ese único máximo con los mismos sorteos de
signo por sesión. Así el costo de buscar entre pesos queda dentro del nulo y no se paga dos veces.

Validez del nulo: cada columna de cada panel es una combinación lineal fija de las filas de sesión de las columnas
estandarizadas; su norma es invariante al cambio de signo de una sesión. Bajo simetría conjunta por sesión (el mismo
supuesto del detector actual), el máximo conjunto tiene la distribución del máximo con signos sorteados. Con
asimetría o dependencia temporal deja de ser exacto, igual que el actual.

Equivalencias:
- `detectar_combinado(..., lambdas=(0.,))` es el máximo individual (mismo ranking que `evaluador_fuentes.detectar`).
- `lambdas=(.5,)` es el apoyo parcial V1 de Astra (reimplementado aquí: su código no está en el repositorio). La
  equivalencia vale sin columnas idénticas: Astra colapsa copias exactas dentro de la familia y rechaza copias entre
  familias; aquí no se colapsan.
- `lambdas=(0., .5, 1.)` es el adaptativo V2.
"""
import numpy as np

from edgelab.discovery.scan import cell_z, max_null, p_value


def panel_apoyo(Z, familias, lam):
    """Z: sesiones × columnas estandarizadas (norma 1). Columna j: Z_j + λ · media de sus hermanas, renormalizada.
    Sin hermanas, o λ = 0, queda Z_j. Las familias sólo se usan por igualdad de etiqueta."""
    if lam == 0:
        return Z.copy()
    ids = {}
    fam = np.array([ids.setdefault(x, len(ids)) for x in familias])  # igualdad de Python, sin convertir tipos
    out = Z.copy()
    for j in range(Z.shape[1]):
        h = np.flatnonzero((fam == fam[j]) & (np.arange(len(fam)) != j))
        if len(h):
            v = Z[:, j] + lam * Z[:, h].mean(1)
            nv = np.linalg.norm(v)
            out[:, j] = v / nv if nv > 0 else 0.
    return out


def detectar_combinado(M, N, familias, lambdas, sorteos, semilla, minimo, mitades=True, bloque=None):
    """Máximo de una cola sobre la unión de paneles `panel_apoyo(Z, fam, λ)` para λ en `lambdas`, con p de familia
    por el máximo conjunto bajo signos de sesión sorteados. `familias`: etiqueta por columna de M (todas las
    columnas, elegibles o no). Elegidas: columnas propias de los paneles empatados en el máximo (tolerancia relativa
    1e-9); `lam`: los λ empatados. `mitades`: además exige que cada elegida tenga suma propia positiva en cada mitad
    de las sesiones (como el piloto de Astra); si falla, `confirmable` es False.

    Empate estructural: con familias de m columnas y λ = m − 1 los paneles de las hermanas son idénticos por
    construcción. Dentro del conjunto empatado se conserva sólo la columna (o columnas) de mayor z propio (λ = 0);
    el p no cambia (es el del máximo conjunto). Si el z propio también empata, queda el empate.

    `bloque`: si es un entero > 1, además devuelve `p_bloque`, con el mismo estadístico y signos sorteados por bloques
    de `bloque` sesiones consecutivas (conserva la dependencia dentro del bloque). Es una lectura declarada aparte; no
    reemplaza al p por sesión ni se elige después de ver cuál da mejor.

    Devuelve dict(cols, z, p, elegibles, lam, confirmable[, p_bloque])."""
    z, _, cols, Z = cell_z(np.asarray(M, float), np.asarray(N, float), minimo)
    if not len(cols):
        return dict(cols=[], z=None, p=1., elegibles=0, lam=[], confirmable=False,
                    **({} if not bloque or bloque <= 1 else dict(p_bloque=1.)))
    fam = [familias[int(c)] for c in cols]
    orden = sorted(range(len(cols)), key=lambda j: (Z[:, j].tobytes(), repr(fam[j])))
    Z, cols, fam = Z[:, orden], cols[orden], [fam[j] for j in orden]
    K = len(cols)
    P = np.hstack([panel_apoyo(Z, fam, float(l)) for l in lambdas])
    est = P.sum(0)
    pico = float(est.max())
    js = np.flatnonzero(np.abs(est - pico) <= 1e-9 * max(1., abs(pico)))
    propias = sorted({int(j % K) for j in js})
    zp = Z[:, propias].sum(0)
    propias = [c for c, x in zip(propias, zp) if abs(x - zp.max()) <= 1e-9 * max(1., abs(zp.max()))]
    elegidas = sorted(int(cols[j]) for j in propias)
    p = 1.
    if pico > 0:
        # El nulo usa float32: un sorteo igual al observado cuenta como extremo.
        p = float(p_value(pico - 1e-6 * max(1., pico), max_null(P, sorteos, semilla, one_sided=True)))
    pb = None
    if bloque and bloque > 1:
        pb = 1.
        if pico > 0:
            idx = np.arange(P.shape[0]) // int(bloque)
            Pb = np.zeros((idx[-1] + 1, P.shape[1]))
            np.add.at(Pb, idx, P)
            pb = float(p_value(pico - 1e-6 * max(1., pico), max_null(Pb, sorteos, semilla, one_sided=True)))
    k = Z.shape[0] // 2
    ok = all(Z[:k, j].sum() > 0 and Z[k:, j].sum() > 0 for j in propias) if mitades else True
    return dict(cols=elegidas, z=pico, p=p, elegibles=int(K),
                lam=sorted({float(lambdas[j // K]) for j in js if int(j % K) in propias}),
                confirmable=bool(ok), **({} if pb is None else dict(p_bloque=pb)))


def para_evaluador(lambdas, sorteos, semilla, minimo, mitades=True, bloque=None):
    """Envoltura con la interfaz de `evaluador_fuentes.mundo_evaluacion(detectores=...)`: si la condición de mitades
    falla, devuelve p = 1 (no confirma) y conserva el p del máximo en `p_maximo` (lo mismo con `p_bloque`, cuyo valor
    sin la condición queda en `p_bloque_maximo`)."""
    lambdas = tuple(float(x) for x in lambdas)

    def f(M, N, familias):
        s = detectar_combinado(M, N, familias, lambdas, sorteos, semilla, minimo, mitades, bloque)
        s["p_maximo"] = s["p"]
        s["lambdas"] = list(lambdas)
        if "p_bloque" in s:
            s["p_bloque_maximo"] = s["p_bloque"]
        if not s["confirmable"]:
            s["p"] = 1.
            if "p_bloque" in s:
                s["p_bloque"] = 1.
        return s
    return f


def protegido(ref, nueva, alfa):
    """Canal de confirmación de Astra (parentesco V1): confirma sólo si `ref` y `nueva` eligen la misma única columna
    y ambos p efectivos son <= alfa. Sobre los mismos datos, sus confirmaciones son un subconjunto de las de `ref`:
    no agrega falsos respecto de la referencia ni recupera señales que la referencia pierde. Conserva las dos salidas
    como diagnóstico; el p reportado es el mayor de los dos (1 si no coinciden)."""
    def f(M, N, familias):
        a, b = ref(M, N, familias), nueva(M, N, familias)
        ok = len(a["cols"]) == 1 and a["cols"] == b["cols"] and a["p"] <= alfa and b["p"] <= alfa
        out = dict(cols=list(a["cols"]) if ok else [], z=b["z"], p=max(a["p"], b["p"]) if ok else 1.,
                   elegibles=b["elegibles"], lam=b.get("lam", []), confirmable=bool(ok), p_maximo=b.get("p_maximo"),
                   referencia=dict(cols=a["cols"], p=a["p"]), libre=dict(cols=b["cols"], p=b["p"], lam=b.get("lam")))
        if "p_bloque" in a and "p_bloque" in b:
            out["p_bloque"] = max(a["p_bloque"], b["p_bloque"]) if ok else 1.
        return out
    return f


def detectores_estandar(sorteos, semilla, minimo, bloque=None, alfa=None):
    """Los detectores de la comparación con idéntico código, sorteos, semilla, mínimo, condición de mitades y
    empates: R (λ = 0), V1 (único peso λ = 0.5) y V2 (λ = 0, 0.5 y 1); con `alfa`, también V2g (`protegido`: R y V2
    coinciden)."""
    out = {nombre: para_evaluador(lams, sorteos, semilla, minimo, True, bloque)
           for nombre, lams in (("R", (0.,)), ("V1", (0.5,)), ("V2", (0., 0.5, 1.)))}
    if alfa is not None:
        out["V2g"] = protegido(out["R"], out["V2"], alfa)
    return out


def panel_artificial(caso, rng, sesiones=958, efecto=.18):
    """Panel artificial con la especificación del piloto de Astra (runs/evidencia_v1/PLAN.md): 5 familias de 4
    columnas, ruido común 0,25, familiar 0,42 (0,93 con carga alta) e individual; actividad agrupada ~10 %;
    volatilidad por bloques de 20 sesiones; efecto por operación en unidades de ruido antes de la escala.

    Casos: nulo, compartida (4 con señal), par (2), aislada (1), correlacion (4, carga 0,93), estres (nulo asimétrico
    y con dependencia temporal en el ruido común), y los nuevos de esta auditoría:
    - opuesta: 1 hermana con +efecto y otra con −efecto (familia mal declarada en el sentido);
    - mal_declarada: 4 con señal en una familia verdadera, pero las etiquetas declaradas se barajan entre columnas;
    - estres_familiar: nulo con factor familiar asimétrico y autocorrelacionado (ρ = 0,5).

    Devuelve (M, N, verdad, familias_declaradas). `verdad` no se pasa al detector."""
    t = sesiones
    k = dict(nulo=0, compartida=4, par=2, aislada=1, correlacion=4, estres=0, opuesta=1, mal_declarada=4,
             estres_familiar=0)[caso]
    fam = int(rng.integers(5))
    verdad = set((4 * fam + rng.permutation(4)[:k]).tolist())
    carga = .93 if caso == "correlacion" else .42
    actividad = rng.random((t, 5)) < .06
    n = actividad.repeat(4, axis=1) | (rng.random((t, 20)) < .043)
    vol = np.exp(.28 * rng.normal(size=(t // 20 + 1, 1))).repeat(20, axis=0)[:t]
    comun = rng.normal(size=(t, 1))
    hermanas = rng.normal(size=(t, 5))
    ruido = rng.normal(size=(t, 20))
    if caso == "estres":
        comun = (comun ** 2 - 1) / np.sqrt(2)
        comun = np.vstack([(comun[1:] + comun[:-1]) / np.sqrt(2), [[0.]]])
        ruido = (ruido ** 2 - 1) / np.sqrt(2)
    if caso == "estres_familiar":
        h = (hermanas ** 2 - 1) / np.sqrt(2)
        for i in range(1, t):
            h[i] = .5 * h[i - 1] + np.sqrt(1 - .25) * h[i]
        hermanas = h
    m = .25 * comun + carga * hermanas.repeat(4, axis=1) + np.sqrt(1 - .25 ** 2 - carga ** 2) * ruido
    m[:, sorted(verdad)] += efecto
    if caso == "opuesta":
        otra = int(4 * fam + [i for i in rng.permutation(4) if 4 * fam + i not in verdad][0])
        m[:, otra] -= efecto
    familias = [str(i // 4) for i in range(20)]
    if caso == "mal_declarada":
        familias = [familias[i] for i in rng.permutation(20)]
    return n * m * vol, n.astype(float), verdad, familias
