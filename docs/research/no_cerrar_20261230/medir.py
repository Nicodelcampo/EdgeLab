"""K68: ajusta — matrices de base.py; los tramos no cruzan huecos, empalmes ni bloques A5 (`tanda.tramo_siguiente`). Sostener hasta la sesión siguiente. Uso: medir.py MATRICES, después de medir.py y momentum.py de `queda_por_devolver_20261230`. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
from edgelab.sdk.tanda import tramo_siguiente  # noqa: E402
TRAMOS = {"apertura": (1, 571), "1": (1, 955), "2": (2, 955), "3": (3, 955), "5": (5, 955)}


def principal(d):
    A = pd.read_pickle(d / "queda.pkl").rename(columns={"fam": "regla"}).assign(grupo="devuelven", viva=True); E = pd.read_pickle(d / "momentum6.pkl"); E = E[E.clase >= 0].assign(viva=E.sal >= 950); E["grupo"] = np.where(E.clase == 1, "siguen", "control, sin motivo"); c = ["grupo", "regla", "sym", "fecha", "lado", "bruto", "neto", "viva"]; X = pd.concat([A[c], E[c]], ignore_index=True); L = []
    for s, x in X.groupby("sym"):
        M = B.Mkt(s, d); i = np.searchsorted(M.ses, x.fecha.to_numpy()); assert (M.ses[i] == x.fecha).all()
        for n, (k, m) in TRAMOS.items(): a, b = tramo_siguiente(M, i, x.lado.to_numpy(), k, m); x = x.assign(**{f"r{n}": a, f"x{n}": b})
        L.append(x)
    X = pd.concat(L, ignore_index=True); X.to_pickle(d / "no_cerrar.pkl"); F = []
    def fila(que, x, n="1"):
        x = x[x.viva & x[f"x{n}"].notna()]
        if len(x) < 30: return
        t = x[f"x{n}"]; r = x[f"r{n}"]; o = x.neto + r; v = x.fecha < 20180101; g = o.groupby(x.fecha).sum().sort_values().index[-10:]
        F.append(dict(que=que, tramo=n, ops=len(x), dia_neto=x.neto.mean(), tramo_bruto=r.mean(), tramo_sin_mercado=t.mean(), t=B.t_dia(t, x.fecha), antes18=t[v].mean(), desde18=t[~v].mean(), entera_neto=o.mean(), t_entera=B.t_dia(o, x.fecha), entera_sin_10=o[~x.fecha.isin(g)].mean(), t_dia=B.t_dia(x.neto, x.fecha), peor_1pct=r.quantile(.01)))
    for g in ("devuelven", "siguen", "control, sin motivo"):
        x = X[X.grupo == g]; w = x[x.bruto > 0]; fila(f"{g}: SOSTENER", x); fila(f"{g}: SÓLO GANADORAS", w); fila(f"{g}: las que perdían", x[x.bruto <= 0])
        for n in TRAMOS:
            if n != "1": fila(f"{g}: SOSTENER", x, n); fila(f"{g}: SÓLO GANADORAS", w, n)
        if g == "devuelven": fila("devuelven sin SOBREVENTA: SOSTENER", x[x.regla != "SOBREVENTA"]); fila("devuelven sin SOBREVENTA: SÓLO GANADORAS", w[w.regla != "SOBREVENTA"])
        if g[0] != "c":
            for r in sorted(x.regla.unique()): fila(f"{r}: SOSTENER", x[x.regla == r]); fila(f"{r}: SÓLO GANADORAS", w[w.regla == r])
    F = pd.DataFrame(F).round(4); F.to_csv(AQ / "TABLA.csv", index=False); pd.set_option("display.width", 330); print(F.round(3).to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]))
