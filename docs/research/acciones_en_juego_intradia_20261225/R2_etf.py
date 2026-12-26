"""Segunda ronda, extra: ¿el volumen relativo de apertura ordena la continuación en los ETF líquidos (>= 100 M USD por día)?
Uso: python -I R2_etf.py <tmp> eleccion | python -I R2_etf.py <tmp> reserva "<nombre de la variante>"
Placebo: la misma regla en los ETF líquidos de ese día con volumen relativo < 1,2 (mismo lado). Error estándar por día."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from detalle import ssr  # noqa: E402
from extraer import ELECCION, RESERVA, U, meses  # noqa: E402
from medir import Datos  # noqa: E402
from orb import operar  # noqa: E402
from R2_comun import costo, limite_ssr, resumen  # noqa: E402
from R2_probar import cargar_pref  # noqa: E402

AQUI = Path(__file__).resolve().parent


def variantes(d):
    D = Datos(d); c = costo(d)[0]; ap = np.isin(d["tk"], ["TQQQ", "SQQQ", "SPXL", "SPXS", "UPRO", "SPXU", "SDS", "SSO", "QLD", "QID", "TNA", "TZA", "FAS", "FAZ", "SOXL",
        "SOXS", "NUGT", "DUST", "JNUG", "UVXY", "TVIX", "VXX", "SVXY", "UCO", "SCO", "UGAZ", "DGAZ", "LABU", "LABD", "ERX", "ERY", "BOIL", "KOLD", "TSLL", "NVDL", "UGL", "AGQ", "TBT", "TMF"])
    ip = d["ip"]; p = 1 + d["p"].astype(np.float32) * np.float32(U); at = (d["atr"] * d["ay"] / d["base"])[ip]; cor = ssr(D, 5); out = {}
    for te in (5, 30):
        n = te; col = "rv5" if te == 5 else "rv30"; m0 = (D.px(te) - 1) / d["atr"]; r = D.ret(te, 390, 1).astype(float); lado = np.sign(m0)
        r = np.where((lado < 0) & cor, np.nan, r) * lado; r[np.abs(m0) < 0.1] = np.nan
        z = operar(p, at, n, 1.0, False, 0, 390, limite_ssr(d)[ip])
        for nom, i, rr, la in ((f"seguir t{te}", np.arange(len(r)), r, lado), (f"ruptura {n}m", ip, z[:, 0] * (z[:, 2] / z[:, 1] - 1), z[:, 0])):
            for ns, q in (("ambos", la != 0), ("largo", la > 0), ("corto", la < 0)):
                for ng, g in (("todos", np.ones(len(i), bool)), ("sin apalancados", ~ap[i])):
                    ok = q & g & np.isfinite(rr); pl = ok & (d[col][i] < 1.2)
                    mu = np.bincount(D.j[i[pl]], rr[pl], D.nd) / np.maximum(np.bincount(D.j[i[pl]], minlength=D.nd), 1)
                    mu = np.where(np.bincount(D.j[i[pl]], minlength=D.nd) > 0, mu, np.nan)
                    for rm in (1.5, 2.5, 4):
                        s = ok & (d[col][i] >= rm); k = i[s]; ex = rr[s] - np.nan_to_num(mu[D.j[k]])
                        out[f"{nom} {ns} {ng} rv{rm}"] = (d["dia"][k], rr[s], ex, c[k], d["tk"][k])
    return out


def main():
    cual = sys.argv[2]; d = cargar_pref(sys.argv[1], "e_", True)
    ms = [y * 100 + m for a, b in {"eleccion": ELECCION, "reserva": RESERVA}[cual] for y, m in meses(a, b)]; q = np.isin(d["dia"] // 100, ms)
    nue = np.cumsum(q) - 1; qi = q[d["ip"]]; d["p"] = d["p"][qi]; d["ip"] = nue[d["ip"][qi]]
    for k in d:
        if k not in ("ip", "p"): d[k] = d[k][q]
    print(cual, "días", len(np.unique(d["dia"])), "ETF por día", {y: round(len(z) / len(np.unique(z))) for y in (2010, 2013, 2017, 2021, 2025) if len(z := d["dia"][d["dia"] // 10000 == y])}, "costo mediano", round(float(np.median(costo(d)[0])), 1))
    V = variantes(d); V = {k: v for k, v in V.items() if len(sys.argv) < 4 or k in sys.argv[3:]}
    T = pd.DataFrame([f for k, (a, r, e, c, _) in V.items() if (f := resumen(k, a, r, e, c))]).round(2); T.to_csv(AQUI / f"R2_T4_ETF_{cual.upper()}.csv", index=False)
    pd.set_option("display.width", 220); print("variantes", len(T)); print(T.sort_values("t_e", ascending=False).head(16).to_string(index=False)); print(T.sort_values("t_e").head(4).to_string(index=False))


if __name__ == "__main__":
    main()
