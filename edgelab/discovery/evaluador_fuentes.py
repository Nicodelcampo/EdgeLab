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

Nada de esto lee datos económicos reales, REP ni HOLDOUT: sólo mundos sintéticos del banco."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from edgelab.discovery import frontera as FR, recuperacion_dr as R, recuperacion_dr2 as X
from edgelab.discovery.scan import cell_z, max_null, p_value

INSTRUMENTOS = ("ES", "NQ")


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
    régimen). `no_propuesta`: expresables en la gramática V1 pero fuera del manifiesto (AEU, descartada por presupuesto
    en el registro; D0830 sólo los lunes). `fuera`: no expresables en la gramática V1 (régimen de expansión, condición
    en la sesión anterior, volatilidad sin dirección)."""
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
        dict(id="NP_D0830_ES_cont_lunes", clase="no_propuesta", inst="ES", ventana=v(d0830_es), lado="cont",
             regimen="lunes"),
        dict(id="F_HRV_ES_cont_expansion", clase="fuera", inst="ES", ventana=v(hrv_es), lado="cont",
             regimen="expansion"),
        dict(id="F_D0830_NQ_cont_sesion_previa", clase="fuera", inst="NQ", ventana=v(d0830_nq), lado="cont",
             regimen="sesion_previa"),
        dict(id="F_D0830_ES_sin_direccion", clase="fuera", inst="ES", ventana=v(d0830_es), lado=None,
             regimen="sin_direccion"),
    ]
    return out


def mapa_verdad(fuente, filas):
    """Equivalencia declarada ex ante, sin mirar resultados: columna verdadera (sólo para `propuesta`, y debe ser
    única) y columna de mejor aproximación (misma ventana, instrumento y sentido, régimen base). Una aproximación nunca
    cuenta como acierto. Una fuente sin dirección no tiene sentido verdadero ni aproximación."""
    if fuente["clase"] == "nulo":
        return dict(verdad=None, aproximacion=None)
    t0, t1, e, s = fuente["ventana"]
    misma = [f for f in filas if f["inst"] == fuente["inst"] and (f["exposicion"][0], f["exposicion"][1],
                                                                  f["exposicion"][3], f["exposicion"][4]) == (t0, t1, e, s)]
    if fuente["clase"] == "propuesta":
        v = [f["col"] for f in misma if f["lado"] == fuente["lado"] and f["regimen"] == fuente["regimen"]]
        if len(v) != 1:
            raise Incompatible(f"{fuente['id']}: equivalencia no única ({v})")
        return dict(verdad=v[0], aproximacion=None)
    ap = [f["col"] for f in misma if f["lado"] == fuente["lado"] and f["regimen"] == "base"]
    return dict(verdad=None, aproximacion=ap[0] if len(ap) == 1 else None)


def plantar(z, fechas, fuente, intensidad, rng):
    """Mundo con la fuente plantada: tras el movimiento t0→t1 del instrumento, presión en su sentido (continuación) o
    en contra (reversión) que empieza después de la entrada y decae dentro de la ventana entrada→salida, con peso por
    sesión según el régimen. Devuelve el mundo y la etiqueta; la etiqueta nunca entra en el mundo."""
    if fuente["clase"] == "nulo" or intensidad == 0:
        return z, dict(fuente=fuente["id"], intensidad=0.)
    a = INSTRUMENTOS.index(fuente["inst"])
    t0, t1, e, s = fuente["ventana"]
    desde = 0 if t0 == "apertura" else minuto(t0) + 1
    corte, ke, ks = minuto(t1) + 1, minuto(e), minuto(s)
    largo = ks - ke
    w = pesos(fuente["regimen"], z, a, fechas, rng)
    if fuente["regimen"] == "sin_direccion":
        w = w * rng.choice([-1., 1.], size=len(w))
    signo = -1 if fuente["lado"] == "rev" else 1
    out = R.plantar(z, intensidad * w, rng, corte=corte, desde=desde, retraso=(ke - corte + 1, ke - corte + 6),
                    duracion=(largo / 4, largo / 2), signo=signo, activos=(a,), largo=largo)
    return out, dict(fuente=fuente["id"], intensidad=float(intensidad), sesiones_activas=float(np.mean(w != 0)))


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
    sentido). Base y subconjunto no son independientes; el complemento es disjunto. Estadístico: R medio por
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


def adjudicar(salida, pi, filas, fuente, verdad, regimen, alfa, alfa_regimen):
    """Clasifica un mundo. `salida` es lo que devolvió el detector (índices anónimos); `pi` los lleva al mapa. Los
    pasos se registran por separado: representable, propuesta, activa (lo pone quien llama), elegida, confirmada, y
    los errores de instrumento, exposición, sentido y régimen. Recuperar el sentido y recuperar el régimen son
    preguntas distintas: el régimen afirmado es compresión sólo si se eligió una columna de compresión y su contraste
    con el complemento da p ≤ `alfa_regimen`; si no, se afirma la base."""
    elegidas = [int(pi[a]) for a in salida["cols"]]
    out = dict(fuente=fuente["id"], clase=fuente["clase"], representable=fuente["clase"] in ("propuesta", "no_propuesta"),
               propuesta=fuente["clase"] == "propuesta", verdad=verdad["verdad"], aproximacion=verdad["aproximacion"],
               elegidas=[filas[c]["id"] for c in elegidas], p=salida["p"], z=salida["z"], elegibles=salida["elegibles"],
               empate=len(elegidas) > 1, confirma=bool(elegidas) and salida["p"] <= alfa)
    if not out["confirma"]:
        out["resultado"] = "abstencion"
        return out
    if fuente["clase"] == "nulo":
        out["resultado"] = "falso"
        return out
    if out["empate"]:
        out["resultado"] = "empate"
        out["empate_con_verdad"] = verdad["verdad"] in elegidas or verdad["aproximacion"] in elegidas
        return out
    c = filas[elegidas[0]]
    afirmado = "compresion" if (c["regimen"] == "compresion" and regimen is not None
                                and regimen["p"] <= alfa_regimen) else "base"
    out.update(regimen_afirmado=afirmado, p_regimen=None if regimen is None else regimen["p"])
    ventana = lambda f: (f["exposicion"][0], f["exposicion"][1], f["exposicion"][3], f["exposicion"][4])  # noqa: E731
    out["error_instrumento"] = c["inst"] != fuente["inst"]
    out["error_exposicion"] = ventana(c) != fuente["ventana"]
    out["error_sentido"] = None if fuente["lado"] is None else c["lado"] != fuente["lado"]
    out["error_regimen"] = (afirmado != fuente["regimen"]) if fuente["regimen"] in ("base", "compresion") else None
    if fuente["clase"] == "propuesta":
        exacta = elegidas[0] == verdad["verdad"]
        if not (out["error_instrumento"] or out["error_exposicion"] or out["error_sentido"]):
            out["resultado"] = "correcta" if not out["error_regimen"] else "correcta_sin_regimen"
        else:
            out["resultado"] = "incorrecta"
        out["columna_exacta"] = exacta
    else:
        out["resultado"] = "aproximacion" if elegidas[0] == verdad["aproximacion"] else "incorrecta"
    return out
