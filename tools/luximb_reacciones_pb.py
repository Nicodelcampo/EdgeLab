#!/usr/bin/env python3
"""LXR-PB (pre-registro: docs/research/luximb_reacciones_pb_20261206/PREREGISTRO.md).

Retroceso a una zona LUX-IMB dentro de una secuencia de reacciones en tendencia, con el PICO como objetivo. ES M1, 2015 → sep-2026,
sesiones sueltas (sin overnight), partición A5: DESC elige, REP confirma una vez, HOLDOUT A5 / TERMINAL no se leen.

  python tools/luximb_reacciones_pb.py sintetico          # control del simulador: random walk, el bruto debe incluir 0
  python tools/luximb_reacciones_pb.py desc               # 54 celdas + placebo sobre DESC, tamiz FDR (exige pre-registro contado)
  python tools/luximb_reacciones_pb.py rep                # sólo las nominadas en DESC, una vez
"""
from __future__ import annotations

import concurrent.futures as cf
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT / "tools" / "luximb_parity"))

from edgelab import costos  # noqa: E402
from edgelab.funnel import escalera as E  # noqa: E402
from edgelab.holdout import a5_bloque, exigir_sin_holdout_no_abierto  # noqa: E402
from edgelab.research import luximb_reacciones as R  # noqa: E402
import parity_luximb as P  # noqa: E402

PRE = "docs/research/luximb_reacciones_pb_20261206/PREREGISTRO.md"
OUT = ROOT / "docs/research/luximb_reacciones_pb_20261206"
M1 = Path("E:/DatosNT8/m1_history")
INST = "ES"; TICK = costos.tick_size(INST); FR = costos.friccion_rt_puntos(INST); FR_ADV = costos.friccion_rt_puntos(INST, "adverso")
GRILLA = dict(a=[1.0, 2.0, 4.0], v=[1.0, 2.0, 4.0], e=[-0.5, 0.0, 0.5], n_act=[1, 2])      # 54 celdas, en unidades u de la sesión
FIJOS = dict(w=3, vida=240, pen=1.0, tol=0.25, L=30, M=30, gap=240, tendencia=1)          # pen/tol en u
MAX_BARRAS = 120; STOP_MAX = 3.0; ORDEN_MAX = 60                                                          # tope de tenencia; stop ≤ 3 × recorrido al pico


def celdas():
    return [dict(zip(GRILLA, v)) for v in itertools.product(*GRILLA.values())]


def cid(c):
    return f"a{c['a']:g}_v{c['v']:g}_e{c['e']:g}_n{c['n_act']}"


