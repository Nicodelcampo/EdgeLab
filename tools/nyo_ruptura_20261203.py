"""NYO_RUPTURA (EF2, sólo meses DESC de A5): la ruptura comprada en la apertura de Nueva York, como UNA hipótesis, en ES y YM.

Pre-registro: docs/research/nyo_ruptura_20261203/PREREGISTRO.md (2 pruebas, familia BH q 0,10).
Origen: la mejor celda del Mini-Builder v2 en NQ (`CTX_VENTANA_SESION_INST(ny_open)|GAT_RUPTURA_RANGO_LONG(24)|SAL_HORIZONTE_FIJO_N_BARRAS(24)`),
elegida entre 6.930 en los meses DESC de NQ. Se prueba congelada en ES y YM, que el Mini-Builder no minó.

Regla (la de la celda, con la ejecución de la Fase 2 del Mini-Builder):
- Barras H1 en hora de Nueva York armadas con el M1 de NT8 (todas las horas de Globex), sello = apertura de la barra.
- Señal al cierre de una barra cuya hora de apertura es 9, 10 u 11: cierre > máximo de los máximos de las 24 barras H1 previas.
- Entrada a la apertura de la barra H1 siguiente. Stop 1,5 × ATR20 (media simple del rango verdadero H1), objetivo 3 × ATR20, salida al
  cierre de la barra 24 si no tocó antes. Si stop y objetivo caen en la misma barra, cuenta el stop. Una posición a la vez.
- R neto = (salida − entrada − fricción canónica) / (1,5 × ATR20).
Control (mismo bloque de ejecución, sin la condición de ruptura): toda barra 9–11 que no rompe, con la misma salida, una posición a la vez.
Prueba por instrumento: media(R señal) − media(R control) > 0, una cola; errores estándar agrupados por día.
Sólo señales cuyo día (Nueva York) es DESC según `edgelab.holdout.a5_bloque`; M1 cortado antes de la apertura del holdout.

Uso: python tools/nyo_ruptura_20261203.py contar   # frecuencia sin retornos (potencia previa)
     python tools/nyo_ruptura_20261203.py correr
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from edgelab import costos  # noqa: E402
from edgelab.holdout import HOLDOUT_APERTURA_UTC_ISO, a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/nyo_ruptura_20261203"
LB, N_BARRAS, SL, TP, ATR_N = 24, 24, 1.5, 3.0, 20
HORAS = (9, 10, 11)
PRUEBAS = ("ES", "YM")
DESCRIPTIVO = ("NQ",)                       # ya minado por el Mini-Builder: sólo referencia, no entra a BH


def h1(raiz: str) -> pd.DataFrame:
    from datos import ruta
    m = pd.read_parquet(Path(ruta("M1NT8")) / f"{raiz}_M1_nonadj_utc.parquet")
    corte = pd.Timestamp(HOLDOUT_APERTURA_UTC_ISO)                     # UTC naive, como el índice del parquet
    m = m[m.index < corte]
    m.index = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    b = m.resample("1h", label="left", closed="left").agg({"open": "first", "high": "max", "low": "min", "close": "last"}).dropna()
    pc = b.close.shift(1)
    tr = np.maximum(b.high - b.low, np.maximum((b.high - pc).abs(), (b.low - pc).abs()))
    b["atr"] = tr.rolling(ATR_N).mean()
    b["techo"] = b.high.shift(1).rolling(LB).max()
    b["hora"] = b.index.hour
    b["dia"] = b.index.normalize()
    dias = pd.Series(b.dia.unique())
    blq = {d: a5_bloque(int(d.strftime("%Y%m%d"))) for d in dias}
    b["desc"] = b.dia.map(blq) == "DESC"
    return b


def simular(b: pd.DataFrame, cand: np.ndarray, fr: float) -> pd.DataFrame:
    o, hi, lo, c, a = (b[k].to_numpy() for k in ("open", "high", "low", "close", "atr"))
    T, ops, t = len(b), [], 0
    idx = np.flatnonzero(cand)
    j = 0
    while j < len(idx):
        t = idx[j]
        if t + 1 >= T or not (a[t] > 0):
            j += 1
            continue
        e, r0 = o[t + 1], SL * a[t]
        sl, tp = e - r0, e + TP * a[t]
        fin = min(t + N_BARRAS, T - 1)
        sal, k = c[fin], t + 1
        while k <= fin:                        # misma convención que el motor calibrado de la Fase 2 (fase2_cpu_numba, K28)
            if lo[k] <= sl:
                sal = sl
                break
            if hi[k] >= tp:
                sal = tp
                break
            k += 1
        ops.append((b.index[t], b.dia.iloc[t], (sal - e - fr) / r0, (sal - e) / r0))
        while j < len(idx) and idx[j] < k + 1:  # una posición a la vez: la próxima señal se busca desde la barra k + 1
            j += 1
    return pd.DataFrame(ops, columns=["ts", "dia", "R", "R_bruto"])


def stats(x: pd.Series, dia: pd.Series) -> dict:
    n = len(x)
    if n < 10:
        return dict(n=n)
    g = pd.DataFrame({"x": x.values, "d": dia.values}).groupby("d").x.sum()
    se = math.sqrt(len(g) * g.var(ddof=1)) / n
    return dict(n=n, media=round(float(x.mean()), 4), se=round(se, 4), t=round(float(x.mean()) / se, 2))


def correr(contar: bool) -> dict:
    res = {}
    for raiz in PRUEBAS + DESCRIPTIVO:
        b = h1(raiz)
        en_hora = b.hora.isin(HORAS).to_numpy() & b.desc.to_numpy() & b.atr.notna().to_numpy() & b.techo.notna().to_numpy()
        rompe = (b.close > b.techo).to_numpy()
        if contar:
            meses = b[en_hora].dia.dt.to_period("M").nunique()
            res[raiz] = dict(barras_en_hora=int(en_hora.sum()), senales=int((en_hora & rompe).sum()), meses_desc=int(meses),
                             senales_por_mes=round(float((en_hora & rompe).sum()) / max(meses, 1), 2))
            continue
        fr = costos.friccion_rt_puntos(raiz)
        S = simular(b, en_hora & rompe, fr)
        C = simular(b, en_hora & ~rompe, fr)
        s, cst = stats(S.R, S.dia), stats(C.R, C.dia)
        dif = s["media"] - cst["media"]
        t = dif / math.sqrt(s["se"] ** 2 + cst["se"] ** 2)
        p = 0.5 * math.erfc(t / math.sqrt(2))
        m = S.assign(mes=S.dia.dt.to_period("M")).groupby("mes").R.sum()
        res[raiz] = dict(friccion_pts=fr, senal=s, senal_bruto=stats(S.R_bruto, S.dia), control=cst, contraste=round(dif, 4),
                         t_contraste=round(t, 2), p_1c=round(p, 4),
                         episodios=dict(meses=len(m), meses_pos=round(float((m > 0).mean()), 3), peor_mes=round(float(m.min()), 2),
                                        por_anio={str(k): round(float(v), 2) for k, v in S.groupby(S.dia.dt.year).R.sum().items()}))
    if not contar:
        ps = sorted(((k, res[k]["p_1c"]) for k in PRUEBAS), key=lambda z: z[1])
        res["BH_q010"] = {k: bool(p <= 0.10 * i / len(ps)) for i, (k, p) in enumerate(ps, 1)}
        res["candidata"] = {k: bool(res["BH_q010"][k] and res[k]["senal"]["media"] > 0) for k in PRUEBAS}
    return res


def main():
    modo = sys.argv[1] if len(sys.argv) > 1 else "contar"
    if modo == "correr":
        from registro_global import exigir_contada
        exigir_contada(OUT / "PREREGISTRO.md")
    res = correr(contar=(modo == "contar"))
    OUT.mkdir(parents=True, exist_ok=True)
    nombre = "FRECUENCIA.json" if modo == "contar" else "RESULTADO.json"
    (OUT / nombre).write_text(json.dumps(res, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=str))


if __name__ == "__main__":
    main()
