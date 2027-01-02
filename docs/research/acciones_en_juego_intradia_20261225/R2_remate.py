"""Segunda ronda, remate de R2 (corto 09:36 en líquidas en juego). Descriptivo, sobre datos ya leídos. Uso: python -I R2_remate.py <tmp>"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from medir import cargar, t  # noqa: E402
from R2_probar import cargar_pref, reglas, unir  # noqa: E402

AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]


def dia_a_dia(o):
    """capital fijo por día repartido en partes iguales; topea=5: como mucho un quinto del capital por acción."""
    g = o.groupby("dia"); a = pd.DataFrame({"n": g.size(), "bruto": g.r.mean(), "exceso": g.ex.mean(), "costo": g.c.mean() / 1e4})
    a["neto"] = a.bruto - a.costo; a["ex_neto"] = a.exceso - a.costo; peso = a.n / np.maximum(a.n, 5)
    a["neto_tope5"] = a.neto * peso; a["ex_neto_tope5"] = a.ex_neto * peso
    return a


def main():
    dv = unir(cargar(sys.argv[1], "eleccion", True), cargar(sys.argv[1], "reserva", True)); dn = cargar_pref(sys.argv[1], "n_", False); F, S = [], []
    for nom, k in {"R2": {}, "volrel>=2": dict(rmin=2), "volrel>=3": dict(rmin=3), "volrel>=6": dict(rmin=6), ">=60M": dict(dvmin=60e6), ">=200M": dict(dvmin=200e6)}.items():
        ops = {}
        for cual, d in (("vistos", dv), ("nuevos", dn)): ops[cual] = reglas(d, **k)["R2 corto 09:36"]
        ops["juntos"] = pd.concat(ops.values())
        for cual, o in ops.items():
            a = dia_a_dia(o)
            F.append({"regla": nom, "datos": cual, "ops": len(o), "dias": len(a), "bruto": 1e4 * a.bruto.mean(), "exceso": 1e4 * a.exceso.mean(), "t_ex": t(a.exceso),
                      "neto": 1e4 * a.neto.mean(), "t_n": t(a.neto), "ex_neto": 1e4 * a.ex_neto.mean(), "t_exn": t(a.ex_neto), "neto_tope5": 1e4 * a.neto_tope5.mean(),
                      "t_nt5": t(a.neto_tope5), "exn_tope5": 1e4 * a.ex_neto_tope5.mean(), "t_ent5": t(a.ex_neto_tope5), "neto_por_op": 1e4 * (o.r.mean()) - o.c.mean(),
                      "exn_por_op": 1e4 * o.ex.mean() - o.c.mean(), "exn_sin10": 1e4 * a.ex_neto.sort_values().iloc[:-10].mean()})
            if nom == "R2" and cual != "juntos": S.append(a.assign(datos=cual));
            if nom == "R2" and cual == "juntos":
                j = o.assign(n=o.groupby("dia").r.transform("size")); b = pd.cut(j.n, [0, 1, 3, 6, 999])
                print("por cantidad de señales del día (pb por op):\n", (1e4 * j.groupby(b, observed=True)[["r", "ex"]].mean()).round(1).assign(ops=j.groupby(b, observed=True).size(), dias=j.groupby(b, observed=True).dia.nunique()).to_string())
                print("10 mejores acción-día en exceso:", [(x.tk, x.dia, round(x.ex, 2)) for x in o.nlargest(8, "ex").itertuples()])
    T = pd.DataFrame(F).round(1); T.to_csv(AQUI / "R2_T5_REMATE.csv", index=False); pd.set_option("display.width", 250); print(T.to_string(index=False))
    s = pd.concat(S).sort_index(); s.round(6).to_csv(AQUI / "R2_SERIE_DIARIA.csv"); y = s.groupby(s.index // 10000)
    Y = (1e4 * y[["bruto", "exceso", "neto", "ex_neto"]].mean()).round(0).assign(dias=y.size()); Y.to_csv(AQUI / "R2_T6_POR_ANIO.csv"); print(Y.T.to_string())
    print("años con neto > 0:", int((Y.neto > 0).sum()), "ex_neto > 0:", int((Y.ex_neto > 0).sum()), "de", len(Y), "| sd diaria pb", round(1e4 * s.neto.std()), "tope5", round(1e4 * s.neto_tope5.std()), "peor día", round(s.neto.min(), 3))
    orb = pd.read_csv(RAIZ / "docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv"); orb["dia"] = orb.fecha.astype(str).str.replace("-", "").str[:8].astype(int)
    m = s.reset_index().merge(orb, on="dia", suffixes=("", "_orb")); print("corr con ORB", len(m), round(m.neto.corr(m.neto_orb), 2), "exceso", round(m.exceso.corr(m.neto_orb), 2))


if __name__ == "__main__":
    main()
