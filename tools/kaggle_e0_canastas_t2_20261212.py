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
              f"SRC_ROLL = {json.dumps(lectura.fuente(roll_nt8))}",
              f"SRC_T = {json.dumps(corrida.fuente_t())}",
              f"SRC_CC = {json.dumps(corrida._limpio(inspect.getsource(CC)))}",
              f"SRC_BANCO = {json.dumps(corrida._limpio(inspect.getsource(B)))}",
              f"SRC_E0 = {json.dumps(corrida._limpio(inspect.getsource(E)))}",
              lector, CUERPO]
    txt = "\n".join(partes)
    assert not lectura.PALABRAS_VEDADAS.search(txt), lectura.PALABRAS_VEDADAS.search(txt)
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
