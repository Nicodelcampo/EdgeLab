#!/usr/bin/env python3
"""Arma el script autocontenido que corre la medición pre-registrada del generador por transferencia dentro de un notebook de Kaggle.

El notebook no puede importar el repo, así que este armador pega el código tal cual del repo (`transferir.py`, `roll_nt8.py`,
`diagnostico_grilla.py`, `lectura_dos_preguntas.py` y `audit.benjamini_hochberg`) y fija, ya calculados acá:
- las sesiones DESC de A5 como tramos contiguos [desde, hasta] (de `a5_bloque`, hasta 2026-09-30);
- las fricciones de `costos.friccion_rt_puntos`, leídas dentro de `costos.estimados_permitidos(<pre-registro>)`.
La lectura del parquet filtra en pyarrow por esos tramos (en UTC, sesión CME 18:00 NY del día anterior → 18:00 NY), así que ninguna vela
fuera de DESC llega a pandas; después se repite el filtro y el `assert` del corredor local.
K68: excluye — igual que `tools/transferencia_generador_20261211.py`: descarta toda tenencia cuya sesión de salida reabre como posible
empalme (`transferir.sesiones_con_roll`).

Uso: python tools/kaggle_transferencia_20261211.py > /tmp/notebook.py   (y se sube como script privado, sin internet, con el dataset
nicolasbuttaro/edgelab-nt8-m1-futuros como única fuente).
"""
from __future__ import annotations

import datetime as dt
import inspect
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab import audit, costos  # noqa: E402
from edgelab.generador_prior import transferir as T  # noqa: E402
from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque  # noqa: E402

PRE = "docs/research/transferencia_generador_20261211/PREREGISTRO.md"
PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)


def tramos_desc(desde=dt.date(2006, 1, 1), hasta=dt.date(2026, 9, 30)) -> list:
    out, d, cur = [], desde, None
    while d <= hasta:
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5:
            if f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == "DESC":
                cur = [f, f] if cur is None else [cur[0], f]
            elif cur is not None:
                out.append(cur); cur = None
        d += dt.timedelta(days=1)
    if cur is not None: out.append(cur)
    return out


def fuente(mod_o_src, quitar=()) -> str:
    """Fuente sin docstrings ni comentarios (`ast.unparse`): mismo código, texto más corto para el notebook."""
    import ast
    src = mod_o_src if isinstance(mod_o_src, str) else inspect.getsource(mod_o_src)
    arbol = ast.parse(src)
    for n in ast.walk(arbol):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    arbol.body = [n for n in arbol.body if not (isinstance(n, ast.FunctionDef) and n.name in quitar)]   # funciones que la medición no usa
    return ast.unparse(arbol)


