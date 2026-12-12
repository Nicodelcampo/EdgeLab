#!/usr/bin/env python3
"""ATH-PLANTILLAS (pre-registro docs/research/ath_plantillas_20261209/PREREGISTRO.md): IBS en NQ y ATR-oro en GC, reglas fijas de
AlgoTradingHub, sobre M1 de NT8 ajustado por roll (razón), máscara A5 (sólo DESC/REP; HOLDOUT/EMBARGO/TERMINAL no se leen), costos
canónicos, placebo de exposición, bootstrap por mes.

  python tools/ath_plantillas.py IBS --bloque DESC
  python tools/ath_plantillas.py ATRORO --bloque DESC

K68: ajusta — `cargar` pasa el M1 sin ajuste por roll_nt8.ajustar(detectar_rolls, modo="razon"); los precios de las reglas salen de
la serie ajustada. La serie sin ajustar sólo se usa para el costo (precio real) y la lectura cruda sólo para las marcas de hora UTC.
"""
from __future__ import annotations

import argparse, json, sys
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402
from edgelab.holdout import HOLDOUT_APERTURA_UTC_NS, a5_bloque  # noqa: E402
from edgelab.metasimu.roll_nt8 import ajustar, detectar_rolls  # noqa: E402
from edgelab.research.m1_intradia import leer_m1nt8  # noqa: E402

DATOS = ROOT / "data/m1nt8"
OUT = ROOT / "docs/research/ath_plantillas_20261209"
PERMITIDOS = ("DESC", "REP")
CRISIS = [("2008-09", "2009-03"), ("2020-02", "2020-04"), ("2022-01", "2022-12")]
PERIODOS = [(2006, 2011), (2012, 2017), (2018, 2026)]
RNG = np.random.default_rng(20261209)


def cargar(sym: str):
    """M1 NY (índice), ajustado por razón, precio real, fecha de sesión CME (NY + 6 h) y bloque A5 por vela."""
    D = leer_m1nt8(DATOS / f"{sym}_M1_nonadj_utc.parquet")
    A = ajustar(D, detectar_rolls(D, sym), modo="razon")
    ses = (D.index + pd.Timedelta(hours=6)).normalize()
    fechas = pd.Index(ses.unique())
    blq = {f: a5_bloque(int(f.strftime("%Y%m%d"))) for f in fechas}
    b = np.array([blq[f] for f in ses])
    return D, A, ses, b


def friccion_pct(sym: str, real: np.ndarray, esc: str) -> np.ndarray:
    return float(costos.friccion_rt_puntos(sym, esc)) / real


# ------------------------------------------------------------------------------------------------------------------------------ IBS
def tabla_ibs(sym="NQ", dia: str = "rth"):
    """dia='rth': vela 09:30-15:55 NY; dia='completo': sesión CME entera (18:00-17:00 NY), cierre = último minuto de la sesión."""
    D, A, ses, blq = cargar(sym)
    if dia == "completo":
        T = pd.DataFrame(dict(h=A.h, l=A.l, c=A.c, creal=D.c, s=ses)).groupby("s").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"), creal=("creal", "last"))
        T = T[T.index.weekday < 5]
    else:
        T = None
    t = A.index; hm = t.hour * 60 + t.minute
    T_c = T
    dia = t.normalize()
    rth = (hm >= 570) & (hm < 955) & (t.weekday < 5)
    g = pd.DataFrame(dict(h=A.h[rth], l=A.l[rth], d=dia[rth])).groupby("d").agg(h=("h", "max"), l=("l", "min"))
    ult = (hm == 954) & (t.weekday < 5)                                   # vela que abre 15:54 → su cierre es el de las 15:55
    c = pd.Series(A.c.to_numpy()[ult], index=dia[ult]); creal = pd.Series(D.c.to_numpy()[ult], index=dia[ult])
    T = g.join(c.rename("c"), how="inner").join(creal.rename("creal"), how="inner") if T_c is None else T_c
    T = T[T.h > T.l]
    T["ibs"] = (T.c - T.l) / (T.h - T.l)
    # ATR(20) diario de sesiones completas previas (serie ajustada)
    S = pd.DataFrame(dict(o=A.o, h=A.h, l=A.l, c=A.c, s=ses)).groupby("s").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    tr = np.maximum(S.h - S.l, np.maximum((S.h - S.c.shift()).abs(), (S.l - S.c.shift()).abs()))
    atr_prev = tr.rolling(20).mean().shift(1)                            # sesiones anteriores a la de hoy
    T["atr"] = atr_prev.reindex(T.index).to_numpy()
    T["blq"] = [a5_bloque(int(d.strftime("%Y%m%d"))) for d in T.index]
    # cierre forzado: último cierre de la última sesión permitida antes de un día no permitido
    last_c = pd.DataFrame(dict(c=A.c, s=ses, b=blq)).groupby("s").agg(c=("c", "last"), b=("b", "first"))
    T["c_fin_sesion"] = last_c.c.reindex(T.index).to_numpy()
    return T.dropna(subset=["atr"])


