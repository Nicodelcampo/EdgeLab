#!/usr/bin/env python3
"""Módulo 2 (`META_SIMULADOR_EDGELAB`): Máquina del Tiempo (7 orígenes 2012..2024), competencia de protocolos y 4 ejes de N."""
from __future__ import annotations

import json
import shutil
import sys
import time
from pathlib import Path

try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    import matplotlib
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/metasimu_m2_n_y_protocolos.py") from _e
matplotlib.use("Agg")
try:  # dependencia opcional fuera del lock (tests/test_dependencias_lock.py)
    import matplotlib.pyplot as plt
except ImportError as _e:  # pragma: no cover
    raise SystemExit(f"falta {_e.name}: instalalo para usar tools/metasimu_m2_n_y_protocolos.py") from _e
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "tools") not in sys.path:
    sys.path.insert(0, str(ROOT / "tools"))

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.metasimu import CACHE_DIR, OUT_DIR, PRE_PATH  # noqa: E402
from edgelab.metasimu.datos import verificar_universo_sin_holdout  # noqa: E402
from edgelab.metasimu.maquina_tiempo import (  # noqa: E402
    ORIGENES_INT,
    _add_months_int,
    _sub_years_int,
    compute_col_stats,
    eval_portfolio,
    greedy_decorr_select,
    run_protocol_at_origin,
)
from registro_global import exigir_contada  # noqa: E402

ART_PNG = Path(r"C:\Users\nicoc\.gemini\antigravity\brain\417d395c-1bd7-4157-b782-277352881af1\m2_leyes_n_y_protocolos.png")


def _agg_origin_rows(rows: list[dict]) -> dict:
    if not rows:
        return {}
    keys = ["n_sel", "n_eff", "sh_is", "sh_oos", "sh_oos_2x", "retention", "oos_pos", "fdr_oos", "mdd10_oos"]
    out = {}
    for k in keys:
        vals = [float(r[k]) for r in rows]
        out[k] = round(float(np.mean(vals)), 3)
    out["p10_sh_oos"] = round(float(np.percentile([r["sh_oos"] for r in rows], 10)), 3)
    out["n_origenes"] = len(rows)
    return out


