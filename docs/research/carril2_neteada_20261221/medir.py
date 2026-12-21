#!/usr/bin/env python3
"""Idea 73: CARRIL2_NETEADA_POR_SESIONES vs IBS10 por sesion solo (solo DESC).

Netea las 16 series congeladas de Carril2_Sell16 cada tarde (18:05 NY) por mercado.
Mientras la suma de pesos de las series abiertas en ese mercado sea > 0, opera la
sesion CME entera (18:05-16:35 NY) pagando friccion canonica en cada reapertura,
tope 1 R/dia entre mercados, empalmes excluidos.

Uso:
  EDGELAB_DATOS=E:\\EdgeLab-rev1206\\data python docs/research/carril2_neteada_20261221/medir.py
"""
from __future__ import annotations

import gc
import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab.sdk import fichas as F  # noqa: E402
from edgelab.sdk import senales as Q  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = Path(__file__).resolve().parent
MERCADOS_5 = ("ES", "NQ", "YM", "RTY", "GC")
MERCADOS_4 = ("ES", "NQ", "YM", "RTY")
SEED = 20261221


def _siempre(M: Q.Mercado) -> dict[str, np.ndarray]:
    n = len(M.ses)
    return dict(activa=np.ones(n, bool), valida=np.ones(n, bool), lado=np.ones(n, float))


def _cargar_sesiones_base(stop_atr: float | None) -> dict[str, pd.DataFrame]:
    """Operaciones base 18:05-16:35 en todas las sesiones limpias DESC de los 5 mercados."""
    tmp_name = "_SIEMPRE_TMP"
    Q.SENALES[tmp_name] = Q.Senal(_siempre, MERCADOS_5, Q.M0, "auxiliar interno")
    try:
        out: dict[str, pd.DataFrame] = {}
        ficha = dict(
            id="base",
            senal=tmp_name,
            mercados=list(MERCADOS_5),
            ventana=["18:05", "16:35"],
            stop_atr=stop_atr,
            empalme="excluye",
        )
        for sym in MERCADOS_5:
            M = Q.cargar(sym, ("DESC",))
            df = F.operar(M, ficha)
            out[sym] = df[["fecha", "bruto", "costo", "R", "R_adv", "stop"]].copy()
            del M
            gc.collect()
        return out
    finally:
        Q.SENALES.pop(tmp_name, None)


def _matriz_pesos(
    fechas: np.ndarray,
    mercados: tuple[str, ...],
    ops: pd.DataFrame,
    pesos: dict[str, float],
    excluir: set[str] | None = None,
) -> pd.DataFrame:
    """Peso causal sumado de series abiertas en [18:05] de cada sesion s: fecha <= s <= fecha_sal."""
    ex = excluir or set()
    idx = pd.Index(fechas, name="fecha")
    W = pd.DataFrame(0.0, index=idx, columns=list(mercados))
    f_arr = fechas.astype(np.int64)
    for row in ops.itertuples(index=False):
        serie = row.serie
        if serie in ex or serie not in pesos:
            continue
        inst = serie.rsplit("_", 1)[1]
        if inst not in W.columns:
            continue
        a = int(np.searchsorted(f_arr, int(row.fecha), side="left"))
        b = int(np.searchsorted(f_arr, int(row.fecha_sal), side="right"))
        if b > a:
            W.iloc[a:b, W.columns.get_loc(inst)] += float(pesos[serie])
    return W


