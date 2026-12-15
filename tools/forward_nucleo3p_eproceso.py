#!/usr/bin/env python3
"""§1.3 — Calibración (< 2026-10-01) y Runner de Monitoreo TERMINAL (>= 2026-10-01) con e-proceso para el Núcleo 3P.

Patas vigiladas:
  - `IBS_US2` (`DIA` / `IWM` o `YM` / `RTY`, exceso sobre caja K66 / futuros)
  - `TEMPORADA_INTL4` (`DEUIDXEUR`, `FRAIDXEUR`, `JPNIDXJPY`, `AUSIDXAUD`)
  - `CRIPTO_COMBO` (`50% 1D + 50% 4H` market-neutral)
  - `IBS_DEUIDXEUR` (pata DAX para Kaggle con `edgelab-holdout-sellado/DEUIDXEUR`)

Gobernanza:
  - `calibrar` lee exclusivamente `DESC` y `REP` (< 2026-10-01).
  - `correr --espejo <ruta>` corre únicamente en el notebook privado de Kaggle de Nico sobre el espejo sellado;
    imprime y guarda sólo conteos, fechas, hashes y estados (`EDGE / SIN_DECIDIR / SUSPENDER_FUTILIDAD / SUSPENDER_DRAWDOWN`).
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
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

from edgelab import costos  # noqa: E402
from edgelab.funnel.secuencial import EProceso  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1, cargar_sesiones_nt8  # noqa: E402
from edgelab.sdk.stats import bloques_contiguos  # noqa: E402

CALIB_PATH = ROOT / "docs" / "forward" / "CALIBRACION_NUCLEO3P_20261214.json"
FOTO_PATH = ROOT / "docs" / "forward" / "FOTO_NUCLEO3P_202612.json"
SER_CRIPTO = ROOT / "docs" / "research" / "cripto_combo_holdout_a5_20261205" / "SERIES_HOLDOUT_A5.csv.gz"
PRE_REG_COSTOS = ROOT / "docs" / "research" / "holdout_a6_div_ort_20261213" / "PREREGISTRO.md"


def _calibrar_serie_diaria(serie: pd.Series, dias_anio: float = 252.0) -> dict[str, Any]:
    vals = serie.dropna().to_numpy(float)
    sd = float(np.std(vals, ddof=1))
    x = vals / max(sd, 1e-12)
    b = max(8.0, 1.5 * float(np.max(np.abs(x)))) if len(x) else 8.0
    eq = np.cumsum(x)
    pk = np.maximum.accumulate(np.r_[0.0, eq])[1:]
    mdd_x = float(np.max(pk - eq)) if len(eq) else 5.0
    return {
        "n_dias_dev": int(len(x)),
        "sd_diaria": sd,
        "cota_b": round(b, 4),
        "mu_util_x": round(0.30 / math.sqrt(dias_anio), 6),
        "mdd_dev_x": round(mdd_x, 4),
        "dd_corte_x": round(1.5 * max(mdd_x, 3.0), 4),
        "e_edge_umbral": 20.0,
        "e_futilidad_umbral": 10.0,
    }


def _diaria_ibs_dev(syms: tuple[str, ...]) -> pd.Series:
    series = []
    with costos.estimados_permitidos(PRE_REG_COSTOS):
        frics = {s: costos.friccion_rt_puntos(s, "base") for s in syms}
    for sym in syms:
        s = cargar_sesiones_nt8(sym, bloques=("DESC", "REP"))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        emp = s["empalme"].to_numpy(bool)
        c, h, l, atr = s["c"].to_numpy(float), s["h"].to_numpy(float), s["l"].to_numpy(float), s["atr"].to_numpy(float)
        v = np.where((h - l) > 0, (c - l) / np.where((h - l) > 0, h - l, 1.0), np.nan)
        r_d = np.zeros(len(fe), dtype=float)
        d = 0
        while d < len(fe) - 1:
            if np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0:
                e = next((j for j in range(d + 1, min(d + 10, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), min(d + 10, len(fe) - 1))
                if bid[e] == bid[d] and blq[e] == blq[d] and (not emp[d : e + 1].any()):
                    for k in range(d + 1, e + 1):
                        r_d[k] += (c[k] - c[k - 1]) / atr[d]
                    r_d[e] -= frics[sym] / atr[d]
                    d = e + 1
                    continue
            d += 1
        idx = pd.to_datetime([f"{int(f) // 10000:04d}-{int(f) // 100 % 100:02d}-{int(f) % 100:02d}" for f in fe])
        series.append(pd.Series(r_d, index=idx))
    return pd.concat(series, axis=1).mean(axis=1).fillna(0.0)


def _diaria_temp_dev() -> tuple[pd.Series, pd.Series]:
    specs = [
        ("DEUIDXEUR", "Europe/Berlin", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("FRAIDXEUR", "Europe/Paris", 9 * 60, 17 * 60 + 30, 17 * 60 + 25, 320),
        ("JPNIDXJPY", "Asia/Tokyo", 9 * 60, 15 * 60, 14 * 60 + 55, 220),
        ("AUSIDXAUD", "Australia/Sydney", 10 * 60, 16 * 60, 15 * 60 + 55, 220),
    ]
    tmp_list = []
    ibs_deu = pd.Series(dtype=float)
    for inst, tz, ap, ci, mibs, mv in specs:
        s = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mibs, min_velas=mv, bloques=("DESC", "REP"))
        fe = s["fecha"].to_numpy(np.int64)
        blq = s["blq"].to_numpy(str)
        bid = bloques_contiguos(fe, blq)
        o, c, atr, sp = s["o"].to_numpy(float), s["c"].to_numpy(float), s["atr"].to_numpy(float), s["spread"].to_numpy(float)
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        idx = pd.to_datetime([d.isoformat() for d in dts])
        grupos: dict[dt.date, list[int]] = {}
        for i, d_i in enumerate(dts):
            grupos.setdefault(d_i - dt.timedelta(days=d_i.weekday()), []).append(i)
        r_d = np.zeros(len(fe), dtype=float)
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or bid[b] != bid[a] or blq[b] != blq[a] or not (np.isfinite(atr[a]) and atr[a] > 0):
                continue
            if dts[a].weekday() > 1 or dts[b].weekday() < 3:
                continue
            qm = (lunes.month - 1) // 3 * 3
            fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
            if 10 <= (lunes - fin).days <= 45:
                r_d[a] += (c[a] - o[a] - sp[a]) / atr[a]
                for k in range(a + 1, b + 1):
                    r_d[k] += (c[k] - c[k - 1]) / atr[a]
        tmp_list.append(pd.Series(r_d, index=idx))

        if inst == "DEUIDXEUR":
            p, rh, rl = s["p_ibs"].to_numpy(float), s["h"].to_numpy(float), s["l"].to_numpy(float)
            v = np.where((rh - rl) > 0, (p - rl) / np.where((rh - rl) > 0, rh - rl, 1.0), np.nan)
            r_ibs = np.zeros(len(fe), dtype=float)
            d = 0
            while d < len(fe) - 1:
                if np.isfinite(v[d]) and v[d] < 0.10 and np.isfinite(atr[d]) and atr[d] > 0:
                    e = next((j for j in range(d + 1, min(d + 10, len(fe) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.50), min(d + 10, len(fe) - 1))
                    if bid[e] == bid[d] and blq[e] == blq[d]:
                        r_ibs[d] -= sp[d] / atr[d]
                        for k in range(d + 1, e + 1):
                            r_ibs[k] += (p[k] - p[k - 1]) / atr[d]
                        d = e + 1
                        continue
                d += 1
            ibs_deu = pd.Series(r_ibs, index=idx)

    return pd.concat(tmp_list, axis=1).mean(axis=1).fillna(0.0), ibs_deu


def calibrar() -> dict[str, Any]:
    """Calibra parámetros del e-proceso usando únicamente DESC+REP (< 2026-10-01)."""
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    from edgelab.sdk.datos import cargar_vix_dtb3_causal  # noqa: E402
    from tools.evaluar_cripto_mn_4h1d_20261214 import cargar_paneles_diarios  # noqa: E402
    from tools.evaluar_cripto_mn_baja_rotacion_20261214 import construir_senales_y_universo, evaluar_bloque_factor  # noqa: E402
    from tools.evaluar_ibs_global_sectores_20261214 import _eval_ibs_u20_sectores_11etf  # noqa: E402

    s_ibs = _diaria_ibs_dev(("YM", "RTY"))
    s_tmp, s_ibs_deu = _diaria_temp_dev()

    vdf = cargar_vix_dtb3_causal()
    d_ibs11 = _eval_ibs_u20_sectores_11etf(vdf, "DESC", b_plac=10, retornar_ops=True)["df_ops"]
    r_ibs11 = _eval_ibs_u20_sectores_11etf(vdf, "REP", b_plac=10, retornar_ops=True)["df_ops"]
    ops_11 = pd.concat([d_ibs11, r_ibs11], ignore_index=True)
    ops_11["dt"] = pd.to_datetime(ops_11["entrada"].astype(str), format="%Y%m%d")
    s_ibs11 = ops_11.groupby("dt")["R"].sum().sort_index() / 11.0

    pan_cr = cargar_paneles_diarios()
    dat_cr = construir_senales_y_universo(pan_cr)
    df_cr_d = evaluar_bloque_factor(dat_cr, "XS_TAKER_FLOW_7D_DB", "DESC", b_plac=10, retornar_diario=True)["df_diario"]
    df_cr_r = evaluar_bloque_factor(dat_cr, "XS_TAKER_FLOW_7D_DB", "REP", b_plac=10, retornar_diario=True)["df_diario"]
    df_cr_dr = pd.concat([df_cr_d, df_cr_r], ignore_index=True).sort_values("dt")
    s_taker = pd.Series(df_cr_dr["R_0bps"].to_numpy(float), index=pd.to_datetime(df_cr_dr["dt"]))

    cr = pd.read_csv(SER_CRIPTO)
    cr = cr[cr["bloque"].isin(["DESC", "REP"])].copy()
    cr["dt"] = pd.to_datetime(cr["dt"])
    s_cr = pd.Series(cr["combo_50_50_lighter_postonly"].to_numpy(float) / 10000.0, index=cr["dt"])

    cal = {
        "schema": "edgelab_calibracion_nucleo3p_v1",
        "generado": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "corte_desarrollo": "< 2026-10-01 (DESC+REP A5)",
        "patas": {
            "IBS_US2": _calibrar_serie_diaria(s_ibs, 252.0),
            "TEMPORADA_INTL4": _calibrar_serie_diaria(s_tmp, 252.0),
            "CRIPTO_COMBO_LIGHTER": _calibrar_serie_diaria(s_cr, 365.0),
            "IBS_DEUIDXEUR_M1": _calibrar_serie_diaria(s_ibs_deu, 252.0),
            "IBS_U20_SECTORES_11ETF": _calibrar_serie_diaria(s_ibs11, 252.0),
            "XS_TAKER_FLOW_7D_DB": _calibrar_serie_diaria(s_taker, 365.0),
        },
    }
    CALIB_PATH.parent.mkdir(parents=True, exist_ok=True)
    CALIB_PATH.write_text(json.dumps(cal, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    foto = {
        "mes": "202612",
        "nucleo": "NUCLEO_3P_CONFIRMADO",
        "pesos_riesgo_vol": {"IBS_US2": 0.35, "TEMPORADA_INTL4": 0.35, "CRIPTO_COMBO": 0.30},
        "calibracion_sha256": hashlib.sha256(CALIB_PATH.read_bytes()).hexdigest(),
        "venuetipo": {
            "capital_10k_75k": "IBKR_ETFS_1X_CASH_SGOV (75%) + LIGHTER_POSTONLY (25%)",
            "capital_75k_plus": "IBKR_MICROS_TBILLS (75%) + LIGHTER_POSTONLY (25%)",
        },
    }
    FOTO_PATH.write_text(json.dumps(foto, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK calibrado -> {CALIB_PATH} y {FOTO_PATH}")
    return cal


def evaluar_eproceso_desde_series(series_terminal: dict[str, pd.Series], hasta: str) -> dict[str, Any]:
    """Corre EProceso sobre retornos diarios TERMINAL sin exponer ni un retorno o precio."""
    cal = json.loads(CALIB_PATH.read_text(encoding="utf-8"))
    resultados: dict[str, Any] = {}
    for pata, p_cal in cal["patas"].items():
        if pata not in series_terminal:
            continue
        s = series_terminal[pata].dropna()
        s = s[s.index >= pd.Timestamp("2026-10-01")].sort_index()
        x_arr = (s.to_numpy(float) / p_cal["sd_diaria"]).tolist()
        ep_edge = EProceso(mu0=0.0, piso=-p_cal["cota_b"], techo=p_cal["cota_b"], lado="mayor")
        ep_fut = EProceso(mu0=p_cal["mu_util_x"], piso=-p_cal["cota_b"], techo=p_cal["cota_b"], lado="menor")
        estado = "SIN_DECIDIR"
        eq = 0.0
        pk = 0.0
        mdd = 0.0
        for x in x_arr:
            if not (-p_cal["cota_b"] <= x <= p_cal["cota_b"]):
                estado = "LIMITE_VIOLADO"
                break
            e_e = ep_edge.agregar(x)
            e_f = ep_fut.agregar(x)
            eq += x
            pk = max(pk, eq)
            mdd = max(mdd, pk - eq)
            if mdd >= p_cal["dd_corte_x"]:
                estado = "SUSPENDER_DRAWDOWN"
                break
            if e_e >= p_cal["e_edge_umbral"]:
                estado = "EDGE"
            elif e_f >= p_cal["e_futilidad_umbral"]:
                estado = "SUSPENDER_FUTILIDAD"
        resultados[pata] = {
            "n_dias": len(x_arr),
            "estado": estado,
            "e_edge": round(ep_edge.e_valor if x_arr else 1.0, 3),
            "e_futilidad": round(ep_fut.e_valor if x_arr else 1.0, 3),
            "dd_x": round(mdd, 3),
            "dd_corte_x": p_cal["dd_corte_x"],
        }
    return {"hasta": hasta, "fuente_calib": CALIB_PATH.name, "patas": resultados}


def _r_diario_etf_ibs(dfs: dict[str, pd.DataFrame], costo_rt: float = 0.0002, umbral: float = 0.10, tope: int = 10) -> pd.Series:
    """Serie diaria R (`IBS <= umbral -> > 0.50`, tope sesiones) sobre ETFs sin leer precios fuera."""
    series = []
    for df in dfs.values():
        d = df.sort_values("fecha").reset_index(drop=True)
        o, h, l, c = d["o"].to_numpy(float), d["h"].to_numpy(float), d["l"].to_numpy(float), d["c"].to_numpy(float)
        fe = d["fecha"].to_numpy(np.int64)
        cp = np.r_[np.nan, c[:-1]]
        tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
        atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
        ibs = np.where((h - l) > 0, (c - l) / np.where((h - l) > 0, h - l, 1.0), np.nan)
        r_d = np.zeros(len(fe), dtype=float)
        i = 0
        while i < len(fe) - 1:
            entra = (ibs[i] <= umbral) if umbral > 0.10 else (ibs[i] < umbral)
            if np.isfinite(ibs[i]) and entra and np.isfinite(atr[i]) and atr[i] > 0:
                e = next((j for j in range(i + 1, min(i + tope, len(fe) - 1) + 1) if np.isfinite(ibs[j]) and ibs[j] > 0.50), min(i + tope, len(fe) - 1))
                for k in range(i + 1, e + 1):
                    r_d[k] += (c[k] - c[k - 1]) / atr[i]
                r_d[e] -= (c[i] * costo_rt) / atr[i]
                i = e + 1
                continue
            i += 1
        idx = pd.to_datetime([f"{int(f) // 10000:04d}-{int(f) // 100 % 100:02d}-{int(f) % 100:02d}" for f in fe])
        series.append(pd.Series(r_d, index=idx))
    return pd.concat(series, axis=1).mean(axis=1).fillna(0.0)


def _r_diario_etf_temporada(dfs: dict[str, pd.DataFrame], costo_rt: float = 0.0002) -> pd.Series:
    """Serie diaria R semanal (`10-45d` post-trimestre, lun open -> vie close) sobre ETFs."""
    series = []
    for df in dfs.values():
        d = df.sort_values("fecha").reset_index(drop=True)
        o, c = d["o"].to_numpy(float), d["c"].to_numpy(float)
        fe = d["fecha"].to_numpy(np.int64)
        h, l = d["h"].to_numpy(float), d["l"].to_numpy(float)
        cp = np.r_[np.nan, c[:-1]]
        tr = np.where(np.isfinite(cp), np.maximum(h, cp) - np.minimum(l, cp), h - l)
        atr = pd.Series(tr).rolling(20, min_periods=15).mean().shift(1).to_numpy(float)
        dts = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        grupos: dict[dt.date, list[int]] = {}
        for i, di in enumerate(dts):
            grupos.setdefault(di - dt.timedelta(days=di.weekday()), []).append(i)
        r_d = np.zeros(len(fe), dtype=float)
        for lunes, ii in sorted(grupos.items()):
            a, b = ii[0], ii[-1]
            if a >= b or not (np.isfinite(atr[a]) and atr[a] > 0) or dts[a].weekday() > 1 or dts[b].weekday() < 3:
                continue
            qm = (lunes.month - 1) // 3 * 3
            prev_q = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm, 1) - dt.timedelta(days=1)
            if 10 <= (lunes - prev_q).days <= 45:
                r_d[a] += (c[a] - o[a]) / atr[a]
                for k in range(a + 1, b + 1):
                    r_d[k] += (c[k] - c[k - 1]) / atr[a]
                r_d[b] -= (o[a] * costo_rt) / atr[a]
        idx = pd.to_datetime([x.isoformat() for x in dts])
        series.append(pd.Series(r_d, index=idx))
    return pd.concat(series, axis=1).mean(axis=1).fillna(0.0)


def correr_auto_kaggle(hasta: str | None = None) -> dict[str, Any]:
    """Baja ETFs >= 2026-08-01 en Kaggle, corre e-proceso >= 2026-10-01 y reporta sólo estados."""
    if str(ROOT / "tools") not in sys.path:
        sys.path.insert(0, str(ROOT / "tools"))
    import forward_diario_sellado as FDS  # noqa: E402

    hoy = int(hasta) if hasta else FDS.hoy_ba()
    etfs11 = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY", "EFA", "EEM")
    tickers = ("DIA", "IWM", "EWG", "EWQ", "EWJ", "EWA") + etfs11
    dfs: dict[str, pd.DataFrame] = {}
    for tk in tickers:
        j = FDS._bajar_yahoo(tk, 20260801)
        df = FDS.parsear_chart(j, invertir=False, descarga=hoy)
        dfs[tk] = df[df["fecha"] <= hoy].reset_index(drop=True)

    series = {
        "IBS_US2": _r_diario_etf_ibs({k: dfs[k] for k in ("DIA", "IWM")}),
        "TEMPORADA_INTL4": _r_diario_etf_temporada({k: dfs[k] for k in ("EWG", "EWQ", "EWJ", "EWA")}),
        "IBS_DEUIDXEUR_M1": _r_diario_etf_ibs({"EWG": dfs["EWG"]}),
        "IBS_U20_SECTORES_11ETF": _r_diario_etf_ibs({k: dfs[k] for k in etfs11}, umbral=0.20, tope=5),
    }
    out = evaluar_eproceso_desde_series(series, str(hoy))
    kw = Path("/kaggle/working")
    dest = (kw / f"EPROCESO_NUCLEO3P_{hoy}.json") if kw.exists() else (ROOT / "docs" / "forward" / f"EPROCESO_NUCLEO3P_{hoy}.json")
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Calibración y monitoreo TERMINAL del Núcleo 3P.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("calibrar", help="Calibra sobre DESC+REP (< 2026-10-01)")
    p_cor = sub.add_parser("correr", help="Corre monitoreo en entorno sellado de Kaggle (>= 2026-10-01)")
    p_cor.add_argument("--hasta", required=True, help="AAAAMMDD límite")
    p_cor.add_argument("--espejo", required=True, help="Ruta a datos sellados (solo en Kaggle privado de Nico)")
    p_ak = sub.add_parser("auto-kaggle", help="Descarga ETFs en Kaggle privado, corre e-proceso y reporta estados.")
    p_ak.add_argument("--hasta", default=None, help="AAAAMMDD límite (por defecto hoy BA)")
    args = ap.parse_args(argv)

    if args.cmd == "calibrar":
        calibrar()
        return 0
    if args.cmd == "auto-kaggle":
        correr_auto_kaggle(hasta=args.hasta)
        return 0

    espejo = Path(args.espejo)
    if not espejo.exists():
        raise SystemExit(f"Espejo sellado inexistente en esta máquina (ejecutar en Kaggle privado): {espejo}")
    diario_p = espejo / "diario" / "nucleo3p_terminal.parquet"
    if not diario_p.exists():
        raise SystemExit(f"Falta {diario_p}; ver docs/forward/MONITOREO_NUCLEO3P_TERMINAL.md")
    df = pd.read_parquet(diario_p)
    df.index = pd.to_datetime(df.index)
    df = df[df.index <= pd.to_datetime(args.hasta, format="%Y%m%d")]
    out = evaluar_eproceso_desde_series({c: df[c] for c in df.columns}, args.hasta)
    dest = ROOT / "docs" / "forward" / f"EPROCESO_NUCLEO3P_{args.hasta}.json"
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"OK -> {dest}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