def salidas_ibs(T, salida: float = 0.5):
    """Para cada día i: índice de salida j (> i) = primer día con IBS > 0,5; si antes aparece un día no permitido, salida forzada al
    cierre de sesión del último día permitido."""
    n = len(T); ibs = T.ibs.to_numpy(); ok = np.isin(T.blq.to_numpy(), PERMITIDOS)
    sal = np.full(n, -1); forz = np.zeros(n, bool); nxt = -1; nxt_forz = False
    for i in range(n - 1, -1, -1):
        sal[i], forz[i] = nxt, nxt_forz
        if not ok[i]:
            nxt, nxt_forz = i - 1, True                                   # día prohibido: el anterior cierra forzado
        elif ibs[i] > salida:
            nxt, nxt_forz = i, False
    return sal, forz


def r_ibs(T, i, j, forz, sym, esc):
    c = T.c.to_numpy(); cf = T.c_fin_sesion.to_numpy(); atr = T.atr.to_numpy(); creal = T.creal.to_numpy()
    sal = np.where(forz, cf[j], c[j])
    bruto = (sal - c[i]) / atr[i]
    costo = friccion_pct(sym, creal[i], esc) * c[i] / atr[i]
    return bruto, bruto - costo


def correr_ibs(bloque: str, sym="NQ", umbral: float = 0.10, salida: float = 0.5, placebo: bool = True, dia: str = "rth"):
    T = tabla_ibs(sym, dia); sal, forz = salidas_ibs(T, salida)
    ok = T.blq.to_numpy() == bloque; ibs = T.ibs.to_numpy(); n = len(T)
    ent = []; i = 0
    while i < n:
        if ok[i] and ibs[i] < umbral and sal[i] >= 0:
            ent.append(i); i = sal[i] + 1
        else:
            i += 1
    ent = np.array(ent); j = sal[ent]; f = forz[ent]
    res = {}
    for esc in ("base", "adverso"):
        b, r = r_ibs(T, ent, j, f, sym, esc); res[esc] = r
    ops = pd.DataFrame(dict(entrada=T.index[ent], salida=T.index[j], forzada=f, R_bruto=b, R=res["base"], R_adverso=res["adverso"]))
    # placebo: días al azar del mismo bloque y año con IBS >= 0,10, misma salida
    cand = np.where(ok & (ibs >= umbral) & (sal >= 0))[0]
    anio_c = T.index.year.to_numpy()[cand]; anio_e = T.index.year.to_numpy()[ent]
    plac = []
    for _ in range(300 if placebo else 0):
        pick = np.concatenate([RNG.choice(cand[anio_c == y], (anio_e == y).sum(), replace=True) for y in np.unique(anio_e) if (anio_c == y).any()])
        plac.append(r_ibs(T, pick, sal[pick], forz[pick], sym, "base")[1].mean())
    return ops, np.array(plac)


