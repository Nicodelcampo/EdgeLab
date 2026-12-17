#!/usr/bin/env python3
"""Arma el script del cuaderno privado de Kaggle de RUPTURA3H-REGIMEN (pre-registro
docs/research/ruptura3h_regimen_20261212/PREREGISTRO.md). Embebe la regla congelada (`ruptura_dia`, `correr_ruptura` de
`tools/rupturas_historia_motor.py`), el lector del régimen (`tools/ruptura3h_regimen_motor.py`) y los días DESC de A5 como tramos.
Sólo USDJPY, sólo DESC; los resultados salen por el registro entre marcadores.

  python tools/kaggle_ruptura3h_regimen_20261212.py > /tmp/ruptura3h_regimen.py
"""
from __future__ import annotations

import ast
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

from kaggle_rupturas_historia_20261212 import PALABRAS_VEDADAS, dias_desc, tramos_desc  # noqa: E402

SEMILLA = 20261213
CORTE_SPREAD = 20160101                 # spread estimado: 1,0 pip antes (2,0 adverso), 0,5 desde (1,0 adverso); comisión 1,2 / 1,95 pip
K_CORTE = 12                            # regla de corte principal; 6 y 24 sólo diagnóstico

CUERPO = r'''
import glob, json, os, time
ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")
N_PLAC = int(os.environ.get("N_PLAC", "2000"))
DESC = set(int(x.strftime("%Y%m%d")) for a, b in DESC_TRAMOS for x in pd.bdate_range(str(a), str(b)))
assert max(DESC) < 20261001
DS = {str(d) for d in DESC}
PIP = 0.01

def leer():
    ps = sorted(glob.glob(ENTRADA + "/**/USDJPY_M1_dukas-M1-.csv", recursive=True))
    partes = []
    for D in pd.read_csv(ps[0], dtype={"Date": str, "Time": str}, usecols=["Date", "Time", "Open", "High", "Low", "Close"], chunksize=2_000_000):
        D = D[D["Date"].isin(DS) & (D["Date"] >= "20030505")]
        if len(D): partes.append(D)
    D = pd.concat(partes, ignore_index=True)
    out = pd.DataFrame(dict(dia=D["Date"].astype(np.int64).to_numpy(),
                            minuto=(D["Time"].str[:2].astype(int) * 60 + D["Time"].str[3:5].astype(int)).to_numpy(),
                            o=D["Open"].to_numpy(float), h=D["High"].to_numpy(float), l=D["Low"].to_numpy(float), c=D["Close"].to_numpy(float)))
    out = out.drop_duplicates(["dia", "minuto"], keep="last").sort_values(["dia", "minuto"]).reset_index(drop=True)
    assert set(int(x) for x in np.unique(out.dia)) <= DESC
    return out

def ops_era(D, adverso):
    a = D[D.dia < CORTE_SPREAD]; b = D[D.dia >= CORTE_SPREAD]
    sa, sb, com = (2.0, 1.0, 1.95) if adverso else (1.0, 0.5, 1.2)
    return pd.concat([correr_ruptura(a, sa * PIP, com * PIP), correr_ruptura(b, sb * PIP, com * PIP)], ignore_index=True)

def emitir(nombre, d):
    print("===H " + nombre + "===\n" + json.dumps(d, default=float) + "\n===FIN===", flush=True)

def resumen_estab(pa, desde):
    ys = {k: v for k, v in pa.items() if int(k) >= desde}
    if not ys: return None
    return dict(anios=len(ys), positivos=sum(1 for v in ys.values() if v["R_mes"] > 0),
                peso_max=max(v["peso"] for v in ys.values()), media_sin_min=min(v["media_mes_sin"] for v in ys.values()))

def principal():
    t0 = time.time(); rng = np.random.default_rng(SEMILLA)
    D = leer(); dias = sorted(int(x) for x in np.unique(D.dia)); meses = sorted(set(d // 100 for d in dias))
    base = ops_era(D, False); adv = ops_era(D, True)
    cierres = D.groupby("dia").c.last()
    del D
    # A) estabilidad por año
    pa = por_anio(base.dia, base.R, meses)
    estab = dict(por_anio=pa, desde_2016=resumen_estab(pa, 2016), desde_2018=resumen_estab(pa, 2018))
    emitir("ESTABILIDAD", estab)
    # B) regla de corte por desempeño propio
    S = serie_mes(base.dia // 100, base.R, meses); Sa = serie_mes(adv.dia // 100, adv.R, meses)
    mes_arr = np.array(meses); eraB = mes_arr >= CORTE_SPREAD // 100
    corte = {}
    for K in (6, K_CORTE, 24):
        on = filtro_propio(S, K); el = np.arange(K, len(S))
        obs, pf = p_filtro(S, on, rng, N_PLAC, K)
        t, pn = t_p(np.where(on, S, 0.0)[el])
        ta, pna = t_p(np.where(on, Sa, 0.0)[el])
        d = dict(K=K, meses_eleg=int(len(el)), meses_on=int(on[el].sum()), R_mes_filtrado=obs, R_mes_sin_filtro=float(S[el].mean()),
                 p_neto=pn, t=t, p_filtro=pf, R_mes_filtrado_adverso=float(np.where(on, Sa, 0.0)[el].mean()), p_neto_adverso=pna,
                 por_era={e: dict(meses=int(m.sum()), on=int(on[m].sum()), R_mes_on=float(S[m & on].mean()) if (m & on).any() else None,
                                  R_mes_off=float(S[m & ~on].mean()) if (m & ~on).any() else None, R_mes_filtrado=float(np.where(on, S, 0.0)[m].mean()))
                          for e, m in (("2003-2015", (~eraB) & (np.arange(len(S)) >= K)), ("2016+", eraB & (np.arange(len(S)) >= K)))},
                 apagados_2016=[int(x) for x in mes_arr[eraB & ~on]],
                 R_op_on=float(base.R[np.isin(base.dia // 100, mes_arr[on])].mean()))
        corte[str(K)] = d; emitir("CORTE_K" + str(K), d)
    # C) estado de mercado
    E = estado_diario(cierres)
    rd = base.groupby("dia").R.sum().reindex(E.index, fill_value=0.0)
    cond = {}
    for nom in ("ef", "vol"):
        pc = E[nom + "_pct"].to_numpy(); alto = np.where(np.isfinite(pc), (pc > 0.5).astype(float), np.nan)
        obs, p = p_estado(rd.to_numpy(), alto, rng, N_PLAC)
        idx = E.index.to_numpy(); d = dict(dif_R_dia=obs, p=p)
        for e, m in (("2003-2015", idx < CORTE_SPREAD), ("2016+", idx >= CORTE_SPREAD)):
            ok = m & np.isfinite(alto); hi = ok & (alto == 1); lo = ok & (alto == 0)
            dh = set(idx[hi]); dl = set(idx[lo])
            d[e] = dict(dias_alto=int(hi.sum()), dias_bajo=int(lo.sum()), dif_R_dia=float(rd.to_numpy()[hi].mean() - rd.to_numpy()[lo].mean()),
                        R_op_alto=float(base.R[base.dia.isin(dh)].mean()), R_op_bajo=float(base.R[base.dia.isin(dl)].mean()))
        cond[nom] = d; emitir("ESTADO_" + nom.upper(), d)
    # Decisión
    c12 = corte[str(K_CORTE)]
    ps = {"R2_CORTE_K12": max(c12["p_neto"], c12["p_filtro"]), "R3_ESTADO_EF": cond["ef"]["p"], "R4_ESTADO_VOL": cond["vol"]["p"]}
    ok = bh(list(ps.values()), 0.10); res = {}
    for (k, p), b in zip(ps.items(), ok):
        if k.startswith("R2"):
            pasa = b and c12["p_neto"] <= 0.05 and c12["p_filtro"] <= 0.05 and c12["R_mes_filtrado_adverso"] > 0
        else:
            d = cond["ef" if k.endswith("EF") else "vol"]
            pasa = b and d["p"] <= 0.05 and d["2003-2015"]["dif_R_dia"] > 0 and d["2016+"]["dif_R_dia"] > 0 and d["2003-2015"]["R_op_alto"] > 0
        res[k] = dict(p=p, bh=bool(b), pasa=bool(pasa))
    print("===RESULTADO===\n" + json.dumps(res) + "\n===FIN===", flush=True)
    print("tiempo", round(time.time() - t0), "s", flush=True)

principal()
'''


