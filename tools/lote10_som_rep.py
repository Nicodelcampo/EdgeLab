#!/usr/bin/env python3
"""SOM sin trailing en los meses REP de HOLDOUT-A5 (pre-registro docs/research/mecanismos_trz_20261212/PREREGISTRO_SOM_REP.md).

Una sola lectura de REP para la familia SOM_SIN_TRAIL_REP, k = 2 hipótesis (BH q 0,10), las dos con signo > 0:
  H1 SOM_SIN_TRAIL_NETO   R neto por operación de SOM con la misma entrada y stop inicial, sin trailing, cierre del viernes 15:55
                          (bruto − fricción canónica / riesgo inicial).
  H2 SIN_TRAIL_MENOS_FAB  diferencia pareada SIN_TRAIL − FAB (la fricción se cancela): el trailing a la EMA120 resta.
Orden dentro de la corrida: (1) DESC, como el lote 10: efecto de desarrollo, sd por operación y operaciones esperadas en REP (sólo
cuenta sesiones REP, no lee velas de REP), y su plan de potencia MDE-A1 (`analizar_tabla.potencia_replica`); (2) recién después lee las
velas REP y prueba. Error agrupado por mes, p unilateral por inversión de signo por mes (`banco_eventos.estabilidad`, 5 bloques).
Se reutiliza todo del lote 10 (Velas, som_nq, som_sin_trail, media_agrupada) y del lote 9 (leer_desc, sesiones_empalme, FRIC).
K68: excluye — como en el lote 10, toda operación cuya sesión CME es la de un empalme (`roll_nt8.detectar_rolls`, vía
`lote9.sesiones_empalme`) se descarta, en DESC y en REP; ninguna operación cruza un roll.

  python tools/lote10_som_rep.py sesiones --write      # config/lote10_som_rep_sesiones.json (tramos REP, días hábiles, hasta 2026-09-30)
  python tools/lote10_som_rep.py correr <parquet de NQ> SALIDA
  python tools/lote10_som_rep.py kernel <commit>
"""
from __future__ import annotations

import datetime as dt
import json
import sys
import time
from math import sqrt
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

from lote9_intradia_desc import DESDE, FRIC, HASTA, leer_desc, sesiones_desc, sesiones_empalme, tramos  # noqa: E402
from lote10_mecanismos_desc import SEMILLA, Velas, media_agrupada, piezas, som_nq, som_sin_trail  # noqa: E402

VERSION = "lote10_som_rep_20261212"
PREREGISTRO = "docs/research/mecanismos_trz_20261212/PREREGISTRO_SOM_REP.md"
FAMILIA = "SOM_SIN_TRAIL_REP"
SESIONES_REP = ROOT / "config/lote10_som_rep_sesiones.json"
HIPOTESIS = ("SOM_SIN_TRAIL_NETO", "SIN_TRAIL_MENOS_FAB")
UTIL = {"SOM_SIN_TRAIL_NETO": 0.10, "SIN_TRAIL_MENOS_FAB": 0.0}     # umbral del extremo alto del IC 90 % para EN_CONTRA / NO_GANA