# ------------------------------------------------------------------------------------------------------------------------- ATR oro
@njit(cache=True)
def _escanear(h, l, o, c, ok, s0, e, sl, tp, lado):
    """Desde la vela s0 (inclusive): primer toque de stop o objetivo; hueco → apertura; ambos en la vela → stop.
    Si aparece una vela no permitida, salida forzada al cierre de la anterior. Devuelve (precio, índice, código 0 sl/1 tp/2 forzada)."""
    for k in range(s0, len(h)):
        if not ok[k]:
            return c[k - 1], k - 1, 2
        if lado > 0:
            if l[k] <= sl:
                return min(sl, o[k]), k, 0
            if h[k] >= tp:
                return tp, k, 1
        else:
            if h[k] >= sl:
                return max(sl, o[k]), k, 0
            if l[k] <= tp:
                return tp, k, 1
    return c[len(h) - 1], len(h) - 1, 2


@njit(cache=True)
def _todas(h, l, o, c, ok, starts, ents, lados):
    n = len(starts); px = np.empty(n); ix = np.empty(n, np.int64); cod = np.empty(n, np.int64)
    for i in range(n):
        e = ents[i]; ld = lados[i]
        sl = e * (1 - 0.005 * ld); tp = e * (1 + 0.035 * ld)
        px[i], ix[i], cod[i] = _escanear(h, l, o, c, ok, starts[i], e, sl, tp, ld)
    return px, ix, cod


def tabla_oro(sym="GC"):
    D, A, ses, blq = cargar(sym)
    raw = pd.read_parquet(DATOS / f"{sym}_M1_nonadj_utc.parquet", columns=["datetime"] if False else None)
    tu = pd.DatetimeIndex(raw.index if "datetime" not in raw else raw["datetime"]).astype("datetime64[ns]")
    tu = tu[tu.asi8 < HOLDOUT_APERTURA_UTC_NS]
    assert len(tu) == len(A), "desalineado UTC/NY"
    hora = tu.floor("h")
    pos = np.arange(len(A))
    H = pd.DataFrame(dict(o=A.o.to_numpy(), h=A.h.to_numpy(), l=A.l.to_numpy(), c=A.c.to_numpy(), creal=D.c.to_numpy(), p=pos,
                          b=blq), index=hora).groupby(level=0).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                                                                   creal=("creal", "last"), p=("p", "last"), b=("b", "last"))
    tr = np.maximum(H.h - H.l, np.maximum((H.h - H.c.shift()).abs(), (H.l - H.c.shift()).abs()))
    H["atr_prev"] = tr.rolling(200).mean().shift(1)
    H["rng"] = H.h - H.l
    H["lado_vela"] = np.sign(H.c - H.o)
    larga = (H.h - H.c) <= 0.25 * H.rng; corta = (H.c - H.l) <= 0.25 * H.rng
    H["senal"] = np.where((H.rng > 2.5 * H.atr_prev) & (H.c > H.o) & larga, 1, np.where((H.rng > 2.5 * H.atr_prev) & (H.c < H.o) & corta, -1, 0))
    M = dict(h=A.h.to_numpy(), l=A.l.to_numpy(), o=A.o.to_numpy(), c=A.c.to_numpy(), ok=np.isin(blq, PERMITIDOS))
    return H.dropna(subset=["atr_prev"]), M


def r_oro(H, M, idx, lados, sym, esc):
    e = H.c.to_numpy()[idx]; st = H.p.to_numpy()[idx] + 1
    px, ix, cod = _todas(M["h"], M["l"], M["o"], M["c"], M["ok"], st, e, lados.astype(np.float64))
    bruto = lados * (px / e - 1) / 0.005
    costo = friccion_pct(sym, H.creal.to_numpy()[idx], esc) / 0.005
    return bruto, bruto - costo, ix, cod


