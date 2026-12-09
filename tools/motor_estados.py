#!/usr/bin/env python3
"""MOTOR_ESTADOS: regla por estado de los dos días anteriores en índices D1 (pedido de Nico, 2026-12-09).

Pre-registro: docs/research/motor_estados_20261209/PREREGISTRO.md. Reutiliza `datos_fut.barras_futuro` (roll ajustado, K68),
`sqx_catalogo.simular` (calibrado K28, con el M1 para el orden dentro de la barra), `holdout.a5_bloque` y la fricción canónica de
`barras_futuro` (`fric_rt_pct`), como `tools/carril2.py`.

  python tools/motor_estados.py correr   # operaciones de las tres acciones (largo, corto) en cada estado → OPS.csv.gz (DESC y REP)
  python tools/motor_estados.py desc     # nominación por estado en DESC (BH q 0,10) → DESC.json (commitear antes de rep)
  python tools/motor_estados.py rep      # canasta de los estados nominados en REP, placebo de etiquetas → REP.json
  python tools/motor_estados.py correr|desc|rep salida   # MOTOR_ESTADOS_SALIDA (motor_estados_salida_20261209): salida por señal

Estado del día t (al cierre, sin mirar t+1): IBS = (c − l)/(h − l) en tercios fijos a < 1/3 ≤ b ≤ 2/3 < c; rango: expansión si
(h − l) > 1,2 × ATR20(t−1). H9: IBS(t−1)·IBS(t) (9 estados). H18: H9 × expansión(t) (18 estados).
Operación: orden a mercado al cierre de t → llena en la apertura de t+1, sale al cierre de t+1 (tope 1 barra), stop 1 × ATR20(t).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

DIR = ROOT / "docs/research/motor_estados_20261209"
PRE = "docs/research/motor_estados_20261209/PREREGISTRO.md"
FAM = "MOTOR_ESTADOS"
INST = ("ES", "NQ", "YM", "RTY")
FIN = 20250731
EXPANSION = 1.2
SL_ATR = 1.0
N_PLACEBO = 1000
SEMILLA = 20261209
SALIDA = False      # MOTOR_ESTADOS_SALIDA: salida por señal (largo: c > h(t−1) o IBS > 0,8; corto: c < l(t−1) o IBS < 0,2), tope 10, stop 1,5 ATR


def _modo_salida():
    global DIR, PRE, FAM, SALIDA, SL_ATR
    DIR = ROOT / "docs/research/motor_estados_salida_20261209"; PRE = "docs/research/motor_estados_salida_20261209/PREREGISTRO.md"
    FAM = "MOTOR_ESTADOS_SALIDA"; SALIDA = True; SL_ATR = 1.5
_N = NormalDist()


def estados(B: pd.DataFrame) -> pd.DataFrame:
    """Etiquetas causales del cierre de cada sesión."""
    from edgelab.research import sqx_catalogo as Q
    o, h, l, c = (B[k].to_numpy(float) for k in "ohlc")
    rng = np.maximum(h - l, 1e-12); ibs = (c - l) / rng
    cat = np.where(ibs < 1 / 3, "a", np.where(ibs > 2 / 3, "c", "b"))
    a20 = Q.atr(h, l, c, 20); a_prev = np.r_[np.nan, a20[:-1]]
    exp_ = np.where(np.isfinite(a_prev), np.where(h - l > EXPANSION * a_prev, "X", "N"), "")
    prev = np.r_[[""], cat[:-1]]
    h9 = np.char.add(prev.astype(str), cat.astype(str))
    ok = np.isfinite(a20) & (prev != "") & (exp_ != "")
    h9 = np.where(ok, h9, ""); h18 = np.where(ok, np.char.add(h9.astype(str), exp_.astype(str)), "")
    return pd.DataFrame(dict(H9=h9, H18=h18, atr=a20))


def correr() -> None:
    from registro_global import exigir_contada
    from edgelab.metasimu.datos_fut import barras_futuro
    from edgelab.research import sqx_catalogo as Q
    from edgelab.holdout import a5_bloque
    exigir_contada(PRE)
    partes = []
    for inst in INST:
        B, m1 = barras_futuro(inst, "D1", PRE, con_m1=True); B = B.reset_index(drop=True)
        E = estados(B); f = B.fecha.to_numpy()
        grupos = [(H, E[H].to_numpy() == e) for H in ("H9", "H18") for e in sorted(set(E[H]) - {""})] if SALIDA \
            else [("", E.H9.to_numpy() != "")]                               # con tenencia de varios días, cada estado por separado
        for (grupo, mask), lado in ((g, ld) for g in grupos for ld in (1, -1)):
            sig = dict(lado=np.where(mask, lado, 0).astype(int), tipo="mkt", sl=SL_ATR * E.atr.to_numpy(),
                       tp=np.nan, tope=1)
            if SALIDA:                                                       # salida por señal al cierre (Carril 2: IBS / TT)
                hh, ll, cc = (B[k].to_numpy(float) for k in "hlc"); ib = (cc - ll) / np.maximum(hh - ll, 1e-12)
                sig.update(tope=10, salida=lambda i, ld: bool((cc[i] > hh[i - 1]) or (ib[i] > 0.8)) if ld == 1
                           else bool((cc[i] < ll[i - 1]) or (ib[i] < 0.2)))
            O = Q.simular(B, sig, viernes=False, m1=m1)
            if not len(O): continue
            i_sen = O.i0.to_numpy() - 1                                  # barra de la señal (estado conocido al cierre)
            fr = (B.fric_rt_pct.to_numpy(float) * B.c.to_numpy(float))[O.i0.to_numpy()]
            rg = (O.entrada - O.stop0).abs()
            O["R"] = (O.lado * (O.salida_px - O.entrada) - fr) / rg
            O["H9"], O["H18"] = E.H9.to_numpy()[i_sen], E.H18.to_numpy()[i_sen]
            O["fecha_senal"] = f[i_sen]; O["fecha_salida"] = f[np.minimum(O.i0 + O.barras - 1, len(f) - 1)]
            O["inst"] = inst; O["H"] = grupo; partes.append(O[(rg > 0) & (O.H9 != "")])
        print(inst, flush=True)
    T = pd.concat(partes, ignore_index=True)
    bl = {int(x): a5_bloque(int(x)) for x in pd.unique(np.r_[T.fecha.to_numpy(), T.fecha_salida.to_numpy()])}
    T["bloque"] = T.fecha.map(bl); T["bloque_salida"] = T.fecha_salida.map(bl)
    T = T[(T.fecha_salida <= FIN) & T.bloque.isin(["DESC", "REP"]) & (T.bloque == T.bloque_salida)]
    assert not T.bloque_salida.isin(["HOLDOUT", "EMBARGO"]).any()
    cols = ["inst", "fecha", "fecha_senal", "fecha_salida", "lado", "H9", "H18", "R", "bloque"] + (["H"] if SALIDA else [])
    T[cols].to_csv(DIR / "OPS.csv.gz", index=False)
    print(T.groupby(["bloque", "lado"]).size().to_string())


def _media_sesion(f, r, B=1000, seed=7):
    """R medio por operación y su error estándar con bootstrap por sesión."""
    s = pd.DataFrame(dict(f=f, r=r)).groupby("f").r.agg(["sum", "count"]).to_numpy(float); rng = np.random.default_rng(seed)
    if len(s) < 5: return float("nan"), float("nan")
    bs = [(lambda x: x[:, 0].sum() / x[:, 1].sum())(s[rng.integers(0, len(s), len(s))]) for _ in range(B)]
    return float(s[:, 0].sum() / s[:, 1].sum()), float(np.std(bs, ddof=1))


def _bh(p: dict, q=0.10) -> set:
    k = sorted(p, key=p.get); m = len(k); ok = 0
    for i, x in enumerate(k, 1):
        if p[x] <= q * i / m: ok = i
    return set(k[:ok])


def desc() -> None:
    T = pd.read_csv(DIR / "OPS.csv.gz"); D = T[T.bloque == "DESC"]; out = {}
    for H in ("H9", "H18"):
        L = D[(D.lado == 1) & ((D.H == H) if "H" in D else True)]; filas, p = {}, {}
        for e, g in L.groupby(H):
            m, se = _media_sesion(g.fecha.to_numpy(), g.R.to_numpy())
            if not np.isfinite(se) or se <= 0: continue
            z = m / se; filas[e] = dict(n=int(len(g)), R_largo=m, se=se, z=z)
            p[e] = 2 * (1 - _N.cdf(abs(z)))                                  # dos colas: largo o corto
        if SALIDA:                                    # el corto tiene su propia salida: cada lado se mide, una cola, BH sobre estados × lados
            filas, p = {}, {}
            for (e, ld), g in D[D.H == H].groupby([H, "lado"]):
                m, se = _media_sesion(g.fecha.to_numpy(), g.R.to_numpy())
                if not np.isfinite(se) or se <= 0: continue
                k = f"{e}|{ld:+d}"; filas[k] = dict(n=int(len(g)), R=m, se=se, z=m / se); p[k] = 1 - _N.cdf(m / se)
            nomk = _bh(p); nominados = {}
            for k in sorted(nomk, key=lambda k: -filas[k]["z"]):
                e, ld = k.split("|"); nominados.setdefault(e, int(ld))
            out[H] = dict(estados=filas, nominados=nominados, q=0.10, m=len(p)); continue
        nom = _bh(p)
        out[H] = dict(estados=filas, nominados={e: (1 if filas[e]["z"] > 0 else -1) for e in sorted(nom)}, q=0.10, m=len(p))
    (DIR / "DESC.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({H: out[H]["nominados"] for H in out}, indent=2))


def _canasta_mensual(R: pd.DataFrame, nom: dict, H: str) -> pd.Series:
    sel = R[R[H].map(lambda e: nom.get(e, 0)) == R.lado]
    return sel.groupby(sel.fecha // 100).R.sum().reindex(sorted((R.fecha // 100).unique()), fill_value=0.0)


def rep() -> None:
    T = pd.read_csv(DIR / "OPS.csv.gz"); R = T[T.bloque == "REP"].copy(); dsc = json.loads((DIR / "DESC.json").read_text())
    rng = np.random.default_rng(SEMILLA); out, p = {}, {}
    R0 = R
    for H in ("H9", "H18"):
        R = R0[R0.H == H] if "H" in R0 else R0
        nom = {k: int(v) for k, v in dsc[H]["nominados"].items()}
        if not nom: out[H] = dict(nominados=0); continue
        m = _canasta_mensual(R, nom, H); x = m.to_numpy()
        t = float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x)))) if x.std(ddof=1) > 0 else 0.0
        sel = R[R[H].map(lambda e: nom.get(e, 0)) == R.lado]
        placebo = []                                                         # etiquetas barajadas dentro de cada instrumento
        for _ in range(N_PLACEBO):
            Rp = R.copy(); Rp[H] = Rp.groupby(["inst", "lado"])[H].transform(lambda s: s.sample(frac=1, random_state=int(rng.integers(1 << 31))).to_numpy())
            placebo.append(_canasta_mensual(Rp, nom, H).mean())
        pp = float((1 + np.sum(np.array(placebo) >= x.mean())) / (1 + N_PLACEBO))
        p[H] = 1 - _N.cdf(t)
        out[H] = dict(nominados=len(nom), meses=len(x), media_mensual=float(x.mean()), t=t, p=p[H], meses_positivos=int((x > 0).sum()),
                      ops_mes=float(len(sel) / len(x)), R_op=float(sel.R.mean()), p_placebo_etiquetas=pp,
                      placebo_media=float(np.mean(placebo)))
    conf = _bh(p) if p else set()
    for H in out:
        if "t" in out[H]: out[H]["BH_q010"] = H in conf
    (DIR / "REP.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[2:3] == ["salida"]: _modo_salida()
    {"correr": correr, "desc": desc, "rep": rep}[sys.argv[1]]()
