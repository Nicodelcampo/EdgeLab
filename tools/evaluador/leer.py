"""Lectura del evaluador de fuentes v3, fijada antes de ver resultados (plan: OPUS_EVALUADOR_FUENTES_V1_PLAN.md).

  python tools/evaluador/leer.py <dir con evaluacion_*.jsonl> <salida.json>

Reglas declaradas:
- Integridad: todas las líneas con el mismo hash de fuentes y de intensidades. Los mundos «no_convergio» se cuentan
  aparte y nunca como acierto.
- p principal: por sesión, salvo que la tasa de falsos por sesión a α 0,05 en los nulos dependientes, en el nivel
  máximo y para algún detector, supere 0,05 + 2·EE. En ese caso manda p por bloques para todos los detectores.
- Lectura principal a α nominal 0,05 (exacta bajo nulo simétrico). Complementaria a igual tasa empírica: umbral por
  detector y nivel, calibrado con los nulos `calibracion_umbral`, con tope 0,05 porque las demás etiquetas sólo
  existen si confirma a α nominal. Falsos reportados en los nulos de evaluación.
- Cada escenario se reporta aparte (propuesta por factor, cada no propuesta o fuera, cada tipo de compartida por
  plantilla, cada nulo dependiente), sin potencia promedio.
- Diferencias entre detectores pareadas sobre los mismos mundos: b = sólo A, c = sólo B. Intervalo exacto al 95 % de
  (b − c)/n condicionando en b + c (Clopper-Pearson sobre b/(b + c))."""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from edgelab.discovery.confirmacion_sintetica import cota  # noqa: E402

ALFA = .05
PARES = (("V2", "R"), ("V1", "R"), ("V2g", "R"), ("V2", "V1"))


def _umbral(ps, tasa):
    ps = np.sort(np.asarray(ps))
    mejor = -1.
    for u in np.unique(ps):
        if np.mean(ps <= u) <= tasa:
            mejor = float(u)
    return mejor


def escenario(r):
    """Clave de reporte: un escenario por fuente (propuestas agrupadas por factor de intensidad)."""
    if r["clase"] == "propuesta":
        return f"propuesta_x{r['mundo'].split('_x')[1].split('_')[0]}"
    if r["clase"] == "compartida":
        return r["fuente"]
    return r["fuente"]


def _p(d, clave):
    return d["p"] if clave == "p" else d.get("p_bloque", 1.)


def _ic_par(b, c, n):
    if b + c == 0:
        return 0., 0.
    lo, hi = cota(b, b + c, .975, "baja"), cota(b, b + c, .975, "alta")
    return (b + c) / n * (2 * lo - 1), (b + c) / n * (2 * hi - 1)


def leer(carpeta):
    filas = [json.loads(x) for f in sorted(Path(carpeta).glob("evaluacion_*.jsonl")) for x in open(f, encoding="utf8")]
    hashes = Counter((r["hash_fuentes"], r["hash_intensidades"]) for r in filas)
    niveles = sorted({n for r in filas for n in r["niveles"]}, key=int)
    nmax = niveles[-1]
    dets = sorted(filas[0]["niveles"][nmax]["detectores"])
    out = dict(integridad=dict(lineas=len(filas), hashes={f"{a[:12]}|{(b or '')[:12]}": k for (a, b), k in hashes.items()},
                               unico=len(hashes) == 1, no_convergio=sum(not r["convergio"] for r in filas),
                               mundos_unicos=len({r["mundo"] for r in filas})))
    # regla de p principal
    nd = [r for r in filas if r["clase"] == "nulo_dependiente"]
    regla = {}
    for d in dets:
        k = sum(r["niveles"][nmax]["detectores"][d]["p"] <= ALFA and r["niveles"][nmax]["detectores"][d]["elegidas"] for r in nd)
        regla[d] = dict(falsos=k, n=len(nd))
    lim = ALFA + 2 * np.sqrt(ALFA * (1 - ALFA) / max(1, len(nd)))
    clave = "p_bloque" if any(v["falsos"] / max(1, v["n"]) > lim for v in regla.values()) else "p"
    out["p_principal"] = dict(clave=clave, limite=lim, nulos_dependientes_por_sesion=regla)
    # umbrales a igual tasa empírica
    cu = [r for r in filas if r["rol"] == "calibracion_umbral"]
    umb = {n: {d: min(ALFA, _umbral([_p(r["niveles"][n]["detectores"][d], clave) for r in cu], ALFA)) for d in dets}
           for n in niveles}
    out["umbrales"] = umb
    ev = [r for r in filas if r["rol"] == "evaluacion"]
    grupos = defaultdict(list)
    for r in ev:
        grupos[escenario(r)].append(r)
    tabla = {}
    for g, rs in sorted(grupos.items()):
        tabla[g] = {}
        for n in niveles:
            fila = {}
            for d in dets:
                for lectura, u in (("nominal", ALFA), ("empirica", umb[n][d])):
                    xs = [r["niveles"][n]["detectores"][d] for r in rs]
                    conf = [x for x in xs if x["resultado"] != "abstencion" and _p(x, clave) <= u]
                    m = len(xs)
                    c = Counter(x["resultado"] for x in conf)
                    bloque = dict(n=m, confirma=len(conf), resultados=dict(c),
                                  exacta=c.get("exacta", 0), cota_exacta=[cota(c.get("exacta", 0), m, .975, "baja"),
                                                                          cota(c.get("exacta", 0), m, .975, "alta")] if m else None)
                    for campo in ("recupera_familia", "recupera_instrumento", "recupera_direccion", "recupera_regimen",
                                  "confirma_sin_senal_en_familia"):
                        bloque[campo] = sum(bool(x.get(campo)) for x in conf)
                    bloque["lam"] = dict(Counter(str(x.get("lam_ganador")) for x in conf if x.get("lam_ganador") is not None))
                    if rs[0]["clase"] in ("nulo", "nulo_dependiente"):
                        bloque["cota_falsos"] = [cota(len(conf), m, .975, "baja"), cota(len(conf), m, .975, "alta")] if m else None
                    fila[f"{d}_{lectura}"] = bloque
            # pareadas a α nominal: acierto = exacta (o falso en nulos)
            nulo = rs[0]["clase"] in ("nulo", "nulo_dependiente")
            obj = "falso" if nulo else "exacta"
            par = {}
            for a, b_ in PARES:
                if a not in dets or b_ not in dets:
                    continue
                ha = [r["niveles"][n]["detectores"][a]["resultado"] == obj and _p(r["niveles"][n]["detectores"][a], clave) <= ALFA for r in rs]
                hb = [r["niveles"][n]["detectores"][b_]["resultado"] == obj and _p(r["niveles"][n]["detectores"][b_], clave) <= ALFA for r in rs]
                b = sum(x and not y for x, y in zip(ha, hb))
                c = sum(y and not x for x, y in zip(ha, hb))
                par[f"{a}-{b_}"] = dict(b=b, c=c, n=len(rs), dif=(b - c) / len(rs), ic95=_ic_par(b, c, len(rs)))
            fila["pareadas"] = par
            tabla[g][n] = fila
    out["escenarios"] = tabla
    return out


if __name__ == "__main__":
    r = leer(sys.argv[1])
    Path(sys.argv[2]).write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf8")
    print(json.dumps(dict(integridad=r["integridad"], p_principal=r["p_principal"]["clave"]), ensure_ascii=False))
