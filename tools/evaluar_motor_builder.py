#!/usr/bin/env python3
"""Evaluador oficial de MOTOR_BUILDER (EF4): lectura unica en REP (2012-01 -> 2026-09) para EURUSD y USDJPY.

Pre-registro + Adenda #2: docs/research/motor_builder_20261204/PREREGISTRO.md (1 prueba combinada Fisher).
- Lee EXCLUSIVAMENTE dias habiles en bloque `REP` de A5 (2012-01..2026-09); DESC, HOLDOUT A5 y >=2026-10-01 sellados.
- Friccion canonica `edgelab/costos.py`: `6E` para EURUSD, `6J * openPrice^2 / 0.01` para USDJPY (K69).
- Verificacion K58 target-free (EST+07 -> NY = -7h; 0 aperturas en sabado).
"""
from __future__ import annotations

import concurrent.futures
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

from builder_v2_validacion_20261203 import (  # noqa: E402
    DESFASE_H,
    IS_FIN,
    IS_INI,
    RHO,
    dias_habiles,
    nw_t,
)
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from registro_global import exigir_contada  # noqa: E402
from sqx_extraer_mecanismos import parsear_firma_sqx  # noqa: E402

PRE = "docs/research/motor_builder_20261204/PREREGISTRO.md"
BASE = ROOT / "sqx/fabrica/motor_builder"
OUT = ROOT / "docs/research/motor_builder_20261204"
OUT.mkdir(parents=True, exist_ok=True)
SIMBOLOS_ACTIVADOS = ("EURUSD", "USDJPY")


def calendario_rep(ini: str = "2012-01-01", fin: str = "2026-09-29") -> pd.DatetimeIndex:
    """Devuelve exclusivamente dias habiles en bloque `REP` de A5 dentro de [ini, fin]."""
    dv = dias_habiles(ini, fin)
    mask = [a5_bloque(int(d.strftime("%Y%m%d"))) == "REP" for d in dv]
    return dv[mask]


def friccion_pips_por_op(simbolo: str, open_prices: pd.Series | np.ndarray | float) -> np.ndarray:
    """Friccion canónica RT en pips de `simbolo` por operación (`6E` para EURUSD, `6J` recíproca para USDJPY)."""
    px = np.asarray(open_prices, dtype=float)
    if simbolo == "EURUSD":
        f6e_pips = float(costos.friccion_rt_puntos("6E")) / 0.0001
        return np.full_like(px, f6e_pips, dtype=float)
    if simbolo == "USDJPY":
        with costos.estimados_permitidos("MOTOR_BUILDER: friccion canonica 6J convertida a pips USDJPY"):
            f6j_pts = float(costos.friccion_rt_puntos("6J"))
        return f6j_pts * (px ** 2) / 0.01
    raise ValueError(f"Símbolo no soportado en friccion_pips_por_op: {simbolo}")


def contar_aperturas_sabado_ny(open_times: pd.Series, desfase_h: int = DESFASE_H) -> int:
    """Verificacion K58: cuenta aperturas que caen en sabado NY tras restar `desfase_h` horas."""
    ap = pd.to_datetime(open_times, format="%Y.%m.%d %H:%M:%S", errors="coerce") - pd.Timedelta(hours=desfase_h)
    return int((ap.dt.dayofweek == 5).sum())


def fisher_p_2(p1: float, p2: float) -> float:
    """Valor p exacto de Fisher para k=2 pruebas independientes (chi2_4)."""
    p1c = max(min(float(p1), 1.0), 1e-12)
    p2c = max(min(float(p2), 1.0), 1e-12)
    chi2 = -2.0 * (math.log(p1c) + math.log(p2c))
    return float((1.0 + 0.5 * chi2) * math.exp(-0.5 * chi2))