def main() -> int:
    exigir_contada(PRE_PATH)
    t0 = time.time()
    cat = pd.read_parquet(CACHE_DIR / "catalogo_v1.parquet")
    z = np.load(CACHE_DIR / "universo_base_v1.npz")
    fechas_int = z["fechas_int"].astype(np.int64)
    mask_dr = z["mask_dr"].astype(bool)
    R1 = z["R1"].astype(np.float32)
    R2 = z["R2"].astype(np.float32)
    TR = z["TR"].astype(np.float32)

    verificar_universo_sin_holdout(fechas_int, mask_dr)
    blq_arr = np.asarray([a5_bloque(int(f)) for f in fechas_int])

    gens = {
        "GEN_EDGELAB_PRIOR": (~cat["is_null"].to_numpy()) & cat["is_edgelab_prior"].to_numpy(),
        "GEN_NEUTRO": ~cat["is_null"].to_numpy(),
        "GEN_NULO": cat["is_null"].to_numpy(),
    }
    protos = ("P1_Naive_IS", "P2_Split_Chrono", "P3_Interleaved_A5", "P4_MultiAsset_Transfer", "P5_EdgeLab_Full")

    # --------------------------------------------------------------------------------------------- 2A. 5 Protocolos x 3 Generadores
    exp2a: dict[str, dict] = {g: {} for g in gens}
    exp2a_by_origin = []
    for gname, gmask in gens.items():
        for pr in protos:
            rows = []
            for org in ORIGENES_INT:
                res = run_protocol_at_origin(pr, cat, gmask, R1, R2, TR, fechas_int, mask_dr, blq_arr, org)
                rows.append(res)
                exp2a_by_origin.append({"generador": gname, "protocolo": pr, "origen": org, **res})
            exp2a[gname][pr] = _agg_origin_rows(rows)

    # --------------------------------------------------------------------------------------------- 2B. 4 Ejes de N
    mask_real = gens["GEN_NEUTRO"]
    mask_prior = gens["GEN_EDGELAB_PRIOR"]

    # Cache stats por origen para 2B
    k_grid = (1, 2, 3, 5, 10, 15, 25, 50, 100)
    methods_k = ("TopK_Naive", "Greedy_Decorr", "Arch_Balanced", "Ensemble_NoValid_08_20")
    eje1 = {m: {str(k): [] for k in k_grid} for m in methods_k}

    # Eje 2: N_trades buckets + H1 vs D1 scaling
    buckets = ("<25", "25-80", "80-200", ">200")
    eje2_buckets = {b: [] for b in buckets}
    tf_k_grid = (1, 3, 5, 10, 25, 50)
    eje2_tf = {("H1", k): [] for k in tf_k_grid} | {("D1", k): [] for k in tf_k_grid}

    # Eje 3: N_assets (5 sorteos deterministas por origen)
    asset_pool = sorted(cat.loc[mask_real & (~cat["is_multi_asset"]), "asset_key"].unique().tolist())
    n_assets_grid = (1, 3, 6, 12, len(asset_pool))
    eje3 = {str(na): [] for na in n_assets_grid}

    # Eje 4: N_time (ventana IS previa)
    w_grid = (2, 4, 6, 10, 99)
    eje4 = {("2y" if w == 2 else "4y" if w == 4 else "6y" if w == 6 else "10y" if w == 10 else "Expanding"): [] for w in w_grid}

    arch_list = ("MEAN_REV", "TREND_BO", "VOL_REGIME", "CALENDAR_SESS", "CROSS_ASSET")

    for oi, org in enumerate(ORIGENES_INT):
        is_m = (fechas_int < org) & mask_dr
        oos_end = min(_add_months_int(org, 24), 20261001)
        oos_m = (fechas_int >= org) & (fechas_int < oos_end) & mask_dr

        st_is = compute_col_stats(R1, TR, is_m, fechas_int, min_days=180)
        st_oos = compute_col_stats(R1, TR, oos_m, fechas_int, min_days=120)
        st_oos2 = compute_col_stats(R2, TR, oos_m, fechas_int, min_days=120)
        t_is = st_is["t"].to_numpy()
        ok_is = st_is["ok"].to_numpy()

        # Eje 1 sobre GEN_EDGELAB_PRIOR
        pool_prior = np.flatnonzero(mask_prior & ok_is & (t_is > 0.5))
        pool_prior_ord = pool_prior[np.argsort(-t_is[pool_prior])]
        pool_decorr = greedy_decorr_select(pool_prior, t_is, R1[is_m], max_corr=0.25, max_k=100)
        pool_noval = np.flatnonzero(mask_real & ok_is & (t_is >= 0.8) & (t_is < 2.0))
        pool_noval_ord = pool_noval[np.argsort(-t_is[pool_noval])]

        # Arch-Balanced ranking (round-robin por archetype sobre pool_prior_ord)
        arch_queues = {a: [int(i) for i in pool_prior_ord if cat["archetype"].iloc[i] == a] for a in arch_list}
        arch_ord: list[int] = []
        idx_q = {a: 0 for a in arch_list}
        while len(arch_ord) < len(pool_prior_ord):
            added = False
            for a in arch_list:
                if idx_q[a] < len(arch_queues[a]):
                    arch_ord.append(arch_queues[a][idx_q[a]])
                    idx_q[a] += 1
                    added = True
            if not added:
                break
        arch_ord_arr = np.asarray(arch_ord, dtype=np.int64)

        for k in k_grid:
            eje1["TopK_Naive"][str(k)].append(eval_portfolio(pool_prior_ord[:k], R1, R2, is_m, oos_m, st_oos))
            eje1["Greedy_Decorr"][str(k)].append(eval_portfolio(pool_decorr[:k], R1, R2, is_m, oos_m, st_oos))
            eje1["Arch_Balanced"][str(k)].append(eval_portfolio(arch_ord_arr[:k], R1, R2, is_m, oos_m, st_oos))
            eje1["Ensemble_NoValid_08_20"][str(k)].append(eval_portfolio(pool_noval_ord[:k], R1, R2, is_m, oos_m, st_oos))

        # Eje 2: Buckets individuales de N_trades (sobre candidatos t_IS >= 0.8)
        tr_yr = st_is["tr_yr"].to_numpy()
        for j in np.flatnonzero(mask_real & ok_is & (t_is >= 0.8) & st_oos["ok"].to_numpy()):
            v = float(tr_yr[j])
            b = "<25" if v < 25 else "25-80" if v <= 80 else "80-200" if v <= 200 else ">200"
            sh_i = float(st_is["sh"].iloc[j])
            sh_o1 = float(st_oos["sh"].iloc[j])
            sh_o2 = float(st_oos2["sh"].iloc[j])
            eje2_buckets[b].append({"sh_is": sh_i, "sh_oos_1x": sh_o1, "sh_oos_2x": sh_o2, "oos_pos": float(sh_o1 > 0)})

        # Eje 2: Escala H1 alta frecuencia vs D1 swing (t_IS >= 0.8, greedy decorr <= 0.35)
        h1_cand = np.flatnonzero(mask_real & ok_is & (t_is >= 0.8) & (cat["timeframe"].to_numpy() == "H1"))
        d1_cand = np.flatnonzero(mask_real & ok_is & (t_is >= 0.8) & (cat["timeframe"].to_numpy() == "D1"))
        h1_sel = greedy_decorr_select(h1_cand, t_is, R1[is_m], max_corr=0.35, max_k=50)
        d1_sel = greedy_decorr_select(d1_cand, t_is, R1[is_m], max_corr=0.35, max_k=50)
        for k in tf_k_grid:
            eje2_tf[("H1", k)].append(eval_portfolio(h1_sel[:k], R1, R2, is_m, oos_m, st_oos))
            eje2_tf[("D1", k)].append(eval_portfolio(d1_sel[:k], R1, R2, is_m, oos_m, st_oos))

        # Eje 3: N_assets
        rng = np.random.default_rng(20261128 + oi)
        for na in n_assets_grid:
            draws = 1 if na == len(asset_pool) else 5
            for _ in range(draws):
                chosen_assets = set(asset_pool) if na == len(asset_pool) else set(rng.choice(asset_pool, size=na, replace=False).tolist())
                cand_a = np.flatnonzero(mask_prior & ok_is & (t_is >= 1.2) & cat["asset_key"].isin(chosen_assets).to_numpy())
                sel_a = greedy_decorr_select(cand_a, t_is, R1[is_m], max_corr=0.30, max_k=25)
                eje3[str(na)].append(eval_portfolio(sel_a, R1, R2, is_m, oos_m, st_oos))

        # Eje 4: N_time (W años previos)
        for w, lbl in ((2, "2y"), (4, "4y"), (6, "6y"), (10, "10y"), (99, "Expanding")):
            w_start = _sub_years_int(org, w)
            m_w = (fechas_int >= w_start) & (fechas_int < org) & mask_dr
            if int(m_w.sum()) < 220:
                continue
            st_w = compute_col_stats(R1, TR, m_w, fechas_int, min_days=min(180, int(m_w.sum()) - 20))
            cand_w = np.flatnonzero(mask_prior & st_w["ok"].to_numpy() & (st_w["t"].to_numpy() >= 1.2))
            sel_w = greedy_decorr_select(cand_w, st_w["t"].to_numpy(), R1[m_w], max_corr=0.25, max_k=25)
            eje4[lbl].append(eval_portfolio(sel_w, R1, R2, m_w, oos_m, st_oos))

    eje1_agg = {m: {str(k): _agg_origin_rows(eje1[m][str(k)]) for k in k_grid} for m in methods_k}
    eje2_b_agg = {
        b: {
            "n_obs": len(v),
            "sh_is": round(float(np.mean([x["sh_is"] for x in v])), 3) if v else 0.0,
            "sh_oos_1x": round(float(np.mean([x["sh_oos_1x"] for x in v])), 3) if v else 0.0,
            "sh_oos_2x": round(float(np.mean([x["sh_oos_2x"] for x in v])), 3) if v else 0.0,
            "p_oos_pos": round(float(np.mean([x["oos_pos"] for x in v])), 3) if v else 0.0,
        }
        for b, v in eje2_buckets.items()
    }
    eje2_tf_agg = {
        tf: {str(k): _agg_origin_rows(eje2_tf[(tf, k)]) for k in tf_k_grid}
        for tf in ("H1", "D1")
    }
    eje3_agg = {str(na): _agg_origin_rows(eje3[str(na)]) for na in n_assets_grid}
    eje4_agg = {lbl: _agg_origin_rows(rows) for lbl, rows in eje4.items()}

    out = {
        "origenes": list(ORIGENES_INT),
        "exp2a_protocolos": exp2a,
        "exp2b_eje1_n_strats": eje1_agg,
        "exp2b_eje2_buckets": eje2_b_agg,
        "exp2b_eje2_tf_scaling": eje2_tf_agg,
        "exp2b_eje3_n_assets": eje3_agg,
        "exp2b_eje4_n_time": eje4_agg,
        "elapsed_s": round(time.time() - t0, 1),
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUT_DIR / "M2_RESULTADOS.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")

    # --------------------------------------------------------------------------------------------- Gráfico 2x2 M2
    plt.rcParams.update({"figure.facecolor": "#fff", "axes.facecolor": "#fafafa", "axes.grid": True, "grid.alpha": 0.3, "font.size": 8.8})
    fig, axes = plt.subplots(2, 2, figsize=(14.5, 9.2), dpi=150)
    fig.suptitle("Meta-Simulador EdgeLab (2012-2026-09, 7 Orígenes) — Leyes de N y Protocolos", fontsize=12.5, fontweight="bold", y=0.98)

    # Panel A: 5 Protocolos x 3 Generadores
    ax = axes[0, 0]
    x = np.arange(len(protos))
    w_bar = 0.25
    for gi, (gn, col) in enumerate([("GEN_EDGELAB_PRIOR", "#198754"), ("GEN_NEUTRO", "#0d6efd"), ("GEN_NULO", "#dc3545")]):
        vals = [exp2a[gn][p]["sh_oos"] for p in protos]
        ax.bar(x + (gi - 1) * w_bar, vals, width=w_bar, color=col, label=gn, edgecolor="#333", linewidth=0.5)
    ax.axhline(0, color="#222", lw=0.9)
    ax.set_xticks(x)
    ax.set_xticklabels(["P1 Naive", "P2 Chrono", "P3 A5", "P4 MultiAct", "P5 Full"], fontsize=8)
    ax.set_ylabel("Sharpe OOS medio (24m futuros)")
    ax.set_ylim(-0.25, max(0.95, max(exp2a[g][p]["sh_oos"] for g in gens for p in protos) * 1.25))
    ax.set_title("A. PROTOCOLOS x GENERADORES (ciegos al futuro)", fontweight="bold")
    ax.legend(loc="upper right", fontsize=7.5)

    # Panel B: Curva de N_strats (K = 1..100)
    ax = axes[0, 1]
    for mn, col, ls in [
        ("Greedy_Decorr", "#198754", "-"),
        ("Arch_Balanced", "#0d6efd", "--"),
        ("TopK_Naive", "#fd7e14", ":"),
        ("Ensemble_NoValid_08_20", "#6f42c1", "-."),
    ]:
        ys = [eje1_agg[mn][str(k)]["sh_oos"] for k in k_grid]
        ax.plot(k_grid, ys, marker="o", ms=4, lw=1.9, ls=ls, color=col, label=mn)
    ax.set_xscale("log")
    ax.set_xticks(k_grid)
    ax.set_xticklabels([str(k) for k in k_grid], fontsize=7.5)
    ax.set_xlabel("Cantidad de estrategias K en cartera (escala log)")
    ax.set_ylabel("Sharpe OOS medio (7 orígenes)")
    ax.set_title("B. EJE 1 (N_strats): Escala K=1..100 (incl. 0.8<=t<2.0)", fontweight="bold")
    ax.legend(fontsize=7.3)

    # Panel C: H1 Alta Frecuencia vs D1 Swing (1x vs 2x costo)
    ax = axes[1, 0]
    for tf, col in [("H1", "#0d6efd"), ("D1", "#198754")]:
        y1 = [eje2_tf_agg[tf][str(k)]["sh_oos"] for k in tf_k_grid]
        y2 = [eje2_tf_agg[tf][str(k)]["sh_oos_2x"] for k in tf_k_grid]
        ax.plot(tf_k_grid, y1, marker="o", lw=2.0, color=col, label=f"{tf} (1x fricción)")
        ax.plot(tf_k_grid, y2, marker="x", lw=1.5, ls="--", color=col, alpha=0.75, label=f"{tf} (2x estrés)")
    ax.axhline(0, color="#222", lw=0.8)
    ax.set_xticks(tf_k_grid)
    ax.set_xlabel("K estrategias decorrelacionadas en cartera")
    ax.set_ylabel("Sharpe OOS medio")
    ax.set_title("C. EJE 2 (N_trades): Intradía H1 vs Swing D1 (1x y 2x fricción)", fontweight="bold")
    ax.legend(fontsize=7.3)

    # Panel D: N_assets vs N_time
    ax = axes[1, 1]
    xa = np.arange(len(n_assets_grid))
    ya = [eje3_agg[str(na)]["sh_oos"] for na in n_assets_grid]
    pa = [eje3_agg[str(na)]["oos_pos"] * 100 for na in n_assets_grid]
    ax.bar(xa - 0.18, ya, width=0.35, color="#20c997", edgecolor="#333", label="Sh OOS vs N_assets")
    ax.set_xticks(xa)
    ax.set_xticklabels([f"{na} act." for na in n_assets_grid], fontsize=8)
    ax.set_ylabel("Sharpe OOS medio")
    ax.set_title("D. EJES 3 y 4: N_assets (barras) y P(OOS>0)% (línea)", fontweight="bold")
    ax2 = ax.twinx()
    ax2.plot(xa, pa, color="#0d6efd", marker="s", lw=1.8, label="P(OOS > 0) %")
    ax2.set_ylim(0, 105)
    ax2.set_ylabel("P(OOS > 0) %")
    ax2.grid(False)
    ax.legend(loc="upper left", fontsize=7.5)
    ax2.legend(loc="lower right", fontsize=7.5)

    plt.tight_layout(rect=[0.01, 0.01, 0.99, 0.95])
    fig.savefig(OUT_DIR / "m2_leyes_n_y_protocolos.png", dpi=150)
    plt.close(fig)
    shutil.copy2(OUT_DIR / "m2_leyes_n_y_protocolos.png", ART_PNG)

    # --------------------------------------------------------------------------------------------- Markdown M2
    md = [
        "# Módulo 2 — La Máquina del Tiempo (`2012–2026-09`): Leyes de `N` y Competencia de Protocolos",
        "",
        "Estado: RESULTADO — `15` pruebas pre-registradas en [PREREGISTRO.md](PREREGISTRO.md) sobre `7` orígenes (`2012..2024`). **`HOLDOUT A5` y `TERMINAL >= 2026-10-01` sellados (`NaN`).**",
        "",
        "![Leyes de N y Protocolos](m2_leyes_n_y_protocolos.png)",
        "",
        "## 1. Competencia de 5 Protocolos × 3 Generadores (`OOS 24m` medio sobre 7 orígenes)",
        "| Generador | Protocolo | `N sel` | `N_eff` | `Sh IS` | **`Sh OOS (1x)`** | `Sh OOS (2x)` | `Retención` | `P(OOS>0)` | `FDR OOS` | `MDD@10%` |",
        "| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ]
    for gn in gens:
        for pr in protos:
            r = exp2a[gn][pr]
            md.append(
                f"| `{gn}` | `{pr}` | `{r['n_sel']}` | `{r['n_eff']}` | `{r['sh_is']}` | **`{r['sh_oos']}`** | `{r['sh_oos_2x']}` | `{r['retention']}` | `{r['oos_pos']}` | `{r['fdr_oos']}` | `{r['mdd10_oos']}%` |"
            )

    md.extend([
        "",
        "## 2. Eje 1 (`N_strats`): Escala `K = 1 .. 100` (incluyendo estrategias no validadas individualmente `0.8 <= t_IS < 2.0`)",
        "| Método | `K=1 Sh` | `K=5 Sh` | `K=10 Sh` | `K=25 Sh` | `K=50 Sh` | `K=100 Sh` | `K=25 P(OOS>0)` | `K=50 p10 Sh` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for mn in methods_k:
        md.append(
            f"| `{mn}` | `{eje1_agg[mn]['1']['sh_oos']}` | `{eje1_agg[mn]['5']['sh_oos']}` | `{eje1_agg[mn]['10']['sh_oos']}` | "
            f"**`{eje1_agg[mn]['25']['sh_oos']}`** | **`{eje1_agg[mn]['50']['sh_oos']}`** | `{eje1_agg[mn]['100']['sh_oos']}` | "
            f"`{eje1_agg[mn]['25']['oos_pos']}` | `{eje1_agg[mn]['50']['p10_sh_oos']}` |"
        )

    md.extend([
        "",
        "## 3. Eje 2 (`N_trades`): Frecuencia individual y escalado `H1` Alta Frecuencia vs `D1` Swing",
        "| Cubeta Trades/Año | `N obs` | `Sh IS medio` | `Sh OOS (1x)` | `Sh OOS (2x)` | `P(OOS > 0)` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for b in buckets:
        v = eje2_b_agg[b]
        md.append(f"| `{b}` | `{v['n_obs']}` | `{v['sh_is']}` | `{v['sh_oos_1x']}` | `{v['sh_oos_2x']}` | `{v['p_oos_pos']}` |")

    md.extend([
        "",
        "| Cartera Timeframe | `K=1 (1x/2x)` | `K=10 (1x/2x)` | `K=25 (1x/2x)` | **`K=50 (1x/2x)`** | `K=50 N_eff` | `K=50 P(OOS>0)` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for tf in ("H1", "D1"):
        t = eje2_tf_agg[tf]
        md.append(
            f"| `{tf}` | `{t['1']['sh_oos']} / {t['1']['sh_oos_2x']}` | `{t['10']['sh_oos']} / {t['10']['sh_oos_2x']}` | "
            f"`{t['25']['sh_oos']} / {t['25']['sh_oos_2x']}` | **`{t['50']['sh_oos']} / {t['50']['sh_oos_2x']}`** | `{t['50']['n_eff']}` | `{t['50']['oos_pos']}` |"
        )

    md.extend([
        "",
        "## 4. Eje 3 (`N_assets`)",
        "| `N_assets` | `N sel` | `N_eff` | **`Sh OOS`** | `P(OOS>0)` | `MDD@10%` |",
        "| :---: | :---: | :---: | :---: | :---: | :---: |",
    ])
    for na in n_assets_grid:
        ea = eje3_agg[str(na)]
        md.append(f"| `{na}` | `{ea['n_sel']}` | `{ea['n_eff']}` | **`{ea['sh_oos']}`** | `{ea['oos_pos']}` | `{ea['mdd10_oos']}%` |")

    md.extend([
        "",
        "## 5. Eje 4 (`N_time`)",
        "| Ventana `N_time` | `N sel` | `N_eff` | **`Sh OOS`** | `P(OOS>0)` | `Retención` |",
        "| :--- | :---: | :---: | :---: | :---: | :---: |",
    ])
    for tk, et in eje4_agg.items():
        md.append(f"| `{tk}` | `{et['n_sel']}` | `{et['n_eff']}` | **`{et['sh_oos']}`** | `{et['oos_pos']}` | `{et['retention']}` |")

    md.extend([
        "",
        "Diagnóstico de grilla: no aplica — barrido walk-forward sobre protocolos congelados P1..P5 y rejilla fija de `K`, `N_assets`, `W` sin optimización en OOS.",
        "Episodios: evaluado sobre `7` orígenes históricos (`2012..2024`, cada uno con `24m` futuros en `DESC+REP` A5); `HOLDOUT A5` (`63m`) sellado en `NaN`.",
        "",
        f"Aporte al referente: cuantifica en {out['elapsed_s']}s el efecto empírico real de `N_strats`, `N_trades`, `N_assets`, `N_time` y `P1..P5` sobre `14` años de historia sin fuga futura.",
    ])
    (OUT_DIR / "M2_LEYES_N_Y_PROTOCOLOS.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"M2 completado en {out['elapsed_s']}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
