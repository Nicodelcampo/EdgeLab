"""Evaluador independiente de las propuestas de fuentes V1 de Astra (contrato `runs/puerta_fuentes/CONTRATO_V1.md`).

Cuatro procesos que no comparten información:
1. Coordinador (conoce la verdad): `fuentes_de_prueba` y `plantar` arman un mundo sintético y su etiqueta, sin mirar
   resultados. `mapa_verdad` fija ex ante qué columna del manifiesto equivale a cada fuente, o que ninguna equivale.
2. Medición (no conoce la verdad): `medir` corre las 24 reglas del manifiesto sobre los precios del mundo y devuelve las
   matrices sesión × regla de R neto (M) y de operaciones (N), en el orden del mapa explícito de columnas.
3. Detector (no conoce nada): `detectar` recibe sólo M y N con las columnas permutadas (`anonimizar`): sin ids,
   nombres, grupos, intensidades ni semillas del generador. Devuelve índices anónimos, el p de la búsqueda completa y
   los empates, sin desempatar.
4. Adjudicación: `adjudicar` vuelve a los ids originales fuera del detector y clasifica contra la verdad.
   `contraste_regimen` usa la estructura pública del manifiesto (qué columna es la base de cuál), nunca la verdad.

Nada de esto lee datos económicos reales, REP ni HOLDOUT: sólo mundos sintéticos del banco.

Versión 2 (enmienda tras la auditoría de Astra, 2026-12-18): recuperación de columna exacta, de mecanismo, de dirección y
evidencia de régimen por separado; compresión sin contraste significativo = régimen indeterminado; contraste de régimen
sobre réplicas que el detector no vio (el de la misma muestra queda como diagnóstico del sesgo); régimen plantado por
punto fijo sobre la trayectoria ya modificada y matriz de confusión contra el filtro observado; D0830 de los lunes
fuera de la gramática V1; estados de columna y exclusiones de medición por separado.

Versión 3 (segunda auditoría de Astra, 2026-12-18): detectores R/V1/V2 con el mismo código (`detectores_estandar`);
fuentes compartidas ES/NQ y nulos con dependencia temporal y familiar, aparte de los escenarios previstos; atribución
por familia, instrumento, sentido y régimen con λ ganador y p persistidos; p con signos por bloques como lectura
declarada aparte; mundos con régimen no convergido marcados `no_convergio`."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from edgelab.discovery import frontera as FR, recuperacion_dr as R, recuperacion_dr2 as X
from edgelab.discovery.detector_adaptativo import detectores_estandar, para_evaluador
from edgelab.discovery.scan import cell_z, max_null, p_value

INSTRUMENTOS = ("ES", "NQ")
VERSION = "evaluador_fuentes_v3"


class Incompatible(ValueError):
    """El manifiesto o una equivalencia no cumple lo que el evaluador necesita: se informa, no se improvisa."""


# ---------------------------------------------------------------- manifiesto y mapa explícito de columnas

def cargar(carpeta, sha_esperado):
    """Lee candidatos_v1.json verificando su SHA256 contra el .sha256 y contra `sha_esperado`, y que la firma del
    contrato dentro del JSON coincida con CONTRATO_V1.md copiado al lado."""
    carpeta = Path(carpeta)
    crudo = (carpeta / "candidatos_v1.json").read_bytes()
    h = hashlib.sha256(crudo).hexdigest()
    declarado = (carpeta / "candidatos_v1.sha256").read_text(encoding="utf8").split()[0]
    if not h == declarado == sha_esperado:
        raise Incompatible(f"SHA256 del manifiesto {h} no coincide con {declarado} / {sha_esperado}")
    d = json.loads(crudo)
    hc = hashlib.sha256((carpeta / "CONTRATO_V1.md").read_bytes()).hexdigest()
    if d.get("firmas", {}).get("runs/puerta_fuentes/CONTRATO_V1.md") != hc:
        raise Incompatible("la firma del contrato dentro del manifiesto no coincide con CONTRATO_V1.md")
    if d.get("estado") != "SOLO_SINTETICO":
        raise Incompatible(f"estado {d.get('estado')!r}: el evaluador sólo acepta manifiestos SOLO_SINTETICO")
    return d


def firmas_locales(manifiesto, raiz):
    """Compara las firmas de dependencias del manifiesto con los archivos de `raiz` (rutas relativas). Devuelve
    {ruta: True/False/None}; None si el archivo no existe. La medición importa `edgelab/research/generador_viable.py`:
    una corrida sólo es válida si esa firma da True (la herramienta de lote debe exigirlo)."""
    out = {}
    for ruta, h in manifiesto["firmas"].items():
        f = Path(raiz) / ruta
        out[ruta] = None if not f.exists() else hashlib.sha256(f.read_bytes()).hexdigest() == h
    return out


def _exposicion(r):
    c = r["cond"]
    return (c["t0"], c["t1"], c["u"], r["entrada"], r["salida"], r["stop_atr"])


def mapa(manifiesto):
    """Una fila por regla, en el orden del JSON (grupo por grupo; los instrumentos quedan intercalados). No se asume
    ningún orden de columnas: cada fila dice su columna, id, grupo, instrumento, exposición, régimen y sentido."""
    filas = []
    for gr in manifiesto["grupos"]:
        for r in gr["reglas"]:
            if r["cond"].get("tipo") != "mov" or r.get("reloj", "NY") != "NY":
                raise Incompatible(f"{r['id']}: sólo se mapean condiciones 'mov' en reloj NY")
            f = r.get("filtro")
            if f is None:
                reg = "base"
            elif f == {"tipo": "compresion", "u": 0.75}:
                reg = "compresion"
            else:
                raise Incompatible(f"{r['id']}: filtro {f} sin equivalencia declarada")
            if r["lado"] not in ("cont", "rev") or r["inst"] != gr["inst"]:
                raise Incompatible(f"{r['id']}: lado o instrumento inesperado")
            filas.append(dict(col=len(filas), id=r["id"], grupo=gr["id"], inst=r["inst"], exposicion=_exposicion(r),
                              plantilla=gr["padres"][0].split("__")[1].split("_")[0], regimen=reg, lado=r["lado"], regla=r))
    for g in {f["grupo"] for f in filas}:
        fg = [f for f in filas if f["grupo"] == g]
        if (len({f["exposicion"] for f in fg}) != 1
                or sorted((f["regimen"], f["lado"]) for f in fg) != sorted((a, b) for a in ("base", "compresion")
                                                                             for b in ("cont", "rev"))):
            raise Incompatible(f"grupo {g}: no son base/compresión × continuación/reversión de una misma exposición")
    if len({f["id"] for f in filas}) != len(filas):
        raise Incompatible("ids repetidos")
    return filas


def base_de(filas, col):
    """Columna base (sin filtro) de la misma exposición, instrumento y sentido; None si `col` ya es base."""
    f = filas[col]
    if f["regimen"] == "base":
        return None
    b = [x["col"] for x in filas if x["grupo"] == f["grupo"] and x["lado"] == f["lado"] and x["regimen"] == "base"]
    if len(b) != 1:
        raise Incompatible(f"{f['id']}: base ambigua")
    return b[0]


# ---------------------------------------------------------------- 1. coordinador: fuentes y verdad

def minuto(hhmm):
    """Índice de la barra M1 del mundo que cierra a la hora NY dada (0 = 18:01)."""
    h, m = map(int, hhmm.split(":"))
    return (h * 60 + m - 18 * 60) % 1440 - 1


def _rangos(z, a):
    H, L, C = np.nanmax(z[a, :, :, 1], 1), np.nanmin(z[a, :, :, 2], 1), z[a, :, -1, 3]
    pc = np.r_[np.nan, C[:-1]]
    tr = np.fmax(H - L, np.fmax(np.abs(H - pc), np.abs(L - pc)))
    return tr


def _media_previa(x, k):
    """Media de las k sesiones anteriores (sin la actual); NaN hasta tener k."""
    c = np.r_[0., np.nancumsum(x)]
    out = np.full(len(x), np.nan)
    out[k:] = (c[k:-1] - c[:-k - 1]) / k
    return out


def pesos(regimen, z, a, fechas, rng):
    """Peso por sesión de la fuente según su régimen, calculado por el coordinador con la definición del contrato
    (ATR5 anterior < 0,75 ATR20 anterior), sin usar el código del generador."""
    n = z.shape[1]
    if regimen in ("base", "sin_direccion"):
        return np.ones(n)
    tr = _rangos(z, a)
    a5, a20 = _media_previa(tr, 5), _media_previa(tr, 20)
    if regimen == "compresion":
        return np.nan_to_num(a5 < .75 * a20).astype(float)
    if regimen == "expansion":
        return np.nan_to_num(a5 > 1.25 * a20).astype(float)
    if regimen == "lunes":
        dias = np.array([np.datetime64(f"{f // 10000:04d}-{f // 100 % 100:02d}-{f % 100:02d}") for f in fechas])
        return ((dias.astype("datetime64[D]").view("int64") - 4) % 7 == 0).astype(float)
    if regimen == "sesion_previa":
        o, c = z[a, :, 0, 0], z[a, :, -1, 3]
        return np.r_[0., (c - o)[:-1] > 0].astype(float)
    raise ValueError(regimen)


def fuentes_de_prueba(filas):
    """Fuentes fijadas ex ante. `propuesta`: una por columna del manifiesto (misma exposición, instrumento, sentido y
    régimen). `no_propuesta`: las genera la gramática V1 pero no entraron al manifiesto (AEU: admitida por `admitir` de
    proponer.py y descartada por presupuesto en el registro). `fuera`: la gramática V1 no las genera (sólo admite
    `mov` sin filtro, reloj NY, cont/rev, más el filtro de compresión 0,75 que agrega la composición): D0830 sólo los
    lunes, régimen de expansión, condición en la sesión anterior y volatilidad sin dirección."""
    out = [dict(id="nulo", clase="nulo")]
    for f in filas:
        t0, t1, _, e, s, _ = f["exposicion"]
        out.append(dict(id=f"P_{f['plantilla']}_{f['inst']}_{f['regimen']}_{f['lado']}", clase="propuesta",
                        inst=f["inst"], ventana=(t0, t1, e, s), lado=f["lado"], regimen=f["regimen"]))
    expo = {(f["plantilla"], f["inst"]): f["exposicion"] for f in filas}
    d0830_es, d0830_nq, hrv_es = expo[("D0830", "ES")], expo[("D0830", "NQ")], expo[("HRV", "ES")]
    v = lambda x: (x[0], x[1], x[3], x[4])  # noqa: E731
    out += [
        dict(id="NP_AEU_ES_rev", clase="no_propuesta", inst="ES", ventana=("apertura", "02:00", "02:00", "06:00"),
             lado="rev", regimen="base"),
        dict(id="NP_AEU_NQ_cont", clase="no_propuesta", inst="NQ", ventana=("apertura", "02:00", "02:00", "06:00"),
             lado="cont", regimen="base"),
        dict(id="F_D0830_ES_cont_lunes", clase="fuera", inst="ES", ventana=v(d0830_es), lado="cont",
             regimen="lunes"),
        dict(id="F_HRV_ES_cont_expansion", clase="fuera", inst="ES", ventana=v(hrv_es), lado="cont",
             regimen="expansion"),
        dict(id="F_D0830_NQ_cont_sesion_previa", clase="fuera", inst="NQ", ventana=v(d0830_nq), lado="cont",
             regimen="sesion_previa"),
        dict(id="F_D0830_ES_sin_direccion", clase="fuera", inst="ES", ventana=v(d0830_es), lado=None,
             regimen="sin_direccion"),
    ]
    return out


def fuentes_compartidas(filas):
    """Escenarios agregados por la segunda auditoría, aparte de `fuentes_de_prueba`: por cada exposición del
    manifiesto (régimen base), ventaja sólo ES, sólo NQ, compartida ES/NQ de igual intensidad, compartida desigual (NQ
    a la mitad) y de sentido opuesto (ES continuación, NQ reversión). `factor` multiplica la intensidad calibrada de
    cada instrumento; se fija antes de medir."""
    out = []
    expo = {}
    for f in filas:
        if f["regimen"] == "base":
            t0, t1, _, e, s, _ = f["exposicion"]
            expo.setdefault(f["plantilla"], (t0, t1, e, s))
    for pl, v in sorted(expo.items()):
        def comp(inst, lado, factor):
            return dict(inst=inst, ventana=v, lado=lado, regimen="base", factor=factor, plantilla=pl)
        for nombre, comps in (("solo_ES", [comp("ES", "cont", 1.)]), ("solo_NQ", [comp("NQ", "cont", 1.)]),
                              ("igual", [comp("ES", "cont", 1.), comp("NQ", "cont", 1.)]),
                              ("desigual", [comp("ES", "cont", 1.), comp("NQ", "cont", .5)]),
                              ("opuesta", [comp("ES", "cont", 1.), comp("NQ", "rev", 1.)])):
            out.append(dict(id=f"C_{pl}_{nombre}", clase="compartida", componentes=comps, plantilla=pl))
    return out


def nulos_dependientes(filas, rho=.9):
    """Nulos con dependencia temporal y familiar: en una exposición, ES y NQ reciben la misma presión de continuación
    con peso por sesión AR(1) (ρ = `rho`), de media cero y desvío 1. No hay ventaja esperada, pero sí rachas
    persistentes y compartidas que el nulo de signos por sesión no reproduce."""
    out = []
    for pl in ("D0830", "LNY"):
        for f in filas:
            if f["plantilla"] == pl and f["regimen"] == "base" and f["lado"] == "cont" and f["inst"] == "ES":
                t0, t1, _, e, s, _ = f["exposicion"]
                v = (t0, t1, e, s)
        comps = [dict(inst=i, ventana=v, lado="cont", regimen="base", factor=1., plantilla=pl) for i in INSTRUMENTOS]
        out.append(dict(id=f"ND_{pl}_ar{rho}", clase="nulo_dependiente", componentes=comps, plantilla=pl, rho=rho))
    return out


def _componentes(fuente):
    return fuente.get("componentes") or [fuente]


def _ventana_de(f):
    return (f["exposicion"][0], f["exposicion"][1], f["exposicion"][3], f["exposicion"][4])


def es_nulo(fuente):
    return fuente["clase"] in ("nulo", "nulo_dependiente")


def mapa_verdad(fuente, filas):
    """Equivalencia declarada ex ante, sin mirar resultados: columna verdadera (sólo para `propuesta`, y debe ser
    única) y columna de mejor aproximación (misma ventana, instrumento y sentido, régimen base). Una aproximación nunca
    cuenta como acierto. Una fuente sin dirección no tiene sentido verdadero ni aproximación."""
    if es_nulo(fuente):
        return dict(verdad=None, aproximacion=None, verdades=[])
    if fuente["clase"] == "compartida":
        vs = []
        for k in _componentes(fuente):
            v = [f["col"] for f in filas if f["inst"] == k["inst"] and _ventana_de(f) == k["ventana"]
                 and f["lado"] == k["lado"] and f["regimen"] == k["regimen"]]
            if len(v) != 1:
                raise Incompatible(f"{fuente['id']}: equivalencia no única ({v})")
            vs.append(v[0])
        return dict(verdad=vs[0], aproximacion=None, verdades=vs)
    t0, t1, e, s = fuente["ventana"]
    misma = [f for f in filas if f["inst"] == fuente["inst"] and (f["exposicion"][0], f["exposicion"][1],
                                                                  f["exposicion"][3], f["exposicion"][4]) == (t0, t1, e, s)]
    if fuente["clase"] == "propuesta":
        v = [f["col"] for f in misma if f["lado"] == fuente["lado"] and f["regimen"] == fuente["regimen"]]
        if len(v) != 1:
            raise Incompatible(f"{fuente['id']}: equivalencia no única ({v})")
        return dict(verdad=v[0], aproximacion=None, verdades=[v[0]])
    ap = [f["col"] for f in misma if f["lado"] == fuente["lado"] and f["regimen"] == "base"]
    return dict(verdad=None, aproximacion=ap[0] if len(ap) == 1 else None, verdades=[])


def plantar(z, fechas, fuente, intensidad, rng, iteraciones=None):
    """Mundo con la fuente plantada: tras el movimiento t0→t1 del instrumento, presión en su sentido (continuación) o
    en contra (reversión) que empieza después de la entrada y decae dentro de la ventana entrada→salida, con peso por
    sesión según el régimen. Devuelve el mundo y la etiqueta; la etiqueta nunca entra en el mundo.

    El régimen depende de sesiones anteriores, que el propio plantado modifica. Por eso el peso se calcula por punto
    fijo sobre la trayectoria ya plantada: se planta con los pesos del mundo original, se recalculan sobre el mundo
    plantado y se vuelve a plantar desde el original con la misma corriente de azar, hasta que los pesos no cambien o
    se agoten `iteraciones` (por defecto 30). La etiqueta guarda los pesos con que se plantó el mundo devuelto
    (`pesos`), si coinciden con los recalculados sobre ese mundo (`convergio`) y en cuántas sesiones difieren."""
    if fuente["clase"] == "nulo":
        return z, dict(fuente=fuente["id"], intensidad=0., pesos=None)
    if "componentes" in fuente:
        # Componentes plantados en secuencia con la misma corriente de azar externa. `intensidad`: dict instrumento ->
        # intensidad calibrada (1×); cada componente usa factor × esa intensidad. Nulo dependiente: peso AR(1)
        # compartido por los componentes.
        w_fijo = None
        if fuente["clase"] == "nulo_dependiente":
            e = rng.normal(size=z.shape[1])
            w_fijo = np.zeros(z.shape[1])
            for t in range(z.shape[1]):
                w_fijo[t] = (fuente["rho"] * w_fijo[t - 1] if t else 0.) + np.sqrt(1 - fuente["rho"] ** 2) * e[t]
            w_fijo = (w_fijo - w_fijo.mean()) / w_fijo.std()
        out, ets = z, []
        for k in _componentes(fuente):
            kf = dict(k, id=f"{fuente['id']}:{k['inst']}", clase="componente")
            if w_fijo is not None:
                kf["w_fijo"] = w_fijo
            out, et = plantar(out, fechas, kf, k["factor"] * float(intensidad[k["inst"]]), rng, iteraciones)
            ets.append(et)
        return out, dict(fuente=fuente["id"], intensidad={k["inst"]: float(intensidad[k["inst"]]) for k in _componentes(fuente)},
                         componentes=[{x: v for x, v in et.items() if x != "pesos"} for et in ets],
                         convergio=all(et.get("convergio", True) for et in ets),
                         iteraciones=max(et.get("iteraciones", 0) for et in ets), pesos=ets[0].get("pesos"))
    if intensidad == 0:
        return z, dict(fuente=fuente["id"], intensidad=0., pesos=None)
    iteraciones = 30 if iteraciones is None else iteraciones
    a = INSTRUMENTOS.index(fuente["inst"])
    t0, t1, e, s = fuente["ventana"]
    desde = 0 if t0 == "apertura" else minuto(t0) + 1
    corte, ke, ks = minuto(t1) + 1, minuto(e), minuto(s)
    largo = ks - ke
    signos = rng.choice([-1., 1.], size=z.shape[1]) if fuente["regimen"] == "sin_direccion" else 1.
    semilla = int(rng.integers(2 ** 62))
    signo = -1 if fuente["lado"] == "rev" else 1
    if "w_fijo" in fuente:
        w = np.asarray(fuente["w_fijo"], float)
        out = R.plantar(z, intensidad * w, np.random.default_rng(semilla), corte=corte, desde=desde,
                        retraso=(ke - corte + 1, ke - corte + 6), duracion=(largo / 4, largo / 2), signo=signo,
                        activos=(a,), largo=largo)
        return out, dict(fuente=fuente["id"], intensidad=float(intensidad), sesiones_activas=1., iteraciones=1,
                         convergio=True, sesiones_distintas=0, pesos=w)
    w = pesos(fuente["regimen"], z, a, fechas, rng)
    for k in range(iteraciones):
        usado = w
        out = R.plantar(z, intensidad * usado * signos, np.random.default_rng(semilla), corte=corte, desde=desde,
                        retraso=(ke - corte + 1, ke - corte + 6), duracion=(largo / 4, largo / 2), signo=signo,
                        activos=(a,), largo=largo)
        w = pesos(fuente["regimen"], out, a, fechas, rng)
        if np.array_equal(w, usado):
            break
    distintas = int((w != usado).sum())
    return out, dict(fuente=fuente["id"], intensidad=float(intensidad), sesiones_activas=float(np.mean(usado != 0)),
                     iteraciones=k + 1, convergio=distintas == 0, sesiones_distintas=distintas, pesos=usado)


def confusion_regimen(w, Nbase, Ncomp):
    """Régimen plantado (w > 0) contra el filtro de compresión que observó la regla (Ncomp > 0), sólo en sesiones con
    eventos de la base. Claves: plantado_observado (pc = plantado y observado, p_ = plantado y no observado, ...)."""
    s = Nbase > 0
    pl, ob = (w > 0)[s], (Ncomp > 0)[s]
    return dict(sesiones_base=int(s.sum()), pc=int((pl & ob).sum()), p_=int((pl & ~ob).sum()),
                _c=int((~pl & ob).sum()), __=int((~pl & ~ob).sum()))


# ---------------------------------------------------------------- 2. medición

def medir(mundos, filas):
    """`mundos`: lista de (fechas, z) (réplicas que se apilan en el tiempo). Devuelve M y N (sesiones × reglas) con
    la columna j = fila j del mapa."""
    reglas = {s: [f["regla"] for f in filas if f["inst"] == s] for s in INSTRUMENTOS}
    pos = {f["id"]: [r["id"] for r in reglas[f["inst"]]].index(f["id"]) for f in filas}
    Ms, Ns = [], []
    for g, z in mundos:
        P = FR._matrices(X._paneles(g, z, reglas))
        S = P["ES"][0].shape[0]
        M, N = np.zeros((S, len(filas))), np.zeros((S, len(filas)))
        for f in filas:
            M[:, f["col"]] = P[f["inst"]][0][:, pos[f["id"]]]
            N[:, f["col"]] = P[f["inst"]][1][:, pos[f["id"]]]
        Ms.append(M)
        Ns.append(N)
    return np.concatenate(Ms), np.concatenate(Ns)


def estado_columnas(M, N, minimo):
    """Por columna, por separado: sin_eventos (0 operaciones), insuficiente (menos de `minimo`), sin_variabilidad
    (operaciones suficientes pero suma de cuadrados nula: el detector no puede estandarizarla) o elegible."""
    n, v = N.sum(0), (M ** 2).sum(0)
    return ["sin_eventos" if x == 0 else "insuficiente" if x < minimo else "sin_variabilidad" if q == 0
            else "elegible" for x, q in zip(n, v)]


def exclusiones(mundos):
    """Exclusiones de medición por instrumento, sumadas sobre las réplicas dadas: sesiones totales, sesiones en
    bloques DESC (las únicas que `eventos_de` calcula) y, de ésas, con ATR20 previo finito (el resto no puede
    disparar ninguna regla). Se calcula con el mismo corte en dos mitades que usa `medir` (`recuperacion_dr2._paneles`
    reinicia la historia de ATR en el corte), así que las sesiones perdidas por el corte cuentan como no medibles."""
    G = X.B.G
    out = {s: dict(sesiones=0, desc=0, medibles=0) for s in INSTRUMENTOS}
    for g, z in mundos:
        mitad = len(g) // 2
        for a, s in enumerate(INSTRUMENTOS):
            for gg, sl in ((g[:mitad], slice(None, mitad)), (g[mitad:], slice(mitad, None))):
                ctx = R.contexto(gg, z[a, sl])
                ses = np.asarray(ctx["ses"], np.int64)
                fil = list(G._historia_por_bloque(ses, *(np.asarray(ctx[k], float) for k in "hlc"), ("DESC",)))
                out[s]["sesiones"] += len(np.unique(ses))
                out[s]["desc"] += len(fil)
                out[s]["medibles"] += sum(bool(np.isfinite(x[3]) and x[3] > 0) for x in fil)
    return out


# ---------------------------------------------------------------- 3. detector anónimo

def anonimizar(M, N, rng):
    """Permuta columnas. Columna anónima a ↔ columna del mapa pi[a]. El detector no ve pi."""
    pi = rng.permutation(M.shape[1])
    return M[:, pi], N[:, pi], pi


def detectar(M, N, sorteos, semilla, minimo):
    """Búsqueda completa sobre todas las columnas con ≥ `minimo` operaciones (cada sentido es una columna): máximo z
    de una cola y p de familia por signos de sesión. `semilla` es del evaluador, no del generador. Las columnas se
    ordenan por contenido antes del nulo, para que el resultado no dependa del orden ni de los nombres. Empates: todas
    las columnas con z igual al máximo (tolerancia relativa 1e-9); no se desempata."""
    z, _, cols, Z = cell_z(M, N, minimo)
    if not len(z):
        return dict(cols=[], z=None, p=1., elegibles=0)
    zmax = float(z.max())
    empate = cols[np.abs(z - zmax) <= 1e-9 * max(1., abs(zmax))]
    orden = sorted(range(Z.shape[1]), key=lambda j: Z[:, j].tobytes())
    p = 1. if zmax <= 0 else float(p_value(zmax, max_null(Z[:, orden], sorteos, semilla, one_sided=True)))
    return dict(cols=sorted(int(c) for c in empate), z=zmax, p=p, elegibles=int(len(cols)))


# ---------------------------------------------------------------- 4. adjudicación

def contraste_regimen(M, N, filas, col, sorteos, semilla):
    """Columna de compresión contra el complemento dentro de los eventos de su base (misma exposición, instrumento y
    sentido). Para la adjudicación se llama con M y N de réplicas que el detector no vio (independiente de la
    selección); con la misma muestra de la selección sólo sirve como diagnóstico del sesgo. Base y subconjunto no son independientes; el complemento es disjunto. Estadístico: R medio por
    operación en compresión menos en el complemento; nulo: permutar la marca de compresión entre las sesiones con
    eventos de la base. Una cola (compresión mejor). Exige que cada operación de compresión sea la misma operación de
    la base (si no, la equivalencia falla y se informa)."""
    b = base_de(filas, col)
    if b is None:
        return None
    Mb, Nb, Mc, Nc = M[:, b], N[:, b], M[:, col], N[:, col]
    if ((Nc > 0) & (Nb == 0)).any() or not np.allclose(Mc[Nc > 0], Mb[Nc > 0]):
        raise Incompatible(f"{filas[col]['id']}: sus operaciones no son un subconjunto de las de la base")
    s = Nb > 0
    r, comp = Mb[s] / Nb[s], Nc[s] > 0
    k = int(comp.sum())
    if k == 0 or k == len(r):
        return dict(p=1., compresion=k, complemento=int(len(r) - k), dif=None, dif_vs_base=None)
    dif = float(r[comp].mean() - r[~comp].mean())
    rng = np.random.default_rng(semilla)
    nulo = np.array([r[x].mean() - r[~x].mean() for x in (rng.permutation(comp) for _ in range(sorteos))])
    return dict(p=float(p_value(dif, nulo)), compresion=k, complemento=int(len(r) - k), dif=dif,
                dif_vs_base=float(r[comp].mean() - r.mean()))


def adjudicar(salida, pi, filas, fuente, verdad, regimen, alfa, alfa_regimen, regimen_diagnostico=None):
    """Clasifica un mundo. `salida` es lo que devolvió el detector (índices anónimos); `pi` los lleva al mapa.
    `regimen` es el contraste de la columna elegida sobre réplicas independientes de la selección (None si la elegida
    es base); `regimen_diagnostico`, el de la misma muestra, sólo se registra.

    Por separado:
    - columna_exacta: la elegida es la columna verdadera (sólo fuentes propuestas). Ninguna otra columna cuenta.
    - recupera_mecanismo: mismo instrumento y misma exposición (ventana); recupera_direccion: mismo sentido (None si
      la fuente no define dirección).
    - evidencia_regimen: base_elegida / compresion_confirmada (contraste independiente p ≤ `alfa_regimen`) /
      indeterminado (compresión elegida sin contraste significativo: NO se adjudica la base).
    - regimen_vs_verdad (sólo verdad base o compresión): consistente / recuperado / indeterminado / no_recuperado /
      error.
    resultado: abstencion, falso, empate, exacta, parcial (sólo fuentes propuestas: mecanismo y dirección bien, otra
    columna), incorrecta o aproximacion (fuente no propuesta y se eligió la columna de mejor aproximación; nunca
    acierto). En fuentes no propuestas, otra columna de la misma ventana es «incorrecta» (sus flags siguen abajo)."""
    elegidas = [int(pi[a]) for a in salida["cols"]]
    nulo = es_nulo(fuente)
    vs = verdad.get("verdades") or ([] if verdad["verdad"] is None else [verdad["verdad"]])
    out = dict(version=VERSION, fuente=fuente["id"], clase=fuente["clase"],
               representable=fuente["clase"] in ("propuesta", "no_propuesta", "compartida"),
               propuesta=fuente["clase"] in ("propuesta", "compartida"),
               verdad=verdad["verdad"], verdades=list(vs), aproximacion=verdad["aproximacion"],
               elegidas=[filas[c]["id"] for c in elegidas], p=salida["p"], z=salida["z"], elegibles=salida["elegibles"],
               p_maximo=salida.get("p_maximo"), p_bloque=salida.get("p_bloque"), lam=salida.get("lam"),
               confirmable=salida.get("confirmable"), empate=len(elegidas) > 1,
               confirma=bool(elegidas) and salida["p"] <= alfa,
               confirma_bloque=None if salida.get("p_bloque") is None else bool(elegidas) and salida["p_bloque"] <= alfa,
               p_regimen=None if regimen is None else regimen["p"],
               p_regimen_diagnostico=None if regimen_diagnostico is None else regimen_diagnostico["p"])
    if not out["confirma"]:
        out["resultado"] = "abstencion"
        return out
    if nulo:
        out["resultado"] = "falso"
        return out
    if out["empate"]:
        out["resultado"] = "empate"
        out["empate_con_verdad"] = any(v in elegidas for v in vs)
        out["empate_con_aproximacion"] = verdad["aproximacion"] is not None and verdad["aproximacion"] in elegidas
        return out
    c = filas[elegidas[0]]
    ventana = _ventana_de(c)
    comps = _componentes(fuente)
    # Componente de referencia: el del mismo instrumento y ventana; si no, el de la misma ventana; si no, el primero.
    k = next((x for x in comps if x["inst"] == c["inst"] and x["ventana"] == ventana), None) \
        or next((x for x in comps if x["ventana"] == ventana), None) or comps[0]
    out["columna_exacta"] = (elegidas[0] in vs) if out["propuesta"] else None
    out["error_instrumento"] = c["inst"] not in {x["inst"] for x in comps}
    out["error_exposicion"] = ventana not in {x["ventana"] for x in comps}
    out["recupera_mecanismo"] = any(x["inst"] == c["inst"] and x["ventana"] == ventana for x in comps)
    out["recupera_direccion"] = None if k["lado"] is None else c["lado"] == k["lado"]
    # Familia = misma exposición, sentido y régimen en cualquier instrumento. Recuperar la familia no prueba que el
    # instrumento elegido tenga ventaja propia: eso es `columna_exacta`.
    fam_v = {(_ventana_de(filas[v]), filas[v]["lado"], filas[v]["regimen"]) for v in vs}
    out["recupera_familia"] = (ventana, c["lado"], c["regimen"]) in fam_v if out["propuesta"] else None
    out["recupera_instrumento"] = any(filas[v]["inst"] == c["inst"] for v in vs) if out["propuesta"] else None
    out["confirma_sin_senal_en_familia"] = bool(out["recupera_familia"] and not out["columna_exacta"]) \
        if out["propuesta"] else None
    out["lam_ganador"] = salida.get("lam")
    if c["regimen"] == "base":
        ev = "base_elegida"
    else:
        ev = "compresion_confirmada" if (regimen is not None and regimen["p"] <= alfa_regimen) else "indeterminado"
    out["evidencia_regimen"] = ev
    vr = k.get("regimen")
    if vr == "base":
        out["regimen_vs_verdad"] = dict(base_elegida="consistente", compresion_confirmada="error",
                                        indeterminado="indeterminado")[ev]
    elif vr == "compresion":
        out["regimen_vs_verdad"] = dict(base_elegida="no_recuperado", compresion_confirmada="recuperado",
                                        indeterminado="indeterminado")[ev]
    else:
        # Régimen que la gramática V1 no expresa (expansión, lunes, sesión previa, sin dirección): afirmar compresión
        # es un error de régimen; la base es la aproximación declarada.
        out["regimen_vs_verdad"] = dict(base_elegida="fuera_de_gramatica", compresion_confirmada="error",
                                        indeterminado="indeterminado")[ev]
    out["recupera_regimen"] = out["regimen_vs_verdad"] in ("consistente", "recuperado")
    if out["columna_exacta"]:
        out["resultado"] = "exacta"
    elif not out["propuesta"] and elegidas[0] == verdad["aproximacion"]:
        out["resultado"] = "aproximacion"
    elif out["propuesta"] and out["recupera_mecanismo"] and out["recupera_direccion"]:
        out["resultado"] = "parcial"
    else:
        out["resultado"] = "incorrecta"
    return out


# ---------------------------------------------------------------- unidad de corrida (coordinador)

def _columnas_de(fuente, filas):
    """Base y compresión del manifiesto con la ventana, instrumento y sentido de la fuente (sentido cont si no define
    dirección); (None, None) si la ventana no está en el manifiesto."""
    if fuente["clase"] == "nulo":
        return None, None
    fuente = _componentes(fuente)[0]
    lado = fuente["lado"] or "cont"
    cand = {f["regimen"]: f["col"] for f in filas if f["inst"] == fuente["inst"] and f["lado"] == lado
            and (f["exposicion"][0], f["exposicion"][1], f["exposicion"][3], f["exposicion"][4]) == fuente["ventana"]}
    return cand.get("base"), cand.get("compresion")


def familias_anonimas(filas, pi):
    """Etiqueta de familia por columna anonimizada: misma exposición, sentido y régimen (distinto instrumento). Sale
    sólo del manifiesto; los números se asignan por orden de aparición en el orden permutado, así que no revelan
    nombres, ventanas ni la verdad. Sólo la reciben los detectores que la declaran (ver `mundo_evaluacion`)."""
    vistos, out = {}, []
    for c in pi:
        f = filas[int(c)]
        out.append(vistos.setdefault((f["exposicion"], f["lado"], f["regimen"]), len(vistos)))
    return out


def detector_actual(sorteos, semilla, minimo):
    """El detector de referencia con la interfaz común: es R de `detectores_estandar` (λ = 0, con la condición de
    mitades y el tratamiento de empates de los demás). `detectar` queda como primitiva sin mitades; la v2 usaba
    ésa, que con el mismo ranking podía dar p 0,001 donde R da 1 (auditoría de Astra)."""
    return para_evaluador((0.,), sorteos, semilla, minimo)


def mundo_evaluacion(datos, filas, fuente, intensidad, semilla, niveles, replicas_regimen, sorteos, semilla_detector,
                     minimo, alfa, alfa_regimen, detectores=None, bloque=None, iteraciones=None):
    """Un mundo de evaluación completo. El coordinador genera max(niveles) réplicas de selección y
    `replicas_regimen` réplicas aparte (misma fuente y parámetros, innovaciones nuevas) que el detector nunca ve; la
    medición corre las reglas; el detector recibe sólo prefijos anonimizados; el contraste de régimen usa las réplicas
    aparte. Devuelve un registro JSON-serializable.

    `detectores`: nombre -> función (M, N, familias) -> dict(cols, p, z, elegibles), todas sobre las mismas matrices
    anonimizadas, para compararlas pareadas. Por defecto R, V1, V2 y V2g (`detectores_estandar`, con p por bloques de
    `bloque` sesiones si se da). `familias` son etiquetas anónimas (`familias_anonimas`); la verdad, los nombres y
    las intensidades nunca llegan al detector. `intensidad`: número, o dict instrumento -> intensidad para fuentes con
    componentes.

    Si alguna réplica no convergió en el régimen plantado, cada detector conserva su clasificación en
    `resultado_bruto` y `resultado` pasa a «no_convergio»: nunca se cuenta como recuperación válida."""
    if detectores is None:
        detectores = detectores_estandar(sorteos, semilla_detector, minimo, bloque, alfa)
    from collections import Counter
    from edgelab.discovery import banco_dr as D
    fl, xl, g, e = datos
    rng = np.random.default_rng(semilla)
    prm = D.sortear(rng, R.AMPLIO)

    def replica():
        return plantar(D.mundo(fl, xl, e, prm, rng), g, fuente, intensidad, rng, iteraciones)

    sel = [replica() for _ in range(max(niveles))]
    reg = [replica() for _ in range(replicas_regimen)]
    M, N = medir([(g, z) for z, _ in sel], filas)
    Mr, Nr = medir([(g, z) for z, _ in reg], filas)
    verdad = mapa_verdad(fuente, filas)
    b, c = _columnas_de(fuente, filas)
    conf = None
    if b is not None and c is not None and sel[0][1].get("pesos") is not None:
        w = np.concatenate([et["pesos"] for _, et in sel])
        conf = confusion_regimen(w, N[:, b], N[:, c])
    S = len(g)
    convergio = all(et.get("convergio", True) for _, et in sel + reg)
    out = dict(version=VERSION, fuente=fuente["id"], clase=fuente["clase"], semilla=[int(x) for x in np.atleast_1d(semilla)],
               intensidad={k: float(v) for k, v in intensidad.items()} if isinstance(intensidad, dict) else float(intensidad),
               prm={k: float(v) for k, v in prm.items()}, confusion=conf, convergio=convergio,
               plantado=[{k: v for k, v in et.items() if k != "pesos"} for _, et in sel + reg],
               exclusiones={str(n): exclusiones([(g, z) for z, _ in sel[:n]]) for n in niveles}, niveles={})
    for n in niveles:
        Mn, Nn = M[:n * S], N[:n * S]
        Mp, Np, pi = anonimizar(Mn, Nn, np.random.default_rng([*np.atleast_1d(semilla), 7, n]))
        fam = familias_anonimas(filas, pi)
        dets = {}
        for nombre, det in detectores.items():
            s = det(Mp, Np, fam)
            regimen = diag = None
            if len(s["cols"]) == 1 and filas[int(pi[s["cols"][0]])]["regimen"] == "compresion":
                col = int(pi[s["cols"][0]])
                regimen = contraste_regimen(Mr, Nr, filas, col, sorteos, semilla_detector)
                diag = contraste_regimen(Mn, Nn, filas, col, sorteos, semilla_detector)
            dets[nombre] = adjudicar(s, pi, filas, fuente, verdad, regimen, alfa, alfa_regimen, diag)
            if not convergio:
                dets[nombre]["resultado_bruto"] = dets[nombre]["resultado"]
                dets[nombre]["resultado"] = "no_convergio"
        est = estado_columnas(Mn, Nn, minimo)
        r = dict(detectores=dets, sesiones=int(n * S), estados=dict(Counter(est)),
                 estado_verdad=None if verdad["verdad"] is None else est[verdad["verdad"]],
                 estados_verdad=[est[v] for v in verdad.get("verdades", [])],
                 ops_verdades=[int(Nn[:, v].sum()) for v in verdad.get("verdades", [])],
                 ops_verdad=None if verdad["verdad"] is None else int(Nn[:, verdad["verdad"]].sum()),
                 ops_base=None if b is None else int(Nn[:, b].sum()), ops_compresion=None if c is None else int(Nn[:, c].sum()))
        out["niveles"][str(n)] = r
    out["ops_regimen"] = None if c is None else dict(base=int(Nr[:, b].sum()), compresion=int(Nr[:, c].sum()))
    return out


def mundo_calibracion(datos, filas, fuente, intensidad, semilla, replicas):
    """Calibración de intensidad (antes de la evaluación, semillas propias): z del oráculo en la columna verdadera de
    una fuente propuesta de régimen base, con `replicas` réplicas apiladas. La intensidad 1× de la exposición e
    instrumento es intensidad_ref × 3 / mediana(z), asumiendo z proporcional a la intensidad (se registra el z para
    verificarlo)."""
    from edgelab.discovery import banco_dr as D
    fl, xl, g, e = datos
    rng = np.random.default_rng(semilla)
    prm = D.sortear(rng, R.AMPLIO)
    sel = [plantar(D.mundo(fl, xl, e, prm, rng), g, fuente, intensidad, rng) for _ in range(replicas)]
    M, N = medir([(g, z) for z, _ in sel], filas)
    v = mapa_verdad(fuente, filas)["verdad"]
    z, _, cols, _ = cell_z(M, N, 1)
    zv = float(z[list(cols).index(v)]) if v in cols else None
    return dict(version=VERSION, fuente=fuente["id"], intensidad=float(intensidad), replicas=int(replicas),
                semilla=[int(x) for x in np.atleast_1d(semilla)], z_oraculo=zv, ops=int(N[:, v].sum()))


def intensidad_calibrada(registros, intensidad_ref, z_objetivo=3.):
    """Intensidad 1× por fuente: intensidad_ref × z_objetivo / mediana del z del oráculo (registros sin z se ignoran)."""
    zs = [r["z_oraculo"] for r in registros if r["z_oraculo"] is not None]
    if not zs or np.median(zs) <= 0:
        raise ValueError("calibración sin z positivo")
    return float(intensidad_ref * z_objetivo / np.median(zs))
