"""Días DESC que cada serie puede medir (1) o no (0: arranque de tramo, sin rango en la sesión o en la víspera), y qué rindieron los días que se pierden."""
from comun import *
Z = {s: np.load(TMP / f"remedir/{s}.npz") for s in ("NQ", "ES", "YM", "RTY", "NG")}; X = None
for s, z in Z.items():
    u = np.isfinite(media(z["tr"], z["bid"])); v = u & np.r_[False, u[:-1]] & z["cont"] & ~z["emp"]; d = pd.DataFrame({"fecha": z["fe"], s: v.astype(int)}); X = d if X is None else X.merge(d, on="fecha", how="outer")
X.sort_values("fecha").astype("Int64").to_csv(AQUI / "DIAS_MEDIBLES.csv", index=False); print(X.drop(columns="fecha").agg(["sum", "count"]).to_string())
for f in ("T_INDICES", "T_GAS", "T_FLUJOS"):
    for r, d in pd.read_csv(AQUI / f"{f}.csv").groupby("regla"):
        d = d.set_index("version"); a, b = d.loc["VIEJO"], d.loc["VIEJO MISMOS DIAS"]; k = a.ops - b.ops; print(f"{r}: días perdidos {k} ops, neto viejo {(a.neto * a.ops - b.neto * b.ops) / k if k else 0:+.3f}")