def _evaluar_estrategia(
    nombre: str,
    R_mat: pd.DataFrame,
    B_mat: pd.DataFrame,
    C_mat: pd.DataFrame,
    W_mat: pd.DataFrame,
    proporcional: bool = False,
    reps: int = 400,
) -> tuple[dict[str, Any], pd.Series]:
    """Evalua una cartera diaria con tope de 1 R/dia entre mercados (solo DESC)."""
    cols = list(W_mat.columns)
    R = R_mat.reindex(columns=cols).to_numpy(float)
    B = B_mat.reindex(columns=cols).to_numpy(float)
    C = C_mat.reindex(columns=cols).to_numpy(float)
    W = W_mat.to_numpy(float)
    hay = np.isfinite(R)
    act = (W > 0) & hay
    n_mkt = len(cols)

    if proporcional:
        sw = (W * act).sum(axis=1, keepdims=True)
        # Normaliza por peso total cuando suma > 0 (tope estricto 1 R/dia)
        peso_dia = np.where(sw > 0, (W * act) / np.where(sw > 0, sw, 1.0), 0.0)
    else:
        peso_dia = act.astype(float) / n_mkt

    d_net = (np.nan_to_num(R) * peso_dia).sum(axis=1)
    d_bruto = (np.nan_to_num(B) * peso_dia).sum(axis=1)
    d_costo = (np.nan_to_num(C) * peso_dia).sum(axis=1)
    fechas = W_mat.index.to_numpy(np.int64)
    meses_arr = fechas // 100
    meses = np.unique(meses_arr)
    dias_act = act.any(axis=1)

    m_net = pd.Series(d_net, index=fechas).groupby(meses_arr).sum().reindex(meses).fillna(0.0)
    sh, ic = sharpe_ic90_bloques(m_net.to_numpy(float), seed=SEED)
    p = bootstrap_p_mensual(m_net.to_numpy(float), seed=SEED)

    # Por operacion (peso igual en celdas activas)
    ops_n = int(act.sum())
    op_bruto = float(np.nanmean(B[act])) if ops_n else 0.0
    op_costo = float(np.nanmean(C[act])) if ops_n else 0.0
    op_neto = float(np.nanmean(R[act])) if ops_n else 0.0

    # Placebo por corrimiento circular de calendario de activacion
    rng = np.random.default_rng(SEED)
    pl = []
    R0 = np.nan_to_num(R)
    for k in rng.integers(10, max(len(act) - 10, 11), reps):
        w_sh = np.roll(peso_dia, int(k), axis=0) * hay
        den = float(w_sh.sum())
        if den > 0:
            pl.append(float((R0 * w_sh).sum() / den))
    obs_w = float(d_net.sum() / max(float(peso_dia.sum()), 1e-12))
    p_pl = float((1 + (np.array(pl) >= obs_w).sum()) / (len(pl) + 1)) if pl else 1.0

    def _sub(f_ini: int) -> dict[str, Any]:
        msk = fechas >= f_ini
        if not msk.any():
            return dict(meses=0, dias_act=0, R_mes=0.0, sharpe=0.0, neto_op=0.0, neto_dia=0.0)
        mm = pd.Series(d_net[msk]).groupby(meses_arr[msk]).sum()
        sh_s, _ = sharpe_ic90_bloques(mm.to_numpy(float), seed=SEED)
        a_s = act[msk]
        da_s = dias_act[msk]
        return dict(
            meses=int(len(mm)),
            dias_act=int(da_s.sum()),
            dias_mes=round(float(da_s.sum() / len(mm)), 2),
            R_mes=round(float(mm.mean()), 4),
            sharpe=round(float(sh_s), 2),
            neto_op=round(float(np.nanmean(R[msk][a_s])), 4) if a_s.any() else 0.0,
            neto_dia=round(float(d_net[msk][da_s].mean()), 4) if da_s.any() else 0.0,
        )

    por_mkt = {}
    for j, col in enumerate(cols):
        aj = act[:, j]
        if aj.any():
            por_mkt[col] = dict(
                ops=int(aj.sum()),
                neto=round(float(np.nanmean(R[aj, j])), 4),
                costo=round(float(np.nanmean(C[aj, j])), 4),
            )

    anios = pd.Series(d_net).groupby(fechas // 10000).sum()
    peor_mes = round(float(m_net.min()), 4)
    peor_dia = round(float(d_net.min()), 4)

    res = dict(
        nombre=nombre,
        ops=ops_n,
        dias=int(dias_act.sum()),
        dias_mes=round(float(dias_act.sum() / len(meses)), 2),
        exposicion_media_r=round(float(peso_dia.sum(axis=1).mean()), 4),
        bruto_op=round(op_bruto, 4),
        costo_op=round(op_costo, 4),
        neto_op=round(op_neto, 4),
        neto_dia=round(float(d_net[dias_act].mean()), 4) if dias_act.any() else 0.0,
        costo_dia=round(float(d_costo[dias_act].mean()), 4) if dias_act.any() else 0.0,
        R_mes=round(float(m_net.mean()), 4),
        sharpe=round(float(sh), 2),
        ic90=[round(float(v), 2) for v in ic],
        p=round(float(p), 4),
        p_placebo=round(p_pl, 4),
        peor_mes=peor_mes,
        peor_dia=peor_dia,
        anios_pos=f"{int((anios > 0).sum())}/{len(anios)}",
        desde_2018=_sub(20180101),
        desde_2022=_sub(20220101),
        por_mercado=por_mkt,
    )
    return res, m_net


def _contraste_pareado(a: pd.Series, b: pd.Series) -> dict[str, Any]:
    idx = a.index.union(b.index)
    xa = a.reindex(idx).fillna(0.0).to_numpy(float)
    xb = b.reindex(idx).fillna(0.0).to_numpy(float)
    d = xa - xb
    sd = float(d.std(ddof=1))
    t = float(d.mean() / (sd / math.sqrt(len(d)))) if sd > 0 else 0.0
    corr = float(np.corrcoef(xa, xb)[0, 1]) if (xa.std() > 0 and xb.std() > 0) else 0.0
    d18 = d[idx.to_numpy() >= 201801]
    d22 = d[idx.to_numpy() >= 202201]
    return dict(
        meses=int(len(d)),
        dif_R_mes=round(float(d.mean()), 4),
        t=round(t, 2),
        p=round(float(bootstrap_p_mensual(d, seed=SEED)), 4),
        corr_mensual=round(corr, 3),
        dif_R_mes_desde_2018=round(float(d18.mean()), 4) if len(d18) else 0.0,
        dif_R_mes_desde_2022=round(float(d22.mean()), 4) if len(d22) else 0.0,
    )


def main() -> int:
    pesos = json.loads(
        (ROOT / "docs/research/canasta_amplia_20261127/PESOS_CARRIL2_SELLADA.json").read_text(encoding="utf-8")
    )
    h3 = pd.read_csv(
        ROOT / "docs/research/confianza_sin_forward_20261127/OPS_H3_PLACEBO.csv.gz",
        usecols=["fecha", "fecha_sal", "tipo", "serie", "bloque"],
    )
    # Solo operaciones de regla/control; las sesiones evaluadas se filtran estrictamente a DESC.
    h3_reg = h3[(h3.tipo == "regla") & (h3.bloque == "DESC")].copy()
    h3_ctl = h3[(h3.tipo == "control") & (h3.bloque == "DESC")].copy()

    # IBS10 por sesion desde el motor oficial de fichas
    f_ibs_sin = dict(id="IBS10_SIN", senal="IBS10", mercados=list(MERCADOS_4), ventana=["18:05", "16:35"], empalme="excluye")
    f_ibs_15 = dict(id="IBS10_15", senal="IBS10", mercados=list(MERCADOS_4), ventana=["18:05", "16:35"], stop_atr=1.5, empalme="excluye")
    ops_ibs = F.operaciones([f_ibs_sin, f_ibs_15], ("DESC",), procesos=1)

    resultados: dict[str, Any] = {}
    contrastes: dict[str, Any] = {}
    solapamiento: dict[str, Any] = {}

    for tag, stop in (("SIN_STOP", None), ("STOP_15", 1.5)):
        base = _cargar_sesiones_base(stop)
        R_mat = pd.DataFrame({s: d.set_index("fecha")["R"] for s, d in base.items()}).sort_index()
        B_mat = pd.DataFrame({s: d.set_index("fecha")["bruto"] for s, d in base.items()}).sort_index()
        C_mat = pd.DataFrame({s: d.set_index("fecha")["costo"] for s, d in base.items()}).sort_index()
        fechas = R_mat.index.to_numpy(np.int64)

        df_ibs = ops_ibs["IBS10_SIN" if stop is None else "IBS10_15"]
        W_ibs = (
            df_ibs[df_ibs.clase == "EVENTO"]
            .assign(v=1.0)
            .pivot_table(index="fecha", columns="mercado", values="v", aggfunc="max", fill_value=0.0)
            .reindex(index=R_mat.index, columns=list(MERCADOS_4))
            .fillna(0.0)
        )
        W_reg5 = _matriz_pesos(fechas, MERCADOS_5, h3_reg, pesos)
        W_reg4 = _matriz_pesos(fechas, MERCADOS_4, h3_reg, pesos)
        W_sin_ibs = _matriz_pesos(fechas, MERCADOS_5, h3_reg, pesos, excluir={"C2_IBS_ES", "C2_IBS_NQ"})
        W_ctl5 = _matriz_pesos(fechas, MERCADOS_5, h3_ctl, pesos)

        specs = [
            (f"IBS10_SOLO__{tag}", W_ibs, False),
            (f"CARRIL2_BIN_5M__{tag}", W_reg5, False),
            (f"CARRIL2_PROP_5M__{tag}", W_reg5, True),
            (f"CARRIL2_BIN_4IDX__{tag}", W_reg4, False),
            (f"CARRIL2_SIN_IBS__{tag}", W_sin_ibs, False),
            (f"CONTROL_N_BIN_5M__{tag}", W_ctl5, False),
        ]
        series_m: dict[str, pd.Series] = {}
        for nm, Wm, prop in specs:
            res, sm = _evaluar_estrategia(nm, R_mat, B_mat, C_mat, Wm, proporcional=prop)
            resultados[nm] = res
            series_m[nm] = sm

        base_m = series_m[f"IBS10_SOLO__{tag}"]
        for nm, sm in series_m.items():
            if nm != f"IBS10_SOLO__{tag}":
                contrastes[f"{nm} - IBS10_SOLO__{tag}"] = _contraste_pareado(sm, base_m)
        contrastes[f"CARRIL2_BIN_5M__{tag} - CONTROL_N_BIN_5M__{tag}"] = _contraste_pareado(
            series_m[f"CARRIL2_BIN_5M__{tag}"], series_m[f"CONTROL_N_BIN_5M__{tag}"]
        )

        # Solapamiento y dias de Carril2 SIN IBS10
        d_ibs = (W_ibs > 0).any(axis=1)
        d_c2 = (W_reg5 > 0).any(axis=1)
        d_solo_c2 = d_c2 & ~d_ibs
        W_solo_c2 = W_reg5.copy()
        W_solo_c2.loc[d_ibs] = 0.0
        r_solo_c2, _ = _evaluar_estrategia(f"C2_DIAS_SIN_IBS__{tag}", R_mat, B_mat, C_mat, W_solo_c2, proporcional=False)
        solapamiento[tag] = dict(
            dias_ibs=int(d_ibs.sum()),
            dias_c2=int(d_c2.sum()),
            dias_ambos=int((d_ibs & d_c2).sum()),
            pct_dias_ibs_en_c2=round(float((d_ibs & d_c2).sum() / max(int(d_ibs.sum()), 1)), 3),
            pct_dias_c2_en_ibs=round(float((d_ibs & d_c2).sum() / max(int(d_c2.sum()), 1)), 3),
            dias_c2_sin_ibs=int(d_solo_c2.sum()),
            c2_en_dias_sin_ibs=dict(
                ops=r_solo_c2["ops"],
                neto_op=r_solo_c2["neto_op"],
                costo_op=r_solo_c2["costo_op"],
                R_mes=r_solo_c2["R_mes"],
                sharpe=r_solo_c2["sharpe"],
                desde_2018=r_solo_c2["desde_2018"],
                desde_2022=r_solo_c2["desde_2022"],
            ),
        )

    out = dict(
        lote="carril2_neteada_20261221",
        pregunta="Idea 73: ¿Carril2_Sell16 neteada por sesiones (18:05-16:35) agrega ventaja sobre IBS10 por sesion solo?",
        bloque="DESC",
        resultados=resultados,
        contrastes_pareados=contrastes,
        solapamiento=solapamiento,
    )
    (DIR / "MEDIDAS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "Estado: GENERADO (docs/research/carril2_neteada_20261221/medir.py)",
        "",
        "Sólo DESC, sesiones CME 18:05–16:35 con empalmes excluidos, fricción canónica en cada reapertura, tope 1 R/día entre mercados. Nada confirmado.",
        "",
        "| Estrategia | Días/mes | Bruto op | Costo op | Neto op | R/mes | Sharpe | p | p placebo | Desde 2018 Sh (R/m) | Desde 2022 Sh (R/m) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for r in resultados.values():
        d18, d22 = r["desde_2018"], r["desde_2022"]
        lines.append(
            f"| {r['nombre']} | {r['dias_mes']} | {r['bruto_op']:+.3f} | {r['costo_op']:.3f} | {r['neto_op']:+.3f} | "
            f"{r['R_mes']:+.3f} | {r['sharpe']:.2f} | {r['p']:.3f} | {r['p_placebo']:.3f} | "
            f"{d18['sharpe']:.2f} ({d18['R_mes']:+.3f}) | {d22['sharpe']:.2f} ({d22['R_mes']:+.3f}) |"
        )
    lines += [
        "",
        "| Contraste pareado mensual | Dif R/mes | t | p | Corr | Dif 2018+ | Dif 2022+ |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for k, c in contrastes.items():
        lines.append(
            f"| {k} | {c['dif_R_mes']:+.3f} | {c['t']:+.2f} | {c['p']:.3f} | {c['corr_mensual']:+.3f} | "
            f"{c['dif_R_mes_desde_2018']:+.3f} | {c['dif_R_mes_desde_2022']:+.3f} |"
        )
    (DIR / "TABLA.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    print("\nSOLAPAMIENTO:", json.dumps(solapamiento, indent=1, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
