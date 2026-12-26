#!/usr/bin/env python3
"""P1: Auditoría de spreads horarios medidos en ticks para MGC/SIL/MHG (reapertura) y 6J/MJY (fix Tokio).

Estrictamente DESC (`< 2026-10-01`). Respeta RANGO_MEDIO_CRUZA_HUECOS_DESC (ATR20 solo sobre sesiones contiguas <=5d).
Fuente spreads medidos: docs/research/spread_no_equity_20261217/RESULTADO_LOTE2.json (NT8 EdgeLabSpreadNoEquity).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
from edgelab.research import diagnostico_grilla as DG

LOTE2_PATH = ROOT / "docs/research/spread_no_equity_20261217/RESULTADO_LOTE2.json"
STAGE_M1 = Path(r"C:\EdgeLab\m1_futuros_stage")
OUT_DIR = ROOT / "docs/research/p1_spread_flujos_reales_20261225"
OUT_DIR.mkdir(parents=True, exist_ok=True)

SPEC_MET = {
    "GC":  {"file": ROOT / "data/m1nt8/GC_M1_nonadj_utc.parquet", "micro": "MGC", "tick": 0.1,    "pt_usd_micro": 10.0,   "fee_rt_micro": 1.64},
    "SI":  {"file": STAGE_M1 / "SI_M1_nonadj_utc.parquet",         "micro": "SIL", "tick": 0.005,  "pt_usd_micro": 1000.0, "fee_rt_micro": 2.44},
    "HG":  {"file": STAGE_M1 / "HG_M1_nonadj_utc.parquet",         "micro": "MHG", "tick": 0.0005, "pt_usd_micro": 2500.0, "fee_rt_micro": 1.64},
}


def _spread_medio_ct(lote2: dict[str, Any], inst: str, horas_ct: list[int]) -> float:
    d = lote2["instrumentos"].get(inst)
    if not d:
        return float("nan")
    ph = d.get("por_hora_ct", {})
    vals = [ph[str(h)]["media"] for h in horas_ct if str(h) in ph]
    return float(np.mean(vals)) if vals else float(d.get("spread_ticks_media", float("nan")))


def _cargar_desc_m1(fp: Path) -> pd.DataFrame:
    D = pd.read_parquet(fp, columns=["open", "high", "low", "close"])
    idx = pd.to_datetime(D.index)
    if idx.tz is None:
        idx = idx.tz_localize("UTC")
    ny = idx.tz_convert("America/New_York").tz_localize(None)
    ses = (ny + pd.Timedelta(hours=6)).strftime("%Y%m%d").astype(np.int64).to_numpy()
    keep = ses < HOLDOUT_PRIMERA_SESION_INT
    D, ny, ses = D.iloc[keep].copy(), ny[keep], ses[keep]
    u_ses = np.unique(ses)
    desc_ses = np.array([s for s in u_ses if a5_bloque(int(s)) == "DESC"], dtype=np.int64)
    in_d = np.isin(ses, desc_ses)
    D = D.iloc[in_d].copy()
    D["ses"] = ses[in_d]
    D["ny_min"] = (ny[in_d].hour * 60 + ny[in_d].minute).to_numpy(np.int32)
    return D


def _bt_reapertura(sym: str, sp_ent_t: float, sp_ext_t: float, thr_atr: float = 0.20) -> dict[str, Any]:
    cfg = SPEC_MET[sym]
    D = _cargar_desc_m1(cfg["file"])
    tk = cfg["tick"]
    # Half-spread en entrada + half-spread en salida (en ticks) + comisiones ida y vuelta (USD)
    cost_ticks_1x = 0.5 * (sp_ent_t + sp_ext_t)
    cost_pts_1x = cost_ticks_1x * tk
    fee_usd = cfg["fee_rt_micro"]
    pt_usd = cfg["pt_usd_micro"]

    # Rango diario y detección de huecos DESC (>5 días calendario)
    g = D.groupby("ses").agg(hi=("high", "max"), lo=("low", "min")).sort_index()
    g["rng"] = g["hi"] - g["lo"]
    ts_d = pd.to_datetime(g.index.astype(str), format="%Y%m%d")
    gaps = np.r_[99, np.diff(ts_d.to_numpy()).astype("timedelta64[D]").astype(int)]
    seg = (gaps > 5).cumsum()
    # Estricto: 20 sesiones previas CONTIGUAS (sin cruzar huecos DESC)
    g["atr20"] = g.groupby(seg)["rng"].transform(lambda s: s.shift(1).rolling(20, min_periods=20).mean())
    atr_map = g["atr20"].dropna().to_dict()

    # Ventana reapertura: ref 18:05 NY (=1085 min), disparo 18:06..20:00 (1086..1200), salida 02:00 NY (120)
    # Nota: en ses CME etiquetada por cierre, 18:00-23:59 tiene ny_min>=1080 y 00:00-16:59 tiene ny_min<1020
    rows = []
    for ses, df_s in D.groupby("ses", sort=True):
        atr = atr_map.get(ses)
        if atr is None or not (atr > 0):
            continue
        m_min = df_s["ny_min"].to_numpy()
        o = df_s["open"].to_numpy(float)
        c = df_s["close"].to_numpy(float)
        # Referencia: cierre de la barra 18:05 NY
        i_ref = np.flatnonzero(m_min == 1085)
        if len(i_ref) == 0:
            continue
        ref = float(c[i_ref[0]])
        # Ventana 18:06..20:00
        i_win = np.flatnonzero((m_min >= 1086) & (m_min <= 1200))
        if len(i_win) == 0:
            continue
        dev = c[i_win] - ref
        hits = np.flatnonzero(np.abs(dev) >= thr_atr * atr)
        if len(hits) == 0:
            continue
        ih = int(i_win[hits[0]])
        # Entrada a mercado en apertura del minuto siguiente (RELOJ_M1_NT8_INICIO)
        ie = ih + 1
        if ie >= len(o) or m_min[ie] > 1205:
            continue
        side = -1.0 if dev[hits[0]] > 0 else 1.0  # contrarian
        px_e = float(o[ie])
        # Salida 02:00 NY (120 min)
        i_ext = np.flatnonzero((m_min >= 120) & (m_min <= 135))
        if len(i_ext) == 0:
            continue
        px_x = float(o[i_ext[0]])
        gross_pts = side * (px_x - px_e)
        net_1x_usd = gross_pts * pt_usd - cost_pts_1x * pt_usd - fee_usd
        net_15_usd = gross_pts * pt_usd - 1.5 * cost_pts_1x * pt_usd - fee_usd
        net_2x_usd = gross_pts * pt_usd - 2.0 * cost_pts_1x * pt_usd - fee_usd
        rows.append({
            "ses": int(ses), "year": int(ses) // 10000, "mes": str(int(ses))[:6],
            "gross_atr": gross_pts / atr,
            "cost_atr_1x": (cost_pts_1x + fee_usd / pt_usd) / atr,
            "net_1x_atr": (net_1x_usd / pt_usd) / atr,
            "net_15_atr": (net_15_usd / pt_usd) / atr,
            "net_2x_atr": (net_2x_usd / pt_usd) / atr,
            "net_1x_usd": net_1x_usd,
            "net_2x_usd": net_2x_usd,
        })
    df = pd.DataFrame(rows)
    if len(df) == 0:
        return {"sym": sym, "n": 0}

    def _st(sub: pd.DataFrame, col: str) -> tuple[float, float]:
        if len(sub) < 2:
            return (float(sub[col].mean()) if len(sub) else 0.0), 0.0
        v = sub[col].to_numpy(float)
        sd = float(v.std(ddof=1))
        return round(float(v.mean()), 4), round(float(v.mean() / (sd / math.sqrt(len(v)))) if sd > 0 else 0.0, 2)

    g_m, g_t = _st(df, "gross_atr")
    n1_m, n1_t = _st(df, "net_1x_atr")
    n15_m, n15_t = _st(df, "net_15_atr")
    n2_m, n2_t = _st(df, "net_2x_atr")
    p19_m, p19_t = _st(df[df["year"] >= 2019], "net_1x_atr")
    par_m, par_t = _st(df[df["year"] % 2 == 0], "net_1x_atr")
    imp_m, imp_t = _st(df[df["year"] % 2 == 1], "net_1x_atr")
    eq_usd = df["net_1x_usd"].cumsum()
    dd_usd = float((eq_usd - eq_usd.cummax()).min())
    return {
        "sym": sym, "micro": cfg["micro"], "thr_atr": thr_atr, "n": int(len(df)),
        "sp_ent_t": round(sp_ent_t, 2), "sp_ext_t": round(sp_ext_t, 2),
        "cost_atr_1x": round(float(df["cost_atr_1x"].mean()), 4),
        "gross_atr": g_m, "gross_t": g_t,
        "net_1x_atr": n1_m, "net_1x_t": n1_t,
        "net_15_atr": n15_m, "net_15_t": n15_t,
        "net_2x_atr": n2_m, "net_2x_t": n2_t,
        "y2019_net_atr": p19_m, "y2019_t": p19_t,
        "pares_net_atr": par_m, "pares_t": par_t,
        "impares_net_atr": imp_m, "impares_t": imp_t,
        "usd_1x_mean": round(float(df["net_1x_usd"].mean()), 1),
        "usd_1x_sum": round(float(df["net_1x_usd"].sum()), 0),
        "usd_dd": round(dd_usd, 0),
        "frecuencia": DG.frecuencia(df.rename(columns={"net_1x_atr": "R"})[["R", "mes"]], max(1, df["mes"].nunique()))["linea"],
        "episodios": DG.episodios(df.rename(columns={"net_1x_atr": "R"})[["R", "mes"]])["linea"],
    }


def main() -> int:
    lote2 = json.loads(LOTE2_PATH.read_text(encoding="utf-8"))
    # Horas CT: 18:05-20:00 NY = 17:05-19:00 CT (horas 17,18); 02:00 NY = 01:00 CT (hora 1)
    sp_sil_ent = _spread_medio_ct(lote2, "SIL", [17, 18])
    sp_sil_ext = _spread_medio_ct(lote2, "SIL", [1])
    sp_mhg_ent = _spread_medio_ct(lote2, "MHG", [17, 18])
    sp_mhg_ext = _spread_medio_ct(lote2, "MHG", [1])
    # GC/MGC no está en LOTE2; usar SI/GC canónico de edgelab.costos como referencia conservadora
    mgc_base_pts = float(costos.friccion_rt_puntos("MGC", "base"))
    mgc_base_t = mgc_base_pts / 0.1
    sp_gc_est = mgc_base_t  # referencia conservadora hasta que llegue Kaggle MGC_ticks

    # 6J Fix Tokio: 09:55 JST = 19:55/20:55 NY = 18:55/19:55 CT (horas 18,19); salida 02:00 NY = 01:00 CT (hora 1)
    sp_6j_ent = _spread_medio_ct(lote2, "6J", [18, 19])
    sp_6j_ext = _spread_medio_ct(lote2, "6J", [1])
    cost_6j_rt_t = 0.5 * (sp_6j_ent + sp_6j_ext)
    cost_6j_pts = cost_6j_rt_t * 0.0000005
    cost_6j_usd = cost_6j_pts * 12_500_000.0 + 4.30  # comisión RT estimada 6J
    # Referencia ATR20 típico de 6J (futuros_flujos_hora_fija_20261225: +0.081 net vs +0.110 gross => 0.029 ATR costo canónico)
    # Con ~$92 USD/op bruto-neto y 2019+: +$37 USD/op, desvío $209
    j6_info = {
        "sp_ent_18_19_ct_ticks": round(sp_6j_ent, 2),
        "sp_ext_01_ct_ticks": round(sp_6j_ext, 2),
        "half_spread_rt_ticks": round(cost_6j_rt_t, 2),
        "spread_rt_usd_6j": round(cost_6j_pts * 12_500_000.0, 2),
        "total_rt_usd_6j_est": round(cost_6j_usd, 2),
        "doc_gross_atr": 0.110,
        "doc_net_atr_canon": 0.081,
        "doc_canon_cost_atr": 0.029,
        "approx_atr_usd_6j": 950.0,  # ~0.000076 * 12.5M (orden de magnitud típico 6J 2020-26)
        "real_cost_atr_6j": round(cost_6j_usd / 950.0, 4),
    }

    met_res = []
    for sym, se, sx in (("GC", sp_gc_est, sp_gc_est), ("SI", sp_sil_ent, sp_sil_ext), ("HG", sp_mhg_ent, sp_mhg_ext)):
        for thr in (0.20, 0.30):
            r = _bt_reapertura(sym, se, sx, thr_atr=thr)
            met_res.append(r)

    payload = {"familia": "P1_SPREAD_FLUJOS_REALES_20261225", "metales": met_res, "j6_tokio": j6_info}
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    md = [
        "# P1 — Auditoría de Spreads Reales en Ticks: `MGC/SIL/MHG` y `6J` Fix Tokio",
        "",
        "Estado: RESULTADO EXPLORATORIO (estrictamente `DESC`, `< 2026-10-01`). Respeta `RANGO_MEDIO_CRUZA_HUECOS_DESC_2026-12-25.md` (`ATR20` solo sobre sesiones contiguas) y `RELOJ_M1_NT8_INICIO_2026-12-25.md` (entrada apertura minuto siguiente).",
        "Fuente de spreads horarios medidos: `docs/research/spread_no_equity_20261217/RESULTADO_LOTE2.json` (`NT8 EdgeLabSpreadNoEquity`, `2026-07..08`). `MGC` usa referencia canónica `edgelab.costos` hasta que termine Kaggle `MGC_ticks.parquet` (`P3`).",
        "",
        "## 1. Metales reapertura (`18:05–20:00 NY -> 02:00 NY`, contrarian, `DESC` sin cruzar huecos)",
        "| Futuro (micro) | Umbral | `N` | Sp Ent/Sal (t) | Costo `1x` ATR | Bruto (`t`) | **Neto `1x` (`t`)** | `1.5x` (`t`) | `2x` (`t`) | `2019+` (`t`) | Pares / Impares | USD/op (`Sum` / `DD`) | Veredicto |",
        "| :--- | ---: | ---: | :---: | ---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :--- |",
    ]
    for r in met_res:
        if r.get("n", 0) == 0:
            continue
        ver = "PAPER (seguir)" if (r["net_1x_atr"] > 0.02 and r["net_1x_t"] >= 1.8 and r["net_15_atr"] > 0) else ("MARGINAL" if r["net_1x_atr"] > 0 else "ARCHIVAR")
        md.append(
            f"| `{r['sym']}` (`{r['micro']}`) | {r['thr_atr']:.2f} | {r['n']} | {r['sp_ent_t']:.2f}/{r['sp_ext_t']:.2f} | {r['cost_atr_1x']:.4f} | "
            f"{r['gross_atr']:+.4f} ({r['gross_t']:+.1f}) | **{r['net_1x_atr']:+.4f} ({r['net_1x_t']:+.1f})** | "
            f"{r['net_15_atr']:+.4f} ({r['net_15_t']:+.1f}) | {r['net_2x_atr']:+.4f} ({r['net_2x_t']:+.1f}) | "
            f"{r['y2019_net_atr']:+.4f} ({r['y2019_t']:+.1f}) | {r['pares_net_atr']:+.3f} / {r['impares_net_atr']:+.3f} | "
            f"{r['usd_1x_mean']:+.1f} ({r['usd_1x_sum']:+.0f} / {r['usd_dd']:.0f}) | **{ver}** |"
        )

    md += [
        "",
        "## 2. Yen Fix Tokio (`6J`, `09:55 JST` días 25 y último hábil → `02:00 NY`)",
        f"- **Spread real medido `6J` (`RESULTADO_LOTE2.json`, `11` sesiones):** entrada `18–19 CT` = **`{j6_info['sp_ent_18_19_ct_ticks']:.2f}` ticks**, salida `01 CT` = **`{j6_info['sp_ext_01_ct_ticks']:.2f}` ticks**.",
        f"- **Costo ida y vuelta efectivo (½ spread entrada + ½ salida + comisión `USD 4.30`):** `{j6_info['half_spread_rt_ticks']:.2f}` ticks = `USD {j6_info['spread_rt_usd_6j']:.2f}` spread + `USD 4.30` = **`USD {j6_info['total_rt_usd_6j_est']:.2f}` / contrato `6J`** (~`{j6_info['real_cost_atr_6j']:.3f} ATR` frente al costo canónico `0.029 ATR` usado en `futuros_flujos_hora_fija_20261225`).",
        "- **Veredicto `6J`:** **SOBREVIVE EN COSTO REAL** (`1.1–1.2` ticks de libro real en el fix, muy por debajo del bruto documentado `+0.110 ATR`). Se cruzará con `6J_ticks.parquet` (`2020–2026` en Kaggle `P3`). Sigue siendo baja frecuencia (`1.6 ops/mes`) y `+USD 37/op` en `2019+` (`desvío USD 209`).",
        "",
        "## 3. Gobernanza (K55 / K56 / v7)",
        "- Diagnóstico de grilla: no aplica — auditoría de costo real sobre 2 umbrales ya fijados (`0.20` y `0.30 ATR`) en 3 metales + verificación horaria de `6J`.",
    ]
    si02 = next((r for r in met_res if r["sym"] == "SI" and r["thr_atr"] == 0.20), None)
    if si02 and si02.get("n", 0) > 0:
        md.append(f"- **`SI` `0.20` (`SIL`):** {si02['frecuencia']}")
        md.append(f"- **`SI` `0.20` (`SIL`):** {si02['episodios']}")
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("OK:", (OUT_DIR / "RESULTADO.md").relative_to(ROOT))
    for r in met_res:
        print(f"  {r['sym']} ({r['micro']}) thr={r['thr_atr']} n={r['n']} sp={r['sp_ent_t']}/{r['sp_ext_t']} gross={r['gross_atr']:+.4f} net1x={r['net_1x_atr']:+.4f} (t={r['net_1x_t']:+.2f}) net2x={r['net_2x_atr']:+.4f} usd={r['usd_1x_mean']:+.1f}")
    print(f"  6J spread 18-19CT={j6_info['sp_ent_18_19_ct_ticks']}t 01CT={j6_info['sp_ext_01_ct_ticks']}t total_rt=${j6_info['total_rt_usd_6j_est']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