def _sharpe_diario(arr: np.ndarray) -> float:
    if len(arr) < 10:
        return 0.0
    sd = float(np.std(arr, ddof=1))
    if sd <= 1e-12:
        return 0.0
    return float(np.mean(arr) / sd * math.sqrt(252.0))


def _armar_canasta_rep(
    series_is: dict[str, pd.Series],
    series_rep: dict[str, pd.Series],
    dis_is: pd.DatetimeIndex,
    dias_rep: pd.DatetimeIndex,
) -> tuple[dict, pd.Series]:
    if not series_is:
        return {}, pd.Series(0.0, index=dias_rep)
    M = pd.DataFrame({k: s.reindex(dis_is, fill_value=0.0) for k, s in series_is.items()})
    M = M.loc[:, M.std() > 0]
    if M.empty:
        return {}, pd.Series(0.0, index=dias_rep)
    sh_is = M.mean() / M.std() * math.sqrt(252.0)
    corr = M.corr()
    clus: list[list[str]] = []
    for k in sorted(M.columns):
        for c in clus:
            if corr.loc[k, c[0]] > RHO:
                c.append(k)
                break
        else:
            clus.append([k])
    reps = []
    for c in clus:
        orden = sh_is[c].sort_values()
        reps.append(orden.index[(len(orden) - 1) // 2])
    V = pd.DataFrame({k: series_rep[k].reindex(dias_rep, fill_value=0.0) / M[k].std() for k in reps})
    b = V.mean(axis=1)
    mu, t = nw_t(b.to_numpy())
    p = 0.5 * math.erfc(t / math.sqrt(2.0)) if np.isfinite(t) else 1.0
    sd_b = float(b.std(ddof=1))
    sh_rep = float(mu / sd_b * math.sqrt(252.0)) if sd_b > 1e-12 else 0.0
    mens = b.groupby(b.index.to_period("M")).sum()
    anual = b.groupby(b.index.year).sum()
    res = {
        "clusteres": len(clus),
        "n_reps": len(reps),
        "sharpe_rep": round(sh_rep, 3),
        "t_nw": round(float(t), 2) if np.isfinite(t) else 0.0,
        "p_1c": round(float(p), 5),
        "meses_pos": round(float((mens > 0).mean()), 3),
        "por_anio": {str(k): round(float(v), 2) for k, v in anual.items()},
    }
    return res, b


def _procesar_csv_sqx(
    args: tuple[Path, Path, str, pd.DatetimeIndex, pd.DatetimeIndex, set, float],
) -> dict:
    p_csv, sqx_dir, simbolo, dis_is, dias_rep, set_rep, meses_rep = args
    stem = p_csv.stem
    try:
        with p_csv.open("r", encoding="utf-8", errors="ignore") as fh:
            hdr = fh.readline()
        if "openTime" not in hdr or "plPips" not in hdr:
            return {"invalido": str(p_csv.relative_to(ROOT))}
        t = pd.read_csv(p_csv, usecols=["openTime", "openPrice", "plPips"])
    except Exception:
        return {"invalido": str(p_csv.relative_to(ROOT))}

    if len(t):
        ap = pd.to_datetime(t["openTime"], format="%Y.%m.%d %H:%M:%S") - pd.Timedelta(hours=DESFASE_H)
        sabados = int((ap.dt.dayofweek == 5).sum())
        ap_day = ap.dt.normalize()
        fr_op = friccion_pips_por_op(simbolo, t["openPrice"])
        bruto_op = t["plPips"].astype(float)
        neto_op = bruto_op - fr_op

        s_net = neto_op.groupby(ap_day).sum()
        s_br = bruto_op.groupby(ap_day).sum()
        n_ops_rep = int(ap_day.isin(set_rep).sum())
    else:
        sabados = 0
        s_net = pd.Series(dtype=float)
        s_br = pd.Series(dtype=float)
        n_ops_rep = 0

    v_rep_net = s_net.reindex(dias_rep, fill_value=0.0).to_numpy(dtype=float)
    v_rep_br = s_br.reindex(dias_rep, fill_value=0.0).to_numpy(dtype=float)
    sh_n = _sharpe_diario(v_rep_net)
    sh_b = _sharpe_diario(v_rep_br)
    p_sqx = sqx_dir / f"{stem}.sqx"
    firma = parsear_firma_sqx(p_sqx).firma if p_sqx.exists() else "SIN_SQX"

    return {
        "invalido": None,
        "stem": stem,
        "sabados": sabados,
        "sh_n": sh_n,
        "sh_b": sh_b,
        "ops_mes": n_ops_rep / meses_rep,
        "s_is": s_net.reindex(dis_is, fill_value=0.0),
        "s_rep": s_net.reindex(dias_rep, fill_value=0.0),
        "firma": firma,
    }


def evaluar_corrida(
    simbolo: str,
    corrida: str,
    dis_is: pd.DatetimeIndex,
    dias_rep: pd.DatetimeIndex,
) -> dict:
    """Evalua una corrida (200 estrategias) en 2009-2011 (solo clustering) y REP (2012-2026)."""
    sqx_dir = BASE / "sqx" / simbolo / corrida
    tr_dir = BASE / "trades" / simbolo / corrida
    csvs = sorted(tr_dir.glob("*.csv"))
    if not csvs:
        raise RuntimeError(f"Sin CSVs en {tr_dir}")

    set_rep = set(dias_rep)
    meses_rep = max(1.0, len(dias_rep) / 21.0)

    sh_net_list: list[float] = []
    sh_br_list: list[float] = []
    ops_mes_list: list[float] = []
    firmas_rows: list[dict] = []
    series_is: dict[str, pd.Series] = {}
    series_rep: dict[str, pd.Series] = {}
    sabados_tot = 0
    invalidos: list[str] = []

    tareas = [(p_csv, sqx_dir, simbolo, dis_is, dias_rep, set_rep, meses_rep) for p_csv in csvs]
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        items = list(ex.map(_procesar_csv_sqx, tareas))

    for it in items:
        if it["invalido"] is not None:
            invalidos.append(it["invalido"])
            continue
        sabados_tot += it["sabados"]
        sh_net_list.append(it["sh_n"])
        sh_br_list.append(it["sh_b"])
        ops_mes_list.append(it["ops_mes"])
        series_is[it["stem"]] = it["s_is"]
        series_rep[it["stem"]] = it["s_rep"]
        firmas_rows.append(
            {
                "stem": it["stem"],
                "firma": it["firma"],
                "sh_net": it["sh_n"],
                "sh_br": it["sh_b"],
                "ops_mes": it["ops_mes"],
            }
        )

    if sabados_tot > 0:
        raise RuntimeError(f"Falla K58 en {simbolo}/{corrida}: {sabados_tot} aperturas en sabado NY")

    can_res, b_rep = _armar_canasta_rep(series_is, series_rep, dis_is, dias_rep)
    return {
        "corrida": corrida,
        "n_estrategias": len(sh_net_list),
        "csvs_invalidos": invalidos,
        "sabados_ny": sabados_tot,
        "mediana_sh_net": round(float(np.median(sh_net_list)), 4),
        "media_sh_net": round(float(np.mean(sh_net_list)), 4),
        "mediana_sh_bruto": round(float(np.median(sh_br_list)), 4),
        "pct_sh_net_pos": round(float(np.mean(np.asarray(sh_net_list) > 0.0) * 100.0), 1),
        "mediana_ops_mes": round(float(np.median(ops_mes_list)), 2),
        "canasta": can_res,
        "_canasta_serie": b_rep,
        "_firmas_rows": firmas_rows,
    }


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()

    dis_is = dias_habiles(IS_INI, IS_FIN)
    dias_rep = calendario_rep("2012-01-01", "2026-09-29")
    exigir_sin_holdout_no_abierto(dias_rep.strftime("%Y%m%d").astype(int).tolist(), "MOTOR_BUILDER")

    res_sym: dict[str, dict] = {}
    canastas_reales: dict[str, pd.Series] = {}
    series_export = pd.DataFrame(index=dias_rep)
    anatomia: dict[str, list[dict]] = {}

    for sym in SIMBOLOS_ACTIVADOS:
        man = json.loads((BASE / f"manifest_{sym}.json").read_text(encoding="utf-8"))
        corr_nombres = sorted(man["corridas"].keys())
        nulas_nombres = [c for c in corr_nombres if c != "BUILDER_V2_REAL"]
        assert "BUILDER_V2_REAL" in corr_nombres and len(nulas_nombres) >= 19, f"{sym} incompleto"

        real_res = evaluar_corrida(sym, "BUILDER_V2_REAL", dis_is, dias_rep)
        nulas_res = [evaluar_corrida(sym, c, dis_is, dias_rep) for c in nulas_nombres]

        sh_real = real_res["mediana_sh_net"]
        sh_nulas = [r["mediana_sh_net"] for r in nulas_res]
        p_sym = (1.0 + sum(1 for s in sh_nulas if s >= sh_real)) / (1.0 + len(sh_nulas))

        can_sh_real = real_res["canasta"].get("sharpe_rep", 0.0)
        can_sh_nulas = [r["canasta"].get("sharpe_rep", 0.0) for r in nulas_res]
        p_can = (1.0 + sum(1 for s in can_sh_nulas if s >= can_sh_real)) / (1.0 + len(can_sh_nulas))

        canastas_reales[sym] = real_res["_canasta_serie"]
        series_export[f"{sym}_canasta_real_rep"] = real_res["_canasta_serie"]

        # Anatomia diagnostica: firmas en REAL vs NULOS
        c_real_f = Counter(x["firma"] for x in real_res["_firmas_rows"])
        sh_by_f_real: dict[str, list[float]] = defaultdict(list)
        br_by_f_real: dict[str, list[float]] = defaultdict(list)
        for x in real_res["_firmas_rows"]:
            sh_by_f_real[x["firma"]].append(x["sh_net"])
            br_by_f_real[x["firma"]].append(x["sh_br"])
        c_null_f = Counter(x["firma"] for r in nulas_res for x in r["_firmas_rows"])
        n_null_corr = len(nulas_res)
        top_f = []
        for f, n_r in c_real_f.most_common(12):
            esp_nulo = c_null_f[f] / float(n_null_corr)
            lift = (n_r / esp_nulo) if esp_nulo > 0 else 99.9
            top_f.append({
                "firma": f,
                "n_real": n_r,
                "media_nulo": round(esp_nulo, 2),
                "lift": round(lift, 2),
                "med_sh_net": round(float(np.median(sh_by_f_real[f])), 3),
                "med_sh_bruto": round(float(np.median(br_by_f_real[f])), 3),
            })
        anatomia[sym] = top_f

        res_sym[sym] = {
            "n_nulas": len(nulas_res),
            "p_mediana_sharpe": round(p_sym, 5),
            "p_canasta_sharpe": round(p_can, 5),
            "delta_mediana_real_vs_nulo": round(sh_real - float(np.median(sh_nulas)), 4),
            "delta_bruto_real_vs_nulo": round(real_res["mediana_sh_bruto"] - float(np.median([r["mediana_sh_bruto"] for r in nulas_res])), 4),
            "real": {k: v for k, v in real_res.items() if not k.startswith("_")},
            "nulas_resumen": {
                "mediana_sh_net": round(float(np.median(sh_nulas)), 4),
                "rango_sh_net": [round(float(min(sh_nulas)), 4), round(float(max(sh_nulas)), 4)],
                "mediana_sh_bruto": round(float(np.median([r["mediana_sh_bruto"] for r in nulas_res])), 4),
                "mediana_ops_mes": round(float(np.median([r["mediana_ops_mes"] for r in nulas_res])), 2),
                "canasta_mediana_sh": round(float(np.median(can_sh_nulas)), 3),
            },
            "nulas_detalle": [{k: v for k, v in r.items() if not k.startswith("_")} for r in nulas_res],
        }

    p_fisher = fisher_p_2(res_sym["EURUSD"]["p_mediana_sharpe"], res_sym["USDJPY"]["p_mediana_sharpe"])
    p_fisher_can = fisher_p_2(res_sym["EURUSD"]["p_canasta_sharpe"], res_sym["USDJPY"]["p_canasta_sharpe"])
    ambos_pos = all(res_sym[s]["delta_mediana_real_vs_nulo"] > 0 for s in SIMBOLOS_ACTIVADOS)
    veredicto = "CONFIRMA" if p_fisher <= 0.05 else ("NO_CONCLUYENTE" if ambos_pos else "NO_CONFIRMA")

    c_eu = canastas_reales["EURUSD"]
    c_uj = canastas_reales["USDJPY"]
    corr_diaria = round(float(c_eu.corr(c_uj)), 3)
    m_eu = c_eu.groupby(c_eu.index.to_period("M")).sum()
    m_uj = c_uj.groupby(c_uj.index.to_period("M")).sum()
    corr_mensual = round(float(m_eu.corr(m_uj)), 3)
    combo_eu_uj = 0.5 * (c_eu / max(float(c_eu.std(ddof=1)), 1e-9)) + 0.5 * (c_uj / max(float(c_uj.std(ddof=1)), 1e-9))
    sh_combo = round(_sharpe_diario(combo_eu_uj.to_numpy()), 3)
    _, t_combo = nw_t(combo_eu_uj.to_numpy())

    series_export.to_csv(OUT / "SERIES_CANASTAS_REP.csv.gz")

    out_json = {
        "veredicto": veredicto,
        "simbolos_incluidos": list(SIMBOLOS_ACTIVADOS),
        "dias_rep": len(dias_rep),
        "p_fisher_primario": round(p_fisher, 5),
        "p_fisher_canasta_desc": round(p_fisher_can, 5),
        "corr_canastas_diaria_rep": corr_diaria,
        "corr_canastas_mensual_rep": corr_mensual,
        "combo_canastas_50_50_sh_rep": sh_combo,
        "combo_canastas_50_50_t_nw": round(float(t_combo), 2),
        "simbolos": res_sym,
        "anatomia_top_firmas": anatomia,
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(out_json, indent=2, ensure_ascii=False, default=float), encoding="utf-8")

    md = [
        "# MOTOR_BUILDER: Lectura Única `REP` (`2012-01 → 2026-09`, `EURUSD` + `USDJPY`, resultado 2026-12-06)",
        "",
        f"Estado: RESULTADO — EF4 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` prueba combinada de Fisher, veredicto **`{veredicto}`**). **`HOLDOUT A5` (`18m`), `DESC` y `>= 2026-10-01` sellados (`0` aperturas en sábado NY K58).**",
        "",
        f"- Días hábiles `REP` evaluados: `{len(dias_rep)}` (`8.400` estrategias `.sqx` + CSVs en `{time.time() - t0:.1f}s`).",
        f"- **Prueba única primaria (Fisher sobre medianas Sharpe neto):** `p_EURUSD = {res_sym['EURUSD']['p_mediana_sharpe']}`, `p_USDJPY = {res_sym['USDJPY']['p_mediana_sharpe']}` → **`p_Fisher = {round(p_fisher, 5)}`**.",
        f"- **Descriptivo Canastas Clúster (`09–11`) + Diversificación:** `p_Fisher_canasta = {round(p_fisher_can, 5)}` | `corr_diaria(EURUSD, USDJPY) = {corr_diaria}` | `corr_mensual = {corr_mensual}` | **`50/50 EURUSD+USDJPY` `REP` Sharpe `{sh_combo}` (`t_nw = {round(float(t_combo), 2)}`)**.",
        "",
        "## 1. Prueba Primaria por Símbolo (`200` estrategias por corrida, `20` nulas por símbolo)",
        "",
        "| Símbolo | Real Med Sh Neto | Nulas Med [rango] Neto | Δ Real−Nulo Neto | `p` símbolo | Real Med Bruto | Nulas Med Bruto | Real Ops/mes | `% Real > 0` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for s in SIMBOLOS_ACTIVADOS:
        rs = res_sym[s]
        rl = rs["real"]
        nl = rs["nulas_resumen"]
        md.append(
            f"| **`{s}`** | **`{rl['mediana_sh_net']}`** | `{nl['mediana_sh_net']}` `[{nl['rango_sh_net'][0]}..{nl['rango_sh_net'][1]}]` | "
            f"`{rs['delta_mediana_real_vs_nulo']:+.4f}` | **`{rs['p_mediana_sharpe']}`** | `{rl['mediana_sh_bruto']}` | "
            f"`{nl['mediana_sh_bruto']}` | `{rl['mediana_ops_mes']}` | `{rl['pct_sh_net_pos']}%` |"
        )

    md.extend([
        "",
        "## 2. Descriptivo: Canasta de Clústeres (`2009–2011`) en `REP` (`2012–2026`)",
        "",
        "| Símbolo | Clústeres Real | Canasta Real `REP` Sh (`t_nw`) | Canastas Nulas Med Sh | `p` Canasta |",
        "| :--- | :---: | :---: | :---: | :---: |",
    ])
    for s in SIMBOLOS_ACTIVADOS:
        rs = res_sym[s]
        cr = rs["real"]["canasta"]
        md.append(
            f"| **`{s}`** | `{cr.get('clusteres', 0)}` | **`{cr.get('sharpe_rep', 0.0)}` (`{cr.get('t_nw', 0.0)}`)** | "
            f"`{rs['nulas_resumen']['canasta_mediana_sh']}` | `{rs['p_canasta_sharpe']}` |"
        )

    md.extend(["", "## 3. Anatomía Diagnóstica de Firmas `.sqx` (Top 8 más frecuentes en `REAL` vs `NULOS`)"])
    for s in SIMBOLOS_ACTIVADOS:
        md.extend([
            "",
            f"### `{s}`",
            "| Firma estructural | `N Real` | `Media Nulos` | `Lift` | `Med Sh Neto REP` | `Med Sh Bruto REP` |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ])
        for row in anatomia[s][:8]:
            md.append(
                f"| `{row['firma']}` | `{row['n_real']}` | `{row['media_nulo']}` | `{row['lift']}x` | `{row['med_sh_net']}` | `{row['med_sh_bruto']}` |"
            )

    md.extend([
        "",
        "Diagnóstico de mecanismo: motor congelado `BUILDER_V2` (`IS 2003–2008`, `OOS 2009–2011`), `0` ajuste posterior.",
        f"Episodios anuales canastas reales (`REP` puntos estandarizados): EURUSD={res_sym['EURUSD']['real']['canasta'].get('por_anio', {})}; USDJPY={res_sym['USDJPY']['real']['canasta'].get('por_anio', {})}.",
        "",
        f"**Aporte al referente:** lectura única y limpia de `8.400` estrategias del Builder SQX (`EURUSD` + `USDJPY`) en `REP` (`2012–2026`) contra `20` nulas sintéticas por símbolo (`veredicto={veredicto}`, `p_Fisher={round(p_fisher, 5)}`).",
    ])
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"Listo MOTOR_BUILDER [{veredicto}] en {time.time() - t0:.1f}s -> p_Fisher={round(p_fisher, 5)} (EURUSD p={res_sym['EURUSD']['p_mediana_sharpe']}, USDJPY p={res_sym['USDJPY']['p_mediana_sharpe']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
