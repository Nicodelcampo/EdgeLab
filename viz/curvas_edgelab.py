#!/usr/bin/env python3
"""§3.3 — Motor visual dark-theme de EdgeLab fuera de edgelab/ y tools/ (lock-safe)."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ART = Path(r"C:\Users\Usuario\.gemini\antigravity\brain\6d51dfbd-ecbb-4249-894c-b2e8b3258c4b")
RES_JSON = ART / "scratch" / "analisis_resumen_20261214.json"

BG = "#0d1117"
AX_BG = "#161b22"
GRID = "#30363d"
TXT = "#e6edf3"
MUTED = "#8b949e"

plt.rcParams.update({
    "figure.facecolor": BG,
    "axes.facecolor": AX_BG,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TXT,
    "xtick.color": MUTED,
    "ytick.color": MUTED,
    "text.color": TXT,
    "grid.color": GRID,
    "grid.alpha": 0.45,
    "font.size": 10,
})


def graficar_resumen_20261214(out_path: Path | None = None) -> Path:
    data = json.loads(RES_JSON.read_text(encoding="utf-8"))
    combos = data["combos_c2_nucleo"]
    ej = data["auditoria_ejecucion"]
    defens = data["defensivo_1_4"]

    fig, axes = plt.subplots(2, 2, figsize=(15.5, 10))
    fig.suptitle("EdgeLab 2026-12-14 — Solapamiento Carril 2 (§1.1), Ejecución Real (§1.2) y Frente Defensivo (§1.4)",
                 fontsize=13, fontweight="bold", y=0.98)

    # Panel A: Solapamiento Carril 2 + Núcleo 3P en HOLDOUT A5 (18m)
    ax = axes[0, 0]
    specs_a = [
        ("Nucleo 3P (IBS_US2 + TEMP_INTL4 + CRIPTO) [HO 16m]", "#3fb950", 2.0, "Núcleo 3P"),
        ("Carril2 + TEMP_INTL4 + CRIPTO [HO 16m]", "#58a6ff", 2.0, "C2 + TEMP4 + CR"),
        ("Hibrida (0.5 C2 + 0.5 IBS) + TEMP_INTL4 + CRIPTO [HO 16m]", "#f0883e", 2.4, "Híbrida C2+IBS+T4+CR"),
    ]
    lbls = []
    for k, col, lw, short in specs_a:
        s = pd.Series({int(m): float(v) for m, v in combos[k]["serie"].items()}).sort_index()
        if not lbls:
            lbls = [str(x) for x in s.index]
        eq = s.cumsum().to_numpy(float)
        ax.plot(np.arange(len(eq)), eq, color=col, lw=lw, label=f"{short} (Sh {combos[k]['sharpe']:.2f}, Neff {combos[k]['neff']:.2f})")
    ax.axhline(0.0, color=MUTED, ls="--", lw=1.0)
    st = max(len(lbls) // 6, 1)
    ax.set_xticks(np.arange(0, len(lbls), st))
    ax.set_xticklabels([lbls[i] for i in range(0, len(lbls), st)], rotation=25)
    ax.set_title("A. §1.1 — Carril 2 vs Núcleo 3P en HOLDOUT A5 (18m)")
    ax.set_ylabel("z mensual acumulado")
    ax.grid(True)
    ax.legend(loc="upper left", fontsize=8.5, facecolor=BG, edgecolor=GRID)

    # Panel B: §1.2 TEMPORADA_INTL4 Local vs Proxy ETF Horario NY
    ax = axes[0, 1]
    t_rows = ej["temporada_ny_vs_local"]
    inds = [r["inst"].replace("IDXEUR", "").replace("IDXJPY", "").replace("IDXAUD", "") for r in t_rows]
    sh_loc = [r["sh_local"] for r in t_rows]
    sh_ny = [r["sh_ny_etf"] for r in t_rows]
    x = np.arange(len(inds))
    ax.bar(x - 0.18, sh_loc, width=0.35, color="#3fb950", label="Cierre Local M1 (CET/JST/AEST)")
    ax.bar(x + 0.18, sh_ny, width=0.35, color="#58a6ff", label="Proxy ETF NY (09:35–15:55 ET)")
    for i in range(len(x)):
        ax.text(x[i], max(sh_loc[i], sh_ny[i]) + 0.04, f"ρ={t_rows[i]['corr_ops']:.2f}", ha="center", va="bottom", fontsize=8.5, color=TXT)
    ax.set_xticks(x)
    ax.set_xticklabels(inds)
    ax.set_ylim(0, max(sh_loc + sh_ny) + 0.25)
    ax.set_ylabel("Sharpe anualizado (M1 2016–2026-09)")
    ax.set_title("B. §1.2 — TEMPORADA: Horario Local vs ETFs en NY (IBKR)")
    ax.grid(True, axis="y")
    ax.legend(loc="upper right", fontsize=8.5, facecolor=BG, edgecolor=GRID)

    # Panel C: §1.2 Cripto Post-Only Fill Rate y Sharpe por Perfil
    ax = axes[1, 0]
    perf = ej["postonly_cripto"]["perfiles_combo"]
    p_names = ["Lighter\n0 bps", "PostOnly 15m\n+Fallback", "Binance BNB\nPostOnly", "Binance\nTaker", "Stress\n40 bps"]
    p_keys = ["combo_50_50_lighter_postonly", "protocolo_postonly_15m_fallback", "combo_50_50_binance_bnb_postonly", "combo_50_50_binance_taker", "combo_50_50_stress_40bps"]
    sh_tot = [perf[k]["sh_total"] for k in p_keys]
    sh_ho = [perf[k]["sh_holdout"] for k in p_keys]
    xp = np.arange(len(p_names))
    ax.bar(xp - 0.18, sh_tot, width=0.35, color="#a371f7", label="Sharpe Total (DESC+REP+HO)")
    ax.bar(xp + 0.18, sh_ho, width=0.35, color="#3fb950", label="Sharpe HOLDOUT A5 (18m)")
    ax.set_xticks(xp)
    ax.set_xticklabels(p_names, fontsize=8.5)
    ax.set_ylabel("Sharpe anualizado")
    ax.set_title(f"C. §1.2 — Cripto Combo: Fill 15m (0 bps) = {ej['postonly_cripto']['offsets']['0.0']['fill_15m_pct']:.1f}%")
    ax.grid(True, axis="y")
    ax.legend(loc="upper right", fontsize=8.5, facecolor=BG, edgecolor=GRID)

    # Panel D: §1.4 Frente Defensivo / No-Equity (51m DESC+REP)
    ax = axes[1, 1]
    pr_d = defens["pruebas"]
    s_tom = pd.Series({int(m): float(v) for m, v in pr_d["TOM_DURACION_4"]["serie_51m"].items()}).sort_index()
    s_fomc = pd.Series({int(m): float(v) for m, v in pr_d["PRE_FOMC_NO_EQUITY_6"]["serie_51m"].items()}).sort_index()
    ax.plot(np.arange(len(s_fomc)), (s_fomc / max(float(s_fomc.std(ddof=1)), 1e-6)).cumsum().to_numpy(float),
            color="#58a6ff", lw=2.2, label=f"PRE_FOMC_NO_EQUITY_6 BH (DR Sh {pr_d['PRE_FOMC_NO_EQUITY_6']['dr_sh']:.2f}, q={pr_d['PRE_FOMC_NO_EQUITY_6']['q_bh']:.3f})")
    ax.plot(np.arange(len(s_tom)), (s_tom / max(float(s_tom.std(ddof=1)), 1e-6)).cumsum().to_numpy(float),
            color="#d29922", lw=2.0, label=f"TOM_DURACION_4 (DR Sh {pr_d['TOM_DURACION_4']['dr_sh']:.2f}, cola IBS={pr_d['TOM_DURACION_4']['marginal']['corr_cola_ibs']:+.2f})")
    ax.axhline(0.0, color=MUTED, ls="--", lw=1.0)
    lbls_d = [str(x) for x in s_fomc.index]
    std_idx = max(len(lbls_d) // 6, 1)
    ax.set_xticks(np.arange(0, len(lbls_d), std_idx))
    ax.set_xticklabels([lbls_d[i] for i in range(0, len(lbls_d), std_idx)], rotation=25)
    ax.set_title("D. §1.4 — Frente Defensivo / No-Equity (51m DESC+REP)")
    ax.set_ylabel("z mensual acumulado")
    ax.grid(True)
    ax.legend(loc="upper left", fontsize=8.5, facecolor=BG, edgecolor=GRID)

    plt.tight_layout(rect=[0, 0, 1, 0.95])
    dest = out_path if out_path is not None else (ART / "arquitectura_y_analisis_20261214.png")
    fig.savefig(dest, dpi=160)
    plt.close(fig)
    print("Guardado:", dest)
    return dest


if __name__ == "__main__":
    graficar_resumen_20261214()
