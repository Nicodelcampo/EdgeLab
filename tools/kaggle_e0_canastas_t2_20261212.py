#!/usr/bin/env python3
"""Arma el script autocontenido que corre en un notebook privado de Kaggle E0 por clase de activo sobre las canastas multi-día de la
tanda 2 de ideas baratas (`edgelab/discovery/e0_canastas.py`). Pre-registro: docs/research/e0_canastas_t2_20261212/PREREGISTRO.md.

Datos: sólo sesiones DESC de A5 hasta 2026-09-30, filtradas en pyarrow por tramos antes de llegar a pandas y con `assert` por sesión
(el lector, el ajuste de empalmes por tramo y los momentos por sesión son los del banco de tenencia,
`tools/kaggle_banco_tenencia_20261212.py`, embebidos sin cambios). La partición A5 se reemplaza por un módulo mínimo que sólo reconoce
las sesiones DESC. K68: excluye — una ventana de tenencia con empalme no se opera.

Lote A (este armador): metales (GC, SI, HG) y energía (CL, NG) desde `nicolasbuttaro/edgelab-nt8-m1-futuros`. El yen y Europa
esperan que existan los datos de sus cruces y del CAC 40 (PR 214).

Los resultados salen por el registro del notebook entre marcadores (la salida no se puede bajar desde la nube de Duet).

  python tools/kaggle_e0_canastas_t2_20261212.py > /tmp/e0_canastas.py
"""
from __future__ import annotations

import ast
import inspect
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import banco_tenencia as corredor  # noqa: E402
import kaggle_banco_tenencia_20261212 as lectura  # noqa: E402
import kaggle_banco_tenencia_corrida_20261212 as corrida  # noqa: E402
from edgelab.discovery import banco_tenencia as B  # noqa: E402
from edgelab.discovery import e0_canastas as E  # noqa: E402
from edgelab.metasimu import roll_nt8  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402

LOTE_A = ("METALES", "ENERGIA")
SEMILLA = 20261212

CUERPO = r'''
for p in ("edgelab.research", "edgelab.discovery"): sys.modules.setdefault(p, types.ModuleType(p))
_DESC = sesiones_desc()
part = types.ModuleType("edgelab.particion"); part.PRIMERA_SESION_FUERA = 20261001
part.a5_bloque = lambda f: "DESC" if int(f) in _DESC else "OTRO"; sys.modules["edgelab.particion"] = part
_modulo("edgelab.research.motor_regimen_2etapas", SRC_T)
CC = _modulo("edgelab.research.catalogo_condiciones", SRC_CC); sys.modules["edgelab.research"].catalogo_condiciones = CC
BT = _modulo("edgelab.discovery.banco_tenencia", SRC_BANCO); sys.modules["edgelab.discovery"].banco_tenencia = BT
E = _modulo("edgelab.discovery.e0_canastas", SRC_E0)

def principal():
    import time
    t0 = time.time()
    arch = glob.glob(ENTRADA + "/**/*_M1_nonadj_utc.parquet", recursive=True)
    if not arch: raise SystemExit("no encuentro los parquet M1 en " + ENTRADA)
    base = os.path.dirname(arch[0])
    mercados = [m for c in CLASES_LOTE for m in E.CLASES[c]]
    filas, sig, atr, rolls, datos = [], {}, {}, {}, []
    for s in mercados:
        M = leer(os.path.join(base, f"{s}_M1_nonadj_utc.parquet"), _DESC)
        M, roll = ajustar_por_tramo(M, s); P = momentos(M); P["roll"] = [int(x in roll) for x in P.index]; P["mercado"] = s
        filas.append(P.reset_index().rename(columns={"index": "f"}))
        S = CC.resumen_sesiones(M)
        assert set(int(x) for x in S.index) <= _DESC
        sig[s] = {r: E.senales(S, r) for r in E.REGLAS}; atr[s] = E.atr20_previo(S); rolls[s] = set(int(x) for x in roll)
        datos.append(dict(mercado=s, sesiones=len(S), rolls=len(roll), primera=int(S.index.min()), ultima=int(S.index.max()),
                          **{"senales_" + r: int((sig[s][r] != 0).sum()) for r in E.REGLAS}))
        print(s, len(M), "velas", len(S), "sesiones", round(time.time() - t0), "s", flush=True); del M
    T = pd.concat(filas, ignore_index=True)
    Pn = BT.armar_panel(T, COSTOS, mercados=tuple(mercados))
    A = np.full((Pn.n_dias, len(mercados)), np.nan)
    pos = {int(f): i for i, f in enumerate(Pn.fechas)}
    for k, s in enumerate(mercados):
        for f, v in atr[s].items():
            if int(f) in pos: A[pos[int(f)], k] = v
    out = []
    for regla, kk, clase in E.CANASTAS:
        if clase not in CLASES_LOTE: continue
        ops = [E.ops_mercado(Pn, mercados.index(s), sig[s][regla], kk, apertura=regla in E.DE_APERTURA, local=s in E.APERTURA_LOCAL,
                             roll=rolls[s]) for s in E.CLASES[clase]]
        rng = np.random.default_rng(SEMILLA + len(out))
        r = E.medir(Pn, ops, A, rng, n_placebo=E.N_PLACEBO)
        r.update(canasta=E.nombre(regla, kk, clase), **{"ops_" + s: len(o) for s, o in zip(E.CLASES[clase], ops)})
        out.append(r); print(r["canasta"], round(time.time() - t0), "s", flush=True)
    R = pd.DataFrame(out)
    cols = ["canasta", "n_ops", "ops_mes", "meses", "p_info", "p_neto", "p_e0", "gana_e0", "desv_bruto_op", "desv_neto_op", "desv_neto_mes",
            "R_neto_op", "R_neto_mes", "pct_meses_pos", "placebo_direccion_desv_op", "exposicion_larga_desv_op"]
    cols += [c for c in R.columns if c.startswith("ops_") and c != "ops_mes"]
    print("===RESULTADO===\n" + R[cols].round(5).to_csv(index=False) + "===FIN===", flush=True)
    print("===DATOS===\n" + pd.DataFrame(datos).to_csv(index=False) + "===FIN===", flush=True)
    print("===PANEL===\n" + json.dumps(dict(dias=int(Pn.n_dias), meses=int(Pn.n_meses), primera=int(Pn.fechas.min()),
                                              ultima=int(Pn.fechas.max()), costos=COSTOS)) + "\n===FIN===", flush=True)

principal()
'''

