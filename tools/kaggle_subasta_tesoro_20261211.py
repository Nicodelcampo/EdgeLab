#!/usr/bin/env python3
"""Arma el script autocontenido de la medición pre-registrada SUBASTA_TESORO (ciclo de subastas del Tesoro en ZN y ZB) para un notebook
de Kaggle. Reusa del armador de la transferencia los tramos DESC, la lectura filtrada en pyarrow, la serie mensual y los placebos (mismo
texto), y agrega `edgelab/generador_prior/literatura.py` y el calendario de subastas de cupón del repo como lista fija.
K68: excluye — `literatura.eventos_subasta` descarta toda ventana cuya sesión de salida tiene posible empalme
(`transferir.sesiones_con_roll` vía `literatura.panel_1300`).

Uso: python tools/kaggle_subasta_tesoro_20261211.py > /tmp/nb.py  (script privado, sin internet, sólo el dataset
nicolasbuttaro/edgelab-nt8-m1-futuros).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

import pandas as pd  # noqa: E402

import kaggle_transferencia_20261211 as KT  # noqa: E402
from edgelab import audit, costos  # noqa: E402
from edgelab.generador_prior import literatura as LIT  # noqa: E402
from edgelab.generador_prior import transferir as T  # noqa: E402

PRE = "docs/research/literatura_subasta_tesoro_20261211/PREREGISTRO.md"
COMUN = KT.CUERPO[:KT.CUERPO.index("def exposicion(")].replace(
    'T = _modulo("edgelab.generador_prior.transferir", SRC_TRANSFERIR)',
    'T = _modulo("edgelab.generador_prior.transferir", SRC_TRANSFERIR)\nLIT = _modulo("edgelab.generador_prior.literatura", SRC_LITERATURA)')

CUERPO = COMUN + r'''
def exposicion(paneles, meses, lado):
    """La exposición equivalente más simple: el mismo lado todos los días DESC con el mismo tamaño (sin el evento)."""
    cols = {}
    for s, P in paneles.items():
        v = T.vol20(P); r = P["cierre"] / P["cierre"].shift(1) - 1.0
        ok = P["consec"].astype(bool) & ~P["roll"].astype(bool)
        cols[s] = pd.Series((lado * T.peso_vol(v.shift(1)) * r).where(ok).to_numpy(), index=P["fecha"].to_numpy())
    return sharpe_m(serie_mensual(pd.DataFrame(cols), meses))

def main(reps=2000):
    t0 = dt.datetime.now(dt.timezone.utc)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    if not arch: raise SystemExit("no encuentro los parquet M1 en " + ENTRADA)
    base = os.path.dirname(arch[0]); desc = sesiones_desc(); print("sesiones DESC", len(desc), flush=True)
    desde = 20060101; meses = sorted({f // 100 for f in desc if f >= desde})
    paneles, ev = {}, {k: {} for k in LIT.PIERNAS}
    for s in LIT.CANASTA:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        P = LIT.panel_1300(M, s, desc); P = P[P["fecha"] >= desde].reset_index(drop=True); paneles[s] = P
        for k in LIT.PIERNAS: ev[k][s] = LIT.eventos_subasta(P, SUBASTAS, k, FRIC[s])
        print(s, len(M), "velas", len(P), "sesiones", {k: int((ev[k][s]["tipo"] == "evento").sum()) for k in ev},
              "rachas", len(LIT.rachas(SUBASTAS)), "sin precio 13:00", int(P["px_1300"].isna().sum()), flush=True)
        del M
    E = pd.concat([e.assign(mecanismo=k, mercado=s) for k, d in ev.items() for s, e in d.items()], ignore_index=True)
    assert set(E["fecha"].unique()) <= desc
    E.to_csv(os.path.join(OUT, "EVENTOS.csv.gz"), index=False)
    res, series, fuentes = {}, {}, {}
    for k, d in ev.items():
        lado = LIT.PIERNAS[k]
        r = T.medir_mecanismo(d, list(LIT.CANASTA)); X = T.matriz_eventos(d)
        r["n_efectivo_eventos"] = T.n_efectivo(X)
        sm = serie_mensual(X, meses); series[k] = sm.to_numpy()
        pool = {s: e[e["tipo"] == "placebo"].set_index("fecha")["r_neto"] for s, e in d.items()}
        pl = placebos(X, pool, meses, reps); real = sharpe_m(sm)
        fuentes[k] = L.pregunta_fuente(real, pl["direccion"], pl["momento"], exposicion(paneles, meses, lado))
        ops = E[(E["mecanismo"] == k) & (E["tipo"] == "evento")].assign(R=lambda x: x["r_neto"], mes=lambda x: x["fecha"] // 100)
        por_mercado = {}
        for s, e in d.items():
            a, b = e[e["tipo"] == "evento"], e[e["tipo"] == "placebo"]
            por_mercado[s] = dict(n=len(a), bruto_pb=float(a["r_bruto"].mean() * 1e4), neto_pb=float(a["r_neto"].mean() * 1e4),
                                  t_neto=float(a["r_neto"].mean() / a["r_neto"].std(ddof=1) * sqrt(len(a))) if len(a) > 2 else None,
                                  placebo_neto_pb=float(b["r_neto"].mean() * 1e4), n_placebo=len(b),
                                  pos=float((a["r_neto"] > 0).mean()),
                                  neto_pb_fin_mes=float(a.loc[a["fin_mes"], "r_neto"].mean() * 1e4) if a["fin_mes"].any() else None,
                                  n_fin_mes=int(a["fin_mes"].sum()),
                                  neto_pb_resto=float(a.loc[~a["fin_mes"], "r_neto"].mean() * 1e4) if (~a["fin_mes"]).any() else None)
        r.update(sharpe_mensual=real, meses=len(meses), por_mercado=por_mercado, frecuencia=G.frecuencia(ops, len(meses)),
                 episodios=G.episodios(ops), placebo_direccion_p95=float(np.quantile(pl["direccion"], 0.95)),
                 placebo_momento_media=float(np.mean(pl["momento"])))
        res[k] = r
    gana = L.leer_familia(series, no_usados_para_elegir=True, q=0.10)
    for k in res:
        res[k]["pregunta_1"] = gana[k]; res[k]["pregunta_2"] = fuentes[k]
        res[k]["decision"] = L.decidir(gana[k], fuentes[k], prior_economico=True)
    out = dict(preregistro=PRE, sesiones_desc=len(desc), friccion_rt_puntos=FRIC, resultados=res,
               segundos=(dt.datetime.now(dt.timezone.utc) - t0).total_seconds())
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "RESULTADO.json"), "w", encoding="utf-8").write(txt)
    print("RESULTADO_JSON_INICIO"); print(txt); print("RESULTADO_JSON_FIN")
    for k, r in res.items():
        print(f"== {k}: Sharpe mensual {r['sharpe_mensual']:.2f}; " + json.dumps(r["por_mercado"], default=float))
        print(f"Lectura en dos preguntas: {k} -> P1 {r['pregunta_1'].get('estado')}, P2 {r['pregunta_2'].get('fuente')}, decision {r['decision']}")

if __name__ == "__main__":
    main(int(os.environ.get("REPS", "2000")))
'''


def _subastas_compactas(sub: list) -> str:
    """El calendario como días corridos entre subastas (1.446 fechas en ~3 KB en vez de ~14 KB): el notebook lo reconstruye igual."""
    d = pd.to_datetime([str(x) for x in sub]); dif = [0] + [int(v) for v in (d[1:] - d[:-1]).days]
    return ("import numpy as np" + chr(10) + "import pandas as pd" + chr(10) + f"_D = pd.Timestamp('{d[0].date()}') + pd.to_timedelta(np.cumsum([{','.join(map(str, dif))}]), unit='D')" + chr(10)
            + "SUBASTAS = [int(x.strftime('%Y%m%d')) for x in _D]" + chr(10)
            + f"assert len(SUBASTAS) == {len(sub)} and SUBASTAS[-1] == {sub[-1]}, (len(SUBASTAS), SUBASTAS[-1])")


USA_DE_TRANSFERIR = ("peso_vol", "vol20", "phi", "matriz_eventos", "n_efectivo", "canasta", "ganancia_n", "medir_mecanismo",
                     "fecha_operativa", "filtrar_desc", "_consecutivas", "sesiones_con_roll")


def _transferir_recortado() -> str:
    """`transferir` con sólo lo que usa esta medición. De `medir_mecanismo` se saca el bloque por mercado y la contracción
    jerárquica entre clases: el script reporta su propio `por_mercado` y con una sola clase (tasas) no hay nada que contraer."""
    import ast
    arbol = ast.parse(KT.fuente(T)); cuerpo = []
    for n in arbol.body:
        if isinstance(n, ast.ImportFrom) and n.module == "dataclasses":
            continue
        if isinstance(n, (ast.Import, ast.ImportFrom)) or (isinstance(n, ast.Assign) and ast.unparse(n).startswith("VOL_OBJETIVO")):
            cuerpo.append(n)
        elif isinstance(n, ast.FunctionDef) and n.name in USA_DE_TRANSFERIR:
            if n.name == "medir_mecanismo":
                fuera = ("por = ", "for s in X.columns", "est = ", "for c in (", "k = contraer")
                n.body = [b for b in n.body if not ast.unparse(b).startswith(fuera)]
                ret = n.body[-1].value
                ret.keywords = [kw for kw in ret.keywords if kw.arg not in ("por_mercado", "contraccion")]
            cuerpo.append(n)
    arbol.body = cuerpo
    return ast.unparse(arbol)


_HUELLA = ("hashlib.sha256((SRC_AUDIT + SRC_ROLL + SRC_GRILLA + SRC_LECTURA + SRC_TRANSFERIR + SRC_LITERATURA"
           " + json.dumps([TRAMOS, FRIC, SUBASTAS])).encode()).hexdigest()")


def _huella(ns: dict) -> str:
    import hashlib
    return eval(_HUELLA, {"hashlib": hashlib, "json": json, **ns})


def armar() -> str:
    with costos.estimados_permitidos(PRE):
        fric = {s: costos.friccion_rt_puntos(s) for s in LIT.CANASTA}
    from edgelab.metasimu import roll_nt8
    from edgelab.research import diagnostico_grilla, lectura_dos_preguntas
    sub = sorted({int(x.replace("-", "")) for x in pd.read_csv(ROOT / LIT.CALENDARIO)["auction_date"]})
    cab = ["# EdgeLab: SUBASTA_TESORO, medicion pre-registrada (" + PRE + ").",
           "# Generado por tools/kaggle_subasta_tesoro_20261211.py; no editar a mano.",
           f"PRE = {PRE!r}", f"TRAMOS = {json.dumps(KT.tramos_desc())}", f"FRIC = {json.dumps(fric)}", _subastas_compactas(sub),
           KT._cadena("SRC_AUDIT", "import numpy as np" + chr(10) + KT.fuente(KT.inspect.getsource(audit.benjamini_hochberg))),
           KT._cadena("SRC_ROLL", KT.fuente(roll_nt8, ("detectar_rolls", "ajustar"))),
           KT._cadena("SRC_GRILLA", KT.fuente(diagnostico_grilla, ("numero_efectivo", "diagnostico"))),
           KT._cadena("SRC_LECTURA", KT.fuente(lectura_dos_preguntas)), KT._cadena("SRC_TRANSFERIR", _transferir_recortado()),
           KT._cadena("SRC_LITERATURA", KT.fuente(LIT))]
    ns = {}; exec("\n".join(cab), ns)                                 # huella de lo que se copia a mano al puente: si una letra cambia, el
    huella = _huella(ns)                                               # notebook se detiene antes de leer un precio
    cab.append("import hashlib, json" + chr(10) + "assert " + _HUELLA + f" == {huella!r}, 'el script no es el del repo'")
    cuerpo = KT.fuente(CUERPO)
    cuerpo = "\n".join(l for l in cuerpo.split("\n") if not l.startswith("DESDE = "))   # sólo lo usa la transferencia
    txt = "\n".join(cab) + "\n" + cuerpo
    malas = KT.PALABRAS_VEDADAS.findall(txt)
    if malas: raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
