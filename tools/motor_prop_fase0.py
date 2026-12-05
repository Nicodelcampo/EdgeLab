#!/usr/bin/env python3
"""MOTOR_PROP, fase 0 (E0, sin retornos): ¿las entradas que ya existen sirven en una cuenta prop intradía con un stop operable?

Diseño: docs/research/motor_prop_20261205/DISENO.md §4. Reutiliza sin cambios:
- `externas_a5.VARIANTES`: las `senales()` de las 28 estrategias externas, 114 variantes;
- `externas_estructurales_a5.cargar_ctx_m1nt8_rapido`: M1 de NT8 con sesión CME, sin holdout;
- `holdout.a5_bloque`: sólo sesiones DESC de A5;
- la fricción canónica de `edgelab/costos.py`.

Las 114 variantes murieron en la fase 0 de EXTERNAS-28 por la geometría de su stop (ATR de 1 minuto: fricción ≈ 1 R), no por sus
entradas. Acá se conserva cada entrada (vela, dirección, tiempo máximo) y se mide con dos geometrías:
- nativa: el `stop_pts` de la fuente;
- de sesión: 0,5 × ATR(14) de las sesiones CME completas anteriores (causal).

No se mira ningún desenlace con signo. Por variante e instrumento se publica:
- n de señales en DESC, señales por mes y % de sesiones con al menos una señal;
- fricción / riesgo (mediana) con cada geometría;
- fricción / recorrido absoluto hasta la salida por tiempo o por las 16:40 ET (|precio de salida − precio de entrada|, sin signo).
  Mide si el movimiento típico del horizonte paga la fricción, sin usar la dirección;
- las sesiones activas (para medir solapamiento entre variantes en `juntar`).

  python tools/motor_prop_fase0.py correr <INST> [desde] [hasta]   # -> data/motor_prop_fase0/<INST>.json (+ sesiones .npz)
  python tools/motor_prop_fase0.py juntar                           # -> docs/research/motor_prop_20261205/FASE0.json
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

OUT = ROOT / "docs/research/motor_prop_20261205"
CRUDO = ROOT / "data/motor_prop_fase0"
INST = ("NQ", "ES", "YM", "RTY", "GC", "6E", "6B")       # sólo instrumentos con costo medido en costos.py
K_ATR, N_ATR = 0.5, 14
FLAT_ET_MIN = 16 * 60 + 40                                 # 16:40 ET: regla general de cierre diario en props de futuros
UMBRAL_R = 0.08


def _sesiones_diarias(ctx) -> pd.DataFrame:
    ses = np.asarray(ctx["ses"]); h = np.asarray(ctx["h"]); l = np.asarray(ctx["l"]); c = np.asarray(ctx["c"])
    d = pd.DataFrame(dict(ses=ses, h=h, l=l, c=c)).groupby("ses").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"))
    pc = d["c"].shift(1)
    tr = np.maximum(d["h"] - d["l"], np.maximum((d["h"] - pc).abs(), (d["l"] - pc).abs()))
    d["atr_prev"] = tr.rolling(N_ATR, min_periods=N_ATR).mean().shift(1)          # sólo sesiones completas anteriores
    return d


def _velas_flat(ctx) -> np.ndarray:
    """Por vela: índice de la última vela de su sesión que cierra a más tardar a las 16:40 ET."""
    t = np.asarray(ctx["t"], np.int64); ses = np.asarray(ctx["ses"])
    ny = pd.to_datetime(t, unit="s", utc=True).tz_convert("America/New_York")
    m = (ny.hour * 60 + ny.minute).to_numpy()
    # sesión CME: 18:00 → 17:00 ET; las velas de 18:00–23:59 son del día de operación siguiente, antes del corte de 16:40
    ok = (m <= FLAT_ET_MIN) | (m >= 18 * 60)
    n = len(t); out = np.empty(n, np.int64); ult = -1; prev_ses = None
    for i in range(n - 1, -1, -1):
        if ses[i] != prev_ses:
            prev_ses = ses[i]; ult = -1
            j = i
            while j >= 0 and ses[j] == ses[i]:
                if ok[j] and m[j] <= FLAT_ET_MIN and ult < 0:
                    ult = j
                j -= 1
        out[i] = ult if ult >= 0 else i
    return out


def correr(inst: str, desde: int = 20060101, hasta: int = 20250731) -> None:
    from edgelab.holdout import a5_bloque
    from edgelab.research import externas_a5 as X
    from externas_estructurales_a5 import cargar_ctx_m1nt8_rapido
    from a5_campana import _fric
    t0 = time.time()
    ctx = cargar_ctx_m1nt8_rapido(inst, desde, hasta, carpeta_datos=ROOT / "data/m1nt8")
    f = float(_fric(inst))
    t = np.asarray(ctx["t"], np.int64); c = np.asarray(ctx["c"], float); ses = np.asarray(ctx["ses"])
    ts = t * 1000
    B = pd.DataFrame(dict(ts=ts, o=ctx["o"], h=ctx["h"], l=ctx["l"], c=c, v=ctx["v"], ses=ses))
    D = _sesiones_diarias(ctx)
    atr = D["atr_prev"].reindex(ses).to_numpy(float)
    flat = _velas_flat(ctx)
    us = np.unique(ses)
    desc_ses = np.array([a5_bloque(int(s)) == "DESC" for s in us])
    meses_desc = len({int(s) // 100 for s in us[desc_ses]})
    es_desc = dict(zip(us.tolist(), desc_ses.tolist()))
    print(inst, "barras", len(c), "sesiones DESC", int(desc_ses.sum()), "meses DESC", meses_desc, f"{time.time()-t0:.0f}s", flush=True)
    CRUDO.mkdir(parents=True, exist_ok=True)
    res, activas = {}, {}
    parcial = CRUDO / f"{inst}_parcial"; parcial.mkdir(parents=True, exist_ok=True)   # reanudable tras un corte del contenedor
    for d, (m, p) in zip(X.DEFINICIONES, X.VARIANTES):
        if (parcial / f"{d}.json").exists():
            res[d] = json.loads((parcial / f"{d}.json").read_text())
            if (parcial / f"{d}.npy").exists():
                activas[d] = np.load(parcial / f"{d}.npy")
            continue
        S = m.senales(B, **p)
        if not S:
            res[d] = dict(n=0); (parcial / f"{d}.json").write_text(json.dumps(res[d])); continue
        k = np.searchsorted(ts, np.array([s["available_at"] for s in S], np.int64), side="right") - 1
        sl = np.array([s["stop_pts"] for s in S], float)
        tm = np.array([s.get("time_stop_min") or 10_000 for s in S], float)
        ok = (k >= 0) & (sl > 0)
        k, sl, tm = k[ok], sl[ok], tm[ok]
        dm = np.array([es_desc[int(x)] for x in ses[k]], bool)
        k, sl, tm = k[dm], sl[dm], tm[dm]
        if not len(k):
            res[d] = dict(n=0); (parcial / f"{d}.json").write_text(json.dumps(res[d])); continue
        o_ = np.argsort(k, kind="stable")
        k, sl, tm = k[o_], sl[o_], tm[o_]
        kx = np.minimum(k + tm.astype(np.int64), flat[k])
        kx = np.where(kx <= k, k, kx)
        # una posición por vez: una entrada nueva sólo después de la salida por tiempo/16:40 de la anterior (cota superior de la
        # tenencia; el stop o el objetivo pueden cerrar antes, así que esto subestima un poco las operaciones)
        keep = np.zeros(len(k), bool); libre = -1
        for i in range(len(k)):
            if k[i] > libre:
                keep[i] = True; libre = kx[i]
        n_senales = int(len(k))
        k, sl, tm, kx = k[keep], sl[keep], tm[keep], kx[keep]
        a = atr[k]
        s_new = K_ATR * a
        mov = np.abs(c[kx] - c[k])
        fin = np.isfinite(s_new) & (s_new > 0)
        ses_k = ses[k]
        res[d] = dict(
            estrategia=m.NOMBRE, parametros=p, n=int(len(k)), senales=n_senales,
            ops_mes=round(len(k) / max(meses_desc, 1), 2),
            pct_sesiones=round(len(np.unique(ses_k)) / max(int(desc_ses.sum()), 1), 3),
            fric_R_nativa=round(float(np.median(f / sl)), 4),
            fric_R_sesion=round(float(np.median(f / s_new[fin])), 4) if fin.any() else None,
            fric_sobre_recorrido=round(float(f / np.median(mov[mov > 0])), 4) if (mov > 0).any() else None,
            recorrido_en_stop_sesion=round(float(np.median(mov[fin] / s_new[fin])), 3) if fin.any() else None,
            salida_por_flat=round(float(np.mean(kx == flat[k])), 3),
        )
        activas[d] = np.unique(ses_k).astype(np.int64)
        np.save(parcial / f"{d}.npy", activas[d])
        (parcial / f"{d}.json").write_text(json.dumps(res[d], ensure_ascii=False, default=str))
        print(inst, d, m.NOMBRE, res[d]["n"], res[d]["ops_mes"], res[d]["fric_R_nativa"], res[d]["fric_R_sesion"],
              res[d]["fric_sobre_recorrido"], flush=True)
    np.savez_compressed(CRUDO / f"{inst}_sesiones.npz", **activas)
    (CRUDO / f"{inst}.json").write_text(json.dumps(dict(instrumento=inst, friccion_pts=f, ventana=[desde, hasta], meses_desc=meses_desc,
                                                         sesiones_desc=int(desc_ses.sum()), variantes=res), indent=1, ensure_ascii=False,
                                                    default=str))
    print("listo", inst, f"{time.time()-t0:.0f}s")


def juntar() -> None:
    from edgelab.research import externas_a5 as X
    P = {i: json.loads((CRUDO / f"{i}.json").read_text()) for i in INST if (CRUDO / f"{i}.json").exists()}
    filas = []
    for i, R in P.items():
        for d, r in R["variantes"].items():
            if r.get("n"):
                filas.append(dict(inst=i, variante=d, **{k: v for k, v in r.items() if k != "parametros"}))
    T = pd.DataFrame(filas)
    # regla de paso (declarada en el diseño): con el stop de sesión, fricción/riesgo ≤ 0,08 R Y fricción/recorrido ≤ 0,08,
    # y al menos 1 señal por mes en el instrumento
    T["pasa"] = (T["fric_R_sesion"] <= UMBRAL_R) & (T["fric_sobre_recorrido"] <= UMBRAL_R) & (T["ops_mes"] >= 1.0)
    # solapamiento de sesiones activas entre variantes que pasan, por instrumento (Jaccard)
    solap = {}
    for i in P:
        z = np.load(CRUDO / f"{i}_sesiones.npz")
        vs = T[(T.inst == i) & T.pasa].variante.tolist()
        J = np.eye(len(vs))
        for a in range(len(vs)):
            for b in range(a + 1, len(vs)):
                sa, sb = set(z[vs[a]].tolist()), set(z[vs[b]].tolist())
                J[a, b] = J[b, a] = len(sa & sb) / max(len(sa | sb), 1)
        if len(vs) > 1:
            ev = np.linalg.eigvalsh(J)
            solap[i] = dict(variantes=len(vs), jaccard_medio=round(float(J[np.triu_indices(len(vs), 1)].mean()), 3),
                            n_efectivo_actividad=round(float(ev.sum() ** 2 / (ev ** 2).sum()), 1))
    resumen = T.groupby("inst").agg(variantes=("variante", "size"), pasan=("pasa", "sum"),
                                    fric_nativa_med=("fric_R_nativa", "median"), fric_sesion_med=("fric_R_sesion", "median"),
                                    fric_recorrido_med=("fric_sobre_recorrido", "median")).round(3)
    por_estr = T[T.pasa].groupby("estrategia").agg(instrumentos=("inst", "nunique"), variantes=("variante", "nunique"),
                                                   ops_mes=("ops_mes", "median")).sort_values("instrumentos", ascending=False)
    out = dict(diseno="docs/research/motor_prop_20261205/DISENO.md",
               regla="stop de sesión 0,5×ATR14 diario; pasa si fricción/riesgo ≤ 0,08 R, fricción/recorrido ≤ 0,08 y ≥ 1 operación/mes",
               resumen=resumen.reset_index().to_dict("records"), solapamiento=solap,
               estrategias_que_pasan=por_estr.reset_index().to_dict("records"),
               detalle=T.to_dict("records"))
    (OUT / "FASE0.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(resumen.to_string()); print(json.dumps(solap, indent=1)); print(por_estr.to_string())


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "correr":
        correr(a[1], *(int(x) for x in a[2:4]))
    else:
        juntar()
