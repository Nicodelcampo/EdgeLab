"""Paso 1: junta las operaciones (estrategias auditadas y entradas genéricas), les agrega los rasgos y guarda una tabla por mercado. Sólo DESC. Uso: correr.py <carpeta>"""
from __future__ import annotations

import sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import disparadores as DI
from edgelab.sdk import fichas as F
from edgelab.sdk import filtros as FI
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0

RAIZ = Path(__file__).resolve().parents[3]; GENERICOS = ("NQ", "ES", "YM", "RTY", "EMD", "GC", "CL")
RUPTURA, REVERSION, LARGA = "ruptura", "reversión", "noche o varios días"
FAMILIA = dict(ORB_NQ=RUPTURA, RUPTURA_PREVIA=RUPTURA, ORO_MADRUGADA=RUPTURA, SIGUE_FED=LARGA, DEVUELVE=REVERSION, DEVUELVE_CON_MIEDO=REVERSION, REVERSION_DE_DIA=REVERSION, ENERGIA_AL_REVES=REVERSION, METALES_02=REVERSION, METALES_03=REVERSION, TERCER_VIERNES=REVERSION)
ENTRADAS = dict(ruptura=RUPTURA, climax=RUPTURA, vwap_reclamo=RUPTURA, retroceso=REVERSION, giro=REVERSION, barrida=REVERSION, falla_de_rango=REVERSION, vwap_toque=REVERSION)


def auditadas(sym: str, M: Q.Mercado) -> pd.DataFrame:
    t = [FI.operaciones(pd.read_csv(f), M, f.name.split(".")[0]).assign(tipo="auditada", familia=FAMILIA.get(f.name.split(".")[0], LARGA)) for f in sorted((RAIZ / "docs" / "estrategias").glob("*.csv.gz"))]; return pd.concat([x for x in t if len(x)], ignore_index=True) if any(map(len, t)) else pd.DataFrame()


def genericas(M: Q.Mercado, u: np.ndarray) -> pd.DataFrame:
    """Entradas simples sin ninguna condición: una por lado, sesión y disparador, 09:30 a 15:00, stop 0,3 y salida 15:55. No son estrategias: dan casos."""
    out = []; i0, i1 = M.col(570), M.col(955); val = np.isfinite(u) & (u > 0) & M.contigua & ~M.empalme; W = np.isfinite(M.O[:, i1:i1 + 15]); val &= W.any(1); fin = (i1 + W.argmax(1)).astype(np.int64); px = M.O[np.arange(len(u)), fin]; w = int(fin[val].max()) + 1; V = np.nan_to_num(M.V[:, :w])
    for g in (1.0, -1.0):
        O, C = np.ascontiguousarray(g * M.O[:, :w]), g * M.C[:, :w]; H, L = (np.ascontiguousarray(x) for x in ((M.H[:, :w], M.L[:, :w]) if g > 0 else (-M.L[:, :w], -M.H[:, :w])))
        for nom, fam in ENTRADAS.items():
            A, B = DI.DISPARADORES[nom](DI.Sesion(O, H, L, C, V, i0, u)); x = DI.ejecutar(np.ascontiguousarray(A), np.ascontiguousarray(B), O, L, H, u, i0, M.col(900), fin, g * px, val, 0.3, False, 0.0, 1, 0.05, 1.5, 0); i = x[:, 0].astype(int)
            out.append(pd.DataFrame(dict(regla="g_" + nom, familia=fam, tipo="generica", ses=M.ses[i], m_ent=x[:, 1].astype(int) + M0, p_ent=g * x[:, 3], lado=g, puntos=x[:, 4] - x[:, 3])))
    for nom, v, en, fam in (("g_ruptura_rango", ["09:30", "15:55"], dict(disparador="ruptura_rango", disparos=2), RUPTURA), ("g_ruptura_londres", ["03:00", "09:25"], dict(disparador="ruptura_rango", disparos=2), RUPTURA), ("g_golpe_apertura", ["09:30", "15:55"], dict(disparador="golpe_contra_apertura", parametros=dict(atr=0.2, hasta=330)), REVERSION)):
        d = F.operar(M, dict(id=nom, senal="SIEMPRE", mercados=[M.sym], ventana=v, unidad="sesion20", stop_atr=0.3, entrada=en), detalle=True)
        out.append(pd.DataFrame(dict(regla=nom, familia=fam, tipo="generica", ses=d.fecha, m_ent=d.m_ent, p_ent=d.p_ent, lado=d.lado, puntos=d.lado * (d.p_sal - d.p_ent))))
    return pd.concat(out, ignore_index=True)


def mercado(a) -> str:
    sym, dest = a; t0 = time.time(); M = Q.cargar(sym); u = Q.ancho_sesion(M); T = auditadas(sym, M)
    if sym in GENERICOS: T = pd.concat([T, genericas(M, u)], ignore_index=True)
    i = np.searchsorted(M.ses, T.ses); i = np.minimum(i, len(M.ses) - 1); j = T.m_ent.to_numpy(int) - M0; ok = (M.ses[i] == T.ses) & np.isfinite(u[i]); ok &= np.isfinite(M.C[i, j]) & (M.bloque[i] == "DESC"); fuera = int((~ok).sum()); T = T[ok].reset_index(drop=True); i, j = i[ok], j[ok]
    C = pd.DataFrame(M.C).ffill(axis=1).to_numpy(); T["mercado"] = sym; T["u"] = u[i]; T["bruto"] = T.puntos / T.u; T["costo"] = float(F.costo_puntos(F._contrato(sym, {"contrato": "micro"}), "base")) / T.u
    for n in (15, 60): T[f"a_{n}"] = T.lado * (C[i, np.minimum(j + n - 1, 1379)] - T.p_ent) / T.u
    X, falsas = FI.rasgos(M, T); T.to_parquet(f"{dest}/T_{sym}.parquet"); X.to_parquet(f"{dest}/X_{sym}.parquet"); [f.to_parquet(f"{dest}/F{k}_{sym}.parquet") for k, f in enumerate(falsas)]
    return f"{sym}: {len(T)} operaciones ({fuera} sin vela o sin rango), {X.shape[1]} rasgos, {time.time() - t0:.0f} s"


if __name__ == "__main__":
    syms = sys.argv[2:] or ["NQ", "ES", "YM", "RTY", "EMD", "GC", "CL", "SI", "HG", "NG", "6E", "6B", "ZN", "ZB"]
    with ProcessPoolExecutor(3) as ex:
        for x in ex.map(mercado, [(s, sys.argv[1]) for s in syms]): print(x, flush=True)