BUCLE_A = CUERPO[CUERPO.index('    arch = glob.glob(ENTRADA'):CUERPO.index('del M\n') + len('del M\n')]

# Lote B: yen (USDJPY de SQX, cruces del PR 214) y Europa (DAX de SQX, CAC 40 del PR 214), con `edgelab/discovery/lectura_contado.py`.
# Ver docs/research/e0_canastas_t2_20261212/ADENDA_LOTE_B.md. Un mercado sin datos queda afuera de su canasta; una canasta sin ningún
# mercado con datos no se mide (entra al BH final con p = 1, como dice el pre-registro).
FUENTES_B = {"USDJPY": ("sqx", "USDJPY_M1_dukas-M1-.csv"), "DAX": ("sqx", "DEUIDXEUR-M1-.csv"), "EURJPY": ("pq", "EURJPY"),
             "AUDJPY": ("pq", "AUDJPY"), "GBPJPY": ("pq", "GBPJPY"), "CAC": ("pq", "FRAIDXEUR")}
# K33: fricción ida y vuelta de la tanda 2 (`ideas_baratas_t1.SPOT_FRIC` y `ideas_baratas_t2.SPOT_FRIC`, PR 224: fracción del precio
# en el yen, 1,5 puntos en DAX y CAC), llevada a puntos fijos con un precio típico 2025-2026 declarado en la adenda.
MOTIVO_K33 = "E0_CANASTAS_T2 lote B: fricción estimada de la tanda 2 declarada en docs/research/e0_canastas_t2_20261212/ADENDA_LOTE_B.md"
SPOT_FRIC = {"USDJPY": 0.6e-4, "EURJPY": 1.2e-4, "GBPJPY": 1.8e-4, "AUDJPY": 1.6e-4}
PRECIO_TIPICO = {"USDJPY": 150.0, "EURJPY": 165.0, "GBPJPY": 195.0, "AUDJPY": 98.0}
COSTOS_B = {**{s: round(SPOT_FRIC[s] * PRECIO_TIPICO[s], 6) for s in SPOT_FRIC}, "DAX": 1.5, "CAC": 1.5}
LOTE_B = ("YEN", "EUROPA")

