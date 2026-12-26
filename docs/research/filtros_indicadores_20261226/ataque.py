"""Paso 7: ataque a la compra de las 18:00 tras una caída limpia: hora, salida, stop, umbrales, mercado y año. Sólo índices. Uso: ataque.py"""
from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

from edgelab.sdk import fichas as F
from edgelab.sdk import filtros as FI
from edgelab.sdk import senales as Q
from edgelab.sdk.senales import M0


def uno(sym):
    M = Q.cargar(sym); u = Q.ancho_sesion(M); q = np.flatnonzero(np.isfinite(u) & M.contigua & ~M.empalme & (M.bloque == "DESC") & np.isfinite(M.O[:, 955 - M0:970 - M0]).any(1)); P = pd.DataFrame(M.O).bfill(axis=1).to_numpy(); out = []; costo = float(F.costo_puntos(F._contrato(sym, {"contrato": "micro"}), "base"))
    for c in (0, 1, 5, 15, 30, 60, 120, 240, 360):
        i = q[np.isfinite(M.O[q, c])]; e = M.O[i, c]; d = dict(regla=c, mercado=sym, ses=M.ses[i], m_ent=c + M0, p_ent=e, lado=1.0, u=u[i], costo=costo / u[i])
        for nom, f in (("09:25", 925), ("11:00", 1020), ("15:55", 1315)): d["s" + nom] = (P[i, f] - e) / u[i]
        W = np.where(np.isfinite(M.L[i, c:1315]), M.L[i, c:1315], np.inf); A = np.where(np.isfinite(M.O[i, c:1315]), M.O[i, c:1315], np.inf); d["peor"] = (e - W.min(1)) / u[i]
        for st in (0.3, 0.5, 0.75, 1.0):
            n = e - st * u[i]; toca = W <= n[:, None]; k = toca.argmax(1); hay = toca.any(1); d[f"stop{st}"] = np.where(hay, np.minimum(n, A[np.arange(len(i)), k]) - e, P[i, 1315] - e) / u[i]
        out.append(pd.DataFrame(d))
    T = pd.concat(out, ignore_index=True); X, _ = FI.rasgos(M, T); T["libre"], T["poc"], T["ayer"] = X["PIVOTES_M15:libre"], X["PERFIL:poc_de_ayer"], X["AYER:retorno"]; return T


def fila(a, y): v = a[y] - a.costo; g = v.groupby(a.ses).sum(); return dict(ops=len(a), dias=a.ses.nunique(), bruto=a[y].mean(), neto=v.mean(), t=g.sum() / np.sqrt((g ** 2).sum()), acierto=(v > 0).mean())


if __name__ == "__main__":
    pd.set_option("display.width", 220)
    with ProcessPoolExecutor(3) as ex: T = pd.concat(list(ex.map(uno, ("NQ", "ES", "YM", "RTY", "EMD"))), ignore_index=True)
    base = (T.libre >= 0.5) & (T.poc < 0); z = T.regla == 0; todo = []
    def ver(tit, filas): r = pd.DataFrame(filas); r.insert(0, "corte", tit); todo.append(r); print("\n", r.round(3).to_string(index=False))
    ver("hora de entrada (minutos tras 18:00)", [dict(caso=c, **fila(T[base & (T.regla == c)], "s15:55")) for c in sorted(T.regla.unique())]); ver("salida", [dict(caso=s, **fila(T[base & z], s)) for s in ("s09:25", "s11:00", "s15:55", "stop0.3", "stop0.5", "stop0.75", "stop1.0")])
    ver("umbrales", [dict(caso=f"libre {a} poc {b}", **fila(T[z & (T.libre >= a) & (T.poc < b)], "s15:55")) for a in (0.25, 0.35, 0.5, 0.65, 0.8, 1.0) for b in (0.25, 0, -0.15, -0.3, -0.5)]); ver("mercado", [dict(caso=m, **fila(T[base & z & (T.mercado == m)], "s15:55")) for m in T.mercado.unique()])
    a = T[base & z]; ver("año", [dict(caso=k, **fila(h, "s15:55")) for k, h in a.groupby(a.ses // 10000)]); ver("día de la semana de la sesión", [dict(caso=k, **fila(h, "s15:55")) for k, h in a.groupby(pd.to_datetime(a.ses.astype(str)).dt.dayofweek.to_numpy())])
    un = a.groupby("ses").agg({"s15:55": "mean", "costo": "mean", "peor": "mean"}); n = un["s15:55"] - un.costo; print("\nuna canasta por noche:", len(un), "noches", round(n.mean(), 3), "t", round(n.mean() / n.std() * len(n) ** .5, 2), "sin las 5 mejores", round(n.sort_values()[:-5].mean(), 3), "| peor en contra p50/p90/p99", un.peor.quantile([.5, .9, .99]).round(2).tolist(), "| sesiones con dato", T[z].ses.nunique())
    r = np.random.default_rng(1); S_ = T[z & (T.mercado == "ES")].set_index("ses"); pd.concat(todo).to_csv(__file__.replace(".py", ".csv"), index=False, float_format="%.4f"); T[z & base].to_csv(__file__.replace("ataque.py", "caida_limpia_ops.csv.gz"), index=False, float_format="%.5g")