def correr_oro(bloque: str, sym="GC"):
    H, M = tabla_oro(sym)
    okb = H.b.to_numpy() == bloque
    idx = np.where(okb & (H.senal.to_numpy() != 0))[0]; lados = H.senal.to_numpy()[idx]
    out = {}
    for esc in ("base", "adverso"):
        b, r, ix, cod = r_oro(H, M, idx, lados, sym, esc); out[esc] = r
    ops = pd.DataFrame(dict(entrada=H.index[idx], lado=lados, salida_m1=ix, codigo=cod, R_bruto=b, R=out["base"], R_adverso=out["adverso"]))
    cand = np.where(okb & (H.senal.to_numpy() == 0) & (H.lado_vela.to_numpy() != 0))[0]
    an_c = H.index.year.to_numpy()[cand]; an_e = H.index.year.to_numpy()[idx]
    plac = []
    for _ in range(300):
        pick = np.concatenate([RNG.choice(cand[an_c == y], (an_e == y).sum(), replace=True) for y in np.unique(an_e) if (an_c == y).any()])
        plac.append(r_oro(H, M, pick, H.lado_vela.to_numpy()[pick], sym, "base")[1].mean())
    return ops, np.array(plac)


# ----------------------------------------------------------------------------------------------------------------------- inferencia
def resumen(ops: pd.DataFrame, plac: np.ndarray) -> dict:
    r = ops.R.to_numpy(); mes = pd.DatetimeIndex(ops.entrada).to_period("M")
    meses = np.unique(mes); grupos = [r[mes == m] for m in meses]
    boot = np.empty(2000)
    for k in range(2000):
        g = RNG.integers(0, len(grupos), len(grupos)); x = np.concatenate([grupos[i] for i in g]); boot[k] = x.mean()
    se = boot.std(ddof=1)
    ent = pd.DatetimeIndex(ops.entrada)
    per = {f"{a}-{b}": dict(n=int(((ent.year >= a) & (ent.year <= b)).sum()), R=float(r[(ent.year >= a) & (ent.year <= b)].mean())
                             if ((ent.year >= a) & (ent.year <= b)).any() else None) for a, b in PERIODOS}
    cr = np.zeros(len(r), bool)
    for a, b in CRISIS:
        cr |= (ent >= pd.Timestamp(a)) & (ent < pd.Timestamp(b) + pd.offsets.MonthEnd(1) + pd.Timedelta(days=1))
    return dict(n=int(len(r)), meses=int(len(meses)), ops_por_mes=float(len(r) / max(len(meses), 1)),
                R_neto=float(r.mean()), R_bruto=float(ops.R_bruto.mean()), R_adverso=float(ops.R_adverso.mean()),
                IC90=[float(np.quantile(boot, 0.05)), float(np.quantile(boot, 0.95))], p_unilateral=float((boot <= 0).mean()),
                MDE=float(2.49 * se), sd_R=float(r.std(ddof=1)), acierto=float((r > 0).mean()),
                percentiles={str(q): float(np.quantile(r, q / 100)) for q in (1, 5, 25, 50, 75, 95, 99)},
                placebo_media=float(plac.mean()), placebo_IC90=[float(np.quantile(plac, 0.05)), float(np.quantile(plac, 0.95))],
                regla_menos_placebo=float(r.mean() - plac.mean()), p_vs_placebo=float((plac >= r.mean()).mean()),
                por_periodo=per, R_sin_crisis=float(r[~cr].mean()), R_crisis=float(r[cr].mean()) if cr.any() else None, n_crisis=int(cr.sum()),
                salidas_forzadas=int(ops["forzada"].sum() if "forzada" in ops else (ops["codigo"] == 2).sum()),
                R_por_mes=float(r.sum() / max(len(meses), 1)), meses_positivos=float(np.mean([g.sum() > 0 for g in grupos])))


def main() -> int:
    ap = argparse.ArgumentParser(); ap.add_argument("regla", choices=["IBS", "ATRORO"]); ap.add_argument("--bloque", choices=PERMITIDOS, required=True)
    a = ap.parse_args()
    ops, plac = correr_ibs(a.bloque) if a.regla == "IBS" else correr_oro(a.bloque)
    res = resumen(ops, plac)
    OUT.mkdir(parents=True, exist_ok=True)
    ops.to_csv(OUT / f"OPS_{a.regla}_{a.bloque}.csv.gz", index=False)
    (OUT / f"RESULTADO_{a.regla}_{a.bloque}.json").write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
