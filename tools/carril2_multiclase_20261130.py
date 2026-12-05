"""CARRIL2_MULTICLASE: reglas congeladas de Carril 2 (IBS, D7, TT, TOM) en ETF de tasas, materias primas y FX, en exceso de caja.

Pre-registro: docs/research/carril2_multiclase_20261130/PREREGISTRO.md (1 prueba). Reutiliza `confianza_sin_forward` (`_barras`, `_operar`,
`_canasta`, `_t`) apuntando su directorio de datos a data/carril2_multiclase/; descarga OHLC de Yahoo ajustado por dividendos (factor
adjclose/close) hasta 2026-09-30.

Uso: python tools/carril2_multiclase_20261130.py
"""
from __future__ import annotations

import hashlib
import json
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

import confianza_sin_forward as CSF  # noqa: E402

OUT = ROOT / "docs/research/carril2_multiclase_20261130"
DATA = ROOT / "data/carril2_multiclase"
CLASES = {"tasas": ["TLT", "IEF", "IEI"], "materias_primas": ["SLV", "USO", "DBC"], "fx": ["FXE", "FXY", "FXA", "FXB", "UUP"]}
REGLAS = ("C2_IBS", "C2_D7", "C2_TT", "C2_TOM")
CORTE = pd.Timestamp("2026-10-01")


def bajar_ajustado(sym: str) -> tuple[pd.DataFrame, str]:
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.request.quote(sym)}?period1=631152000"
           f"&period2={int(CORTE.timestamp())}&interval=1d&events=div%2Csplits")
    b = b""
    for _ in range(4):
        try:
            b = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
            break
        except Exception:
            time.sleep(1.0)
    j = json.loads(b)["chart"]["result"][0]
    q = j["indicators"]["quote"][0]
    adj = j["indicators"]["adjclose"][0]["adjclose"]
    off = int(j["meta"].get("gmtoffset", 0))
    idx = (pd.to_datetime(j["timestamp"], unit="s") + pd.Timedelta(seconds=off)).normalize()
    D = pd.DataFrame(dict(o=q["open"], h=q["high"], l=q["low"], c=q["close"], v=q.get("volume") or 0, a=adj), index=idx)
    D = D.dropna(subset=["o", "h", "l", "c", "a"])
    k = D.a / D.c                                                     # factor de ajuste por dividendos y splits
    for col in ("o", "h", "l", "c"):
        D[col] = D[col] * k
    D = D.drop(columns="a")
    return D[~D.index.duplicated(keep="last") & (D.index < CORTE)], hashlib.sha256(b).hexdigest()


def main():
    from registro_global import exigir_contada
    exigir_contada(OUT / "PREREGISTRO.md")
    DATA.mkdir(parents=True, exist_ok=True)
    proc = {}
    for s in [x for v in CLASES.values() for x in v] + ["^VIX"]:
        D, sha = bajar_ajustado(s)
        nombre = "VIX" if s == "^VIX" else s
        D.to_parquet(DATA / f"{nombre}.parquet")
        proc[nombre] = dict(desde=str(D.index[0].date()), hasta=str(D.index[-1].date()), n=len(D), sha256=sha)
    (OUT / "PROCEDENCIA.json").write_text(json.dumps(proc, indent=1), encoding="utf-8")
    CSF.DATA = DATA                                                    # las funciones de CSF leen sus parquets de acá
    irx = pd.read_parquet(ROOT / "data/macro_risk_premia/IDX_IRX.parquet")["val"]
    irx.index = pd.to_datetime(irx.index).tz_localize(None) if getattr(irx.index, "tz", None) else pd.to_datetime(irx.index)
    irx_dia = irx[~irx.index.duplicated(keep="last")].resample("D").last().ffill()
    res, partes_por_costo = {}, {}
    for esc, bps in CSF.COSTO_BPS.items():
        partes = []
        for clase, syms in CLASES.items():
            for s in syms:
                B = CSF._barras(s)
                if len(B) < 300:
                    continue
                T = CSF._operar(B, REGLAS, bps)
                if not len(T):
                    continue
                f0 = pd.to_datetime(T.fecha.astype(str))
                tasa = irx_dia.reindex(f0.to_numpy()).fillna(0.0).to_numpy() / 100.0
                rg = (T.entrada - T.stop0).abs()
                T["R"] = T["R"] - T.lado * tasa * T.barras / 252.0 * T.entrada / rg   # K66: la compra paga la tasa, la venta la cobra
                partes.append(T.assign(clase=clase, indice=s, serie=lambda d: d.definicion + "_" + s))
        partes_por_costo[esc] = pd.concat(partes, ignore_index=True)
    T = partes_por_costo["base"]
    T.to_csv(OUT / "OPS.csv.gz", index=False)
    can = CSF._canasta(T)
    st = CSF._t(can)
    se = np.sqrt(12 / st["meses"])
    res["primario"] = dict(st, ic95_sh=[round(st["sharpe_anual"] - 1.96 * se, 3), round(st["sharpe_anual"] + 1.96 * se, 3)],
                           mde_sh_p80=round(2.487 * se, 3), veredicto=CSF._veredicto(st))
    res["estres_6pb"] = CSF._t(CSF._canasta(partes_por_costo["estres"]))
    res["desde_2009"] = CSF._t(can[can.index >= pd.Period("2009-01", "M")])
    res["por_clase"] = {c: CSF._t(CSF._canasta(T[T.clase == c])) for c in CLASES}
    res["por_regla"] = {r: CSF._t(CSF._canasta(T[T.definicion.str.startswith(r)])) for r in REGLAS}
    res["por_activo"] = {s: CSF._t(CSF._canasta(T[T.indice == s])) for s in T.indice.unique()}
    res["n_ops"] = int((~T.definicion.str.endswith("N")).sum())
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "por_activo"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