def _sin_docstrings(mod) -> str:
    arbol = ast.parse(inspect.getsource(mod))
    for n in ast.walk(arbol):
        if isinstance(n, (ast.FunctionDef, ast.Module)) and n.body and isinstance(n.body[0], ast.Expr) and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    arbol.body = [n for n in arbol.body if not isinstance(n, (ast.Import, ast.ImportFrom))]   # las importaciones van en la cabecera
    return ast.unparse(arbol)


def armar() -> str:
    import rupturas_historia_motor as RH
    import ruptura3h_regimen_motor as RG
    regla = "\n\n".join(inspect.getsource(f) for f in (RH.ruptura_dia, RH.correr_ruptura, RH.bh))
    cab = ("import math\nimport numpy as np\nimport pandas as pd\n"
           f"HORAS_M0 = {RH.HORAS_M0!r}\nL_RANGO = {RH.L_RANGO}\nDURACION = {RH.DURACION}\n")
    regla = ast.unparse(ast.parse(regla))
    partes = ["# EdgeLab RUPTURA3H-REGIMEN (2026-12-12): solo dias DESC de A5. Generado por tools/kaggle_ruptura3h_regimen_20261212.py.",
              cab, regla, _sin_docstrings(RG), f"SEMILLA = {SEMILLA}", f"CORTE_SPREAD = {CORTE_SPREAD}", f"K_CORTE = {K_CORTE}",
              f"DESC_TRAMOS = {tramos_desc()!r}", CUERPO]
    txt = "\n".join(partes)
    import pandas as pd
    ida = sorted(int(x.strftime("%Y%m%d")) for a, b in tramos_desc() for x in pd.bdate_range(str(a), str(b)))
    assert ida == dias_desc(), "los tramos no reproducen la lista de días DESC"
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