LECTOR_B = r"""
import pyarrow.parquet as _pq
FUENTES_B = %r

def _fechas_csv(desc):
    # prefiltro de texto por fecha antes de convertir precios: fechas DESC y el día anterior (la sesión CME y el corrimiento de zona)
    out = set()
    for f in desc:
        d = dt.date(f // 10000, f // 100 %% 100, f %% 100)
        for x in (d, d - dt.timedelta(days=1)): out.add(x.strftime("%%Y%%m%%d"))
    return out

def _sqx(nombre):
    ps = sorted(glob.glob(ENTRADA + "/**/" + nombre, recursive=True))
    if not ps: return None
    ok = _fechas_csv(_DESC); partes = []
    for D in pd.read_csv(ps[0], dtype={"Date": str, "Time": str}, usecols=["Date", "Time", "Open", "High", "Low", "Close"], chunksize=2_000_000):
        D = D[D["Date"].isin(ok)]
        if len(D): partes.append(D)
    D = pd.concat(partes, ignore_index=True)
    return LC.sqx_utc(D, nombre), D.Open, D.High, D.Low, D.Close

def _pq_m1(sim):
    ps = sorted(glob.glob(ENTRADA + "/**/m1/" + sim + "_m1.parquet", recursive=True))
    if not ps: return None
    D = _pq.read_table(ps[0], filters=[("particion", "=", "DESC")]).to_pandas()
    assert set(D["particion"].astype(str).unique()) <= {"DESC"}
    suf = "" if "o" in D.columns else "_bid"
    t = pd.DatetimeIndex(D["ts_utc"])
    t = t.tz_convert("UTC").tz_localize(None) if t.tz is not None else t    # ts_utc con o sin zona: siempre UTC
    return t, D["o" + suf], D["h" + suf], D["l" + suf], D["c" + suf]

def cargar(s):
    tipo, nombre = FUENTES_B[s]
    x = _sqx(nombre) if tipo == "sqx" else _pq_m1(nombre)
    if x is None: return None
    t, o, h, l, c = x
    if s in LC.ZONA_EUROPA:
        M = LC.velas(LC.a_zona(t, LC.ZONA_EUROPA[s]), o, h, l, c)
        M = LC.solo_desc(M, LC.fecha_local(M.index), _DESC)
        return LC.para_resumen_local(M), LC.momentos_local(M), len(M)
    M = LC.velas(LC.a_zona(t, "America/New_York"), o, h, l, c)
    M = LC.solo_desc(M, LC.fecha_ny(M.index), _DESC)
    return M, momentos(M), len(M)
"""

BUCLE_B = """    mercados, filas, sig, atr, rolls, datos = [], [], {}, {}, {}, []
    for s in [m for c in CLASES_LOTE for m in E.CLASES[c]]:
        x = cargar(s)
        if x is None:
            print(s, "sin datos", flush=True); datos.append(dict(mercado=s, sesiones=0)); continue
        Mr, P, nv = x; mercados.append(s); P["roll"] = 0; P["mercado"] = s
        filas.append(P.reset_index().rename(columns={"index": "f"}))
        S = CC.resumen_sesiones(Mr)
        assert set(int(x) for x in S.index) <= _DESC
        sig[s] = {r: E.senales(S, r) for r in E.REGLAS}; atr[s] = E.atr20_previo(S); rolls[s] = set()
        datos.append(dict(mercado=s, sesiones=len(S), rolls=0, primera=int(S.index.min()), ultima=int(S.index.max()),
                          **{"senales_" + r: int((sig[s][r] != 0).sum()) for r in E.REGLAS}))
        print(s, nv, "velas", len(S), "sesiones", round(time.time() - t0), "s", flush=True); del Mr
"""

CAMBIOS_B = [
    (BUCLE_A, BUCLE_B),
    ("        if clase not in CLASES_LOTE: continue\n",
     "        if clase not in CLASES_LOTE: continue\n        presentes = [s for s in E.CLASES[clase] if s in mercados]\n"
     "        if not presentes: print(E.nombre(regla, kk, clase), 'sin datos', flush=True); continue\n"),
    ("roll=rolls[s]) for s in E.CLASES[clase]]", "roll=rolls[s]) for s in presentes]"),
    ('**{"ops_" + s: len(o) for s, o in zip(E.CLASES[clase], ops)}', '**{"ops_" + s: len(o) for s, o in zip(presentes, ops)}'),
    ("    cols += [c for c in R.columns if c.startswith(\"ops_\") and c != \"ops_mes\"]\n",
     "    cols += [c for c in R.columns if c.startswith(\"ops_\") and c != \"ops_mes\"]\n    R = R.reindex(columns=list(dict.fromkeys(list(R.columns) + cols)))\n"),
]


def cuerpo_b() -> str:
    txt = CUERPO
    for viejo, nuevo in CAMBIOS_B:
        assert txt.count(viejo) == 1, viejo[:60]
        txt = txt.replace(viejo, nuevo)
    return txt


