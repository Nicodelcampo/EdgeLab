"""K68: ajusta — usa no_cerrar.pkl, que deja medir.py. Mirada posterior a CIERRE sostenida: ¿es propia o es la sobreventa ya conocida? El t agrupa por mes porque los tramos de varias sesiones se pisan. Uso: cierre.py MATRICES. Sólo DESC."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent


def t_mes(x, fecha): e = (x - x.mean()).groupby(fecha // 100).sum(); return x.mean() * len(x) / np.sqrt((e ** 2).sum())


def principal(d):
    X = pd.read_pickle(d / "no_cerrar.pkl"); so = set(X[X.regla == "SOBREVENTA"].fecha); C = X[X.regla == "CIERRE"]; s = C.fecha.isin(so); F = []
    for que, q in (("CIERRE", s | True), ("compras", C.lado > 0), ("compras, día de SOBREVENTA", (C.lado > 0) & s), ("compras, sin SOBREVENTA", (C.lado > 0) & ~s), ("ventas", C.lado < 0), *((m, C.sym == m) for m in ("ES", "NQ", "YM", "RTY"))):
        for n in ("1", "2", "3", "5"):
            x = C[q & C[f"x{n}"].notna()]; t = x[f"x{n}"]; o = x.neto + x[f"r{n}"]; z = o.groupby(x.fecha).sum().sort_values().index[-10:]; y = x.fecha // 10000
            F.append(dict(que=que, sesiones=n, ops=len(x), dias=x.fecha.nunique(), sin_mercado=t.mean(), t_mes=t_mes(t, x.fecha), antes18=t[y < 2018].mean(), a18_21=t[(y >= 2018) & (y < 2022)].mean(), desde22=t[y >= 2022].mean(), entera_neto=o.mean(), t_entera_mes=t_mes(o, x.fecha), sin_10=o[~x.fecha.isin(z)].mean()))
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA_CIERRE.csv", index=False); pd.set_option("display.width", 260); print(F.round(3).to_string())
    G = X[X.grupo == "devuelven"]
    for n in ("2", "3", "5"): x = G[G[f"x{n}"].notna()]; print("las cuatro,", n, "sesiones: t por mes del tramo", round(t_mes(x[f"x{n}"], x.fecha), 2))


if __name__ == "__main__": principal(Path(sys.argv[1]))
