"""Formas de entrar y salir en las noches de MIEDO_UNICO, contra entrar 18:30 y salir 15:55. Uso: entrada_salida.py"""
# K68: excluye — `fichas.operar` deja afuera la sesión del empalme y la siguiente.
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import fichas as FI
from edgelab.sdk import senales as Q

AQUI = Path(__file__).resolve().parent; NUCLEO = ("ES", "NQ", "YM", "RTY"); BASE = "base"
DISP = {"retroceso 0,25": ("retroceso", dict(atr=0.25)), "retroceso 0,5": ("retroceso", dict(atr=0.5)), "giro 0,25": ("giro", dict(atr=0.25)), "barrida": ("barrida", {}), "rango fallido": ("falla_de_rango", {}), "ruptura 30": ("ruptura", dict(rango=30)), "ruptura 60": ("ruptura", dict(rango=60)), "recupera VWAP": ("vwap_reclamo", {}), "bajo VWAP 0,25": ("vwap_toque", dict(atr=0.25)), "clímax": ("climax", {})}


def variantes() -> dict[str, dict]:
    V = {BASE: {}}; hs = ("20:00", "22:00", "00:00", "02:00", "03:00", "04:00", "06:00", "08:00", "09:30", "10:00", "10:30", "12:00"); V |= {f"entra {h}": dict(ventana=[h, "15:55"]) for h in hs}
    for k in (0.1, 0.2, 0.3, 0.5): V[f"límite −{k}"] = dict(entrada=dict(limite_atr=k)); V[f"límite −{k}, si no 09:30"] = dict(entrada=dict(limite_atr=k, respaldo="09:30"))
    for d, (n, p) in DISP.items():
        for h in ("18:30", "03:00", "09:30"):
            for st in (None, "estructura"): V[f"{d} desde {h}" + (" con stop" if st else "")] = dict(ventana=[h, "15:55"], entrada=dict(disparador=n, parametros=p, hasta="14:00"), stop_atr=st)
    for h in ("03:00", "09:30", "12:00"):
        for s, n in ((1, "ganando"), (-1, "perdiendo")): V[f"entra {h} si venía {n}"] = dict(ventana=[h, "15:55"], condicion=dict(ventana=["18:30", h], signo=s))
    V |= {f"sale {h}": dict(ventana=["18:30", h]) for h in ("00:00", "02:00", "03:00", "04:00", "08:00", "09:30", "10:00", "11:00", "12:00", "14:00", "16:35")}; V |= {f"stop {k}": dict(stop_atr=k) for k in (0.25, 0.5, 0.75, 1.0)}
    ya = lambda s, t: dict(entrada=dict(disparador="inmediata"), stop_atr=s, objetivo_r=t / (s or 1.0)); V |= {f"objetivo {t}": ya(None, t) for t in (0.25, 0.5, 0.75, 1.0, 1.5)}; V |= {f"stop {s} objetivo {t}": ya(s, t) for s in (0.5, 0.75, 1.0) for t in (0.5, 1.0)}
    for i, t in ((0.5, 3), (0.5, 5), (0.7, 3), (0.7, 5), (None, 1)): V[f"días: IBS {i} tope {t}" if i else "días: uno más"] = dict(salida_dias=dict(ibs=i, tope=t, rango="dia"))
    return V


def mercado(s: str) -> pd.DataFrame:
    M = Q.cargar(s); S = Q.SENALES["MIEDO_UNICO"]; q1, q2 = S.funcion(M), S.funcion(M, avisos=2); fuerte = pd.Series(q2["activa"], M.ses); Q.SENALES["MIEDO_FIJO"] = Q.Senal(lambda M: q1, NUCLEO, -330, "copia ya calculada, sólo dentro de este script"); out = []
    for n, v in variantes().items():
        D = FI.operar(M, dict(dict(id=n, senal="MIEDO_FIJO", mercados=[s], ventana=["18:30", "15:55"], unidad="sesion20"), **v)); st = v.get("stop_atr"); r = D.riesgo_atr if "riesgo_atr" in D else (st or 1.0)
        out.append(pd.DataFrame(dict(variante=n, mercado=s, ses=D.fecha, evento=D.clase.eq("EVENTO"), neto=D.R * r, bruto=D.bruto * r, mae=D.mae * r)))
    X = pd.concat(out); X["fuerte"] = X.ses.map(fuerte).fillna(False); return X[X.neto.notna()]


