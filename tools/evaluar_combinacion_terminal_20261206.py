#!/usr/bin/env python3
"""Evaluacion unica en TERMINAL (2026-10-01 -> 2026-11-23) de 70% Carril2_Sell15 + 30% INTRADIA8.

Pre-registro: docs/research/combinacion_terminal_20261206/PREREGISTRO.md
Apertura registrada en docs/research/HOLDOUT_VENTANAS.jsonl bajo autorizacion explicita de Nico (2026-12-06).
No optimiza ni selecciona nada sobre TERMINAL: usa exclusivamente pesos y desvios congelados en DESC+REP <= 2026-09-30.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

import carril2 as C2  # noqa: E402
import nt8_cartera_paridad as PAR  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque, sesion_excluida  # noqa: E402
from edgelab.research import sqx_catalogo as Q  # noqa: E402
from edgelab.research.embudo_runners import friccion  # noqa: E402
from edgelab.research.fuentes_ticks import TICK_FUTURO, bloques_nq_sellado  # noqa: E402
from m1_largo import cargar as cargar_m1  # noqa: E402
from registro_global import exigir_contada  # noqa: E402

PRE = "docs/research/combinacion_terminal_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/combinacion_terminal_20261206"
SELLADO = Path(r"C:\EdgeLab\sellado")
ARTIFACT_IMG = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\curva_terminal_20261001_20261123.png")
INTRA8 = ["T_NQ", "R_NQ", "Z_NQ", "V_NQ", "RQ5_NQ", "FR_NQ", "RQ5_ES", "ES5N_ES"]
CORTO = {
    "T_stop100_BE15R_calFalse": "T",
    "R_osc30_end660_ATR50": "R",
    "Z_b15_e20_eff40_ATR50": "Z",
    "V_nm25_noCap_mae30": "V",
    "RQ5": "RQ5",
    "FRANKLIN": "FR",
    "ES5N": "ES5N",
}
MICRO = {"NQ": "MNQ", "ES": "MES"}


def _fetch_yahoo_daily(sym: str, desde: str = "2026-09-01", hasta_excl: str = "2026-11-24") -> pd.Series:
    p1 = int(pd.Timestamp(desde).timestamp())
    p2 = int(pd.Timestamp(hasta_excl).timestamp())
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(sym)}?period1={p1}&period2={p2}&interval=1d"
    raw = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
    j = json.loads(raw)["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    off = int(j["meta"].get("gmtoffset", 0))
    idx = (pd.to_datetime(j["timestamp"], unit="s") + pd.Timedelta(seconds=off)).normalize()
    s = pd.Series(q["close"], index=idx, dtype=float).dropna()
    s = s[~s.index.duplicated(keep="last")]
    return s.loc[s.index < pd.Timestamp(hasta_excl)]


def _cboe_hasta_20261123() -> pd.DataFrame:
    V = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")[["vix_close", "vxn_close", "vix9d_close"]].copy()
    V.index = pd.to_datetime(V.index).tz_localize(None).normalize()
    V = V.loc[V.index <= pd.Timestamp("2026-11-23")]
    if V.index.max() < pd.Timestamp("2026-11-23"):
        extra = {}
        for col, sym in (("vix_close", "^VIX"), ("vxn_close", "^VXN"), ("vix9d_close", "^VIX9D")):
            try:
                extra[col] = _fetch_yahoo_daily(sym)
            except Exception:
                extra[col] = pd.Series(dtype=float)
        ext_df = pd.DataFrame(extra)
        ext_df = ext_df.loc[ext_df.index > V.index.max()]
        if len(ext_df):
            V = pd.concat([V, ext_df]).sort_index().ffill()
    return V


def _cargar_m1_continuo(inst: str) -> pd.DataFrame:
    """Une M1NT8 (< 2026-09-30 22:00 UTC) + ticks de C:\\EdgeLab\\sellado (2026-10-01..2026-11-23)."""
    d_pre = cargar_m1(inst, str(ROOT / "data/m1nt8"))
    d_pre = d_pre.loc[d_pre.index < pd.Timestamp("2026-09-30 22:00:00")].copy()

    rutas = sorted(SELLADO.glob(f"{inst}_*_ticks.parquet"))
    tk = TICK_FUTURO[inst]
    partes = []
    for blk in bloques_nq_sellado(20261001, 20261123, rutas, acta=str(ROOT / PRE), tick=tk):
        if not len(blk):
            continue
        m_ns = (blk["ts_ns"].to_numpy(np.int64) // 60_000_000_000) * 60_000_000_000
        g = pd.DataFrame({"px": blk["px"].to_numpy(np.float64), "vol": blk["vol"].to_numpy(np.float64)}, index=m_ns)
        agg = g.groupby(level=0, sort=True).agg(o=("px", "first"), h=("px", "max"), l=("px", "min"), c=("px", "last"), v=("vol", "sum"))
        agg.index = pd.to_datetime(agg.index, unit="ns", utc=True).tz_localize(None)
        agg.index.name = "datetime"
        partes.append(agg)

    if not partes:
        raise RuntimeError(f"Sin bloques sellados para {inst}")
    d_post = pd.concat(partes).sort_index()
    d_post = d_post[~d_post.index.duplicated(keep="last")]
    out = pd.concat([d_pre, d_post]).sort_index()
    return out[~out.index.duplicated(keep="last")]


def _carril2_continuo_mtm(m1_map: dict[str, pd.DataFrame], V: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
    pesos = json.loads((ROOT / "docs/research/canasta_amplia_20261127/PESOS_CARRIL2_SELLADA.json").read_text(encoding="utf-8"))
    vc = V["vix_close"].copy()
    vc.index = pd.to_datetime(vc.index).normalize()
    vix_reg = (vc > vc.rolling(100).mean()).shift(1)

    bars = {}
    m1_idx = {}
    for inst, D in m1_map.items():
        B = Q.barras_desde_m1(D, "D1")
        bars[inst] = B
        m1_idx[inst] = Q.indices_m1(B, D, "D1")

    cm = {k: bars[k].assign(mes=lambda b: b.fecha // 100).groupby("mes").c.last() for k in ("ES", "GC")}
    mens = (cm["ES"] / cm["GC"]).dropna()
    mens.attrs["sma"] = mens.rolling(20).mean()

    all_fechas: set[int] = set()
    for B in bars.values():
        all_fechas.update(int(x) for x in B["fecha"].to_numpy())
    cal_int = np.array(sorted(all_fechas), dtype=np.int64)
    cal_idx = pd.to_datetime(cal_int.astype(str), format="%Y%m%d")
    pos_cal = {int(f): i for i, f in enumerate(cal_int)}
    N_d = len(cal_int)

    mtm_wR = np.zeros(N_d, dtype=np.float64)
    low_wR = np.zeros(N_d, dtype=np.float64)
    ops_list = []

    for inst in ("ES", "NQ", "YM", "GC"):
        B = bars[inst]
        f_arr = B["fecha"].to_numpy(np.int64)
        c_arr = B["c"].to_numpy(np.float64)
        l_arr = B["l"].to_numpy(np.float64)
        b_pos = {int(x): i for i, x in enumerate(f_arr)}

        vix_ok = vix_reg.reindex(pd.to_datetime(B["fecha"].astype(str))).ffill().fillna(False).to_numpy(bool)
        S1 = C2._senales(B, vix_ok)
        # Evitar disparo falso de C2_TOM en noviembre parcial (ultima sesion disponible 23-nov != fin de mes)
        tom_dates = pd.to_datetime(f_arr.astype(str))
        # Mes 202611 termina el 2026-11-30 en calendario CME -> 5 dias antes de fin de mes = 2026-11-23 (en 2026-11-23 ya no llena orden siguiente si corte=23)
        S1["C2_TOM"]["lado"][(f_arr // 100 == 202611)] = 0
        S2 = C2._senales2(B, inst, V, mens)
        if "C2_ROT" in S2:
            S2["C2_ROT"]["lado"][(f_arr // 100 == 202611)] = 0

        fr = float(friccion(inst)[0])
        for d, sig in {**S1, **S2}.items():
            serie = f"{d}_{inst}"
            if serie not in pesos:
                continue
            w = float(pesos[serie])
            O = Q.simular(B, sig, viernes=False, m1=m1_idx[inst])
            if not len(O):
                continue
            O = O[O["stop0"].notna()].copy()
            for row in O.itertuples(index=False):
                rg = abs(float(row.entrada) - float(row.stop0))
                if rg <= 0:
                    continue
                i0 = int(row.i0)
                i1 = min(i0 + int(row.barras) - 1, len(f_arr) - 1)
                lado = float(row.lado)
                R_tr = (lado * (float(row.salida_px) - float(row.entrada)) - fr) / rg
                fric_R = fr / rg
                ops_list.append({
                    "serie": serie,
                    "inst": inst,
                    "fecha": int(f_arr[i0]),
                    "fecha_sal": int(f_arr[i1]),
                    "motivo": row.motivo,
                    "R_w": w * R_tr,
                })
                v_prev = 0.0
                ent = float(row.entrada)
                for k in range(i0, i1 + 1):
                    jk = pos_cal[int(f_arr[k])]
                    v_curr = R_tr if k == i1 else (lado * (c_arr[k] - ent) / rg - fric_R)
                    dv = v_curr - v_prev
                    d_low_raw = (lado * (l_arr[k] - ent) / rg - fric_R) if k == i0 else (lado * (l_arr[k] - c_arr[k - 1]) / rg)
                    d_low = min(dv, d_low_raw)
                    mtm_wR[jk] += w * dv
                    low_wR[jk] += w * d_low
                    v_prev = v_curr

    ops_df = pd.DataFrame(ops_list)
    return pd.Series(mtm_wR, index=cal_idx, name="Carril2_15_MTM"), pd.Series(low_wR, index=cal_idx, name="Carril2_15_Low"), ops_df


def _intradia8_terminal(m1_map: dict[str, pd.DataFrame], V: pd.DataFrame) -> pd.Series:
    scratch = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\terminal_harness")
    scratch.mkdir(parents=True, exist_ok=True)

    barras_args = []
    for inst in ("NQ", "ES"):
        sub = m1_map[inst].loc[m1_map[inst].index >= pd.Timestamp("2025-01-01")].copy()
        t_sec = (pd.DatetimeIndex(sub.index).as_unit("s").asi8 + 60)
        csv_p = scratch / f"{inst}_20250101_20261123.csv"
        pd.DataFrame({"t": t_sec, "o": sub.o, "h": sub.h, "l": sub.l, "c": sub.c, "v": sub.v}).to_csv(csv_p, index=False)
        barras_args.append(f"{inst}={csv_p}")

    vol_csv = scratch / "cboe_vol_diario_ext.csv"
    v_out = V[["vix_close", "vxn_close", "vix9d_close"]].copy()
    v_out.insert(0, "fecha", v_out.index.strftime("%Y-%m-%d"))
    v_out.to_csv(vol_csv, index=False, float_format="%.4f")

    exe = PAR.compilar()
    news = ROOT / "config/noticias/calendario_usd_tier1.csv"
    comp = "NQ:T=1,R=1,Z=1,V=1,RQ5=1,FR=1;ES:RQ5=1,ES5N=1"
    r = subprocess.run([str(exe), "broker", str(scratch), str(news), str(vol_csv), "0", comp, *barras_args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"Harness fallo: {r.stdout}\n{r.stderr}")

    fr = {m: float(costos.friccion_rt_puntos(m, "base")) for m in MICRO.values()}
    partes = []
    for root in ("NQ", "ES"):
        o = pd.read_csv(scratch / f"broker_{root}.csv")
        mic = MICRO[root]
        pv = costos.tick_value_usd(mic) / costos.tick_size(mic)
        o["serie"] = o["modulo"].map(CORTO) + "_" + root
        o["usd"] = (o["pnl_pts"] - fr[mic]) * pv
        o["dia"] = pd.to_datetime(o["ex_ny"]).dt.normalize()
        # Excluir sesiones declaradas incompletas en holdout.py
        keep = [not sesion_excluida(root, int(d.strftime("%Y%m%d"))) for d in o["dia"]]
        partes.append(o.loc[keep])

    ops = pd.concat(partes, ignore_index=True)
    ops = ops[ops["serie"].isin(INTRA8)]
    M_term = ops[(ops["dia"] >= "2026-10-01") & (ops["dia"] <= "2026-11-23")].pivot_table(index="dia", columns="serie", values="usd", aggfunc="sum")
    for c in INTRA8:
        if c not in M_term.columns:
            M_term[c] = 0.0
    return M_term[INTRA8].fillna(0.0).sum(axis=1)


def main() -> int:
    exigir_contada(PRE)
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)

    V = _cboe_hasta_20261123()
    m1_map = {inst: _cargar_m1_continuo(inst) for inst in ("ES", "NQ", "YM", "GC")}

    # 1. Carril2_Sell15 MTM continuo (<= 2026-11-23)
    s_c2, s_c2_low, ops_c2 = _carril2_continuo_mtm(m1_map, V)

    # 2. INTRADIA8 via Harness.exe en 2026-10-01..2026-11-23 + historico frozen <= 2026-09-30
    M_hist = pd.read_csv(ROOT / "docs/research/cartera_nt8_20261125/MATRIZ_DIARIA_1MICRO.csv.gz", parse_dates=["dia"]).set_index("dia")
    s_i8_hist = M_hist[INTRA8].sum(axis=1).loc["2019-07-01":"2026-09-30"]
    s_i8_term = _intradia8_terminal(m1_map, V)

    # 3. Normalizacion CONGELADA estrictamente sobre DESC+REP (2019-07..2026-09-30)
    idx_hist = s_c2.index.intersection(s_i8_hist.index)
    blq_hist = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in idx_hist], index=idx_hist)
    mask_dr = blq_hist.isin(["DESC", "REP"])

    sd_c2_dr = float(s_c2.loc[idx_hist[mask_dr]].std(ddof=1))
    sd_i8_dr = float(s_i8_hist.loc[idx_hist[mask_dr]].std(ddof=1))
    comb_dr = 0.70 * (s_c2.loc[idx_hist[mask_dr]] / sd_c2_dr) + 0.30 * (s_i8_hist.loc[idx_hist[mask_dr]] / sd_i8_dr)
    sd_comb_dr = float(comb_dr.std(ddof=1))
    ann_scale = 0.10 / math.sqrt(252.0)

    # 4. Eje de sesiones TERMINAL disponibles (2026-10-01..2026-11-23)
    term_days = pd.bdate_range("2026-10-01", "2026-11-23")
    c2_t = s_c2.reindex(term_days).fillna(0.0)
    i8_t = s_i8_term.reindex(term_days).fillna(0.0)

    c2_t_10 = (c2_t / sd_c2_dr) * ann_scale
    i8_t_10 = (i8_t / sd_i8_dr) * ann_scale
    comb_t_10 = ((0.70 * (c2_t / sd_c2_dr) + 0.30 * (i8_t / sd_i8_dr)) / sd_comb_dr) * ann_scale

    # Equivalente USD operativo realista: 1 micro Intradia8 + Carril2 R_base=$200
    c2_t_usd200 = c2_t * 200.0
    comb_t_usd = c2_t_usd200 + i8_t

    def _stats(s: pd.Series) -> dict:
        mu, sd = float(s.mean()), float(s.std(ddof=1))
        sh = (mu / sd) * math.sqrt(252.0) if sd > 1e-12 else 0.0
        eq = s.cumsum()
        mdd = float((eq - np.maximum.accumulate(np.r_[0.0, eq])[1:]).min())
        return {
            "dias": int(len(s)),
            "ret_acum_pct": round(float(eq.iloc[-1] * 100.0), 2),
            "sharpe": round(sh, 3),
            "pct_dias_pos": round(float((s > 0).mean() * 100.0), 1),
            "mdd_pct": round(mdd * 100.0, 2),
        }

    corr_t = round(float(c2_t.corr(i8_t)), 4) if float(c2_t.std()) > 0 and float(i8_t.std()) > 0 else 0.0

    df_out = pd.DataFrame({
        "Carril2_15_wR": c2_t,
        "INTRADIA8_USD": i8_t,
        "Carril2_15_pct10vol": c2_t_10 * 100.0,
        "INTRADIA8_pct10vol": i8_t_10 * 100.0,
        "COMBO_70_30_pct10vol": comb_t_10 * 100.0,
        "COMBO_USD_R200_1m": comb_t_usd,
    }, index=term_days)
    df_out.to_csv(OUT / "SERIES_TERMINAL.csv.gz")

    ops_term_c2 = ops_c2[ops_c2["fecha_sal"] >= 20261001]
    res_json = {
        "desde": "2026-10-01",
        "hasta": "2026-11-23",
        "sd_congelados_DR": {"sd_c2_wR": round(sd_c2_dr, 4), "sd_i8_usd": round(sd_i8_dr, 2), "sd_comb": round(sd_comb_dr, 4)},
        "corr_diaria_terminal": corr_t,
        "n_ops_carril2_terminal": int(len(ops_term_c2)),
        "carril2_15_pct10vol": _stats(c2_t_10),
        "intradia8_pct10vol": _stats(i8_t_10),
        "combo_70_30_pct10vol": _stats(comb_t_10),
        "usd_referencia": {
            "carril2_R200_usd": round(float(c2_t_usd200.sum()), 1),
            "intradia8_1m_usd": round(float(i8_t.sum()), 1),
            "combo_usd": round(float(comb_t_usd.sum()), 1),
        },
    }
    (OUT / "RESULTADO.json").write_text(json.dumps(res_json, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        "# COMBINACION_HIBRIDA_TERMINAL: Lectura Única `2026-10-01 → 2026-11-23` (resultado, 2026-12-06)",
        "",
        f"Estado: RESULTADO — Etapa EF4 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (`1` lectura autorizada por Nico en `TERMINAL`, `{time.time() - t0:.1f}s`).",
        "",
        f"- **Ventana medida:** `2026-10-01` → `2026-11-23` (`{len(term_days)}` sesiones hábiles de `C:\\EdgeLab\\sellado`, máximo disponible al `2026-12-06`).",
        f"- **Correlación diaria entre patas en `TERMINAL`:** **`{corr_t}`**.",
        "",
        "| Serie (`@ 10% vol ex-ante`) | Días | Retorno acum. | Sharpe ann. | `% días +` | `MDD` | USD ref. |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
        f"| **`70% Carril2_15 + 30% INTRADIA8`** | `{res_json['combo_70_30_pct10vol']['dias']}` | **`{res_json['combo_70_30_pct10vol']['ret_acum_pct']:+.2f}%`** | **`{res_json['combo_70_30_pct10vol']['sharpe']}`** | `{res_json['combo_70_30_pct10vol']['pct_dias_pos']}%` | `{res_json['combo_70_30_pct10vol']['mdd_pct']}%` | **`${res_json['usd_referencia']['combo_usd']:+,.0f}`** |",
        f"| `Carril2_Sell15` sola (`R=$200`) | `{res_json['carril2_15_pct10vol']['dias']}` | `{res_json['carril2_15_pct10vol']['ret_acum_pct']:+.2f}%` | `{res_json['carril2_15_pct10vol']['sharpe']}` | `{res_json['carril2_15_pct10vol']['pct_dias_pos']}%` | `{res_json['carril2_15_pct10vol']['mdd_pct']}%` | `${res_json['usd_referencia']['carril2_R200_usd']:+,.0f}` |",
        f"| `INTRADIA8` sola (`1 micro`) | `{res_json['intradia8_pct10vol']['dias']}` | `{res_json['intradia8_pct10vol']['ret_acum_pct']:+.2f}%` | `{res_json['intradia8_pct10vol']['sharpe']}` | `{res_json['intradia8_pct10vol']['pct_dias_pos']}%` | `{res_json['intradia8_pct10vol']['mdd_pct']}%` | `${res_json['usd_referencia']['intradia8_1m_usd']:+,.0f}` |",
        "",
        "![Curva TERMINAL 2026-10-01 a 2026-11-23](CURVA_TERMINAL_20261001_20261123.png)",
        "",
        "**Aporte al referente:** mide en lectura única pre-registrada el tramo `TERMINAL` (`2026-10-01 → 2026-11-23`) de la cartera congelada `70% Carril2_Sell15 + 30% INTRADIA8`, verificando su correlación y trayectoria sin ajuste post-hoc.",
    ]
    (OUT / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")

    print(f"Listo COMBINACION_HIBRIDA_TERMINAL en {time.time() - t0:.1f}s (corr={corr_t})")
    print("  Combo 10%:", res_json["combo_70_30_pct10vol"], "USD:", res_json["usd_referencia"]["combo_usd"])
    print("  C2_15 10%:", res_json["carril2_15_pct10vol"], "USD:", res_json["usd_referencia"]["carril2_R200_usd"])
    print("  Intra8 10%:", res_json["intradia8_pct10vol"], "USD:", res_json["usd_referencia"]["intradia8_1m_usd"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
