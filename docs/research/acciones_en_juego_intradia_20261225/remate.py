"""Remate de la regla B (ruptura de 5 min, 20 en juego, stop 1 ATR), que fue la que repitió el bruto en los reservados. Descriptivo:
no elige nada nuevo. Uso: python -I remate.py <tmp>. Escribe T7_REMATE_B.csv, T8_POR_ANIO.csv y SERIE_DIARIA_B.csv en esta carpeta."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from medir import Datos, cargar, t  # noqa: E402
from probar import reglas, ruptura  # noqa: E402

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[2]


def res(nom, o):
    g = o.groupby("dia")[["r", "mercado"]].mean(); b = g.r.to_numpy(); e = (g.r - g.mercado).to_numpy()
    x = {"var": nom, "ops_dia": len(o) / len(g), "dias": len(g), "bruto": 1e4 * b.mean(), "t_b": t(b), "exceso": 1e4 * e.mean(), "t_e": t(e),
         "sin10": 1e4 * np.sort(b)[::-1][10:].mean(), "largo": 1e4 * o.r[o.lado > 0].mean(), "corto": 1e4 * o.r[o.lado < 0].mean()}
    for c in (5, 10, 15, 20): x[f"n{c}"] = 1e4 * b.mean() - c; x[f"t{c}"] = t(b - c / 1e4)
    x["sharpe_n10"] = x["t10"] / np.sqrt(len(b)) * np.sqrt(252)
    return x


def main():
    F, ops, tar, ea = [], [], [], []
    for cual in ("eleccion", "reserva"):
        d = cargar(sys.argv[1], cual, minuto=True)
        grande = (d["dv14"] >= 100e6) & (d["ay"] >= 20)
        casos = {"base": {}, "sin cortos con SSR": dict(sin_ssr=True), "SSR + 1 min tarde": dict(sin_ssr=True, tarde=1),
                 "SSR + 2 min tarde": dict(sin_ssr=True, tarde=2), "SSR + sale 15:50": dict(sin_ssr=True, fin=380),
                 "SSR + stop 0,5 ATR": dict(sin_ssr=True, f=0.5), "SSR + stop 2 ATR": dict(sin_ssr=True, f=2.0),
                 "SSR + 10 por día": dict(sin_ssr=True, K=10), "SSR + 30 por día": dict(sin_ssr=True, K=30),
                 "SSR + rango 15 min": dict(sin_ssr=True, n=15, rv="rv15"),
                 "SSR + sólo grandes (>100 M, >20 USD)": dict(sin_ssr=True, filtro=grande),
                 "SSR + sólo chicas": dict(sin_ssr=True, filtro=~grande)}
        for nom, k in casos.items():
            o = ruptura(d, **k); F.append({"datos": cual, **res(nom, o)})
            if nom == "sin cortos con SSR": ops.append(o.assign(datos=cual))
            if nom == "SSR + 1 min tarde": tar.append(o)
        D = Datos(d); s, r, l = reglas(D)["A corto t5"]; dia, b, e, n = D.serie(s, r, l)
        ea.append(pd.DataFrame({"dia": dia, "A_bruto": b, "A_exceso": e, "A_n": n}))
    T = pd.DataFrame(F).round(2); T.to_csv(AQUI / "T7_REMATE_B.csv", index=False)
    pd.set_option("display.width", 260); print(T.to_string(index=False))
    o = pd.concat(ops); A = pd.concat(ea)
    g = o.groupby("dia").agg(bruto=("r", "mean"), mercado=("mercado", "mean"), n=("r", "size"), datos=("datos", "first")).reset_index()
    g = g.merge(pd.concat(tar).groupby("dia").r.mean().rename("bruto_1min_tarde").reset_index(), on="dia", how="left")
    g["neto_10pb"] = g.bruto - 0.0010; g["neto_20pb"] = g.bruto - 0.0020
    g.round(6).to_csv(AQUI / "SERIE_DIARIA_B.csv", index=False)
    g["anio"] = g.dia // 10000; A["anio"] = A.dia // 10000
    Y = g.groupby("anio").agg(dias=("dia", "size"), B_bruto=("bruto", "mean"), B_neto10=("neto_10pb", "mean"), B_bruto_tarde=("bruto_1min_tarde", "mean")).join(A.groupby("anio")[["A_bruto", "A_exceso"]].mean())
    Y.iloc[:, 1:] *= 1e4; Y = Y.round(1); Y.to_csv(AQUI / "T8_POR_ANIO.csv"); print(Y.to_string())
    orb = pd.read_csv(RAIZ / "docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv"); print(list(orb.columns), len(orb))
    c = orb.columns; f = orb[c[0]].astype(str).str.replace("-", "").str[:8].astype(int)
    for k in c[1:]:
        if pd.api.types.is_numeric_dtype(orb[k]):
            m = g.merge(pd.DataFrame({"dia": f, "x": orb[k]}), on="dia"); print("corr con ORB", k, len(m), round(m.bruto.corr(m.x), 2))
    z = o.groupby("tk").r.sum().sort_values(ascending=False); print("suma total", round(z.sum(), 2), "10 mejores símbolos", z.head(10).round(2).to_dict(), "símbolos", len(z))
    print("precio mediano", o.precio.median(), "vol medio 14d mediano M", o.dv14.median() / 1e6, "minuto mediano", o["min"].median(), "sd diaria pb", 1e4 * g.bruto.std())
    x = g.set_index(pd.to_datetime(g.dia.astype(str))).neto_10pb; ac = x.cumsum(); print("peor caída acumulada (neto 10 pb, 1x)", round((ac - ac.cummax()).min(), 3), "peor día", round(x.min(), 3))


if __name__ == "__main__":
    main()
