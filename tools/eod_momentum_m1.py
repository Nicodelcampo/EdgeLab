"""EOD_MOM_M1 (2026-12-05): momentum de la última media hora (Gao, Han, Li y Zhou 2018) re-medido sobre M1 largo de NT8 con el motor
calibrado del Mini-Builder intradía (`tools/kaggle_mini_builder/motor_intradia.py`), como bloque transferible al builder.

La medición del 31-oct (`edgelab/research/eod_momentum.py`, campañas EOD-*-R) usó 8 meses de desarrollo (~160 sesiones por índice),
243 celdas y stops de 1–2 rangos de la media hora 15:00–15:30: R en unidades chicas, fricción grande y sin potencia. Acá: 3 reglas
fijas × 4 índices, A5 2008–2025, R = neto / (0,5 × ATR14 diario previo), stop 1 × esa escala, salida al cierre de la vela de las 15:55.

Reglas (decisión al cierre de la vela que abre a las 15:25 = cierre 15:30; entrada a la apertura de la vela de las 15:30):
  R1     signo de r1 = cierre 10:00 − cierre RTH previo (16:00 del día anterior)
  RP     signo de rp = cierre 15:30 − cierre 15:00
  AMBAS  r1 y rp del mismo signo
Comparador de exposición: el mismo lado, todos los días, en la misma franja (descarta deriva de la franja).

  python tools/eod_momentum_m1.py desc      # exploración EF2 en DESC: 12 pruebas, BH q 0,10 → nominadas congeladas en DESC.json
  python tools/eod_momentum_m1.py rep       # confirmación única en REP de las nominadas (una vez por familia)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools"), str(ROOT / "tools/kaggle_mini_builder")]

OUT = ROOT / "docs/research/eod_momentum_m1_20261205"
INST = ("NQ", "ES", "YM", "RTY")
REGLAS = ("R1", "RP", "AMBAS")
SALIDA = "CIERRE_RTH_s1"
V_R1, V_PEN0, V_DEC = 595, 895, 925       # minuto NY de APERTURA de la vela: cierra 10:00, 15:00 y 15:30


def senales(S) -> dict[str, np.ndarray]:
    """{regla: lado por sesión (+1, −1, 0)} y la vela de decisión; todo con datos ≤ cierre de las 15:30."""
    k1, k0, kd = S.vela(V_R1), S.vela(V_PEN0), S.vela(V_DEC)
    ok = (k1 >= 0) & (k0 >= 0) & (kd >= 0) & np.isfinite(S.rth_c_prev)
    c = lambda k: np.where(k >= 0, S.c[np.maximum(k, 0)], np.nan)        # noqa: E731
    r1 = c(k1) - S.rth_c_prev
    rp = c(kd) - c(k0)
    s1, sp = np.sign(np.nan_to_num(r1)), np.sign(np.nan_to_num(rp))
    out = {"R1": np.where(ok, s1, 0), "RP": np.where(ok, sp, 0), "AMBAS": np.where(ok & (s1 == sp), s1, 0)}
    return {k: v.astype(int) for k, v in out.items()}, kd


def r_regla(S, lado: np.ndarray, kd: np.ndarray, fric: float) -> np.ndarray:
    import motor_intradia as M
    r = np.full(len(lado), np.nan)
    for s in (1, -1):
        k = np.where(lado == s, kd, -1)
        x = M.resultado(S, k, s, SALIDA, fric)
        r = np.where(np.isfinite(x), x, r)
    return r


def _t(x):
    x = x[np.isfinite(x)]
    return float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))) if len(x) > 2 else float("nan")


def _p(t):
    from statistics import NormalDist
    return 1 - NormalDist().cdf(t)


def medir(bloque: str, reglas: list[tuple[str, str]] | None = None) -> list[dict]:
    import motor_intradia as M
    from a5_campana import _fric
    filas = []
    for inst in INST:
        b = M.cargar_5m(inst, bloques=("DESC", "REP"))
        S = M.Serie(b.index, b.o, b.h, b.l, b.c, b.v, b.ses, b.blq)
        m = np.array([S.blq[S.ini[i]] == bloque for i in range(len(S.us))])
        fric = float(_fric(inst))
        L, kd = senales(S)
        for g in REGLAS:
            if reglas is not None and (inst, g) not in reglas:
                continue
            r = np.where(m, r_regla(S, L[g], kd, fric), np.nan)
            # exposición: mismo lado todos los días del bloque en la misma franja
            ex = {s: np.where(m, M.resultado(S, np.where(kd >= 0, kd, -1), s, SALIDA, fric), np.nan) for s in (1, -1)}
            comp = np.where(np.isfinite(r), np.array([np.nanmean(ex[int(x)]) if x else np.nan for x in L[g]]), np.nan)
            ok = np.isfinite(r)
            anios = {int(a): float(np.nanmean(r[ok & (S.us // 10000 == a)])) for a in np.unique(S.us[ok] // 10000)}
            t = _t(r)
            filas.append(dict(inst=inst, regla=g, n=int(ok.sum()), R_op=float(np.nanmean(r)), sd=float(np.nanstd(r)), t=t, p=_p(t),
                              largos=int((ok & (L[g] == 1)).sum()), exceso=float(np.nanmean(r - comp)), t_exceso=_t(r - comp),
                              anios_pos=f"{sum(v > 0 for v in anios.values())}/{len(anios)}", por_anio=anios))
            print(inst, g, filas[-1]["n"], round(filas[-1]["R_op"], 4), round(t, 2), flush=True)
    return filas


def bh(ps, q=0.10):
    o = np.argsort(ps); m = len(ps); ok = np.zeros(m, bool); kmax = -1
    for i, j in enumerate(o):
        if ps[j] <= q * (i + 1) / m: kmax = i
    ok[o[:kmax + 1]] = True
    return ok


def desc():
    f = medir("DESC")
    nom = bh(np.array([x["p"] for x in f]))
    for x, n in zip(f, nom):
        x["nominada"] = bool(n and x["n"] >= 30 and x["exceso"] > 0)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "DESC.json").write_text(json.dumps(f, indent=1, ensure_ascii=False))
    return f


def rep():
    d = json.loads((OUT / "DESC.json").read_text())
    nom = [(x["inst"], x["regla"]) for x in d if x["nominada"]]
    if not nom:
        raise SystemExit("sin nominadas en DESC: no se lee REP")
    f = medir("REP", nom)
    from statistics import NormalDist
    # Stouffer de las nominadas (una prueba por familia)
    z = sum(NormalDist().inv_cdf(1 - min(max(x["p"], 1e-12), 1 - 1e-12)) for x in f) / math.sqrt(len(f))
    res = dict(nominadas=nom, filas=f, z_stouffer=z, p_stouffer=1 - NormalDist().cdf(z),
               veredicto="CONFIRMA" if 1 - NormalDist().cdf(z) <= 0.05 else "NO_CONFIRMA")
    (OUT / "REP.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["desc"]:
        desc()
    elif a == ["rep"]:
        print(json.dumps(rep(), indent=1, ensure_ascii=False)[:3000])
    else:
        raise SystemExit(__doc__)
