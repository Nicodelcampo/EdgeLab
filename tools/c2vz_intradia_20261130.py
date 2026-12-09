"""C2VZ_INTRADIA (EF2, sólo meses DESC de A5): ¿la ventaja de C2_VZ se cobra en la sesión regular o de noche? y versión intradía.

Pre-registro: docs/research/c2vz_intradia_20261130/PREREGISTRO.md (2 pruebas, familia BH q 0,10).
Señal (la de C2_VZ en `nt8/strategies/EdgeLabCarteraEngines.cs`, sin cambios): z de 6 días de la implícita del índice y de VIX9D al cierre
CBOE del día d; señal si 0,5·(z_iv + z_v9) < −1. Implícita: NQ VXN, ES VIX, YM VXD, RTY RVX.
  P1 (intradía): el día hábil d+1 compra a la apertura regular (vela 09:30 ET, entrada a su cierre 09:31), stop 0,5 × ATR20 de los rangos
     regulares (alto − bajo 09:30–16:00) de los 20 días previos, salida 15:55 ET. R neto = (salida − entrada − fricción canónica) / stop.
     Control (descriptivo): la misma operación todos los días DESC.
  P2 (descomposición): en los días en que la regla swing de C2_VZ está comprada (entrada al cierre de d, sale cuando la condición se apaga
     o a las 10 sesiones; el stop no se simula), retorno de la sesión regular (09:30→16:00) contra el de la noche (16:00 → 09:30 siguiente),
     en puntos / ATR20. Se excluye la noche de la sesión de vencimiento (lunes después del 2.º viernes de mar/jun/sep/dic: salto de contrato).
Sólo sesiones DESC de `edgelab.holdout.a5_bloque`; M1 cortado antes de 2026-10-01.

Uso: python tools/c2vz_intradia_20261130.py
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
from edgelab.holdout import a5_bloque  # noqa: E402

OUT = ROOT / "docs/research/c2vz_intradia_20261130"
IV = {"NQ": "vxn_close", "ES": "vix_close", "YM": "vxd_close", "RTY": "rvx_close"}
K_STOP, TOPE = 0.5, 10


def leer_m1(raiz: str, ajuste_roll: str = "suma") -> pd.DataFrame:
    """M1 de NT8 cortado antes del TERMINAL, con el roll ajustado (K68, 2026-12-09: el empalme del continuo cae a las 22:00–23:00 ET,
    dentro del tramo 18:00 → 09:30 de C2VZ_GLOBEX y de la noche de P2). El ajuste se hace después del corte; «ninguno» sólo para
    sensibilidad. Devuelve el índice en hora de Nueva York sin zona (sello = apertura de la vela)."""
    from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls
    m = pd.read_parquet(ROOT / f"data/m1nt8/{raiz}_M1_nonadj_utc.parquet")
    m = m[m.index < "2026-09-30 21:00"]
    if ajuste_roll != "ninguno":
        cols = dict(open="o", high="h", low="l", close="c")
        D = m.rename(columns=cols)[list(cols.values())]
        A = ajustar(D, detectar_rolls(D, raiz), ajuste_roll)
        m = m.copy()
        for k, v in cols.items():
            m[k] = A[v].to_numpy()
    m.index = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    return m


def senal(iv: pd.Series, v9: pd.Series) -> pd.Series:
    z = lambda s: (s - s.rolling(6).mean()) / s.rolling(6).std()
    return (0.5 * (z(iv) + z(v9)) < -1.0)


def sesiones(raiz: str) -> pd.DataFrame:
    m = leer_m1(raiz)                                     # sello = apertura de la vela; roll ajustado (K68)
    dia = m.index.normalize()
    hm = m.index.hour * 60 + m.index.minute
    rth = m[(hm >= 570) & (hm < 960)]
    g = rth.groupby(rth.index.normalize())
    s = pd.DataFrame({"hi": g.high.max(), "lo": g.low.min(), "c16": g.close.last()})
    a = m[hm == 570].close; a.index = a.index.normalize()           # cierre de la vela 09:30 = entrada 09:31
    s["e"] = a
    x = m[hm == 954].close; x.index = x.index.normalize()           # cierre de la vela 15:54 = salida 15:55
    s["x"] = x
    lo_path = rth[(rth.index.hour * 60 + rth.index.minute >= 571) & (rth.index.hour * 60 + rth.index.minute < 955)]
    s["min_tras_entrada"] = lo_path.groupby(lo_path.index.normalize()).low.min()
    s["atr"] = (s.hi - s.lo).rolling(20).mean().shift(1)
    s = s.dropna(subset=["e", "x", "c16", "atr"])
    s = s[s.index.dayofweek < 5]
    return s


def vencimiento(d: pd.Timestamp) -> bool:
    if d.month not in (3, 6, 9, 12):
        return False
    viernes = [x for x in pd.date_range(d.replace(day=1), periods=21) if x.dayofweek == 4][:2]
    return viernes[1] < d <= viernes[1] + pd.Timedelta(days=3)


def stats(x: np.ndarray, cl: np.ndarray | None = None) -> dict:
    x = np.asarray(x, float)
    n = len(x)
    if n < 10:
        return dict(n=n)
    if cl is not None:                                   # error estándar agrupado por día (los índices del mismo día se mueven juntos)
        df = pd.DataFrame({"x": x, "c": cl}).groupby("c").x.sum()
        se = math.sqrt(len(df) * df.var(ddof=1)) / n
    else:
        se = x.std(ddof=1) / math.sqrt(n)
    mu = float(x.mean())
    t = mu / se
    return dict(n=n, media=round(mu, 4), t=round(t, 2), p_1c=round(1 - 0.5 * (1 + math.erf(t / math.sqrt(2))), 4),
                ic95=[round(mu - 1.96 * se, 4), round(mu + 1.96 * se, 4)], mde_p80=round(2.487 * se, 4))


def main():
    from registro_global import exigir_contada
    exigir_contada(OUT / "PREREGISTRO.md")
    cb = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
    cb = cb[cb.index < "2026-10-01"]
    ops, ctrl, desc_rows = [], [], []
    for raiz, col in IV.items():
        s = sesiones(raiz)
        c = cb[[col, "vix9d_close"]].dropna()
        sig = senal(c[col], c["vix9d_close"])
        fr = costos.friccion_rt_puntos(raiz)
        dias = s.index
        prev_sig = sig.reindex(dias.union(sig.index)).ffill().shift(1).reindex(dias).fillna(False).astype(bool)
        blq = pd.Series([a5_bloque(int(d.strftime("%Y%m%d"))) for d in dias], index=dias)
        stop = K_STOP * s.atr
        tocado = s.min_tras_entrada <= s.e - stop
        sal = np.where(tocado, s.e - stop, s.x)
        r = (sal - s.e - fr) / stop
        base = pd.DataFrame({"raiz": raiz, "R": r, "R_bruto": (sal - s.e) / stop, "desc": blq == "DESC", "senal": prev_sig})
        ops.append(base[base.desc & base.senal])
        ctrl.append(base[base.desc])
        # P2: posición swing (entra al cierre de d con señal; sale al cierre en que la señal se apaga o a las 10 sesiones)
        en, held = False, 0
        sw = []
        sig_d = sig.reindex(dias).fillna(False).astype(bool)
        for i, d in enumerate(dias):
            if en:
                held += 1
                sw.append(d)                                  # el día d se lleva comprado desde el cierre anterior
                if (not sig_d.iloc[i]) or held >= TOPE:
                    en = False
            elif sig_d.iloc[i]:
                en, held = True, 0
        sw = pd.DatetimeIndex(sw)
        c16_prev = s.c16.shift(1)
        noche = (s.e - c16_prev) / s.atr                       # 16:00 de ayer → 09:31 de hoy (incluye la vela de apertura)
        dia = (s.c16 - s.e) / s.atr                            # 09:31 → 16:00
        venc = pd.Series([vencimiento(d) for d in dias], index=dias)
        dd = pd.DataFrame({"raiz": raiz, "noche": noche, "dia": dia, "venc": venc, "desc": blq == "DESC"}).loc[sw]
        desc_rows.append(dd[dd.desc & ~dd.venc])
    O, C, D = pd.concat(ops), pd.concat(ctrl), pd.concat(desc_rows)
    res = dict(
        P1_intradia=dict(neto=stats(O.R.values, O.index.values), bruto=stats(O.R_bruto.values, O.index.values),
                         por_indice={k: stats(g.R.values) for k, g in O.groupby("raiz")},
                         control_todos_los_dias=stats(C.R.values, C.index.values),
                         contraste_senal_menos_control=round(float(O.R.mean() - C.R.mean()), 4)),
        P2_descomposicion=dict(dias_comprados=len(D), sesion_regular_atr=stats(D.dia.values, D.index.values),
                               noche_atr=stats(D.noche.values, D.index.values),
                               parte_regular=round(float(D.dia.mean() / (D.dia.mean() + D.noche.mean())), 3)
                               if (D.dia.mean() + D.noche.mean()) != 0 else None,
                               por_indice={k: dict(dia=round(float(g.dia.mean()), 4), noche=round(float(g.noche.mean()), 4), n=len(g))
                                           for k, g in D.groupby("raiz")}))
    p = sorted([("P1", res["P1_intradia"]["neto"]["p_1c"]), ("P2", res["P2_descomposicion"]["sesion_regular_atr"]["p_1c"])],
               key=lambda x: x[1])
    bh = {}
    for i, (k, pv) in enumerate(p, 1):
        bh[k] = pv <= 0.10 * i / 2
    res["BH_q010"] = bh
    m = O.assign(mes=pd.to_datetime(O.index).to_period("M")).groupby("mes").R.sum()
    res["P1_episodios"] = dict(meses=len(m), meses_pos=round(float((m > 0).mean()), 3), peor_mes=round(float(m.min()), 2),
                               por_anio={str(k): round(float(v), 2) for k, v in O.groupby(pd.to_datetime(O.index).year).R.sum().items()})
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    print(json.dumps(res, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
# K68: ajusta — leer_m1 ajusta por suma con roll_nt8 antes de pasar a hora de NY
