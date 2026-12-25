"""Núcleo 3P (IBS_US2 y TEMPORADA_INTL4), SÓLO DESC: tamaño de 1 R con el rango viejo (cruza huecos) contra el corregido."""
import importlib.util, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, pandas as pd
R = Path("/home/user/EdgeLab"); sys.path[:0] = [str(R), str(R / "tools")]
def mod(nombre, ruta): s = importlib.util.spec_from_file_location(nombre, ruta); m = importlib.util.module_from_spec(s); sys.modules[nombre] = m; s.loader.exec_module(m); return m
F = mod("fwd", R / "tools/forward_nucleo3p_eproceso.py"); import edgelab.sdk.datos as nuevo
v = Path(tempfile.mkdtemp()) / "datos_viejo.py"; v.write_text(subprocess.run(["git", "show", "7445aed13:edgelab/sdk/datos.py"], cwd=R, capture_output=True, text=True, check=True).stdout); viejo = mod("edgelab.sdk.datos_viejo", v); viejo.raiz_datos = nuevo.raiz_datos
for n, M in (("viejo", viejo), ("corregido", nuevo)):
    F.cargar_sesiones_nt8 = lambda s, bloques, M=M: M.cargar_sesiones_nt8(s, bloques=("DESC",)); F.cargar_sesiones_dukascopy_m1 = lambda *a, bloques, M=M, **k: M.cargar_sesiones_dukascopy_m1(*a, bloques=("DESC",), **k)
    for p, f in (("IBS_US2", lambda: F._diaria_ibs_dev(("YM", "RTY"))), ("TEMPORADA_INTL4", lambda: F._diaria_temp_dev()[0])):
        try: x = f()
        except Exception as e: print(n, p, "no se pudo:", type(e).__name__, str(e)[:150]); continue
        m = x.groupby([x.index.year, x.index.month]).sum(); d = x[x != 0]; print(f"{n:10s}{p:17s} R total {x.sum():+.1f} | días activos {len(d)} | media {d.mean():+.4f} | t mensual {m.mean()/m.std()*len(m)**.5:.2f} | Sharpe {m.mean()/m.std()*12**.5:.2f} | desde 2019 {x[x.index.year>=2019].sum():+.1f} R")
# COMUN: mismos días activos en las dos versiones
G = {}
for n, M in (("viejo", viejo), ("corregido", nuevo)): F.cargar_sesiones_nt8 = lambda s, bloques, M=M: M.cargar_sesiones_nt8(s, bloques=("DESC",)); G[n] = F._diaria_ibs_dev(("YM", "RTY"))
X = pd.DataFrame(G); X = X[(X.viejo != 0) & (X.corregido != 0)]; print("IBS_US2, días activos en ambas:", len(X), "| media", X.mean().round(4).to_dict(), "| correlación", round(X.corr().iloc[0, 1], 3))
