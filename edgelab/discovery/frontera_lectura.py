"""Lectura preregistrada de la frontera V2 (docs/research/OPUS_DETECTABILITY_FRONTIER_V2.md). Sólo lee los JSONL de
`frontera.mundo`; no simula ni elige nada con los mundos de reporte."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

from edgelab.discovery import confirmacion_sintetica as CS

FORMA = {"EN": "ambos", "E": "es", "N": "nq"}
BANDAS = ((0., .05), (.05, .10), (.10, .20), (.20, 9.))


def cargar(carpeta):
    filas = []
    for p in sorted(Path(carpeta).glob("*.jsonl")):
        filas += [json.loads(l) for l in open(p, encoding="utf8")]
    vistos = {(f["i"], f["tipo_mundo"]) for f in filas}
    if len(vistos) != len(filas):
        raise ValueError("mundos repetidos")
    return filas


def _clave_hip(objetivo, activos):
    return f"{objetivo}|{''.join('EN'[a] for a in activos)}"


def estadistico(det, d, verdad=None, hip=None):
    """p efectivo de cada detector (1 si no cumple la condición estructural) y si el hallazgo es el correcto."""
    if det == "A":
        x = d["A"].get(hip)
        return (1., False) if x is None else (x["p"], True)
    if det == "B":
        obj = hip.split("|")[0]
        x = d["B"].get(obj)
        if x is None:
            return 1., False
        ok = verdad is not None and x["instrumento"] in [("ES", "NQ")[a] for a in verdad["activos"]]
        return x["p"], ok
    x = d[det]
    p = x["p"]
    if det == "C" and not (x["m1_suma"] > 0 and x["m2_suma"] > 0):
        p = 1.
    ok = (verdad is not None and x["mecanismo"] == verdad["objetivo"]
          and x["instrumento"] in [("ES", "NQ")[a] for a in verdad["activos"]])
    return p, ok


def umbral_empirico(ps, tasa):
    """Mayor p tal que la fracción de nulos con p ≤ umbral no supera `tasa` (con empates, no se pasa); -1 si ninguno."""
    v = np.sort(np.asarray(ps, float))
    cand = [x for x in np.unique(v) if (v <= x).mean() <= tasa]
    return float(max(cand)) if cand else -1.


def tabla(filas, niveles=("1", "2", "4", "8"), alfas=(.05, .01), tasas=(.05, .01), clave="efecto", bandas=None):
    """`clave`/`bandas`: por defecto la lectura preregistrada (efecto incremental externo). Con clave="neto" es la
    lectura descriptiva por expectativa neta externa pedida en la auditoría de Astra; no reemplaza a la otra."""
    bandas = BANDAS if bandas is None else bandas
    nulos = [f for f in filas if f["tipo_mundo"] == "nulo"]
    alts = [f for f in filas if f["tipo_mundo"] != "nulo"]
    out = []
    for n in niveles:
        for det in "ABCD":
            # nulos: A y B por hipótesis (9 por mundo); C y D, uno por mundo
            def p_nulos(par):
                ps = {}
                for f in nulos:
                    if par is not None and f["i"] % 2 != par:
                        continue
                    d = f["niveles"][n]["detectores"]
                    if det in "AB":
                        for h in d["A"]:
                            ps.setdefault(h, []).append(estadistico(det, d, hip=h)[0])
                    else:
                        ps.setdefault("*", []).append(estadistico(det, d)[0])
                return ps
            cal, rep = p_nulos(0), p_nulos(1)
            for f in alts:
                v = f["verdad"]
                f.setdefault("_h", _clave_hip(v["objetivo"], v["activos"]))
            for banda in tuple(bandas) + (None,):
                sel = [f for f in alts if banda is None or banda[0] <= f["verdad"]["externo"][clave] < banda[1]]
                if not sel:
                    continue
                fila = dict(nivel=int(n), detector=det, banda=None if banda is None else list(banda), alternativos=len(sel),
                            sesiones=sel[0]["niveles"][n]["sesiones"])
                ps = [estadistico(det, f["niveles"][n]["detectores"], f["verdad"], f["_h"]) for f in sel]
                for a in alfas:
                    k = sum(p <= a and ok for p, ok in ps)
                    kmal = sum(p <= a and not ok for p, ok in ps)
                    todos = [p for v in rep.values() for p in v] + [p for v in cal.values() for p in v]
                    kf = sum(p <= a for p in todos)
                    fila[f"nominal_{a}"] = dict(recupera=k, equivocadas=kmal, potencia=k / len(sel),
                                                potencia_ic=[CS.cota(k, len(sel), .95, "baja"), CS.cota(k, len(sel), .95, "alta")],
                                                falsos=kf, nulos=len(todos), falsos_ic=[CS.cota(kf, len(todos), .95, "baja"),
                                                                                        CS.cota(kf, len(todos), .95, "alta")])
                for t in tasas:
                    # umbral = cuantil t de los nulos de calibración (pares), por hipótesis en A y B
                    umb = {h: umbral_empirico(v, t) for h, v in cal.items() if v}
                    k = sum(p <= umb.get(f["_h"] if det in "AB" else "*", -1) and ok for (p, ok), f in zip(ps, sel))
                    kf = sum(p <= umb.get(h, -1) for h, v in rep.items() for p in v)
                    nr = sum(len(v) for v in rep.values())
                    fila[f"igual_falsos_{t}"] = dict(recupera=k, potencia=k / len(sel),
                                                     potencia_ic=[CS.cota(k, len(sel), .95, "baja"), CS.cota(k, len(sel), .95, "alta")],
                                                     falsos_reporte=kf, nulos_reporte=nr,
                                                     umbral_mediano=float(np.median(list(umb.values()))) if umb else None)
                out.append(fila)
    return out


def eficiencia(tab, regimen="igual_falsos_0.05", minimo=20):
    """Potencia de C (y de B y D) dividida por la de A, en el mismo nivel y banda, sólo si A tiene ≥ `minimo` aciertos."""
    idx = {(r["nivel"], r["detector"], tuple(r["banda"] or ())): r for r in tab}
    out = []
    for (n, det, b), r in idx.items():
        a = idx.get((n, "A", b))
        if det == "A" or a is None or a[regimen]["recupera"] < minimo:
            continue
        out.append(dict(nivel=n, banda=list(b) or None, detector=det,
                        eficiencia=r[regimen]["potencia"] / a[regimen]["potencia"]))
    return out


if __name__ == "__main__":
    filas = cargar(sys.argv[1])
    tab = tabla(filas)
    res = dict(mundos=len(filas), tabla=tab, eficiencia=eficiencia(tab),
               segundos=sum(f["segundos"] for f in filas))
    Path(sys.argv[2]).write_text(json.dumps(res, indent=1, default=float), encoding="utf8")
    for r in tab:
        if r["banda"] in (None, [.05, .10]):
            e, m = r["igual_falsos_0.05"], r["nominal_0.05"]
            print(r["nivel"], r["detector"], r["banda"], r["alternativos"], "nominal", m["recupera"], m["falsos"], "/", m["nulos"],
                  "| igual falsos 5%", e["recupera"], e["falsos_reporte"], "/", e["nulos_reporte"])


def desglose(filas, niveles=("1", "2", "4", "8"), tasa=.05, alfa=.05):
    """Ítems de la lectura preregistrada que `tabla` no cubre (agregado después de ver la tabla principal; no cambia
    ningún umbral): para C y D, recuperación exacta / mecanismo bien e instrumento mal / mecanismo equivocado /
    abstención; potencia de A, B, C y D por mecanismo y por tercio de intensidad relativa; operaciones de la
    hipótesis verdadera (n de A); tiempo. Umbral a igual tasa de falsos: el mismo de `tabla` (nulos pares)."""
    import math
    nulos = [f for f in filas if f["tipo_mundo"] == "nulo"]
    alts = [f for f in filas if f["tipo_mundo"] != "nulo"]
    centro = dict(asia=.40, inventario=.22, londres=.85)
    for f in alts:
        v = f["verdad"]
        f["_h"] = _clave_hip(v["objetivo"], v["activos"])
        x = math.log2(v["intensidad"] / centro[v["mecanismo"]])
        f["_ter"] = "baja" if x < -1 / 3 else ("media" if x < 1 / 3 else "alta")
    out = dict(niveles={}, segundos_mundo=float(np.mean([f["segundos"] for f in filas])),
               segundos_total=float(sum(f["segundos"] for f in filas)))
    for n in niveles:
        umb = {}
        for det in "ABCD":
            cal = {}
            for f in nulos:
                if f["i"] % 2:
                    continue
                d = f["niveles"][n]["detectores"]
                if det in "AB":
                    for h in d["A"]:
                        cal.setdefault(h, []).append(estadistico(det, d, hip=h)[0])
                else:
                    cal.setdefault("*", []).append(estadistico(det, d)[0])
            umb[det] = {h: umbral_empirico(v, tasa) for h, v in cal.items()}
        res = dict(sesiones=alts[0]["niveles"][n]["sesiones"],
                   ops_verdad_mediana=float(np.median([f["niveles"][n]["detectores"]["A"][f["_h"]]["n"] for f in alts])))
        for det in "CD":
            for reg in ("nominal", "igual_falsos"):
                c = dict(exacta=0, instrumento_mal=0, mecanismo_mal=0, abstiene=0)
                for f in alts:
                    d = f["niveles"][n]["detectores"]
                    p, ok = estadistico(det, d, f["verdad"], f["_h"])
                    lim = alfa if reg == "nominal" else umb[det]["*"]
                    if p > lim:
                        c["abstiene"] += 1
                    elif ok:
                        c["exacta"] += 1
                    elif d[det]["mecanismo"] == f["verdad"]["objetivo"]:
                        c["instrumento_mal"] += 1
                    else:
                        c["mecanismo_mal"] += 1
                res[f"{det}_{reg}"] = c
        for clave in ("mecanismo", "_ter"):
            grupos = {}
            for f in alts:
                k = f["verdad"]["mecanismo"] if clave == "mecanismo" else f["_ter"]
                grupos.setdefault(k, []).append(f)
            res["por_" + clave.strip("_")] = {
                k: dict(n=len(fs), **{det: sum(
                    (lambda p_ok: p_ok[0] <= umb[det].get(f["_h"] if det in "AB" else "*", -1) and p_ok[1])(
                        estadistico(det, f["niveles"][n]["detectores"], f["verdad"], f["_h"])) for f in fs)
                    for det in "ABCD"}) for k, fs in sorted(grupos.items())}
        out["niveles"][n] = res
    return out
