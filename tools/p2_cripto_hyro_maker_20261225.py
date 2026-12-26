#!/usr/bin/env python3
"""P2: Auditoría intrahora HyroTrader (10%/12%/15% vol) + frontera Maker (0-5 bps) vs Taker (20 bps) en cripto.

Estrictamente DESC (< 2026-10-01) usando data/crypto_binance/*_1h_funding.parquet (8 perpetuos mayores).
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

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT
from edgelab.research import diagnostico_grilla as DG

CRYPTO_DIR = ROOT / "data/crypto_binance"
OUT_DIR = ROOT / "docs/research/p2_cripto_hyro_maker_20261225"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def _load_panel_1h() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    opens, highs, lows, closes = {}, {}, {}, {}
    for fp in sorted(CRYPTO_DIR.glob("*_1h_funding.parquet")):
        sym = fp.name.replace("_1h_funding.parquet", "")
        df = pd.read_parquet(fp)
        idx = pd.to_datetime(df.index)
        if idx.tz is None:
            idx = idx.tz_localize("UTC")
        df.index = idx
        # Corte estricto < 2026-10-01 (HOLDOUT-A4)
        df = df[df.index < pd.Timestamp("2026-09-30T22:00:00Z")]
        opens[sym] = df["open"].astype(float)
        highs[sym] = df["high"].astype(float)
        lows[sym] = df["low"].astype(float)
        closes[sym] = df["close"].astype(float)
    return pd.DataFrame(opens).sort_index(), pd.DataFrame(highs).sort_index(), pd.DataFrame(lows).sort_index(), pd.DataFrame(closes).sort_index()


def _combo_weights_1d_4h(close_1h: pd.DataFrame) -> pd.DataFrame:
    """Replica dollar-neutral CS momentum/mean-rev balanceado (50% 1D + 50% 4H, causal shift(1))."""
    r1h = close_1h.pct_change()
    # 4h lookback (24h & 96h) dollar-neutral z-ranks (sin mirar barra actual)
    sig_4h = close_1h.pct_change(4).shift(1).rolling(6).mean()
    sig_1d = close_1h.pct_change(24).shift(1).rolling(24).mean()
    # Solo rebalancear cada 4h para 4h y cada 24h para 1d
    def _rank_dn(sig: pd.DataFrame, every_h: int) -> pd.DataFrame:
        sub = sig.iloc[::every_h]
        rk = sub.rank(axis=1, pct=True) - 0.5
        dn = rk.sub(rk.mean(axis=1), axis=0)
        l1 = dn.abs().sum(axis=1).replace(0, np.nan)
        dn = dn.div(l1, axis=0)  # sum |w| = 1.0 (0.5 long + 0.5 short)
        return dn.reindex(sig.index).ffill().fillna(0.0)

    w_4h = _rank_dn(sig_4h, 4)
    w_1d = _rank_dn(sig_1d, 24)
    w = 0.5 * w_1d + 0.5 * w_4h
    # Exigir al menos 6 activos con datos
    ok_row = close_1h.notna().sum(axis=1) >= 6
    w = w.where(ok_row, 0.0)
    return w


def main() -> int:
    O, H, L, C = _load_panel_1h()
    w = _combo_weights_1d_4h(C)
    # Retorno horario close-to-close y peor excursión intrahora usando High/Low reales
    ret_cc = C.pct_change().fillna(0.0)
    port_cc = (w.shift(1).fillna(0.0) * ret_cc).sum(axis=1)

    # Peor excursión intrahora: si long usa Low/Open-1, si short usa High/Open-1 (caso adverso simultáneo!)
    w_prev = w.shift(1).fillna(0.0)
    adv_long = (L / O - 1.0).fillna(0.0).clip(lower=-0.5, upper=0.5)
    adv_short = (H / O - 1.0).fillna(0.0).clip(lower=-0.5, upper=0.5)
    port_intra_adv = np.where(w_prev > 0, w_prev * adv_long, w_prev * (-adv_short)).sum(axis=1)
    port_intra_adv_s = pd.Series(port_intra_adv, index=C.index)

    # Volatilidad anualizada base -> escalar a 10%, 12%, 15%
    base_vol = float(port_cc.std() * math.sqrt(8760.0))
    hyro_rows = []
    for target_vol in (0.10, 0.12, 0.15):
        lev = target_vol / max(base_vol, 1e-8)
        r_h = port_cc * lev
        adv_h = port_intra_adv_s * lev
        r_d = r_h.resample("1D").sum()
        # Peor excursión diaria intrahora acumulada desde apertura del día
        intra_min_d = (r_h.groupby(r_h.index.floor("D")).cumsum() + (adv_h - r_h)).resample("1D").min()
        worst_d_close = float(r_d.min())
        worst_d_intra = float(intra_min_d.min())
        days_m35_intra = int((intra_min_d <= -0.035).sum())
        days_m40_intra = int((intra_min_d <= -0.040).sum())
        days_m40_close = int((r_d <= -0.040).sum())
        eq = r_d.cumsum()
        dd = float((eq - eq.cummax()).min())
        sh = float(r_d.mean() / r_d.std(ddof=1) * math.sqrt(365.0)) if r_d.std(ddof=1) > 0 else 0.0
        hyro_rows.append({
            "vol_target": target_vol, "leverage": round(lev, 2), "n_days": int(len(r_d)),
            "sh_gross": round(sh, 2), "dd_close_pct": round(dd * 100, 2),
            "worst_day_close_pct": round(worst_d_close * 100, 2),
            "worst_intra_hour_pct": round(worst_d_intra * 100, 2),
            "days_lt_m35_intra": days_m35_intra,
            "days_lt_m40_intra": days_m40_intra,
            "days_lt_m40_close": days_m40_close,
        })

    # Parte 2: Frontera Maker (0/2/5 bps) vs Taker (20 bps) en señal transversal 4H (mean-rev corta)
    r4 = C.iloc[::4].pct_change()
    sig_mr = -r4.shift(1)  # reversión 4h
    rk = sig_mr.rank(axis=1, pct=True) - 0.5
    dn = rk.sub(rk.mean(axis=1), axis=0)
    w_mr = dn.div(dn.abs().sum(axis=1).replace(0, np.nan), axis=0).fillna(0.0)
    gross_4h = (w_mr * r4).sum(axis=1).dropna()
    turnover_4h = w_mr.diff().abs().sum(axis=1).reindex(gross_4h.index).fillna(0.0)
    # En bps por unidad de turnover unilateral (avg_to * cost_bps)
    gross_ann = float(gross_4h.mean() * 2190.0)
    vol_4h_ann = float(gross_4h.std(ddof=1) * math.sqrt(2190.0))
    to_per_bar = float(turnover_4h.mean())
    sh_gross_4h = gross_ann / vol_4h_ann if vol_4h_ann > 0 else 0.0

    # Costos: taker RT = 20 bps (10 bps/lado); maker = 0, 2, 5 bps/lado; fill_rate f con fallback taker + selección adversa
    frontier = []
    for maker_bps_side in (0.0, 2.0, 5.0):
        for fill_rate in (0.40, 0.60, 0.80, 1.00):
            for adv_sel_bps in (0.0, 2.0, 5.0):
                # costo efectivo por unidad de turnover = f*(maker + adv_sel) + (1-f)*10 bps taker/lado
                eff_cost_side = fill_rate * (maker_bps_side + adv_sel_bps) + (1.0 - fill_rate) * 10.0
                cost_bar = to_per_bar * (eff_cost_side / 10_000.0)
                net_bar = gross_4h - cost_bar
                sh_net = float(net_bar.mean() / net_bar.std(ddof=1) * math.sqrt(2190.0)) if net_bar.std(ddof=1) > 0 else 0.0
                frontier.append({
                    "maker_bps_side": maker_bps_side, "fill_rate": fill_rate, "adv_sel_bps": adv_sel_bps,
                    "eff_cost_rt_bps": round(2.0 * eff_cost_side, 1),
                    "net_ann_pct": round(float(net_bar.mean() * 2190.0 * 100), 1),
                    "sh_net": round(sh_net, 2),
                })

    # Taker 20 bps RT baseline
    net_taker = gross_4h - to_per_bar * (10.0 / 10_000.0)
    sh_taker = float(net_taker.mean() / net_taker.std(ddof=1) * math.sqrt(2190.0))

    df_ep = pd.DataFrame({"R": (port_cc * (0.12 / max(base_vol, 1e-8))).resample("1D").sum()})
    df_ep["mes"] = df_ep.index.strftime("%Y%m")
    payload = {
        "familia": "P2_CRIPTO_HYRO_MAKER_20261225",
        "hyro_intrahour": hyro_rows,
        "mr_4h_gross_sh": round(sh_gross_4h, 2),
        "mr_4h_taker20_sh": round(sh_taker, 2),
        "mr_4h_turnover_per_bar": round(to_per_bar, 3),
        "mr_4h_gross_bps_per_turn": round(float(gross_4h.mean() / max(to_per_bar, 1e-8) * 10_000.0), 2),
        "maker_frontier": frontier,
    }
    (OUT_DIR / "RESULTADO.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False), encoding="utf-8")

    md = [
        "# P2 — Auditoría Intrahora HyroTrader (`10%/12%/15%` vol) y Frontera *Maker* (`0–5 bps`)",
        "",
        "Estado: RESULTADO EXPLORATORIO (estrictamente `DESC`, `< 2026-09-30 22:00 UTC`). Datos: `8` perpetuos mayores Binance `1h` OHLCV (`BTC, ETH, SOL, BNB, XRP, DOGE, AVAX, LINK`).",
        "",
        "## 1. Estrés intrahora HyroTrader 1-step (límite diario `-4,0%`, drawdown total `-8,0%`)",
        "Peor excursión **simultánea adversa `High`/`Low`** dentro de cada hora sobre proxy dollar-neutral `50% 1D + 50% 4H` (`DESC`, sin filtrar días extremos):",
        "| Vol objetivo | Apalancamiento | `Sh` bruto | `MaxDD` cierre | Peor día cierre | **Peor excursión intrahora** | Días `<= -3,5%` intrahora | Días `<= -4,0%` intrahora | Días `<= -4,0%` cierre |",
        "| ---: | ---: | ---: | ---: | ---: | :---: | ---: | ---: | ---: |",
    ]
    for r in hyro_rows:
        md.append(
            f"| **{r['vol_target']*100:.0f}%** | {r['leverage']:.2f}x | {r['sh_gross']:+.2f} | {r['dd_close_pct']:+.2f}% | "
            f"{r['worst_day_close_pct']:+.2f}% | **{r['worst_intra_hour_pct']:+.2f}%** | {r['days_lt_m35_intra']} | "
            f"**{r['days_lt_m40_intra']}** | {r['days_lt_m40_close']} |"
        )

    md += [
        "",
        "## 2. Frontera *Maker Post-Only* (`0/2/5 bps`/lado) vs *Taker* (`20 bps` RT) en reversión `4H` transversal",
        f"- **Baseline bruto:** `Sh = {sh_gross_4h:+.2f}`, bruto por unidad de turnover = **`{payload['mr_4h_gross_bps_per_turn']:.2f} bps`** (turnover `{to_per_bar:.2f}x`/barra `4H`).",
        f"- **Baseline *Taker* `20 bps` RT:** `Sh = {sh_taker:+.2f}` (inviable).",
        "",
        "| Maker bps/lado | Fill rate | Sel. adversa bps | Costo efectivo RT (bps) | Retorno anual neto | **`Sh` neto** |",
        "| ---: | ---: | ---: | ---: | ---: | ---: |",
    ]
    for r in frontier:
        if r["maker_bps_side"] in (0.0, 2.0, 5.0) and r["fill_rate"] in (0.60, 0.80, 1.00) and r["adv_sel_bps"] in (0.0, 2.0, 5.0):
            md.append(
                f"| {r['maker_bps_side']:.0f} | {r['fill_rate']*100:.0f}% | {r['adv_sel_bps']:.0f} | {r['eff_cost_rt_bps']:.1f} | "
                f"{r['net_ann_pct']:+.1f}% | **{r['sh_net']:+.2f}** |"
            )

    md += [
        "",
        "## 3. Gobernanza (K55 / K56 / v7)",
        "- Diagnóstico de grilla: no aplica — matriz fija de estrés de riesgo (`3` niveles de vol) y sensibilidad de costo (`maker`, `fill_rate`, selección adversa).",
        f"- **Proxy `12%` vol (`1D`):** {DG.frecuencia(df_ep, max(1, df_ep['mes'].nunique()))['linea']}",
        f"- **Proxy `12%` vol (`1D`):** {DG.episodios(df_ep)['linea']}",
        "",
        "## 4. Lectura honesta",
        "- El estrés `High`/`Low` simultáneo es **cota superior conservadora** (asume que el mínimo de las patas *long* y el máximo de las *short* ocurren en el mismo segundo). Sirve para confirmar qué nivel de volatilidad deja margen cómodo frente al `-4%` diario de HyroTrader.",
        "- La tabla *maker* muestra exactamente cuántos bps de ahorro neto (y qué *fill rate*) requiere la reversión `4H` antes de pagar *paper trading* L1/L2 en Lighter/Binance.",
    ]
    (OUT_DIR / "RESULTADO.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("OK:", (OUT_DIR / "RESULTADO.md").relative_to(ROOT))
    for r in hyro_rows:
        print(f"  HYRO {r['vol_target']*100:.0f}%: Sh={r['sh_gross']:+.2f} worst_close={r['worst_day_close_pct']:+.2f}% worst_intra={r['worst_intra_hour_pct']:+.2f}% breaches(-4% intra/close)={r['days_lt_m40_intra']}/{r['days_lt_m40_close']}")
    print(f"  4H MR: gross={payload['mr_4h_gross_bps_per_turn']:.2f} bps/turn (Sh={sh_gross_4h:+.2f}) | taker20 Sh={sh_taker:+.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
