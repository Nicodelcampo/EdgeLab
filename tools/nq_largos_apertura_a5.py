"""NQ_LARGOS_APERTURA (EF5, 2026-12-05): lectura única de los meses HOLDOUT de A5 desde 2020-01 hasta 2026-09-30 de SOM_L + FRANKLIN_L
en NQ (salida CIERRE_RTH_s1, sin filtro), con la compuerta K27 levantada por escrito por Nico. Pre-registro:
docs/research/nq_largos_apertura_a5_20261205/PREREGISTRO.md.

  python tools/nq_largos_apertura_a5.py leer   # registra la apertura en HOLDOUT_VENTANAS.jsonl ANTES de leer, y escribe RESULTADO.json
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(ROOT / "tools/kaggle_mini_builder")]

from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research.holdout_ventanas import aperturas_vigentes, plan_potencia, registrar_apertura  # noqa: E402

OUT = ROOT / "docs/research/nq_largos_apertura_a5_20261205"
FAMILIA = "NQ_LARGOS_APERTURA"
CID = "NQ_LARGOS_APERTURA::holdout_A5_2020_a_20260930"
DESDE_LECTURA, HASTA_LECTURA = 20200101, 20260930
REGLAS = ("SOM_L", "FRANKLIN_L")
SALIDA = "CIERRE_RTH_s1"
EFECTO, SD_OP, N_PLAN = 0.112, 0.924, 342          # desarrollo DESC/REP 2020+ (PREREGISTRO §7), declarados antes de leer
AUTORIZACION_K27 = "Nico, 2026-12-05, chat de la sesión de Claude Code: «Dale levanta k27» (compuerta K27 levantada para esta apertura)"


def _t_unilateral(x: np.ndarray) -> tuple[float, float]:
    x = x[np.isfinite(x)]
    t = float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x))))
    from statistics import NormalDist
    return t, 1 - NormalDist().cdf(t)


def leer() -> dict:
    import motor_intradia as M
    from a5_campana import _fric
    plan = plan_potencia("fijo", EFECTO, SD_OP, n=N_PLAN, fuente_efecto="DESC/REP 2020+ (PREREGISTRO §7), supuesto optimista")
    levantados = plan.pop("problemas")
    plan.update(problemas=[], problemas_levantados_por_humano=levantados, autorizacion=AUTORIZACION_K27, hasta=HASTA_LECTURA)
    registrar_apertura(FAMILIA, CID, desde=DESDE_LECTURA, n_fijo=N_PLAN, plan=plan)        # ANTES de leer
    assert aperturas_vigentes(FAMILIA)
    b = M.cargar_5m("NQ", bloques=("DESC", "REP", "EMBARGO", "HOLDOUT"), hasta="2026-09-30")
    S = M.Serie(b.index, b.o, b.h, b.l, b.c, b.v, b.ses, b.blq)
    blq_ses = np.array([S.blq[S.ini[i]] for i in range(len(S.us))])
    lect = (blq_ses == "HOLDOUT") & (S.us >= DESDE_LECTURA) & (S.us <= HASTA_LECTURA)
    exigir_sin_holdout_no_abierto(S.us[lect], FAMILIA)
    fric = float(_fric("NQ"))
    G = M.gatillos(S)
    por_regla, diaria, comp = {}, np.zeros(len(S.us)), {}
    tiene = np.zeros(len(S.us), bool)
    filas = []
    for g in REGLAS:
        r = np.where(lect, M.resultado(S, G[g], 1, SALIDA, fric), np.nan)
        ok = np.isfinite(r)
        por_regla[g] = dict(n=int(ok.sum()), R_op=float(np.nanmean(r)), t=_t_unilateral(r)[0])
        diaria += np.where(ok, r, 0.0); tiene |= ok
        filas += [(int(S.us[i]), g, float(r[i])) for i in np.flatnonzero(ok)]
        c = M.comparador(S, f"SIN_FILTRO|{g}|{SALIDA}", fric, lect)
        d = r - c
        comp[g] = dict(R_comparador=float(np.nanmean(c)), exceso=float(np.nanmean(d)), t_exceso=_t_unilateral(d)[0])
    R = np.array([f[2] for f in filas])
    t_dia, p_dia = _t_unilateral(diaria[tiene])
    ses_dia = diaria[tiene]
    ci = (float(R.mean() - 1.645 * ses_dia.std(ddof=1) * math.sqrt(tiene.sum()) / len(R)),
          float(R.mean() + 1.645 * ses_dia.std(ddof=1) * math.sqrt(tiene.sum()) / len(R)))
    veredicto = "CONFIRMA" if ci[0] > 0 else ("EN_CONTRA" if ci[1] < 0 else "NO_CONCLUYENTE")
    anio = {}
    for a in sorted({f[0] // 10000 for f in filas}):
        x = np.array([f[2] for f in filas if f[0] // 10000 == a]); anio[a] = dict(ops=len(x), R_op=float(x.mean()))
    meses = {}
    for f in filas:
        meses.setdefault(f[0] // 100, []).append(f[2])
    so = {g: {f[0] for f in filas if f[1] == g} for g in REGLAS}
    res = dict(familia=FAMILIA, cid=CID, autorizacion=AUTORIZACION_K27, friccion_pts=fric, salida=SALIDA,
               sesiones_leidas=int(lect.sum()), meses_leidos=sorted({int(s) // 100 for s in S.us[lect]}),
               n_ops=len(R), R_op=float(R.mean()), sd_op=float(R.std(ddof=1)), ic90_por_dia=ci, t_diario=t_dia, p_unilateral=p_dia,
               veredicto=veredicto, por_regla=por_regla, comparador_exposicion=comp, episodios_por_anio=anio,
               meses_positivos=f"{sum(np.sum(v) > 0 for v in meses.values())}/{len(meses)}",
               dias_con_las_dos=len(so["SOM_L"] & so["FRANKLIN_L"]), plan=plan)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    if sys.argv[1:] != ["leer"]:
        raise SystemExit(__doc__)
    print(json.dumps(leer(), indent=1, ensure_ascii=False))
