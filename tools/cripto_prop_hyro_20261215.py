#!/usr/bin/env python3
"""CRIPTO_PROP_HYRO (2026-12-15): el CRIPTO_COMBO congelado, con sólo monedas operables en Bybit, costos de Bybit y las reglas de HyroTrader.

  python tools/cripto_prop_hyro_20261215.py     # -> docs/research/cripto_prop_hyro_20261215/RESULTADO.json y SERIES_DESC_REP.csv.gz

Las señales y los pesos no cambian. Sólo se publican y se usan días DESC y REP de A5; HOLDOUT se descarta antes de calcular cualquier cifra
y >= 2026-10-01 no se carga. No usa datos de CME (K68 no aplica)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

PRE = "docs/research/cripto_prop_hyro_20261215/PREREGISTRO.md"
DIR = ROOT / "docs/research/cripto_prop_hyro_20261215"
DESDE = "2022-01-01"; CAPITAL = 50_000.0; DIAS_LISTADA = 180; VOL_MIN = 5e7
# Reglas leídas el 2026-12-15 en hyrotrader.com (trading-rules, faq, blog de precios): cuenta de USD 100.000, límites fijos.
PLANES = {"DOS_PASOS": dict(obj=(0.10, 0.05), dia=0.05, total=0.10, precio=579.0, devuelve=True, min_dias=4),
          "UN_PASO": dict(obj=(0.10, 0.0), dia=0.04, total=0.08, precio=749.0, devuelve=True, min_dias=3),
          "CORE": dict(obj=(0.10, 0.0), dia=0.03, total=0.05, precio=349.0, devuelve=False, min_dias=4)}
VOLS = (0.06, 0.08, 0.10, 0.12, 0.15, 0.20); CUENTA = 100_000.0; TOPE = 0.05; REPARTO = 0.80; COSTO_PLANO = 0.0020


@njit(cache=False)
def _sim_hyro(p, lo, N, H, B, obj1, obj2, dia, total, min_dias, precio, devuelve, plano, seed):
    """Una cuenta por vez durante H días; al romper se compra otra. Devuelve por camino: neto a la mitad y al final (USD), evaluaciones,
    cuentas fondeadas, retiros y día del primer retiro (-1 si no hubo). `p` y `lo`: fracción del saldo inicial, cierre y mínimo del día."""
    np.random.seed(seed); L = len(p); out = np.zeros((N, 6))
    for k in range(N):
        c = -precio; fase = 0; e = 0.0; cuenta = 0.0; nd = 0; primero = True; out[k, 2] = 1; out[k, 5] = -1; j = 0
        for d in range(H):
            if d % B == 0: j = np.random.randint(L)
            i = (j + d % B) % L; nd += 1
            if lo[i] <= -dia or e + lo[i] <= -total:
                c -= precio; out[k, 2] += 1; fase = 0; e = 0.0; cuenta = 0.0; nd = 0; primero = True
            else:
                e += p[i]
                if fase < 2:
                    o = obj1 if fase == 0 else obj2
                    cuenta += min(p[i], 0.40 * o)
                    if cuenta >= o + plano and e >= o + plano and nd >= min_dias:
                        fase = 1 if (fase == 0 and obj2 > 0) else 2
                        if fase == 2: out[k, 3] += 1
                        e = 0.0; cuenta = 0.0; nd = 0
                elif e >= TOPE + plano:
                    c += REPARTO * TOPE * CUENTA + (precio if (devuelve and primero) else 0.0); primero = False
                    out[k, 4] += 1; e = 0.0
                    if out[k, 5] < 0: out[k, 5] = d + 1
            if d == H // 2 - 1: out[k, 0] = c
        out[k, 1] = c
    return out


def elegibles(E, QV, barras_dia):
    """Universo original ∩ cotizando en Bybit desde hace >= 180 días (y con >= 2 días por delante antes de la baja) ∩ mediana de volumen >= 50 M."""
    T = pd.read_csv(DIR / "BYBIT_LISTADO.csv").set_index("binance"); idx = E.index.tz_localize(None) if E.index.tz is not None else E.index
    A = pd.DataFrame(False, index=E.index, columns=E.columns)
    for c in E.columns:
        a, b = T.alta.get(c), T.baja.get(c)
        if not isinstance(a, str): continue
        ok = idx >= pd.Timestamp(a) + pd.Timedelta(days=DIAS_LISTADA)
        if isinstance(b, str) and b: ok &= idx < pd.Timestamp(b) - pd.Timedelta(days=2)
        A[c] = ok
    med = QV.rolling(30 * barras_dia, min_periods=15 * barras_dia).median() * barras_dia
    return E & A & (med >= VOL_MIN)


def series(restringir=True):
    """P&L neto diario del combo y su mínimo del día (fracción del nocional 1x), con el camino a cierres de 4 h."""
    from edgelab.cripto_builder_4h import aplicar_control_squeeze_4h, cargar_paneles_4h_pit, generar_pesos_4h
    from edgelab.cripto_builder_v2 import cargar_paneles_ohlc_flujo, generar_pesos_v2
    from edgelab.cripto_simulador import simular_cartera_cripto
    R = ROOT / "docs/research"; w = {k: json.loads((R / k / "RESULTADO.json").read_text(encoding="utf-8"))["ens_pesos_desc"]
                                     for k in ("cripto_builder_v2_20261205", "cripto_builder_4h_20261205")}
    p1 = cargar_paneles_ohlc_flujo(); p4 = cargar_paneles_4h_pit()
    E1 = elegibles(p1["E_hyst"], p1["QV"], 1) if restringir else p1["E_hyst"]; E4 = elegibles(p4["E_hyst"], p4["QV"], 6) if restringir else p4["E_hyst"]
    g1 = generar_pesos_v2(p1["C"], p1["QV"], p1["CNT"], p1["TQV"], E1, p1["inv_vol"]); W1 = sum(float(v) * g1[k] for k, v in w["cripto_builder_v2_20261205"].items())
    g4 = generar_pesos_4h(p4["C"], p4["QV"], p4["CNT"], p4["TQV"], E4, p4["inv_vol"]); W4 = sum(float(v) * g4[k] for k, v in w["cripto_builder_4h_20261205"].items())
    W4 = aplicar_control_squeeze_4h(W4, p4["r_safe"], max_w_short=0.125, target_vol_ann=0.35)
    out = {}
    for pf, ov in (("taker", {"taker_bps": 5.5}), ("estres", None)):
        perfil = "binance_taker" if pf == "taker" else "stress_40bps"
        s1 = simular_cartera_cripto(*(p1[k] for k in "O H L C QV F".split()), W1, perfil=perfil, capital_usd=CAPITAL, r_override=p1["r_safe"], overrides=ov)
        s4 = simular_cartera_cripto(*(p4[k] for k in "O H L C QV F".split()), W4, perfil=perfil, capital_usd=CAPITAL, r_override=p4["r_safe"], overrides=ov)
        out[pf] = (s1, s4)
    s1, s4 = out["taker"]; dia4 = p4["C"].index.normalize(); idx = p1["C"].index
    # pata diaria marcada a cierres de 4 h dentro del día, con costo y funding del día cargados desde el comienzo
    c0 = p1["C"].shift(1).reindex(dia4); c0.index = p4["C"].index; h1 = W1.shift(1).reindex(dia4).fillna(0.0); h1.index = p4["C"].index
    cam1 = (h1 * (p4["C"].reindex(columns=h1.columns) / c0 - 1.0).clip(-0.95, 2.5).fillna(0.0)).sum(axis=1)
    cam1 += ((s1["pnl_funding"] + s1["pnl_costos"]) / CAPITAL).reindex(dia4).fillna(0.0).to_numpy()
    cam4 = (s4["pnl_neto"] / CAPITAL).groupby(dia4).cumsum()
    S = pd.DataFrame(index=idx)
    for pf in out:
        S[pf] = 0.5 * out[pf][0]["pnl_neto"] / CAPITAL + 0.5 * (out[pf][1]["pnl_neto"] / CAPITAL).resample("D").sum().reindex(idx).fillna(0.0)
    S["min_4h"] = np.minimum((0.5 * cam1 + 0.5 * cam4).groupby(dia4).min().reindex(idx), np.minimum(S.taker, 0.0))
    peor = 0.5 * s1["peor_dia_intradia"] / CAPITAL + 0.5 * (s4["peor_dia_intradia"] / CAPITAL).resample("D").min().reindex(idx).fillna(0.0)
    S["min_pesimista"] = np.minimum(S.min_4h, peor)
    S["bruto"] = 0.5 * W1.abs().sum(axis=1).shift(1) + 0.5 * W4.abs().sum(axis=1).resample("D").mean().reindex(idx)
    S["monedas"] = E1.sum(axis=1); S["rot"] = 0.5 * s1["turnover_x_mes"] + 0.5 * s4["turnover_x_mes"]
    return S


def main():
    from cripto_pit_v2 import stats_serie
    from edgelab.holdout import a5_bloque
    from registro_global import exigir_contada
    exigir_contada(PRE); R = {}
    S = series(True); S0 = series(False)
    blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in S.index], S.index); m = blq.isin(["DESC", "REP"]) & (S.index >= pd.Timestamp(DESDE, tz=S.index.tz))
    S, S0, blq = S[m].copy(), S0[m].copy(), blq[m]; S["bloque"] = blq
    R["prueba"] = stats_serie(S.taker * 10_000); R["por_bloque"] = {b: stats_serie(S.taker[blq == b] * 10_000) for b in ("DESC", "REP")}
    R["estres_40bps"] = stats_serie(S.estres * 10_000); R["original_mismos_dias"] = stats_serie(S0.taker * 10_000)
    R["por_anio"] = {int(y): round(float(x.sum() * 100), 1) for y, x in S.taker.groupby(S.index.year)}
    sd = float(S.taker.std() * np.sqrt(365)); R["vol_anual_1x"] = round(sd, 3); R["monedas_mediana"] = float(S.monedas.median())
    R["bruto_medio"] = round(float(S.bruto.mean()), 3); R["rotacion_mes"] = round(float(S.rot.iloc[0]), 1)
    R["peor_dia_1x"] = dict(cierre=round(float(S.taker.min()), 4), min_4h=round(float(S.min_4h.min()), 4), pesimista=round(float(S.min_pesimista.min()), 4))
    Z = pd.read_csv(ROOT / "docs/research/auditoria_cartera_20261126/SERIES_AUDITORIA_DIARIAS.csv.gz"); Z.index = pd.to_datetime(Z.dia)
    T = pd.read_csv(ROOT / "docs/research/huecos_intradia_prop_20261215/TRAMOS_H1.csv.gz").groupby("fecha").R.mean(); T.index = pd.to_datetime(T.index.astype(str))
    s = S.taker.copy(); s.index = s.index.tz_localize(None); com = Z.index.intersection(s.index); Z = Z.loc[com, ["T_NQ", "R_NQ", "Z_NQ", "RQ5_NQ", "FR_NQ"]]
    Z["IBS"] = T.reindex(com).fillna(0.0); Z["C"] = s.reindex(com); R["correlacion"] = dict(dias=len(com), **Z.corr()["C"].drop("C").round(3).to_dict())
    S.round(6).to_csv(DIR / "SERIES_DESC_REP.csv.gz")
    R["cuentas"] = {}; mu = float(S.taker.mean())
    for pl, r in PLANES.items():
        for v in VOLS:
            k = v / sd
            for nom, f in (("contraida", 0.5), ("cero", 0.0), ("medida", 1.0)):
                for mn in ("min_4h", "min_pesimista"):
                    q = (S.taker.to_numpy() - (1 - f) * mu) * k; lo = np.minimum((S[mn].to_numpy() - (1 - f) * mu) * k, 0.0)
                    x = _sim_hyro(q, np.minimum(lo, q), 6000, 730, 10, r["obj"][0], r["obj"][1], r["dia"], r["total"], r["min_dias"], r["precio"], r["devuelve"],
                                  COSTO_PLANO * k * R["bruto_medio"], 11)
                    c = x[:, 5] > 0
                    R["cuentas"][f"{pl}|vol{int(v * 100)}|{nom}|{mn}"] = dict(neto12=round(float(x[:, 0].mean())), neto24=round(float(x[:, 1].mean())),
                        p_pos12=round(float((x[:, 0] > 0).mean()), 3), p_pos24=round(float((x[:, 1] > 0).mean()), 3), evals24=round(float(x[:, 2].mean()), 2),
                        retiros24=round(float(x[:, 4].mean()), 2), p_retiro12=round(float((c & (x[:, 5] <= 365)).mean()), 3),
                        meses_primer_retiro=round(float(np.median(x[c, 5]) / 30.4), 1) if c.any() else None)
    ap = {k: c for k, c in R["cuentas"].items() if k.endswith("|contraida|min_pesimista")}; R["elegido"] = max(ap, key=lambda k: ap[k]["neto12"]); e = ap[R["elegido"]]
    R["apta_senal"] = bool(R["prueba"]["p_una_cola"] <= 0.05 and R["prueba"]["sharpe"] >= 1.0 and R["estres_40bps"]["usd_mes"] > 0)
    R["apta_cuenta"] = bool(e["p_retiro12"] >= 0.5 and e["neto12"] > max(0, R["cuentas"][R["elegido"].replace("contraida", "cero")]["neto12"]))
    R["veredicto"] = "APTA" if R["apta_senal"] and R["apta_cuenta"] else "NO_APTA"
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in R.items() if k != "cuentas"}, indent=1, ensure_ascii=False, default=float))
    for k, c in R["cuentas"].items():
        if "|medida|" not in k or k.startswith("DOS"): print(k, c)


if __name__ == "__main__":
    main()
