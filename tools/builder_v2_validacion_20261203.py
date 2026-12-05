"""BUILDER_V2_VALIDACION (EF3): los 14 mecanismos del Builder SQX V2 en EURUSD H1, 2012-01 → 2026-09, meses DESC de A5.

Pre-registro: docs/research/builder_v2_validacion_20261203/PREREGISTRO.md (14 pruebas, BH q 0,10). Datos: sqx/fabrica/builder_v2_valid/
(tarea E de la sesión local: .sqx + operaciones 2003-06 → 2026-09-29, costos 0, 1 lote).

- Firma de cada estrategia: `sqx_extraer_mecanismos.parsear_firma_sqx` sobre su .sqx (la misma que usó el extractor).
- Hora: los datos de SQX están en EST+07 → Nueva York = hora del servidor − 7 h. Día de una operación = día (Nueva York) de su apertura.
- Neto por operación (pips) = plPips − fricción canónica de 6E (edgelab/costos.py) en pips.
- Clústeres (ρ diaria > 0,60 con la semilla, orden alfabético) y representante (mediana de Sharpe 2009–2011) se arman SÓLO con 2009–2011.
  Escala de cada representante: 1 / desvío diario 2009–2011. Canasta = promedio de los representantes escalados.
- Prueba: t Newey-West (5 rezagos) de la media diaria de la canasta en los días hábiles DESC de 2012-01-01 → 2026-09-29, una cola; BH q 0,10.
- Control: la misma construcción con las estrategias de los nulos (b1..b5) de la misma firma. Nominado = pasa BH y media real > media nula.

Uso: python tools/builder_v2_validacion_20261203.py
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

BASE = ROOT / "sqx/fabrica/builder_v2_valid"
OUT = ROOT / "docs/research/builder_v2_validacion_20261203"
PRE = OUT / "PREREGISTRO.md"
MECANISMOS = list(json.loads((BASE / "manifest.json").read_text(encoding="utf-8"))["conteo_por_mecanismo_y_corrida"])
IS_INI, IS_FIN = "2009-01-01", "2011-12-31"
V_INI, V_FIN = "2012-01-01", "2026-09-29"
RHO, LAGS, Q = 0.60, 5, 0.10
DESFASE_H = 7                               # EST+07 → Nueva York


def friccion_pips() -> float:
    return costos.friccion_rt_puntos("6E") / 0.0001


def cargar(corrida: str, fr: float) -> dict[str, tuple[str, pd.Series]]:
    from sqx_extraer_mecanismos import parsear_firma_sqx
    out = {}
    for p in sorted((BASE / "sqx" / corrida).glob("*.sqx")):
        firma = parsear_firma_sqx(p).firma
        if firma not in MECANISMOS:
            continue
        t = pd.read_csv(BASE / "trades" / corrida / f"{p.stem}.csv")
        ap = pd.to_datetime(t.openTime, format="%Y.%m.%d %H:%M:%S") - pd.Timedelta(hours=DESFASE_H)
        neto = t.plPips.astype(float) - fr
        out[p.stem] = (firma, neto.groupby(ap.dt.normalize()).sum())
    return out


def dias_habiles(ini: str, fin: str) -> pd.DatetimeIndex:
    return pd.bdate_range(ini, fin)


def nw_t(x: np.ndarray, lags: int = LAGS) -> tuple[float, float]:
    x = np.asarray(x, float)
    n, mu = len(x), float(np.mean(x))
    e = x - mu
    s = e @ e / n
    for k in range(1, lags + 1):
        s += 2 * (1 - k / (lags + 1)) * (e[k:] @ e[:-k]) / n
    se = math.sqrt(s / n) if s > 0 else float("nan")
    return mu, mu / se


def canasta(series: dict[str, pd.Series], dias_val: pd.DatetimeIndex) -> dict:
    if not series:
        return {}
    dis = dias_habiles(IS_INI, IS_FIN)
    M = pd.DataFrame({k: s.reindex(dis, fill_value=0.0) for k, s in series.items()})
    M = M.loc[:, M.std() > 0]
    if M.empty:
        return {}
    sharpe = M.mean() / M.std() * math.sqrt(252)
    clus: list[list[str]] = []
    corr = M.corr()
    for k in sorted(M.columns):
        for c in clus:
            if corr.loc[k, c[0]] > RHO:
                c.append(k)
                break
        else:
            clus.append([k])
    reps = []
    for c in clus:
        orden = sharpe[c].sort_values()
        reps.append(orden.index[(len(orden) - 1) // 2])
    V = pd.DataFrame({k: series[k].reindex(dias_val, fill_value=0.0) / M[k].std() for k in reps})
    b = V.mean(axis=1)
    mu, t = nw_t(b.to_numpy())
    p = 0.5 * math.erfc(t / math.sqrt(2)) if np.isfinite(t) else 1.0
    anual = b.groupby(b.index.year).sum()
    mens = b.groupby(b.index.to_period("M")).sum()
    tope = float(anual.clip(lower=0).max() / anual.clip(lower=0).sum()) if anual.clip(lower=0).sum() > 0 else None
    n_ops = int(sum((series[k].reindex(dias_val).fillna(0) != 0).sum() for k in reps))
    return dict(estrategias=len(series), clusteres=len(clus), representantes=reps, media_dia=mu, t_nw=round(t, 2), p_1c=p,
                sharpe_anual=round(mu / b.std() * math.sqrt(252), 3) if b.std() > 0 else None, dias=len(b),
                dias_con_operacion=n_ops, meses_pos=round(float((mens > 0).mean()), 3), peor_mes=round(float(mens.min()), 2),
                parte_mejor_anio=None if tope is None else round(tope, 3),
                por_anio={str(k): round(float(v), 2) for k, v in anual.items()})


def main():
    from registro_global import exigir_contada
    exigir_contada(PRE)
    fr = friccion_pips()
    dv = dias_habiles(V_INI, V_FIN)
    dv = dv[[a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC" for d in dv]]
    real = cargar("BUILDER_V2_REAL", fr)
    nulo: dict = {}
    for b in range(1, 6):
        for k, v in cargar(f"BUILDER_V2_NULO_b{b}", fr).items():
            nulo[f"b{b}:{k}"] = v
    res = {"friccion_pips": round(fr, 3), "dias_desc_validacion": len(dv), "mecanismos": {}}
    for m in MECANISMOS:
        R = canasta({k: s for k, (f, s) in real.items() if f == m}, dv)
        N = canasta({k: s for k, (f, s) in nulo.items() if f == m}, dv)
        res["mecanismos"][m] = dict(real=R, nulo=N)
    ps = sorted(((m, v["real"].get("p_1c", 1.0)) for m, v in res["mecanismos"].items()), key=lambda z: z[1])
    k = len(ps)
    corte = max([i for i, (_, p) in enumerate(ps, 1) if p <= Q * i / k], default=0)
    for i, (m, p) in enumerate(ps, 1):
        v = res["mecanismos"][m]
        v["bh"] = i <= corte
        supera = (not v["nulo"]) or v["real"].get("media_dia", -1e9) > v["nulo"].get("media_dia", 1e9)
        v["supera_nulo"] = bool(supera) if v["nulo"] else None
        v["nominado"] = bool(v["bh"] and supera)
    res["nominados"] = [m for m, v in res["mecanismos"].items() if v["nominado"]]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    for m, v in res["mecanismos"].items():
        r, n = v["real"], v["nulo"]
        print(f"{m:55s} est {r.get('estrategias')} cl {r.get('clusteres')} sh {r.get('sharpe_anual')} t {r.get('t_nw')} "
              f"p {r.get('p_1c', 1):.3f} | nulo sh {n.get('sharpe_anual') if n else '-'} t {n.get('t_nw') if n else '-'} | BH {v['bh']} nom {v['nominado']}")
    print("nominados:", res["nominados"])


if __name__ == "__main__":
    main()