def sesiones_rep_a5(desde=DESDE, hasta=HASTA) -> set[int]:
    """Días hábiles cuyo bloque A5 es REP (sin EMBARGO, DESC ni el resto), entre DESDE y HASTA (2026-09-30)."""
    from edgelab.holdout import a5_bloque
    d, fin, out = dt.date(desde // 10000, desde // 100 % 100, desde % 100), dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100), set()
    while d <= fin:
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5 and a5_bloque(f) == "REP": out.add(f)
        d += dt.timedelta(days=1)
    return out


def sesiones_rep() -> set[int]:
    return sesiones_desc(SESIONES_REP)          # mismo lector de tramos que el lote 9, con el archivo de REP


def tabla_som(D: pd.DataFrame, ses: set[int]) -> pd.DataFrame:
    """Operaciones de SOM de fábrica en esas sesiones con su SIN_TRAIL, el neto de H1 y la diferencia de H2 (sólo las que tienen las dos)."""
    emp = sesiones_empalme(D, "NQ"); V = Velas(D)
    O = piezas(V, som_nq(D, ses, emp), emp, np.random.default_rng(SEMILLA))      # mismo filtro de entrada que el lote 10
    O["SIN_TRAIL"] = som_sin_trail(V, O)
    O = O[np.isfinite(O.SIN_TRAIL) & np.isfinite(O.FAB)].reset_index(drop=True)
    O["costo"] = FRIC["NQ"] / O.riesgo
    O["SOM_SIN_TRAIL_NETO"] = O.SIN_TRAIL - O.costo
    O["SIN_TRAIL_MENOS_FAB"] = O.SIN_TRAIL - O.FAB
    return O


def plan_desde_desc(O: pd.DataFrame, n_ses_rep: int, n_ses_desc: int) -> dict:
    """MDE-A1: efecto de desarrollo = media DESC; sd por operación = EE agrupado por mes × √n (incluye la dependencia dentro del mes);
    operaciones esperadas en REP = operaciones DESC por sesión DESC × sesiones REP. α = 0,10 / 2."""
    from edgelab.research.analizar_tabla import potencia_replica
    out = {}
    for h in HIPOTESIS:
        m = media_agrupada(O[h], O.f); sd = m["ee"] * sqrt(m["n"]); ops = len(O) / max(n_ses_desc, 1) * n_ses_rep
        out[h] = dict(desc=m, ops_rep_esperadas=ops, **potencia_replica(m["media"], sd, ops, k=len(HIPOTESIS)))
    return out


def veredicto(h: str, x: dict, nominada: bool, bloques_pos, n_ses: int, puerta: bool) -> str:
    """MDE-A1: SIN_POTENCIA con < 30 sesiones; CONFIRMADA = nominada BH, ≥ 4/5 bloques, media > 0 (y H1 pasa la puerta de costo); si el
    extremo alto del IC 90 % queda bajo el umbral útil, EN_CONTRA (media ≤ 0) o NO_GANA; si no, NO_CONCLUYENTE."""
    if n_ses < 30 or not np.isfinite(x.get("ee", np.nan)): return "SIN_POTENCIA"
    if nominada and (bloques_pos or 0) >= 4 and x["media"] > 0 and puerta: return "CONFIRMADA"
    if x["media"] + 1.645 * x["ee"] < UTIL[h]: return "EN_CONTRA" if x["media"] <= 0 else "NO_GANA"
    return "NO_CONCLUYENTE"


def correr(ruta, salida):
    from edgelab.research import banco_eventos as BE
    t0 = time.time(); salida = Path(salida); salida.mkdir(parents=True, exist_ok=True)
    log = lambda s: print(f"[{time.time() - t0:6.0f}s] {s}", flush=True)
    desc, rep = sesiones_desc(), sesiones_rep()
    assert not (desc & rep), "DESC y REP se pisan"
    assert max(rep) <= 20260930 and max(desc) <= 20260930, "una sesión desde 2026-10-01"
    # (1) DESC y plan, antes de tocar REP
    Dd = leer_desc(ruta, desc); Od = tabla_som(Dd, desc); del Dd
    n_rep_ses = len([f for f in rep if f >= 20080101]); n_desc_ses = len([f for f in desc if f >= 20080101])
    plan = plan_desde_desc(Od, n_rep_ses, n_desc_ses)
    log("DESC " + json.dumps({h: dict(media=plan[h]["desc"]["media"], sd_op=plan[h]["sd_op"], potencia=plan[h]["potencia"],
                                       plan=plan[h]["plan"]) for h in HIPOTESIS}, default=float))
    # (2) REP: una sola lectura
    Dr = leer_desc(ruta, rep); Or = tabla_som(Dr, rep); del Dr
    res, ps = {}, []
    for h in HIPOTESIS:
        x = media_agrupada(Or[h], Or.f)
        e = BE.estabilidad(Or[h].to_numpy(float), Or.f.to_numpy(np.int64), (Or.f // 100).to_numpy(np.int64), n_perm=20000)
        res[h] = dict(rep=x, sesiones=int(Or.ses.nunique()), p=float(e.get("p_media") or 1.0), bloques_pos=e.get("bloques_pos"),
                      por_bloque=e.get("por_bloque"), mde80=float(2.49 * x["ee"]), ic90_alto=float(x["media"] + 1.645 * x["ee"]))
        ps.append(res[h]["p"])
    nom = BE.bh(ps, 0.10)
    bruto, costo = float(Or.SIN_TRAIL.mean()), float(Or.costo.mean())
    puerta = bool(bruto >= 2.0 * costo)
    for h, nb in zip(HIPOTESIS, nom):
        r = res[h]; r["nominada_bh"] = bool(nb)
        r["veredicto"] = veredicto(h, r["rep"], nb, r["bloques_pos"], r["sesiones"], puerta if h == "SOM_SIN_TRAIL_NETO" else True)
    an = Or.groupby(Or.f // 10000).SOM_SIN_TRAIL_NETO.agg(["mean", "size"])
    fab = media_agrupada(Or.FAB - Or.costo, Or.f)
    out = dict(version=VERSION, preregistro=PREREGISTRO, familia=FAMILIA, sesiones_desc=n_desc_ses, sesiones_rep=n_rep_ses,
               friccion_nq=FRIC["NQ"], plan=plan, resultados=res, q_bh=0.10,
               puerta_costo=dict(bruto=bruto, costo=costo, pasa=puerta), fab_neto_rep=fab, n_rep=int(len(Or)),
               noche=float((Or.ses_out != Or.ses).mean()), por_anio={int(k): dict(media=float(v["mean"]), n=int(v["size"])) for k, v in an.iterrows()},
               ops_mes_rep=float(len(Or) / max(Or.f.floordiv(100).nunique(), 1)), segundos=round(time.time() - t0))
    (salida / "RESULTADO_SOM_REP.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))
    log("listo " + json.dumps({h: dict(media=res[h]["rep"]["media"], p=res[h]["p"], v=res[h]["veredicto"]) for h in HIPOTESIS}, default=float))


EMBEBER = ["edgelab/instruments.py", "edgelab/costos.py", "config/costos/costos_canonicos.json", "edgelab/research/estrategias_scrapeadas.py",
           "edgelab/research/banco_eventos.py", "edgelab/research/ejecucion.py", "edgelab/research/tablas.py", "edgelab/research/analizar_tabla.py",
           "edgelab/metasimu/roll_nt8.py",
           *sorted(str(x.relative_to(ROOT)) for x in (ROOT / "edgelab/research/fundedsyncstack").glob("*.py")),
           *sorted(str(x.relative_to(ROOT)) for x in (ROOT / "edgelab/research/quantlab_mt5").glob("*.py")),
           "tools/m1_largo.py", "tools/neto_pistas.py", "tools/t_regimen.py", "tools/kaggle_grilla/fundedsync_main.py",
           "tools/lote9_intradia_desc.py", "config/lote9_intradia_desc_sesiones.json", "tools/lote10_mecanismos_desc.py",
           "config/lote10_som_rep_sesiones.json", "tools/lote10_som_rep.py"]


def kernel(commit: str) -> str:
    """Mismo arranque que el lote 10 (frontera desde el commit con su sha256, luego kaggle_leer_salida.armar)."""
    import hashlib
    from kaggle_leer_salida import armar
    from edgelab.research.puerta_kernel import validar_script_kernel
    ruta = "edgelab/holdout.py"; sha = hashlib.sha256((ROOT / ruta).read_bytes()).hexdigest()
    pre = (f"# EdgeLab lote 10, SOM sin trailing en REP ({PREREGISTRO})\n"
           "import hashlib, sys, types, urllib.request\n"
           f"_src = urllib.request.urlopen('https://raw.githubusercontent.com/Nicodelcampo/EdgeLab/{commit}/{ruta}', timeout=60).read()\n"
           f"assert hashlib.sha256(_src).hexdigest() == '{sha}', 'frontera distinta'\n"
           "_m = types.ModuleType('edgelab.holdout'); sys.modules['edgelab.holdout'] = _m\n"
           f"exec(compile(_src.decode('utf-8'), {ruta!r}, 'exec'), _m.__dict__)\n")
    txt = pre + armar(EMBEBER, "tools/lote10_som_rep.py correr {ENTRADA}/NQ_M1_nonadj_utc.parquet {SALIDA}", ["RESULTADO_SOM_REP.json"], [],
                      commit=commit)
    errs = validar_script_kernel(txt, require_canonical=True)
    if errs: raise SystemExit("puerta_kernel: " + "; ".join(errs))
    return txt


if __name__ == "__main__":
    if sys.argv[1] == "sesiones":
        S = sesiones_rep_a5(); T = tramos(S)
        if "--write" in sys.argv:
            SESIONES_REP.write_text(json.dumps(dict(bloque="REP", desde=DESDE, hasta=HASTA, dias=len(S), tramos=T), indent=1) + "\n", encoding="utf-8")
        print(len(S), "días REP en", len(T), "tramos")
    elif sys.argv[1] == "correr":
        correr(sys.argv[2], sys.argv[3])
    elif sys.argv[1] == "kernel":
        print(kernel(sys.argv[2]))
