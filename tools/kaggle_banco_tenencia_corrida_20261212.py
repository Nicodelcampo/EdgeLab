#!/usr/bin/env python3
"""Arma el script autocontenido que corre en Kaggle la calibración del banco de tenencia (`tools/banco_tenencia.py`) sobre la salida
del notebook privado `nicolasbuttaro/edgelab-banco-tenencia-20261212` (precios por sesión DESC, armado por
`tools/kaggle_banco_tenencia_20261212.py`).

Por qué en Kaggle: la salida de un notebook se baja de un dominio que la nube de Duet no alcanza. Esta corrida mide allá y escribe
el resumen y el control de costos en el registro del notebook, entre marcadores, para leerlos con el puente.

Embebe sin cambios de lógica `edgelab/discovery/banco_tenencia.py`, las funciones de t de Student de
`edgelab/research/motor_regimen_2etapas.py` y `tools/banco_tenencia.py`. La partición A5 se reemplaza por un módulo mínimo que sólo
reconoce las sesiones DESC (la misma lista de tramos que la lectura de precios): es más estricto que el original, porque toda
sesión fuera de esa lista falla. Los costos se calculan acá con `edgelab/costos.py` y viajan como constantes.

  python tools/kaggle_banco_tenencia_corrida_20261212.py > /tmp/banco_tenencia_corrida.py
"""
from __future__ import annotations

import ast
import inspect
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))

import banco_tenencia as corredor  # noqa: E402
import kaggle_banco_tenencia_20261212 as lectura  # noqa: E402
from edgelab.discovery import banco_tenencia as B  # noqa: E402
from edgelab.research import motor_regimen_2etapas as motor  # noqa: E402

MODULO_PARTICION = "edgelab.particion"
CORTE = "PRIMERA_SESION_FUERA"


class _Renombrar(ast.NodeTransformer):
    """Lleva la importación de la partición al módulo mínimo y renombra la constante del corte."""

    def visit_ImportFrom(self, n):
        if n.module and n.module.endswith("holdout"):
            n.module = MODULO_PARTICION
            for a in n.names:
                if a.name.startswith("HOLDOUT"):
                    a.name = CORTE
        return n

    def visit_Name(self, n):
        if n.id.startswith("HOLDOUT"):
            n.id = CORTE
        return n


def _limpio(src: str) -> str:
    arbol = _Renombrar().visit(ast.parse(src))
    for n in ast.walk(arbol):
        if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef)) and n.body and isinstance(n.body[0], ast.Expr) \
                and isinstance(getattr(n.body[0], "value", None), ast.Constant) and isinstance(n.body[0].value.value, str):
            n.body = n.body[1:] or [ast.Pass()]
    return ast.unparse(ast.fix_missing_locations(arbol))


def fuente_t() -> str:
    arbol = ast.parse(inspect.getsource(motor))
    quedan = [n for n in arbol.body if isinstance(n, ast.FunctionDef) and n.name in ("_betacf", "_betainc", "_t_sf_scalar")]
    return "import math\n" + _limpio(ast.unparse(ast.Module(body=quedan, type_ignores=[])))


def fuente_corredor() -> str:
    arbol = ast.parse(inspect.getsource(corredor))
    arbol.body = [n for n in arbol.body if not (isinstance(n, ast.FunctionDef) and n.name in ("main", "costos_pts"))
                  and not (isinstance(n, ast.If))]
    return _limpio(ast.unparse(arbol))


CUERPO = r'''
import glob, os, sys, types
import pandas as pd

def _modulo(nombre, src):
    m = types.ModuleType(nombre); m.__file__ = "/kaggle/working/" + nombre.replace(".", "_") + ".py"
    sys.modules[nombre] = m; exec(compile(src, nombre, "exec"), m.__dict__); return m

for p in ("edgelab", "edgelab.research", "edgelab.discovery"): sys.modules.setdefault(p, types.ModuleType(p))
_DESC = set()
import datetime as _dt
for a, b in TRAMOS:
    d = _dt.date(a // 10000, a // 100 % 100, a % 100); h = _dt.date(b // 10000, b // 100 % 100, b % 100)
    while d <= h:
        if d.weekday() < 5: _DESC.add(int(d.strftime("%Y%m%d")))
        d += _dt.timedelta(days=1)
part = types.ModuleType("edgelab.particion"); part.PRIMERA_SESION_FUERA = 20261001
part.a5_bloque = lambda f: "DESC" if int(f) in _DESC else "OTRO"; sys.modules["edgelab.particion"] = part
_modulo("edgelab.research.motor_regimen_2etapas", SRC_T)
B = _modulo("edgelab.discovery.banco_tenencia", SRC_BANCO); sys.modules["edgelab.discovery"].banco_tenencia = B
C = _modulo("corredor_banco_tenencia", SRC_CORREDOR.replace("Path(__file__).resolve().parents[1]", "Path('/kaggle/working')"))

def main():
    arch = glob.glob("/kaggle/input/**/momentos_desc.csv.gz", recursive=True)
    if not arch: raise SystemExit("no encuentro momentos_desc.csv.gz")
    T = pd.read_csv(arch[0]); P = B.armar_panel(T, COSTOS)
    R, res, ctrl = C.correr(P, rapido=bool(int(os.environ.get("RAPIDO", "0"))), procesos=os.cpu_count() or 4)
    R.to_csv("/kaggle/working/replicas.csv.gz", index=False)
    print("===RESUMEN===\n" + res.round(4).to_csv(index=False) + "===FIN===", flush=True)
    print("===CONTROL_COSTO===\n" + ctrl.round(4).to_csv(index=False) + "===FIN===", flush=True)
    rol = T.groupby("mercado").agg(sesiones=("f", "size"), rolls=("roll", "sum"),
                                  falta_0930=("p_0930", lambda x: round(float(x.isna().mean()), 4)),
                                  falta_1400=("p_1400", lambda x: round(float(x.isna().mean()), 4)),
                                  falta_1600=("p_1600", lambda x: round(float(x.isna().mean()), 4))).reset_index()
    print("===DATOS===\n" + rol.to_csv(index=False) + "===FIN===", flush=True)

main()
'''


def _literal(nombre: str, src: str) -> str:
    """Fuente como cadena cruda de varias líneas: se lee y se copia al cuaderno sin escapes."""
    comillas = "'" * 3
    assert comillas not in src and chr(92) not in src, nombre
    return f"{nombre} = r{comillas}\n{src}\n{comillas}"


def armar() -> str:
    costos = {m: round(v, 10) for m, v in corredor.costos_pts().items()}
    partes = ["# EdgeLab: calibracion del banco de tenencia (2026-12-12), solo sesiones DESC; 0 pruebas al contador.",
              "# Generado por tools/kaggle_banco_tenencia_corrida_20261212.py; no editar a mano.",
              f"TRAMOS = {lectura.tramos_desc()!r}",
              f"COSTOS = {costos!r}",
              _literal("SRC_T", fuente_t()),
              _literal("SRC_BANCO", _limpio(inspect.getsource(B))),
              _literal("SRC_CORREDOR", fuente_corredor()),
              CUERPO]
    txt = "\n".join(partes)
    assert not lectura.PALABRAS_VEDADAS.search(txt), lectura.PALABRAS_VEDADAS.search(txt)
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
