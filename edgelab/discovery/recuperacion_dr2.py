"""Segunda comparación de buscadores en el banco DR: tres mecanismos plantados en ES y NQ, nulo ampliado
y agrupación entre instrumentos. Plan: docs/research/M1_V5_DETECTORES2_PLAN.md. Sólo mundos sintéticos."""
import sys, json
import numpy as np
from concurrent.futures import ProcessPoolExecutor
from edgelab.discovery import banco_dr as D, banco_m1 as B, forma_m1 as F, recuperacion_dr as R

MECANISMOS = dict(
    inventario=dict(desde=0, corte=885, retraso=(30, 110), duracion=(130, 280), signo=-1, largo=None,
                    objetivo="noche_vs_dia_reversion"),
    asia=dict(desde=0, corte=479, retraso=(0, 30), duracion=(60, 140), signo=1, largo=240, objetivo="asia_a_europa"),
    londres=dict(desde=539, corte=839, retraso=(90, 110), duracion=(30, 80), signo=1, largo=120,
                 objetivo="londres_a_nueva_york"),
)
INTENSIDADES = dict(medio=.30, fuerte=.55)
DETECTORES = ("base_es", "completo_es", "completo_ambos", "agrupado", "mixto")
PLANTA = dict(ambos=(0, 1), es=(0,), nq=(1,))
_CACHE = {}


def escenarios(nulos, plantados):
    out = [("nulo", None, 0., i) for i in range(nulos)]
    out += [(f"{m}_{k}", m, v, i) for m in MECANISMOS for k, v in INTENSIDADES.items() for i in range(plantados)]
    return out


def _paneles(g, z, reglas):
    mitad = len(g) // 2
    out = {}
    for a, s in enumerate(("ES", "NQ")):
        fr = B.G._friccion(s)
        out[s] = [B.panel(R.contexto(gg, z[a, sl]), reglas[s], fr)
                  for gg, sl in ((g[:mitad], slice(None, mitad)), (g[mitad:], slice(mitad, None)))]
    return out


def _unir(p, q, sumar):
    if sumar:
        return (p[0] + q[0], p[1] + q[1], p[2])
    return (np.concatenate([p[0], q[0]], 1), np.concatenate([p[1], q[1]], 1), p[2])


def detectar(P, reglas, seed, sorteos=399):
    mec_es = [r["mecanismo"] for r in reglas["ES"]]
    mec_nq = [r["mecanismo"] for r in reglas["NQ"]]
    mec = dict(base_es=mec_es, completo_es=mec_es, agrupado=mec_es,
               completo_ambos=mec_es + mec_nq, mixto=mec_es + mec_es + mec_nq)
    out = {}
    for det in DETECTORES:
        if det == "base_es":
            d, r = P["ES"]
            j = B.elegir(d, False, [*seed, 4])
            ok = j is not None and B.elegir(r, False, [*seed, 5], j) == j
        else:
            if det == "completo_es":
                d, r = P["ES"]
            elif det == "mixto":
                # familia de 30: 10 agrupadas + 20 por instrumento (no pierde la ventaja de un solo índice)
                d, r = (_unir(_unir(P["ES"][k], P["NQ"][k], True), _unir(P["ES"][k], P["NQ"][k], False), False)
                        for k in range(2))
            else:
                d, r = (_unir(P["ES"][k], P["NQ"][k], det == "agrupado") for k in range(2))
            j, ok = R._completo(d, r, seed)
        out[det] = dict(confirma=bool(ok), mecanismo=None if j is None else mec[det][j])
        if det == "completo_ambos":
            e = R.detalle_completo(d, r, seed, sorteos=sorteos)
            e["mecanismo_max"] = None if e["columna"] is None else mec[det][e["columna"]]
            out[det]["detalle"] = e
    return out