def matriz(X: pd.DataFrame, noches: pd.DataFrame) -> pd.DataFrame:
    """Neto por noche (promedio de los mercados con contexto) y variante; el mercado que no entró vale cero."""
    return (X.pivot_table(index=["ses", "mercado"], columns="variante", values="neto").reindex(pd.MultiIndex.from_frame(noches)).fillna(0.0)).groupby("ses").mean()


def t_(x) -> np.ndarray: x = np.asarray(x, float); return x.mean(0) / np.where(x.std(0, ddof=1) > 0, x.std(0, ddof=1), np.nan) * np.sqrt(len(x))


if __name__ == "__main__":
    pd.set_option("display.width", 230, "display.max_columns", 40, "display.max_rows", 200)
    guarda = AQUI.parents[2] / "data" / "miedo_unico_variantes.parquet"                                  # la parte lenta (un minuto) queda fuera del repo; `--de-nuevo` la rehace
    if "--de-nuevo" in sys.argv or not guarda.exists():
        with ProcessPoolExecutor(3) as ex: pd.concat(ex.map(mercado, (*NUCLEO, "EMD")), ignore_index=True).to_parquet(guarda)
    X = pd.read_parquet(guarda)
    b = X[X.variante == BASE]; orden = list(variantes()); r = np.random.default_rng(3); T = []; print(len(orden) - 1, "variantes; base:", b[b.evento & b.mercado.ne("EMD")].groupby("ses").neto.mean().agg(["size", "mean"]).round(3).to_dict())
    for ctx in ("1 aviso o más", "2 o más"):
        f = b.evento & (b.fuerte | (ctx[0] == "1")); K = lambda q: b.loc[q, ["ses", "mercado"]]; A = matriz(X[X.evento], K(f & b.mercado.ne("EMD"))).reindex(columns=orden).fillna(0.0); E = matriz(X[X.evento], K(f & b.mercado.eq("EMD"))).reindex(columns=orden).fillna(0.0); Z = matriz(X[~X.evento], K(~b.evento & b.mercado.ne("EMD"))).reindex(columns=orden).fillna(0.0); d = A.drop(columns=BASE).sub(A[BASE], axis=0); m = np.arange(len(d)) < len(d) // 2; t = t_(d); W = d.to_numpy()
        azar = np.array([np.nanmax(t_(W * r.choice([-1.0, 1.0], (len(W), 1)))) for _ in range(1000)]); lim = np.quantile(azar, 0.95); usa = X[X.evento].groupby("variante").size() / f.sum()
        R = pd.DataFrame(dict(contexto=ctx, variante=d.columns, entra=[min((X.evento & (X.fuerte | (ctx[0] == "1")) & X.variante.eq(v) & X.mercado.ne("EMD")).sum() / (f & b.mercado.ne("EMD")).sum(), 1) for v in d.columns], neto=A[d.columns].mean().to_numpy(), t_neto=t_(A[d.columns]), dif=d.mean().to_numpy(), t_dif=t, mitad1=t_(d[m]), mitad2=t_(d[~m]), dif_2020=d[d.index >= 20200101].mean().to_numpy(), dif_EMD=E[d.columns].sub(E[BASE], axis=0).mean().to_numpy(), dif_sin_senal=Z[d.columns].sub(Z[BASE], axis=0).mean().to_numpy(), desvio=A[d.columns].std().to_numpy() / A[BASE].std(), peor=A[d.columns].min().to_numpy(), sharpe_noche=(A[d.columns].mean() / A[d.columns].std()).to_numpy())); T.append(R)
        print(f"\n##### {ctx}: {len(A)} noches; base neto {A[BASE].mean():+.3f} t {t_(A[[BASE]])[0]:.1f}, peor {A[BASE].min():+.2f}, media sobre desvío {A[BASE].mean() / A[BASE].std():.3f}; límite del azar para la diferencia: t {lim:.2f}; mayor real {np.nanmax(t):.2f} ({d.columns[np.nanargmax(t)]})"); print(R.drop(columns="contexto").sort_values("t_dif", ascending=False).head(22).round(3).to_string(index=False)); print("… las peores"); print(R.drop(columns="contexto").sort_values("t_dif").head(8).round(3).to_string(index=False))
        for u, w, n in ((m, ~m, "primera mitad"), (~m, m, "segunda mitad")): j = np.argsort(-np.nan_to_num(t_(d[u]), nan=-9))[:5]; print(f"las 5 mejores elegidas en la {n}: allí {W[u][:, j].mean():+.3f}, en la otra {W[w][:, j].mean():+.3f} |", "; ".join(d.columns[j]))
    pd.concat(T).to_csv(AQUI / "entrada_salida.csv", index=False, float_format="%.4f")
