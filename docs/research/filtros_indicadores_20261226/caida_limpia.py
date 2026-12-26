"""Paso 6: ¿la pista vive sola? Comprar TODAS las sesiones a una hora fija y salir 15:55 del mismo día, con y sin «caída limpia» (sin máximos de 15 min intactos a menos de medio rango por encima y precio bajo el más operado de ayer).
Sin estrategias de por medio; venta en el espejo exacto; oro y petróleo aparte; descontando cuánto cayó ayer y dónde cerró. Uso: caida_limpia.py <carpeta del paso 1>"""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from edgelab.sdk import fichas as F
from edgelab.sdk import filtros as FI
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0

HORAS = {"18:00": 0, "03:00": 540, "09:30": 930, "11:00": 1020}; IDX = ("NQ", "ES", "YM", "RTY", "EMD")


def uno(sym):
    M = Q.cargar(sym); u = Q.ancho_sesion(M); fin = M.primera(M.O, 955, 14); out = []
    for h, c in HORAS.items():
        i = np.flatnonzero(np.isfinite(M.O[:, c]) & np.isfinite(fin) & np.isfinite(u) & M.contigua & ~M.empalme & (M.bloque == "DESC"))
        for s in (1.0, -1.0): out.append(pd.DataFrame(dict(regla=h, mercado=sym, ses=M.ses[i], m_ent=c + M0, p_ent=M.O[i, c], lado=s, u=u[i], bruto=s * (fin[i] - M.O[i, c]) / u[i])))
    T = pd.concat(out, ignore_index=True); T["costo"] = float(F.costo_puntos(F._contrato(sym, {"contrato": "micro"}), "base")) / T.u; X, fal = FI.rasgos(M, T); return T, X, fal


def t_dia(v, d):
    g = pd.Series(v).groupby(d).sum(); return g.sum() / np.sqrt((g ** 2).sum())


if __name__ == "__main__":
    pd.set_option("display.width", 230)
    with ProcessPoolExecutor(3) as ex: R = list(ex.map(uno, IDX + ("GC", "CL")))
    T, X = (pd.concat([r[k] for r in R], ignore_index=True) for k in (0, 1)); f0 = pd.concat([r[2][2] for r in R], ignore_index=True); A = pd.concat([pd.read_parquet(f"{sys.argv[1]}/T_{s}.parquet") for s in IDX]); usadas = set(A.ses[(A.tipo == "auditada") & A.familia.eq("noche o varios días")]); T["neto"] = T.bruto - T.costo; T["g"] = np.where(T.mercado.isin(IDX), "índices", T.mercado); T["año"] = T.ses // 10000
    lib, poc = X["PIVOTES_M15:libre"] >= 0.5, X["PERFIL:poc_de_ayer"]; F_ = {"todas": lib | True, "camino libre": lib, "bajo POC −0,25": poc < -0.25, "caída limpia": lib & (poc < 0), "caída limpia honda (−0,25)": lib & (poc < -0.25), "caída sin camino": ~lib & (poc < -0.25), "camino falso y bajo POC": (f0["PIVOTES_M15:libre"] >= 0.5) & (poc < 0), "ayer cayó > 0,4 (control)": X["AYER:retorno"] < -0.4, "caída limpia y ayer NO cayó > 0,4": lib & (poc < 0) & ~(X["AYER:retorno"] < -0.4), "ayer cayó > 0,4 sin camino limpio": ~(lib & (poc < 0)) & (X["AYER:retorno"] < -0.4)}
    fil = []
    for (g, h, s), t in T.groupby(["g", "regla", "lado"]):
        for k, m in F_.items():
            a = t[m[t.index]]
            if len(a) < 40: continue
            sin = a[~a.ses.isin(usadas)]; e = [a.neto[a["año"].between(x, y)].mean() for x, y in ((2006, 2013), (2014, 2019), (2020, 2026))]; fil.append(dict(grupo=g, hora=h, lado="compra" if s > 0 else "venta", filtro=k, n=len(a), dias=a.ses.nunique(), bruto=a.bruto.mean(), neto=a.neto.mean(), t=t_dia(a.neto, a.ses), sin_estrategia=sin.neto.mean(), n_sin=len(sin), e06_13=e[0], e14_19=e[1], e20_26=e[2]))
    R = pd.DataFrame(fil); R.to_csv(__file__.replace(".py", ".csv"), index=False, float_format="%.4f"); print(R[(R.grupo == "índices")].round(3).to_string(index=False)); print(R[(R.grupo != "índices") & R.filtro.isin(["todas", "caída limpia"])].round(3).to_string(index=False))
