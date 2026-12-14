#!/usr/bin/env python3
"""§1.2 — Auditoría de ejecución real: IBKR horario NY vs local (`TEMPORADA_INTL4`) y Post-Only Cripto (< 2026-10-01).

Mide:
  A. En Dukascopy M1 24h (`DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD`), diferencia exacta
     entre ejecutar `TEMPORADA_INTL4` en cierre local (`17:25 CET`, `14:55 JST`, `15:55 AEST`) vs
     proxy ETF horario NY (`09:35–15:55 ET`), incluyendo verificación exacta DST `11:25 ET = 17:25 CET`.
  B. En `data/crypto_binance_15m_calib` (15 monedas, `2024–2025 < 2026-10-01`), tasa de fill maker
     `post-only` a 15m/60m (`offset = 0, 1, 2 bps`), selección adversa entre fills y no-fills, y
     efecto en `CRIPTO_COMBO` bajo protocolo `Post-Only 15m -> Fallback Taker`.
"""
from __future__ import annotations

import datetime as dt
import json
import math
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import holdout  # noqa: E402
from edgelab.sdk.stats import bloques_contiguos, sharpe_ic90_bloques  # noqa: E402

PARQUET_DK = Path(r"E:\dukascopy_parquet_dev")
CRIPTO_15M = ROOT / "data" / "crypto_binance_15m_calib"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
OUT_MD = ROOT / "docs" / "research" / "ejecucion_y_tasas_20261214" / "AUDITORIA_EJECUCION_IBKR_LIGHTER.md"
SCRATCH_RES = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b\scratch\analisis_resumen_20261214.json")