# ---------------------------------------------------------------- datos
def sesiones_es(bloques=("DESC", "REP")) -> dict:
    """{trade_date: DataFrame(t_open, o, h, l, c)} del contrato líder de cada sesión, sólo bloques pedidos (nunca HOLDOUT/TERMINAL)."""
    cob = pd.read_csv(M1 / "ES_cobertura_sesiones.csv")
    cob["td"] = cob.session.str.replace("-", "").astype(int)
    cob["blq"] = [a5_bloque(x) for x in cob.td]
    cob = cob[cob.blq.isin(bloques)]
    exigir_sin_holdout_no_abierto(cob.td.tolist(), "LUXIMB_REACCIONES")
    out = {}
    for ct, g in cob.groupby("leader"):
        fs = sorted((M1 / ct).glob("*.m1.utc.csv"))
        if not fs: continue
        d = pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)
        tc = pd.to_datetime(d.time_utc, utc=True); to = tc - pd.Timedelta(minutes=1)
        td = (to.dt.tz_convert("America/Chicago") + pd.Timedelta(hours=7)).dt.strftime("%Y%m%d").astype(int)
        d = d.assign(t=((to - pd.Timestamp("1970-01-01", tz="UTC")) // pd.Timedelta(seconds=1)).astype(np.int64), td=td.to_numpy())   # unidad-agnóstico (pandas parsea en µs)
        quiero = set(g.td)
        for x, s in d[d.td.isin(quiero)].groupby("td"):
            s = s.sort_values("t").drop_duplicates("t")
            if len(s) >= 200: out[int(x)] = s[["t", "open", "high", "low", "close"]].to_numpy(float)
    return dict(sorted(out.items()))


def zonas_sesion(B, placebo_seed=None, u=1.0):
    t, o, h, l, c = B.T
    Z = []
    for n, (i, ty, dr, tp, bt) in enumerate(P.detect(o, h, l, c)):
        Z.append(dict(id=n, top=float(tp), bottom=float(bt), t0=float(t[i] + 60)))
    if placebo_seed is not None:                                      # placebo: misma zona y nacimiento, nivel desplazado 1–3 u
        rng = np.random.default_rng(placebo_seed)
        for z in Z:
            d = float(rng.choice([-1, 1]) * rng.uniform(1, 3) * u); z["top"] += d; z["bottom"] += d
    return Z


# ---------------------------------------------------------------- simulación
def activo_por_barra(n, h, l, seqs, gap):
    """Por lado: índice de la última reacción conocida de la secuencia vigente en cada barra (o None), y su precio."""
    act = {1: [None] * n, -1: [None] * n}
    for s in seqs:
        lado = s["lado"]; rr = s["reacciones"]
        for m in range(s["det_i"], n):
            conoc = [r for r in rr if r["det_i"] <= m]
            last = conoc[-1]
            if m - last["i"] > gap: break
            if (l[m] if lado == 1 else h[m]) * lado < last["precio"] * lado: break     # rompió el último pico de la secuencia
            act[lado][m] = last
    return act


def simular(B, Z, seqs, c, u, fr):
    t, o, h, l, cl = B.T; n = len(cl); act = activo_por_barra(n, h, l, seqs, FIJOS["gap"])
    a, v, e = c["a"] * u, c["v"] * u, c["e"] * u
    zt0 = np.array([z["t0"] for z in Z]); ztop = np.array([z["top"] for z in Z]); zbot = np.array([z["bottom"] for z in Z])
    ops, pos, orden = [], None, None
    for m in range(n):
        if pos is not None:
            lado, fill, tgt, stop, j0 = pos
            sale = None
            if (l[m] <= stop) if lado == 1 else (h[m] >= stop):
                sale = min(stop, o[m]) if lado == 1 else max(stop, o[m])
            elif m > j0 and ((h[m] >= tgt + TICK) if lado == 1 else (l[m] <= tgt - TICK)):
                sale = tgt
            elif m - j0 >= MAX_BARRAS or m == n - 1:
                sale = cl[m]
            if sale is not None:
                ops.append(dict(lado=lado, bruto=(sale - fill) * lado, neto=(sale - fill) * lado - fr, barras=m - j0)); pos = None
            continue
        if orden is not None:
            lado, entry, last, k0 = orden
            vig = act[lado][m - 1] is not None and m - k0 <= ORDEN_MAX       # la tendencia sigue viva y la orden no venció
            if not vig: orden = None
            else:
                if (l[m] <= entry - TICK) if lado == 1 else (h[m] >= entry + TICK):
                    fill = min(entry, o[m]) if lado == 1 else max(entry, o[m])
                    seg = h[last["i"]:m] if lado == 1 else l[last["i"]:m]
                    tgt = seg.max() if lado == 1 else seg.min()
                    stop = last["precio"] - lado * TICK
                    rec, rie = (tgt - fill) * lado, (fill - stop) * lado
                    orden = None
                    if rec >= v and rie >= TICK and rie <= STOP_MAX * rec:
                        pos = (lado, fill, tgt, stop, m)
                        if ((l[m] <= stop) if lado == 1 else (h[m] >= stop)):     # en la vela de llenado sólo cuenta el stop
                            ops.append(dict(lado=lado, bruto=(stop - fill) * lado, neto=(stop - fill) * lado - fr, barras=0)); pos = None
                    continue
                continue
        if m == n - 1: break
        for lado in (1, -1):
            last = act[lado][m]
            if last is None or (act[-lado][m] is not None): continue          # ambos lados activos: no se opera
            seg = h[last["i"]:m + 1] if lado == 1 else l[last["i"]:m + 1]
            pk = seg.max() if lado == 1 else seg.min()
            borde = ztop if lado == 1 else zbot
            ok = (zt0 <= t[m] + 60) & (t[m] + 60 - zt0 <= FIJOS["vida"] * 60) & ((cl[m] - borde) * lado > 0) \
                & ((borde - last["precio"]) * lado >= 0) & ((pk - borde) * lado >= a)
            if not ok.any(): continue
            idx = np.flatnonzero(ok); z = idx[np.argmax(borde[idx] * lado)]           # la zona más cercana al precio
            entry = round((borde[z] - lado * e) / TICK) * TICK
            if (pk - entry) * lado < v or (cl[m] - entry) * lado <= 0: continue
            orden = (lado, entry, last, m); break
    return ops


def correr_sesion(args):
    td, B, u, celdas_, placebo, fr = args
    Z = zonas_sesion(B, placebo_seed=(td if placebo else None), u=u)
    t, o, h, l, c = B.T; out = {}
    for (a, v), grupo in itertools.groupby(sorted(celdas_, key=lambda x: (x["a"], x["v"])), key=lambda x: (x["a"], x["v"])):
        grupo = list(grupo)
        p = dict(FIJOS, ida=a * u, vuelta=v * u, pen=FIJOS["pen"] * u, tol=FIJOS["tol"] * u, n_min=1)
        reac = R.reacciones(t, h, l, Z, p)
        for cc in grupo:
            seqs = R.secuencias(h, l, reac, dict(p, n_min=cc["n_act"]))
            out[cid(cc)] = simular(B, Z, seqs, cc, u, fr)
    return td, out


def correr(S: dict, celdas_, placebo=False, fr=FR, workers=2):
    tds = list(S); args = []
    for k in range(1, len(tds)):
        Bp = S[tds[k - 1]]; u = float(np.median(Bp[:, 2] - Bp[:, 3]))                 # u = rango mediano de la sesión previa cargada
        if u > 0: args.append((tds[k], S[tds[k]], u, celdas_, placebo, fr))
    res = {cid(c): [] for c in celdas_}
    with cf.ProcessPoolExecutor(workers) as ex:
        for td, out in ex.map(correr_sesion, args, chunksize=8):
            for k, ops in out.items():
                for op in ops: res[k].append(dict(op, td=td))
    return res, len(args)


def resumen(ops, n_ses):
    if not ops: return dict(n_ops=0, ops_por_dia=0.0, media=None, p_unilateral=1.0)
    d = pd.DataFrame(ops); r = E.resumen_sesiones(d.neto.to_numpy(float), d.td.to_numpy())
    return dict(r, ops_por_dia=round(len(d) / n_ses, 3), bruto=float(d.bruto.mean()), acierto=float((d.neto > 0).mean()),
                largos=int((d.lado == 1).sum()), media_largos=float(d[d.lado == 1].neto.mean()) if (d.lado == 1).any() else None,
                media_cortos=float(d[d.lado == -1].neto.mean()) if (d.lado == -1).any() else None,
                neto_adverso=float((d.bruto - FR_ADV).mean()))


# ---------------------------------------------------------------- fases
def sintetico():
    rng = np.random.default_rng(7); S = {}
    for k in range(300):
        n = 1300; c = 5000 + np.cumsum(rng.normal(0, 1.0, n)); o = np.r_[c[0], c[:-1]] + rng.normal(0, 0.4, n)
        h = np.maximum(o, c) + np.abs(rng.normal(0, 0.5, n)); l = np.minimum(o, c) - np.abs(rng.normal(0, 0.5, n))
        q = lambda x: np.round(x / TICK) * TICK
        S[20000101 + k] = np.c_[np.arange(n) * 60.0 + k * 10**6, q(o), q(h), q(l), q(c)]
    cs = [c for c in celdas() if c["n_act"] == 1 and c["a"] == 2.0]
    res, ns = correr(S, cs, fr=0.0)
    out = {k: resumen(v, ns) for k, v in res.items()}
    OUT.mkdir(parents=True, exist_ok=True); (OUT / "CONTROL_SINTETICO.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    for k, r in out.items(): print(k, r.get("n_ops"), round(r["media"], 3) if r.get("media") is not None else None, r.get("ic"))


def desc():
    from registro_global import exigir_contada
    exigir_contada(PRE)
    S = sesiones_es(("DESC",)); print(len(S), "sesiones DESC", flush=True)
    cs = celdas()
    real, ns = correr(S, cs); plac, _ = correr(S, cs, placebo=True)
    filas = []
    for c in cs:
        k = cid(c); r = resumen(real[k], ns); pl = resumen(plac[k], ns)
        filas.append(dict(celda=k, **c, real=r, placebo=pl))
    ps = [f["real"]["p_unilateral"] for f in filas]
    tam = E.tamiz_fdr(ps, q=0.10, metodo="bh")
    nominadas = [filas[i]["celda"] for i in tam["nominadas"] if filas[i]["real"].get("media") and filas[i]["real"]["media"] > 0]
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([dict(celda=f["celda"], **{f"real_{k}": f["real"].get(k) for k in ("n_ops", "ops_por_dia", "media", "p_unilateral", "acierto", "bruto", "neto_adverso", "media_largos", "media_cortos")},
                       **{f"plac_{k}": f["placebo"].get(k) for k in ("n_ops", "media", "bruto")}) for f in filas]).to_csv(OUT / "DESC_CELDAS.csv", index=False)
    (OUT / "RESULTADO_DESC.json").write_text(json.dumps(dict(sesiones=ns, friccion=FR, tamiz=tam, nominadas=nominadas, celdas=filas),
                                                      indent=1, default=float, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(sesiones=ns, nominadas=nominadas, min_q=min(tam["q_valores"])), default=float)[:2000])


def rep():
    from registro_global import exigir_contada
    exigir_contada(PRE)
    d = json.loads((OUT / "RESULTADO_DESC.json").read_text(encoding="utf-8"))
    if (OUT / "RESULTADO_REP.json").exists(): raise SystemExit("REP ya se corrió: una sola vez")
    nom = d["nominadas"]
    if not nom: raise SystemExit("sin nominadas en DESC: REP no se corre")
    cs = [c for c in celdas() if cid(c) in nom]
    S = sesiones_es(("REP",)); real, ns = correr(S, cs); plac, _ = correr(S, cs, placebo=True)
    res = {cid(c): dict(real=resumen(real[cid(c)], ns), placebo=resumen(plac[cid(c)], ns)) for c in cs}
    lote = E.decidir_lote(0.05, [(k, v["real"]["p_unilateral"]) for k, v in res.items()])
    (OUT / "RESULTADO_REP.json").write_text(json.dumps(dict(sesiones=ns, celdas=res, decision=lote), indent=1, default=float, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(dict(decision=lote, celdas={k: (v["real"].get("n_ops"), v["real"].get("media"), v["real"].get("p_unilateral")) for k, v in res.items()}), default=float))


if __name__ == "__main__":
    {"sintetico": sintetico, "desc": desc, "rep": rep}[sys.argv[1]]()