def armar_lote_b() -> str:
    from edgelab.discovery import lectura_contado as LC
    lector = lectura.CUERPO.split("\ndef main():")[0]
    partes = ["# EdgeLab: E0 por clase sobre canastas de la tanda 2 (2026-12-12), lote B (yen y Europa), solo sesiones DESC.",
              "# Generado por tools/kaggle_e0_canastas_t2_20261212.py --lote-b; no editar a mano.",
              "import glob, json, os, sys, types",
              f"TRAMOS = {lectura.tramos_desc()!r}",
              f"MOMENTOS = {json.dumps(lectura.MOMENTOS)}",
              f"COSTOS = {COSTOS_B!r}",
              f"CLASES_LOTE = {LOTE_B!r}",
              f"SEMILLA = {SEMILLA}",
              corrida._literal("SRC_ROLL", lectura.fuente(roll_nt8)),
              corrida._literal("SRC_T", corrida.fuente_t()),
              corrida._literal("SRC_CC", podar(CC, QUEDAN_CC)),
              corrida._literal("SRC_BANCO", podar(B, QUEDAN_BANCO)),
              corrida._literal("SRC_E0", podar(E)),
              corrida._literal("SRC_LC", podar(LC)),
              lector,
              'LC = _modulo("edgelab.discovery.lectura_contado", SRC_LC)',
              LECTOR_B % (FUENTES_B,),
              cuerpo_b()]
    txt = "\n".join(partes)
    assert not lectura.PALABRAS_VEDADAS.search(txt), lectura.PALABRAS_VEDADAS.search(txt)
    return txt


def podar(mod, quedan=None) -> str:
    """Fuente del módulo con sólo las funciones y clases que el cuaderno usa (más las constantes que ellas nombran), sin docstrings ni
    comentarios: el cuaderno queda legible y chico. `quedan=None` deja el módulo entero."""
    arbol = ast.parse(inspect.getsource(mod))
    if quedan is not None:
        defs = [n for n in arbol.body if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in quedan]
        otros = [n for n in arbol.body if isinstance(n, (ast.Assign, ast.AnnAssign))]
        usados = {x.id for d in defs for x in ast.walk(d) if isinstance(x, ast.Name)}
        quedan_a, cambio = [], True
        while cambio:
            cambio = False
            for n in otros:
                if n in quedan_a:
                    continue
                dest = {x.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) for x in ast.walk(t) if isinstance(x, ast.Name)}
                if dest & usados:
                    quedan_a.append(n); usados |= {x.id for x in ast.walk(n.value) if isinstance(x, ast.Name)}; cambio = True
        arbol.body = [n for n in arbol.body if isinstance(n, (ast.Import, ast.ImportFrom)) or n in defs or n in quedan_a]
    return corrida._limpio(ast.unparse(arbol))


QUEDAN_CC = ("fecha_operativa", "_fecha", "resumen_sesiones", "_pctl_previo", "_bloques", "_ventana_contigua", "_previo", "_bool",
             "condiciones_mercado")
QUEDAN_BANCO = ("Panel", "_cortes_desc", "armar_panel", "Ops", "_acum", "rendimiento", "bh", "e0")


def armar(clases=LOTE_A) -> str:
    mercados = [m for c in clases for m in E.CLASES[c]]
    costos = {m: round(v, 10) for m, v in corredor.costos_pts().items() if m in mercados}
    lector = lectura.CUERPO.split("\ndef main():")[0]
    partes = ["# EdgeLab: E0 por clase sobre canastas de la tanda 2 (2026-12-12), solo sesiones DESC.",
              "# Generado por tools/kaggle_e0_canastas_t2_20261212.py; no editar a mano.",
              "import glob, json, os, sys, types",
              f"TRAMOS = {lectura.tramos_desc()!r}",
              f"MOMENTOS = {json.dumps(lectura.MOMENTOS)}",
              f"COSTOS = {costos!r}",
              f"CLASES_LOTE = {tuple(clases)!r}",
              f"SEMILLA = {SEMILLA}",
              corrida._literal("SRC_ROLL", lectura.fuente(roll_nt8)),
              corrida._literal("SRC_T", corrida.fuente_t()),
              corrida._literal("SRC_CC", podar(CC, QUEDAN_CC)),
              corrida._literal("SRC_BANCO", podar(B, QUEDAN_BANCO)),
              corrida._literal("SRC_E0", podar(E)),
              lector, CUERPO]
    txt = "\n".join(partes)
    assert not lectura.PALABRAS_VEDADAS.search(txt), lectura.PALABRAS_VEDADAS.search(txt)
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar_lote_b() if "--lote-b" in sys.argv else armar())
