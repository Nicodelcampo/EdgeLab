"""Paso 3: la pista de las noches, probada comprando TODAS las noches (15:55 a 15:55) y aparte en las que ninguna estrategia auditada estaba adentro. Uso: noches.py <carpeta del paso 1>"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from edgelab.sdk import fichas as F
from edgelab.sdk import filtros as FI
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0

MIRAR = ["PIVOTES_M15:cuantas_adelante", "PIVOTES_M15:libre", "PIVOTES_M15:balance", "PIVOTES_M60:libre", "IGUALES_M5:libre", "IGUALES_M5:cuantas_adelante", "PERFIL:poc_de_ayer", "PERFIL:falta_al_borde_del_area", "PERFIL:fuera_del_area", "AYER:falta_al_extremo_de_ayer", "AYER:lugar_en_ayer", "FVG_M5:cuantas_atras", "PRECIO:rango_gastado", "VOLUMEN:relativo_30", "CONTEXTO:vix", "PRECIO:lugar_en_el_rango", "PRECIO:impulso_180"]


def noche(a):
    sym, dest = a; M = Q.cargar(sym); u = Q.ancho_sesion(M); c = 955 - M0; n = len(M.ses); sig = np.arange(n) + 1; i = np.arange(n - 1); ok = np.isfinite(M.O[i, c]) & np.isfinite(M.O[i + 1, c]) & np.isfinite(u[i]) & M.contigua[i + 1] & ~M.empalme[i + 1] & (M.bloque[i] == "DESC") & (M.bloque[i + 1] == "DESC"); i = i[ok]
    T = pd.DataFrame(dict(regla="noche", ses=M.ses[i], m_ent=955, p_ent=M.O[i, c], lado=1.0, u=u[i])); T["mercado"] = sym; T["bruto"] = (M.O[i + 1, c] - T.p_ent) / T.u; T["costo"] = float(F.costo_puntos(F._contrato(sym, {"contrato": "micro"}), "base")) / T.u
    X, f = FI.rasgos(M, T); H, L = M.rango(M0, 954); T["ibs"] = ((T.p_ent - L[i]) / (H - L)[i]).to_numpy(); return T, X, f


if __name__ == "__main__":
    c = sys.argv[1]; pd.set_option("display.width", 220)
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(noche, [(s, c) for s in ("NQ", "ES", "YM", "RTY", "EMD", "GC", "CL")]))
    T, X = (pd.concat([r[k] for r in R], ignore_index=True) for k in (0, 1)); fal = [pd.concat([r[2][k] for r in R], ignore_index=True) for k in range(4)]; A = pd.concat([pd.read_parquet(f"{c}/T_{s}.parquet") for s in ("NQ", "ES", "YM", "RTY", "EMD")]); A = A[(A.tipo == "auditada") & A.familia.eq("noche o varios días")]; usadas = set(A.ses)
    idx = T.mercado.isin(["NQ", "ES", "YM", "RTY", "EMD"]).to_numpy(); libre = ~T.ses.isin(usadas).to_numpy(); out = []
    for g, m in {"índices, todas": idx, "índices, noches sin estrategia": idx & libre, "índices, noches con estrategia": idx & ~libre, "oro": T.mercado.eq("GC").to_numpy(), "petróleo": T.mercado.eq("CL").to_numpy()}.items():
        t, x = T[m], X.loc[m, MIRAR]; y = t.bruto.clip(-3, 3); y = (y - y.groupby(t.mercado).transform("mean")).to_numpy(); P = FI.puestos(x, t.mercado); d = t.ses.to_numpy(); tt, nulo = FI.examinar(P, y, d, 100); I = FI.puestos(t[["ibs"]], t.mercado)[:, 0].astype(float); Z = np.c_[I, I ** 2, np.ones(len(I))]; yr = y - Z @ np.linalg.lstsq(Z, y, rcond=None)[0]; tc = FI.examinar(P, yr, d, 0)[0]
        z = [np.nan if k not in fal[0] else np.max(np.array([FI.examinar(FI.puestos(q.loc[m, [k]], t.mercado), y, d, 0)[0][0] for q in fal]) * np.sign(tt[j])) for j, k in enumerate(MIRAR)]
        out.append(pd.DataFrame(dict(grupo=g, rasgo=MIRAR, n=len(t), noches=len(np.unique(d)), t=tt, t_sin_ibs=tc, t_mejor_falsa=z, medio_alto=[t.bruto.to_numpy()[P[:, k] > 0].mean() for k in range(len(MIRAR))], medio_bajo=[t.bruto.to_numpy()[P[:, k] < 0].mean() for k in range(len(MIRAR))], costo=t.costo.mean(), limite_azar=np.quantile(nulo, 0.95)))); print("\n", out[-1].round(3).to_string(index=False))
    pd.concat(out).to_csv(__file__.replace("noches.py", "noches.csv"), index=False, float_format="%.4f")