CUERPO = r'''
# ---------------------------------------------------------------------------------------------------------------------------------
import datetime as dt, glob, json, os, sys, types
from math import sqrt
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.compute as pc, pyarrow.dataset as pds, pyarrow.parquet as pq

def _modulo(nombre, src):
    m = types.ModuleType(nombre); sys.modules[nombre] = m; exec(compile(src, nombre, "exec"), m.__dict__); return m

for p in ("edgelab", "edgelab.metasimu", "edgelab.research", "edgelab.generador_prior"):
    sys.modules.setdefault(p, types.ModuleType(p))
_modulo("edgelab.audit", SRC_AUDIT)
_modulo("edgelab.metasimu.roll_nt8", SRC_ROLL)
G = _modulo("edgelab.research.diagnostico_grilla", SRC_GRILLA)
L = _modulo("edgelab.research.lectura_dos_preguntas", SRC_LECTURA)
T = _modulo("edgelab.generador_prior.transferir", SRC_TRANSFERIR)

SEMILLA = 20261211
DESDE = {"TESOROS_FIN_MES_LARGO": "2006-01-01", "PRE_FOMC": "2008-01-01"}
OUT = os.environ.get("SALIDA", "/kaggle/working")
ENTRADA = os.environ.get("ENTRADA", "/kaggle/input")

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100); h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5: out.add(int(d.strftime("%Y%m%d")))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    """18:00 NY del día anterior a la sesión `f` (inicio) o de la sesión `f` (fin) → UTC sin zona."""
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)

def leer(path, desc):
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b"pandas", b"{}") or b"{}")
    idx = [c for c in meta.get("index_columns", []) if isinstance(c, str)]
    col = "datetime" if "datetime" in sch.names else (idx[0] if idx else None)
    if col is None: raise SystemExit(f"{path}: no encuentro la columna de tiempo ({sch.names})")
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp("ns")).cast(typ)
        fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp("ns")).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    D = pds.dataset(path, format="parquet").to_table(filter=expr).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None: t = t.tz_convert("UTC").tz_localize(None)
    ny = t.astype("datetime64[ns]").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = T.filtrar_desc(M, desc).sort_index()
    f = T.fecha_operativa(M.index)
    assert all(x in desc for x in np.unique(f)), "una vela fuera de DESC paso el filtro"
    return M

def serie_mensual(X, meses):
    c = X.mean(axis=1, skipna=True).dropna(); m = pd.Series(c.to_numpy(), index=c.index // 100).groupby(level=0).sum()
    return m.reindex(meses, fill_value=0.0)

def sharpe_m(s):
    s = np.asarray(s, float); sd = s.std(ddof=1); return float(s.mean() / sd * sqrt(12)) if sd > 0 else float("nan")

def placebos(X, pool, meses, reps=2000):
    rng = np.random.default_rng(SEMILLA); c = X.mean(axis=1, skipna=True).dropna(); mes = c.index // 100
    direc = [sharpe_m(pd.Series(c.to_numpy() * rng.choice((-1.0, 1.0), len(c)), index=mes).groupby(level=0).sum().reindex(meses, fill_value=0.0))
             for _ in range(reps)]
    mom = []
    for _ in range(reps // 4):
        Y = X.copy()
        for s in X.columns:
            pl = pool.get(s)
            if pl is None or not len(pl): Y[s] = np.nan; continue
            anio_pl = pl.index // 10000; vals = pl.to_numpy()
            for f in X.index[X[s].notna()]:
                cand = vals[anio_pl == f // 10000]; cand = cand if len(cand) else vals
                Y.at[f, s] = rng.choice(cand)
        mom.append(sharpe_m(serie_mensual(Y, meses)))
    return dict(direccion=direc, momento=mom)

def exposicion(paneles, meses):
    cols = {}
    for s, P in paneles.items():
        v = T.vol20(P); r = P["cierre"] / P["cierre"].shift(1) - 1.0
        ok = P["consec"].astype(bool) & ~P["roll"].astype(bool)
        cols[s] = pd.Series((T.peso_vol(v.shift(1)) * r).where(ok).to_numpy(), index=P["fecha"].to_numpy())
    return sharpe_m(serie_mensual(pd.DataFrame(cols), meses))

def calendario(path):
    cal = pd.read_parquet(path)
    if not isinstance(cal.index, pd.DatetimeIndex):
        for c in ("date", "fecha", "datetime", "session_date"):
            if c in cal.columns: cal = cal.set_index(pd.to_datetime(cal[c])); break
    return cal

def main(reps=2000):
    t0 = dt.datetime.now(dt.timezone.utc)
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    if not arch: raise SystemExit("no encuentro los parquet M1 en " + ENTRADA)
    base = os.path.dirname(arch[0]); print("datos en", base, flush=True)
    desc = sesiones_desc(); print("sesiones DESC", len(desc), flush=True)
    calp = glob.glob(ENTRADA + "/**/us_market_events_calendar_2006_2026.parquet", recursive=True)[0]
    fomc = T.calendario_fomc(calendario(calp), desc, DESDE["PRE_FOMC"]); print("comunicados FOMC en DESC", len(fomc), flush=True)
    hip = T.hipotesis(); por_mec = {m.id: [s for (k, s) in hip if k == m.id] for m in T.MECANISMOS}
    necesarios = sorted({s for v in por_mec.values() for s in v})
    ev = {k: {} for k in por_mec}; pan_d, pan_h = {}, {}
    for s in necesarios:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), desc)
        if s in por_mec["TESOROS_FIN_MES_LARGO"]:
            P = T.panel_diario(M, s, desc); P = P[P["fecha"] >= int(DESDE["TESOROS_FIN_MES_LARGO"].replace("-", ""))]
            pan_d[s] = P; ev["TESOROS_FIN_MES_LARGO"][s] = T.eventos_fin_mes(P, FRIC[s])
        if s in por_mec["PRE_FOMC"]:
            P = T.panel_horario(M, s, desc); P = P[P["fecha"] >= int(DESDE["PRE_FOMC"].replace("-", ""))].reset_index(drop=True)
            pan_h[s] = P; ev["PRE_FOMC"][s] = T.eventos_pre_fomc(P, fomc, FRIC[s])
        print(s, len(M), "velas", {k: int((v[s]["tipo"] == "evento").sum()) for k, v in ev.items() if s in v}, flush=True)
        del M
    E = pd.concat([e.assign(mecanismo=k, mercado=s) for k, d in ev.items() for s, e in d.items()], ignore_index=True)
    assert set(E["fecha"].unique()) <= desc
    E.to_csv(os.path.join(OUT, "EVENTOS.csv.gz"), index=False)
    res, series, fuentes = {}, {}, {}
    for k, d in ev.items():
        r = T.medir_mecanismo(d, por_mec[k]); X = T.matriz_eventos(d)
        desde = int(DESDE[k][:4]) * 100 + 1
        meses = sorted({f // 100 for f in desc if f // 100 >= desde})
        sm = serie_mensual(X, meses); series[k] = sm.to_numpy()
        pool = {s: e[e["tipo"] == "placebo"].set_index("fecha")["r_neto"] for s, e in d.items()}
        pl = placebos(X, pool, meses, reps); real = sharpe_m(sm)
        paneles = pan_d if k == "TESOROS_FIN_MES_LARGO" else pan_h
        fuentes[k] = L.pregunta_fuente(real, pl["direccion"], pl["momento"], exposicion({s: paneles[s] for s in X.columns}, meses))
        ops = E[(E["mecanismo"] == k) & (E["tipo"] == "evento")].assign(R=lambda x: x["r_neto"], mes=lambda x: x["fecha"] // 100)
        r.update(sharpe_mensual=real, meses=len(meses), frecuencia=G.frecuencia(ops, len(meses)), episodios=G.episodios(ops))
        res[k] = r
    gana = L.leer_familia(series, no_usados_para_elegir=True, q=0.10)
    for k in res:
        res[k]["pregunta_1"] = gana[k]; res[k]["pregunta_2"] = fuentes[k]
        res[k]["decision"] = L.decidir(gana[k], fuentes[k], prior_economico=True)
    out = dict(preregistro=PRE, hipotesis=[list(h) for h in hip], sesiones_desc=len(desc), friccion_rt_puntos=FRIC, resultados=res,
               segundos=(dt.datetime.now(dt.timezone.utc) - t0).total_seconds())
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, "RESULTADO.json"), "w", encoding="utf-8").write(txt)
    print("RESULTADO_JSON_INICIO"); print(txt); print("RESULTADO_JSON_FIN")
    for k, r in res.items():
        c = r["canasta_neta"]; g = r["ganancia_n"]
        print(f"== {k}: canasta neta media {c['media']:+.5f} (t {c['t']:.2f}, p {c['p']:.4f}, {c['n_fechas']} fechas), Sharpe mensual "
              f"{r['sharpe_mensual']:.2f}; N efectivo {g.get('n_efectivo_autovalores'):.2f} de {g.get('mercados')} mercados, ganancia {g.get('ganancia'):.2f}")
        print(f"Lectura en dos preguntas: {k} -> P1 {r['pregunta_1'].get('estado')}, P2 {r['pregunta_2'].get('fuente')}, decision {r['decision']}")

if __name__ == "__main__":
    main(int(os.environ.get("REPS", "2000")))
'''