def _mundo(args):
    root, semilla, tarea = args
    esc, m, inten, i = tarea[:4]
    planta = tarea[4] if len(tarea) > 4 else "ambos"
    if "datos" not in _CACHE:
        _CACHE["datos"] = preparar(root)
        _CACHE["reglas"] = {s: F.reglas(s) for s in ("ES", "NQ")}
    fl, xl, g, e = _CACHE["datos"]
    reglas = _CACHE["reglas"]
    op = _opciones(tarea)
    k = [semilla, list(MECANISMOS).index(m) + 1 if m else 0, int(inten * 100) if inten >= 0 else 999, i]
    if planta != "ambos":
        k.append(list(PLANTA).index(planta))
    if op["sesiones"]:
        k.append(1000 + op["sesiones"])
    rng = np.random.default_rng(k)
    tipo = "calmo" if i % 3 == 0 else "amplio"
    prm = D.sortear(rng, R.CALMO if tipo == "calmo" else R.AMPLIO)
    z = D.mundo(fl, xl, e, prm, rng)
    if op["sesiones"]:
        g, z = g[-op["sesiones"]:], z[:, -op["sesiones"]:]
    efecto = None
    if m:
        if op["intensidad_log"]:
            inten = float(np.exp(rng.uniform(*np.log(op["intensidad_log"]))))
        cfg = {c: v for c, v in MECANISMOS[m].items() if c != "objetivo"}
        if op["desalineado"]:
            cfg = desalinear(cfg, rng)
        z0 = z
        z = R.plantar(z, inten, rng, activos=PLANTA[planta], **cfg)
        efecto = efecto_plantado(g, z0, z, reglas, MECANISMOS[m]["objetivo"])
    res = detectar(_paneles(g, z, reglas), reglas, k, op["sorteos"])
    obj = MECANISMOS[m]["objetivo"] if m else None
    for v in res.values():
        v["recupera"] = bool(v["confirma"] and obj and v["mecanismo"] == obj)
    extra = dict(intensidad=inten, sesiones=int(len(g)), efecto=efecto)
    return dict(escenario=esc, mecanismo=m, planta=planta, i=i, tipo=tipo, prm=prm, **extra, **res)


def _opciones(tarea):
    """tarea[5]: «desalineado» (compatibilidad) o dict con desalineado, sesiones (largo del caso real, se toman las
    últimas) e intensidad_log (intervalo para sortear la intensidad log-uniforme y medir potencia según efecto)."""
    op = dict(desalineado=False, sesiones=None, intensidad_log=None, sorteos=399)
    if len(tarea) > 5:
        x = tarea[5]
        op.update(dict(desalineado=True) if x == "desalineado" else x)
    return op


def efecto_plantado(g, z0, z, reglas, objetivo):
    """Efecto verdadero de la ventaja plantada: por índice, R neto por operación de las plantillas del mecanismo
    en el mundo plantado menos en el mismo mundo sin plantar (mismas sesiones y mismo ruido). Devuelve el máximo."""
    sel = {s: [r for r in reglas[s] if r["mecanismo"] == objetivo] for s in reglas}
    if not any(sel.values()):
        return None
    medias = []
    for zz in (z0, z):
        P = _paneles(g, zz, sel)
        fila = []
        for s in sel:
            for c in range(len(sel[s])):
                M = sum(P[s][h][0][:, c].sum() for h in range(2))
                n = sum(P[s][h][1][:, c].sum() for h in range(2))
                fila.append(M / n if n else np.nan)
        medias.append(np.array(fila))
    dif = medias[1] - medias[0]
    return float(np.nanmax(dif)) if np.isfinite(dif).any() else None


