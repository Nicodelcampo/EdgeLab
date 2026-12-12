#!/usr/bin/env python3
"""Arma el script autocontenido que mide en Kaggle las 3 celdas cripto de la tanda 3 que pasaron la puerta de costo.

Pre-registro: docs/research/ideas_baratas_20261212/PREREGISTRO_T3.md (celdas CME_HUECO_K3__MAYORES, LISTADO_CORTO_K10__NUEVOS y
LISTADO_CORTO_K20__NUEVOS). Datos: dataset privado nicolasbuttaro/edgelab-cripto-pit-desarrollo como única fuente, sin internet.

Frontera: este armador fija acá, con `a5_bloque`, la lista de días UTC permitidos de UNA fase (DESC o REP) hasta 2026-09-30. El script
filtra cada parquet en pyarrow por esa lista ANTES de pasarlo a pandas, así que ninguna fila de otros meses llega a la medición; los
cálculos que miran hacia atrás (desvío, listado) sólo usan días permitidos y contiguos. La fase REP se arma y se corre recién cuando la
lectura DESC está guardada en el repo (protocolo de dos etapas).

Uso: python tools/kaggle_ideas_t3_cripto.py DESC > /tmp/ideas_t3_desc.py
"""
from __future__ import annotations

import datetime as dt
import datetime as _dt
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

PRE = "docs/research/ideas_baratas_20261212/PREREGISTRO_T3.md"
VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
CELDAS = ("CME_HUECO_K3__MAYORES", "LISTADO_CORTO_K10__NUEVOS", "LISTADO_CORTO_K20__NUEVOS")


def dias_fase(fase: str, desde=dt.date(2019, 9, 1), hasta=dt.date(2026, 9, 30)) -> list[int]:
    """Días corridos (cripto opera 7 días) cuya etiqueta A5 es exactamente `fase`."""
    assert fase in ("DESC", "REP")
    out, d = [], desde
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        if f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == fase:
            out.append(f)
        d += dt.timedelta(days=1)
    return out