def _cadena(nombre: str, src: str) -> str:
    assert "\'\'\'" not in src and not src.endswith("\\"), nombre
    return f"{nombre} = r\'\'\'\n{src}\n\'\'\'"


def armar() -> str:
    with costos.estimados_permitidos(PRE):
        fric = {s: costos.friccion_rt_puntos(s) for s in T.UNIVERSO}
    from edgelab.metasimu import roll_nt8
    from edgelab.research import diagnostico_grilla, lectura_dos_preguntas
    src_t = fuente(T)
    bh = fuente(inspect.getsource(audit.benjamini_hochberg))
    cab = ["# EdgeLab: generador por transferencia, medicion pre-registrada (" + PRE + ").",
           "# Generado por tools/kaggle_transferencia_20261211.py; no editar a mano.",
           f"PRE = {PRE!r}", f"TRAMOS = {json.dumps(tramos_desc())}", f"FRIC = {json.dumps(fric)}",
           _cadena("SRC_AUDIT", "import numpy as np" + chr(10) + bh),
           _cadena("SRC_ROLL", fuente(roll_nt8, ("detectar_rolls", "ajustar"))), _cadena("SRC_GRILLA", fuente(diagnostico_grilla, ("numero_efectivo", "diagnostico"))),
           _cadena("SRC_LECTURA", fuente(lectura_dos_preguntas)), _cadena("SRC_TRANSFERIR", src_t)]
    txt = "\n".join(cab) + "\n" + fuente(CUERPO)
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas: raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
