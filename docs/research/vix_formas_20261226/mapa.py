"""Formas del VIX que faltaban medir (no su nivel): qué hace cada mercado la noche y el día siguientes. Sólo DESC.

El VIX cierra 16:15; se opera desde las 18:05 de ese día. Se elige en años impares y se lee en pares, y al revés; el azar es el mismo estado corrido en el calendario.
K68: excluye — motor de fichas."""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT))
from edgelab.sdk import fichas as F, senales as S  # noqa: E402

GRUPOS = {"indices": ["ES", "NQ", "YM", "RTY"], "oro": ["GC"], "plata_cobre": ["SI", "HG"], "petroleo": ["CL"], "bonos": ["ZN", "ZB"], "euro_libra": ["6E", "6B"], "yen": ["6J"]}
VENTANAS = {"noche": ["18:05", "09:25"], "dia": ["09:31", "15:55"], "todo": ["18:05", "15:55"]}


def estados() -> pd.DataFrame:
    """Un renglón por fecha de cierre; todo se sabe a las 16:15 de ese día."""
    c = S._cboe().copy(); c.index = pd.to_datetime(c.index); v = c.vix_close.dropna(); d = pd.DataFrame(index=v.index); r = v.pct_change(fill_method=None)
    M = S.cargar_con_pasado("ES"); k = pd.Series(M.ultimo(955), pd.to_datetime(M.ses.astype(str))); u = pd.Series(S.ancho_sesion(M), k.index); e = (k.diff() / u).where(pd.Series(M.contigua & ~M.empalme, k.index)).reindex(v.index)
    o, h, l = (c[f"vix_{x}"].reindex(v.index) for x in ("open", "high", "low")); pos = (v - l) / (h - l); med = v.rolling(10, min_periods=6).mean(); p = lambda x, q: x > x.rolling(250, min_periods=120).quantile(q).shift(1)
    d["sube_con_indice"] = (r > .02) & (e > .1); d["baja_con_indice"] = (r < -.02) & (e < -.1); d["cierra_en_minimo"] = (pos < .1) & (v > med); d["cierra_en_maximo"] = pos > .9
    d["pico_desarmado"] = (h / v.shift(1) > 1.10) & (v < o); d["pico_firme"] = (h / v.shift(1) > 1.10) & (pos > .7); d["hundido"] = v < .9 * med; d["tres_subas"] = (r > 0) & (r.shift(1) > 0) & (r.shift(2) > 0); d["tres_bajas"] = (r < 0) & (r.shift(1) < 0) & (r.shift(2) < 0) & (v > 20)
    d["pierde_20"] = (v < 20) & (v.shift(1) >= 20); d["cruza_20"] = (v >= 20) & (v.shift(1) < 20); d["nasdaq_mas_caro"] = p(c.vxn_close / c.vix_close, .8); d["russell_mas_caro"] = p(c.rvx_close / c.vix_close, .8); d["oro_mas_caro"] = p(c.gvz_close / c.vix_close, .8)
    d["REF_sobre_media"] = v > 1.1 * med; return d.where(v.notna()).astype(bool)


def largos(sym: str) -> pd.DataFrame:
    M = S.cargar_con_pasado(sym); X = []; hora = {"costo": "hora"} if sym == "6J" else {}      # sin spread medido por hora: el costo de siempre
    for n, w in VENTANAS.items(): o = F.operar(M, dict(id="X", senal="MIEDO", mercados=[sym], ventana=w, unidad="tr20", **hora)); X.append(pd.DataFrame(dict(sym=sym, v=n, f=o.fecha.astype(int), b=o.bruto, c=o.costo)))
    x = pd.concat(X); s = pd.Series(M.ses).shift(1); s[~M.contigua] = np.nan; x["previa"] = x.f.map(dict(zip(M.ses, s))); return x.dropna(subset=["previa"])


def t(x): x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 9 else np.nan


def main():
    E = estados()
    with ProcessPoolExecutor(3) as p: L = pd.concat(p.map(largos, sum(GRUPOS.values(), [])))
    f = pd.to_datetime(L.previa.astype(int).astype(str)); L["fd"] = f.to_numpy(); L["g"] = L.sym.map({m: g for g, q in GRUPOS.items() for m in q}); D = L.groupby(["g", "v", "fd"])[["b", "c"]].mean(); R, rng = [], np.random.default_rng(3)
    W = {(g, v): D.loc[(g, v)] for g in GRUPOS for v in VENTANAS}; cal = E.index
    def tabla(E):
        out = []
        for (g, v), x in W.items():
            q = E.reindex(x.index).fillna(False).to_numpy(bool); b, c, a = x.b.to_numpy(), x.c.to_numpy(), x.index.year.to_numpy()
            for j, n in enumerate(E.columns):
                m = q[:, j]
                if m.sum() < 40: continue
                l = 1 if b[m].mean() >= 0 else -1; y = l * b - c; i, z = m & (a % 2 == 1), m & (a % 2 == 0); li, lz = np.sign(b[i].mean()), np.sign(b[z].mean())
                out.append((g, v, n, l, m.sum(), l * b[m].mean(), y[m].mean(), t(y[m]), y[m & (a < 2020)].mean(), y[m & (a >= 2020)].mean(), y[i].mean(), y[z].mean(), t((li * b - c)[i]), (li * b - c)[z].mean(), t((li * b - c)[z]), t((lz * b - c)[z]), (lz * b - c)[i].mean(), (l * b[~m]).mean()))
        return pd.DataFrame(out, columns="grupo ventana estado lado dias bruto neto t hasta2019 desde2020 impares pares t_imp lee_pares t_lee_pares t_par lee_impares sin_estado".split())
    T = tabla(E); T.round(4).to_csv(Path(__file__).parent / "TABLA.csv", index=False); pd.set_option("display.width", 250); N = T[~T.estado.str.startswith("REF")]
    print(len(T), "celdas; netas positivas", (N.neto > 0).mean().round(2)); print(T.sort_values("t", ascending=False).head(22).round(3).to_string(index=False))
    a, b = N[N.t_imp > 1.5], N[N.t_par > 1.5]; print("elegidas en impares", len(a), "leen en pares", round(a.lee_pares.mean(), 4), "| en pares", len(b), "leen en impares", round(b.lee_impares.mean(), 4))
    Z = [tabla(pd.DataFrame(np.roll(E.to_numpy(), int(k), 0), cal, E.columns)) for k in rng.integers(250, len(E) - 250, 100)]; mx = np.array([z[~z.estado.str.startswith("REF")].t.max() for z in Z]); print("mejor t", round(N.t.max(), 2), "azar: media", mx.mean().round(2), "95 %", np.quantile(mx, .95).round(2), "p", (1 + (mx >= N.t.max()).sum()) / 101, "| celdas t>2:", int((N.t > 2).sum()), "azar", np.mean([(z.t > 2).sum() for z in Z]))


if __name__ == "__main__": main()