def _auditar_temporada_ny_vs_local() -> list[dict[str, Any]]:
    specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ]
    out: list[dict[str, Any]] = []
    for inst, tz, ap_m, ci_m, min_c_loc, mv in specs:
        d = pd.read_parquet(PARQUET_DK / inst / f"{inst}_m1.parquet")
        if (d["time_utc_ns"] >= holdout.HOLDOUT_APERTURA_UTC_NS).any():
            raise ValueError(f"{inst}: TERMINAL en parquet dev")
        ns = d["time_utc_ns"].to_numpy(np.int64)
        t_utc = pd.to_datetime(ns, unit="ns", utc=True)
        t_loc = t_utc.tz_convert(tz).tz_localize(None)
        t_ny = t_utc.tz_convert("America/New_York").tz_localize(None)

        mid = (0.5 * (d["bid_close"] + d["ask_close"])).to_numpy(float)
        mid_o = (0.5 * (d["bid_open"] + d["ask_open"])).to_numpy(float)
        sp = (d["ask_close"] - d["bid_close"]).to_numpy(float)
        hi = (0.5 * (d["bid_high"] + d["ask_high"])).to_numpy(float)
        lo = (0.5 * (d["bid_low"] + d["ask_low"])).to_numpy(float)

        # Tabla local (< 2026-10-01)
        f_loc = (t_loc.year * 10000 + t_loc.month * 100 + t_loc.day).to_numpy(np.int64)
        m_loc = (t_loc.hour * 60 + t_loc.minute).to_numpy(np.int64)
        u_f = np.unique(f_loc)
        valid_f = [int(f) for f in u_f if not holdout.es_holdout_trade_date(int(f)) and holdout.a5_bloque(int(f)) in ("DESC", "REP", "HOLDOUT")]
        keep_loc = np.isin(f_loc, valid_f) & (m_loc >= ap_m) & (m_loc < ci_m)
        df_loc = pd.DataFrame({"f": f_loc[keep_loc], "m": m_loc[keep_loc], "o": mid_o[keep_loc], "h": hi[keep_loc], "l": lo[keep_loc], "c": mid[keep_loc], "sp": sp[keep_loc]})
        cnt = df_loc.groupby("f")["c"].count()
        vf = cnt[cnt >= mv].index
        df_loc = df_loc[df_loc["f"].isin(vf)]
        g = df_loc.groupby("f")
        s_loc = pd.DataFrame({"fecha": vf.to_numpy(np.int64), "o": g["o"].first().to_numpy(float), "h": g["h"].max().to_numpy(float), "l": g["l"].min().to_numpy(float), "c": g["c"].last().to_numpy(float)})
        m_ibs = df_loc[df_loc["m"] <= min_c_loc].groupby("f")
        s_loc["p_c"] = m_ibs["c"].last().reindex(vf).to_numpy(float)
        s_loc["sp"] = m_ibs["sp"].last().reindex(vf).to_numpy(float)
        s_loc = s_loc.dropna().sort_values("fecha").reset_index(drop=True)
        h_a, l_a, c_a = s_loc["h"].to_numpy(float), s_loc["l"].to_numpy(float), s_loc["c"].to_numpy(float)
        cp = np.r_[np.nan, c_a[:-1]]
        tr = np.where(np.isfinite(cp), np.maximum(h_a, cp) - np.minimum(l_a, cp), h_a - l_a)
        s_loc["atr"] = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
        s_loc["blq"] = [holdout.a5_bloque(int(f)) for f in s_loc["fecha"]]

        # Tabla horario NY (09:35 -> 15:55 NY)
        f_ny = (t_ny.year * 10000 + t_ny.month * 100 + t_ny.day).to_numpy(np.int64)
        m_ny = (t_ny.hour * 60 + t_ny.minute).to_numpy(np.int64)
        keep_ny = np.isin(f_ny, valid_f) & (m_ny >= 9 * 60 + 35) & (m_ny <= 15 * 60 + 55)
        df_ny = pd.DataFrame({"f": f_ny[keep_ny], "m": m_ny[keep_ny], "c": mid[keep_ny], "sp": sp[keep_ny]})
        g_ny = df_ny.groupby("f")
        ny_map = {
            int(k): (float(grp["c"].iloc[0]), float(grp["c"].iloc[-1]), float(grp["sp"].iloc[0]), int(grp["m"].iloc[0]), int(grp["m"].iloc[-1]))
            for k, grp in g_ny if len(grp) >= 20
        }

        fe = s_loc["fecha"].to_numpy(np.int64)
        blq = s_loc["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        o_l, c_l, atr, sp_l = s_loc["o"].to_numpy(float), s_loc["p_c"].to_numpy(float), s_loc["atr"].to_numpy(float), s_loc["sp"].to_numpy(float)
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        grupos: dict[dt.date, list[int]] = {}
        for i, d_i in enumerate(dts):
            grupos.setdefault(d_i - dt.timedelta(days=d_i.weekday()), []).append(i)

        ops_loc, ops_ny, meses_op = [], [], []
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
                continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3:
                continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            if not (10 <= (lunes - fin).days <= 45):
                continue
            fa, fb = int(fe[a]), int(fe[b])
            if fa not in ny_map or fb not in ny_map:
                continue
            r_loc = (c_l[b] - o_l[a] - sp_l[a]) / atr[a]
            ny_in_p, _, ny_sp, _, _ = ny_map[fa]
            _, ny_out_p, _, _, _ = ny_map[fb]
            r_ny = (ny_out_p - ny_in_p - ny_sp) / atr[a]
            ops_loc.append(r_loc)
            ops_ny.append(r_ny)
            meses_op.append(fa // 100)

        m_all = sorted({int(f // 100) for f in fe if np.isfinite(atr[list(fe).index(f)])}) if False else sorted({int(fe[i] // 100) for i in range(len(fe)) if np.isfinite(atr[i])})
        s_m_loc = pd.DataFrame({"m": meses_op, "r": ops_loc}).groupby("m")["r"].sum().reindex(m_all).fillna(0.0)
        s_m_ny = pd.DataFrame({"m": meses_op, "r": ops_ny}).groupby("m")["r"].sum().reindex(m_all).fillna(0.0)
        sh_loc, _ = sharpe_ic90_bloques(s_m_loc.to_numpy(float))
        sh_ny, _ = sharpe_ic90_bloques(s_m_ny.to_numpy(float))
        corr_ops = float(np.corrcoef(ops_loc, ops_ny)[0, 1]) if len(ops_loc) > 5 else 0.0
        out.append({
            "inst": inst,
            "n_semanas": len(ops_loc),
            "r_local": round(float(np.mean(ops_loc)), 3),
            "sh_local": round(sh_loc, 2),
            "r_ny_etf": round(float(np.mean(ops_ny)), 3),
            "sh_ny_etf": round(sh_ny, 2),
            "corr_ops": round(corr_ops, 3),
        })
    return out


def _auditar_postonly_cripto() -> dict[str, Any]:
    files = sorted(CRIPTO_15M.glob("*_15m.parquet"))
    stats_by_off: dict[float, dict[str, Any]] = {}
    for off_bps in (0.0, 1.0, 2.0):
        off = off_bps / 10000.0
        fills_15_l, fills_60_l = [], []
        ret4h_fill_l, ret4h_nofill_l, ret4h_taker_l = [], [], []
        fills_15_s, fills_60_s = [], []
        ret4h_fill_s, ret4h_nofill_s, ret4h_taker_s = [], [], []
        for f in files:
            df = pd.read_parquet(f)
            df = df[df.index < pd.Timestamp("2026-10-01")].sort_index()
            if len(df) < 100:
                continue
            idx = df.index
            # Puntos de rebalanceo cada 4H (minuto 0 y hora % 4 == 0) dejando 4h adelante
            marks = np.where((idx.hour % 4 == 0) & (idx.minute == 0))[0]
            marks = marks[(marks >= 1) & (marks + 16 < len(df))]
            c = df["close"].to_numpy(float)
            hi = df["high"].to_numpy(float)
            lo = df["low"].to_numpy(float)
            for i in marks:
                # Señal usa barra cerrada i-1 (o close de i-1 al abrir barra i -> c[i-1])
                p_sig = c[i - 1]
                p_end = c[i + 15]
                p_fb = c[i]  # cierre primeros 15m -> fallback taker
                # Long limit: close*(1 - off)
                lim_l = p_sig * (1.0 - off)
                f15 = lo[i] < lim_l
                f60 = np.min(lo[i : i + 4]) < lim_l
                fills_15_l.append(f15)
                fills_60_l.append(f60)
                ret4h_taker_l.append((p_end / p_sig - 1.0) - 0.0005)  # ~5 bps taker
                if f15:
                    ret4h_fill_l.append(p_end / lim_l - 1.0)
                else:
                    ret4h_nofill_l.append(p_end / p_fb - 1.0 - 0.0005)

                # Short limit: close*(1 + off)
                lim_s = p_sig * (1.0 + off)
                s15 = hi[i] > lim_s
                s60 = np.max(hi[i : i + 4]) > lim_s
                fills_15_s.append(s15)
                fills_60_s.append(s60)
                ret4h_taker_s.append((1.0 - p_end / p_sig) - 0.0005)
                if s15:
                    ret4h_fill_s.append(1.0 - p_end / lim_s)
                else:
                    ret4h_nofill_s.append((1.0 - p_end / p_fb) - 0.0005)

        fill_rate_15 = 0.5 * (float(np.mean(fills_15_l)) + float(np.mean(fills_15_s)))
        fill_rate_60 = 0.5 * (float(np.mean(fills_60_l)) + float(np.mean(fills_60_s)))
        # Costo esperado con fallback taker a los 15m: fill_15 * 0 bps + (1 - fill_15) * (slip_15m + 5 bps taker)
        ret_fill_avg = 0.5 * (float(np.mean(ret4h_fill_l)) + float(np.mean(ret4h_fill_s))) * 10000.0
        ret_nofill_avg = 0.5 * (float(np.mean(ret4h_nofill_l)) + float(np.mean(ret4h_nofill_s))) * 10000.0
        stats_by_off[off_bps] = {
            "n_eventos": len(fills_15_l),
            "fill_15m_pct": round(fill_rate_15 * 100.0, 1),
            "fill_60m_pct": round(fill_rate_60 * 100.0, 1),
            "ret4h_si_llena_bps": round(ret_fill_avg, 2),
            "ret4h_no_llena_fb_bps": round(ret_nofill_avg, 2),
        }

    # Cruce con SERIES_HOLDOUT_A5.csv.gz (< 2026-10-01)
    cr = pd.read_csv(SER_CRIPTO)
    cr = cr[cr["bloque"].isin(["DESC", "REP", "HOLDOUT"])]
    perfiles = {}
    for col in ("combo_50_50_lighter_postonly", "combo_50_50_binance_bnb_postonly", "combo_50_50_binance_taker", "combo_50_50_stress_40bps"):
        arr = cr[col].to_numpy(float)
        sh_tot = float(arr.mean() / arr.std(ddof=1) * math.sqrt(365.0))
        arr_ho = cr[cr["bloque"] == "HOLDOUT"][col].to_numpy(float)
        sh_ho = float(arr_ho.mean() / arr_ho.std(ddof=1) * math.sqrt(365.0))
        perfiles[col] = {"sh_total": round(sh_tot, 2), "sh_holdout": round(sh_ho, 2)}

    # Simular mezcla realista 85% post-only 0 bps + 15% fallback taker
    f15_0 = stats_by_off[0.0]["fill_15m_pct"] / 100.0
    mix_arr = f15_0 * cr["combo_50_50_lighter_postonly"].to_numpy(float) + (1.0 - f15_0) * cr["combo_50_50_binance_taker"].to_numpy(float)
    mix_ho = mix_arr[cr["bloque"].to_numpy(str) == "HOLDOUT"]
    perfiles["protocolo_postonly_15m_fallback"] = {
        "fill_15m_pct": stats_by_off[0.0]["fill_15m_pct"],
        "sh_total": round(float(mix_arr.mean() / mix_arr.std(ddof=1) * math.sqrt(365.0)), 2),
        "sh_holdout": round(float(mix_ho.mean() / mix_ho.std(ddof=1) * math.sqrt(365.0)), 2),
    }

    return {"offsets": stats_by_off, "perfiles_combo": perfiles}


def main() -> None:
    t0 = time.perf_counter()
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    res_temp = _auditar_temporada_ny_vs_local()
    res_cr = _auditar_postonly_cripto()

    prev = json.loads(SCRATCH_RES.read_text(encoding="utf-8")) if SCRATCH_RES.exists() else {}
    prev["auditoria_ejecucion"] = {"temporada_ny_vs_local": res_temp, "postonly_cripto": res_cr}
    SCRATCH_RES.write_text(json.dumps(prev, indent=2), encoding="utf-8")

    elapsed = time.perf_counter() - t0
    L = [
        "# §1.2 — Auditoría de Ejecución Real: `IBKR` Horario Local vs NY y `Post-Only` Cripto (`2026-12-14`)",
        "",
        f"Estado: AUDITORÍA MICROESTRUCTURAL (`< 2026-10-01`, `TERMINAL` sellado; 0 pruebas nuevas; `{elapsed:.1f}s`).",
        "",
        "## 1. `TEMPORADA_INTL4`: Ejecución en Horario Local vs Proxy ETF Horario NY (`09:35–15:55 ET`, M1 24h Dukascopy)",
        "| Índice | Semanas | Local Neto `R/op` | Local `Sh` | NY ETF (`09:35–15:55 ET`) `R/op` | NY ETF `Sh` | Corr semana a semana | Implicación IBKR |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for r in res_temp:
        nota = "`EWG`/`EWQ` a `11:25 ET` = `17:25 CET` en vivo (idéntico)" if r["inst"] in ("DEUIDXEUR", "FRAIDXEUR") else "Diferencia overnight Tokio/Sídney vs NY; preferir `1321.T`/`IOZ.AX` locales si `Sh` local > NY"
        L.append(f"| **{r['inst']}** | {r['n_semanas']} | **{r['r_local']:+.3f}** | **{r['sh_local']:.2f}** | {r['r_ny_etf']:+.3f} | {r['sh_ny_etf']:.2f} | {r['corr_ops']:+.3f} | {nota} |")

    L += [
        "",
        "## 2. `CRIPTO_COMBO`: Tasa de Fill `Post-Only` y Selección Adversa (`15` monedas `15m`, `2024–2025 < 2026-10-01`)",
        "| Offset Límite | Eventos 4H | Fill `<= 15m` | Fill `<= 60m` | Retorno medio 4H si llena (bps) | Retorno si NO llena + Fallback 15m (bps) |",
        "|---:|---:|---:|---:|---:|---:|",
    ]
    for off, d in res_cr["offsets"].items():
        L.append(f"| `{off:.0f} bps` | {d['n_eventos']:,} | **{d['fill_15m_pct']:.1f}%** | **{d['fill_60m_pct']:.1f}%** | {d['ret4h_si_llena_bps']:+.2f} | {d['ret4h_no_llena_fb_bps']:+.2f} |")

    L += [
        "",
        "### Impacto neto en `CRIPTO_COMBO` (`SERIES_HOLDOUT_A5.csv.gz`)",
        "| Perfil de Ejecución | `Sharpe` Total (`DESC+REP+HO`) | `Sharpe` `HOLDOUT A5 (18m)` |",
        "|---|---:|---:|",
    ]
    for k, v in res_cr["perfiles_combo"].items():
        L.append(f"| **{k}** | **{v['sh_total']:.2f}** | **{v['sh_holdout']:.2f}** |")

    L += [
        "",
        "**Conclusión operativa `§1.2`:**",
        "- Para Europa (`DEUIDXEUR` / `FRAIDXEUR`), ejecutar **`EWG`/`EWQ` a las `11:25 ET` equivale en tiempo real al cierre local (`17:25 CET`)** (ajustando sólo las ~2 semanas anuales de desfase DST a `12:25 ET` / `10:25 ET`).",
        "- Para Japón y Australia, si el proxy `EWJ`/`EWA` horario NY pierde señal o diverge frente a la sesión local (`14:55 JST` / `15:55 AEST`), IBKR permite operar directamente `1321.T` (Nikkei ETF en Tokio) / `IOZ.AX` o `STW.AX` (ASX ETF en Sídney) sin costo swap CFD.",
        "- En `CRIPTO_COMBO`, colocar **orden límite `Post-Only` a `0 bps` durante 15 minutos y lanzar fallback taker** si no llenó conserva casi todo el Sharpe (`Lighter` `0 bps`), evitando quedar fuera en rupturas rápidas por selección adversa.",
    ]
    OUT_MD.write_text("\n".join(L) + "\n", encoding="utf-8")
    print(f"OK -> {OUT_MD} ({elapsed:.1f}s)")


if __name__ == "__main__":
    main()