def escenarios_potencia(nulos, plantados, sesiones=None, intensidad_log=(.05, .8), desalineado=False, sorteos=399):
    """Nulos y plantados para el método de confirmación: intensidad sorteada para tener la curva potencia-efecto,
    largo pareado con el caso real. La forma de plantado rota entre ambos, sólo ES y sólo NQ."""
    formas = list(PLANTA)
    op_n = dict(sesiones=sesiones, sorteos=sorteos)
    op_p = dict(sesiones=sesiones, intensidad_log=intensidad_log, desalineado=desalineado, sorteos=sorteos)
    out = [("nulo", None, 0., i, "ambos", op_n) for i in range(nulos)]
    out += [(f"potencia_{m}", m, -1., i, formas[(i // 3) % 3], op_p) for m in MECANISMOS for i in range(plantados)]
    return out


def desalinear(cfg, rng, corrimiento=60, escala=(.5, 2.)):
    """Cuarta comparación: el horario plantado deja de coincidir con el de las plantillas. Corre el corte (y el
    inicio de la ventana del choque, si no es la apertura) un número entero de minutos en ±`corrimiento`, y
    multiplica retraso y duración por factores log-uniformes en `escala`."""
    out = dict(cfg)
    d = int(rng.integers(-corrimiento, corrimiento + 1))
    out["corte"] = cfg["corte"] + d
    if cfg["desde"]:
        out["desde"] = cfg["desde"] + d
    f = np.exp(rng.uniform(*np.log(escala), 2))
    out["retraso"] = (max(0, int(cfg["retraso"][0] * f[0])), max(1, int(cfg["retraso"][1] * f[0])) + 1)
    out["duracion"] = (cfg["duracion"][0] * f[1], cfg["duracion"][1] * f[1])
    return out


def escenarios_desalineados(plantados, intensidad=.55):
    """Mecanismo × mundo; la forma de plantado rota entre ambos, sólo ES y sólo NQ (sin chocar con el tipo de mundo)."""
    formas = list(PLANTA)
    return [(f"{m}_desalineado", m, intensidad, i, formas[(i // 3) % 3], "desalineado")
            for m in MECANISMOS for i in range(plantados)]


def escenarios_un_indice(nulos, plantados, intensidad=.55):
    """Tercera comparación: ventaja en los dos índices, sólo en ES o sólo en NQ (intensidad fuerte)."""
    out = [("nulo", None, 0., i) for i in range(nulos)]
    out += [(f"{m}_{p}", m, intensidad, i, p) for m in MECANISMOS for p in PLANTA for i in range(plantados)]
    return out


def preparar(root, desde=2019, hasta=2025):
    datos = F.fuente(root, 2016, hasta)
    fl, xl, _ = F.muestra(datos, 2016, hasta)
    g, y, _ = F.muestra(datos, desde, hasta)
    e = R.V4.escalas(g, y)
    for k, (a, b) in enumerate(((0, R.V4.NOCHE), (R.V4.NOCHE, F.MIN))):
        e[k][:, ~np.isfinite(e[k][0])] = np.nanmedian(R.V4.rangos_seg(xl, a, b), axis=1)[:, None]
    return fl, xl, g, e


def correr(root, salida, nulos, plantados, semilla, procesos=2, diseno="mecanismos"):
    if diseno == "desalineado":
        lista = escenarios_desalineados(plantados)
    elif diseno.startswith("potencia"):
        # potencia[:sesiones][:desalineado][:sNNNN] (sNNNN = sorteos del nulo de signos; p mínimo 1/(N+1))
        partes = diseno.split(":")
        ses = int(partes[1]) if len(partes) > 1 and partes[1] else None
        srt = next((int(x[1:]) for x in partes[2:] if x.startswith("s") and x[1:].isdigit()), 399)
        lista = escenarios_potencia(nulos, plantados, ses, desalineado="desalineado" in partes, sorteos=srt)
    else:
        lista = (escenarios if diseno == "mecanismos" else escenarios_un_indice)(nulos, plantados)
    tareas = [(root, semilla, t) for t in lista]
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        filas = list(pool.map(_mundo, tareas, chunksize=10))
    with open(salida, "x", encoding="utf8") as fh:
        json.dump(dict(semilla=semilla, diseno=diseno, nulos=nulos, plantados=plantados, filas=filas), fh, allow_nan=False)
    for esc in dict.fromkeys(f["escenario"] for f in filas):
        fs = [f for f in filas if f["escenario"] == esc]
        clave = "confirma" if esc == "nulo" else "recupera"
        print(esc, len(fs), {d: sum(f[d][clave] for f in fs) for d in DETECTORES}, flush=True)


if __name__ == "__main__":
    correr(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]),
           diseno=sys.argv[6] if len(sys.argv) > 6 else "mecanismos")