CUERPO = r'''
import glob, json, os
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
KIN = os.environ.get("KIN", "/kaggle/input")
PERM = pa.array(DIAS, pa.int64()); PERMS = set(DIAS)
FRIC = {"MAYORES": 20e-4, "NUEVOS": 50e-4}

def _tcol(t):
    for n in ("dt", "__index_level_0__", "open_time", "t"):
        if n in t.column_names: return n
    raise SystemExit("sin columna de tiempo: " + ",".join(t.column_names))

def leer(p):
    t = pq.read_table(p); c = _tcol(t); ts = t.column(c)
    if not pa.types.is_timestamp(ts.type): ts = pc.cast(ts, pa.timestamp("ms"))
    dia = pc.cast(pc.strftime(ts, format="%Y%m%d"), pa.int64())
    t = t.filter(pc.is_in(dia, value_set=PERM))
    d = t.to_pandas()
    if c in d.columns: d = d.set_index(c)
    d.index = pd.to_datetime(d.index, utc=True)
    assert all(int(x.strftime("%Y%m%d")) in PERMS for x in d.index), p
    return d.sort_index()

def archivos(pat): return sorted(p for p in glob.glob(KIN + "/**/*", recursive=True) if pat in os.path.basename(p))
def sym(p, suf): return os.path.basename(p).split("__")[-1].replace(suf, "")
D1 = {sym(p, "_1d_funding.parquet"): leer(p) for p in archivos("_1d_funding.parquet")}
H4 = {sym(p, "_4h.parquet"): leer(p) for p in archivos("_4h.parquet") if sym(p, "_4h.parquet") in ("BTCUSDT", "ETHUSDT")}
assert "BTCUSDT" in D1 and "BTCUSDT" in H4, "faltan datos de entrada: " + KIN
UNI = pd.read_csv(archivos("UNIVERSO_PIT.csv")[0])
def mes_ok(m):  # el mes entero debe estar en la fase: así no se usa la fila de un mes de otro bloque
    d0 = pd.Timestamp(m + "-01"); ds = pd.date_range(d0, d0 + pd.offsets.MonthEnd(0))
    return all(int(x.strftime("%Y%m%d")) in PERMS for x in ds)
UNI = UNI[UNI.mes.map(mes_ok)]

def dia(x): return int(pd.Timestamp(x).strftime("%Y%m%d"))
def contiguo(a, b):
    return all(dia(x) in PERMS for x in pd.date_range(pd.Timestamp(a).normalize(), pd.Timestamp(b).normalize()))

def funding(s, a, b, lado):  # lado +1 comprado paga funding positivo
    f = D1[s]["funding"] if "funding" in D1[s] else pd.Series(0.0, index=D1[s].index)
    return -lado * float(f[(f.index > pd.Timestamp(a).normalize()) & (f.index <= pd.Timestamp(b).normalize())].sum())

def resumen(x):
    x = np.asarray(x, float)
    if len(x) < 2: return dict(n=int(len(x)), media=float(x.mean()) if len(x) else None)
    return dict(n=int(len(x)), media=float(x.mean()), sd=float(x.std(ddof=1)), t=float(x.mean() / x.std(ddof=1) * np.sqrt(len(x))),
                positivos=float((x > 0).mean()))

out = dict(pre=PRE, fase=FASE, celdas={})
# ---- CME_HUECO_K3__MAYORES
ev = []
for s in ("BTCUSDT", "ETHUSDT"):
    h = H4.get(s)
    if h is None: continue
    cierre = h["close"]; cierre.index = cierre.index + pd.Timedelta(hours=4)        # precio al cierre de cada barra
    d = D1[s]["close"]; r = np.log(d).diff()
    for t in cierre.index[(cierre.index.dayofweek == 6) & (cierre.index.hour == 20)]:
        vie, sal = t - pd.Timedelta(days=2), t + pd.Timedelta(days=3)
        if vie not in cierre.index or sal not in cierre.index or not contiguo(vie - pd.Timedelta(days=30), sal): continue
        sd = r[(r.index < vie.normalize()) & (r.index >= vie.normalize() - pd.Timedelta(days=30))].std()
        g = cierre[t] / cierre[vie] - 1
        if abs(g) <= 0.015 or not np.isfinite(sd) or sd <= 0: continue
        lado = -np.sign(g); bruto = lado * (cierre[sal] / cierre[t] - 1)
        ev.append(dict(t=str(t), s=s, w=1 / sd, bruto=bruto, neto=bruto - FRIC["MAYORES"] + funding(s, t, sal, lado)))
E = pd.DataFrame(ev)
if len(E):
    E["w"] = E.w / E.groupby("t").w.transform("sum")
    G = E.assign(bn=E.bruto * E.w, nn=E.neto * E.w).groupby("t")[["bn", "nn"]].sum()
    out["celdas"]["CME_HUECO_K3__MAYORES"] = dict(bruto=resumen(G.bn), neto=resumen(G.nn))
else:
    out["celdas"]["CME_HUECO_K3__MAYORES"] = dict(neto=resumen([]))
# ---- LISTADO_CORTO_K10/K20__NUEVOS
top = UNI[UNI.rango <= 25]
for k in (10, 20):
    ev = []
    for m, g in top.groupby("mes"):
        inicio = pd.Timestamp(m + "-01", tz="UTC"); ent = inicio + pd.Timedelta(days=1); sal = ent + pd.Timedelta(days=k)
        for s in g.simbolo:
            if s in ("BTCUSDT", "ETHUSDT") or s not in D1 or "BTCUSDT" not in D1: continue
            d = D1[s]; d0 = d.index.min()
            if dia(d0 - pd.Timedelta(days=1)) not in PERMS: continue                 # no se sabe si se listó ese día
            if not (inicio - pd.Timedelta(days=31) <= d0 < inicio) or not contiguo(d0 - pd.Timedelta(days=1), sal): continue
            c, b = d["close"], D1["BTCUSDT"]["close"]
            fe, fs = ent - pd.Timedelta(days=1), sal - pd.Timedelta(days=1)          # cierre del día previo = precio de las 00:00 UTC
            if not all(x in c.index and x in b.index for x in (fe, fs)): continue
            bruto = -(c[fs] / c[fe] - 1) + (b[fs] / b[fe] - 1)
            ev.append(dict(mes=m, s=s, bruto=bruto, neto=bruto - FRIC["NUEVOS"] + funding(s, fe, fs, -1) + funding("BTCUSDT", fe, fs, 1)))
    E = pd.DataFrame(ev)
    G = E.groupby("mes")[["bruto", "neto"]].mean() if len(E) else pd.DataFrame(columns=["bruto", "neto"])
    out["celdas"][f"LISTADO_CORTO_K{k}__NUEVOS"] = dict(eventos=int(len(E)), meses=int(len(G)), bruto=resumen(G.bruto), neto=resumen(G.neto))
# ---- embudo del corto de listados: sólo conteos de elegibilidad, ningún retorno
emb = dict(meses_universo=int(UNI.mes.nunique()), filas_top25=int(len(top)), simbolos_top25=int(top.simbolo.nunique()),
           simbolos_d1=len(D1), ejemplo_universo=sorted(top.simbolo.unique())[:3], ejemplo_d1=sorted(D1)[:3])
c = dict(en_d1=0, dia_previo_en_fase=0, listado_31d=0, contiguo=0)
for m, g in top.groupby("mes"):
    inicio = pd.Timestamp(m + "-01", tz="UTC"); sal = inicio + pd.Timedelta(days=11)
    for s in g.simbolo:
        if s in ("BTCUSDT", "ETHUSDT") or s not in D1: continue
        c["en_d1"] += 1; d0 = D1[s].index.min()
        if dia(d0 - pd.Timedelta(days=1)) not in PERMS: continue
        c["dia_previo_en_fase"] += 1
        if not (inicio - pd.Timedelta(days=31) <= d0 < inicio): continue
        c["listado_31d"] += 1
        if contiguo(d0 - pd.Timedelta(days=1), sal): c["contiguo"] += 1
emb.update(c); out["embudo_listados"] = emb
json.dump(out, open("RESULTADO_T3.json", "w"), indent=1, default=str); print(json.dumps(out, indent=1, default=str))
'''


def rangos(dias: list[int]) -> list[list[int]]:
    """Agrupa días corridos consecutivos en tramos [desde, hasta] (el script los expande y verifica el total)."""
    out = []
    for d in dias:
        f = _dt.date(d // 10000, d // 100 % 100, d % 100)
        if out and (f - out[-1][2]).days == 1:
            out[-1][1], out[-1][2] = d, f
        else:
            out.append([d, d, f])
    return [[a, b] for a, b, _ in out]


def armar(fase: str) -> str:
    cab = [f"# EdgeLab: ideas baratas T3 cripto, medicion pre-registrada ({PRE}), fase {fase}.",
           "# Generado por tools/kaggle_ideas_t3_cripto.py; no editar a mano.", f"PRE = {PRE!r}", f"FASE = {fase!r}",
           f"RANGOS = {json.dumps(rangos(dias_fase(fase)))}  # tramos [desde, hasta] de días corridos de la fase",
           "import datetime as _dt",
           "def _dia(x): return _dt.date(x // 10000, x // 100 % 100, x % 100)",
           "DIAS = [int((_dia(a) + _dt.timedelta(days=i)).strftime('%Y%m%d')) for a, b in RANGOS for i in range((_dia(b) - _dia(a)).days + 1)]",
           f"assert len(DIAS) == {len(dias_fase(fase))} and DIAS[0] == {dias_fase(fase)[0]} and DIAS[-1] == {dias_fase(fase)[-1]}"]
    txt = "\n".join(cab) + "\n" + CUERPO
    malas = VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar(sys.argv[1] if len(sys.argv) > 1 else "DESC"))
