"""Lectura única de R6 en PROBAR y RECIENTE; después, y sólo como descripción, sus vecinas."""
from nuevos_regla import *  # noqa: F401,F403
from con_stop import dias_de

nac, R = nacidos(), []
q = {g: dias_vida({g}, nac, 24, 14, (0, .10, .15, .25)) for g in ("ELEGIR", "PROBAR", "RECIENTE")}
q["AFUERA"] = pd.concat([q["PROBAR"], q["RECIENTE"]])
dd = {g: dias_de({g}) for g in ("ELEGIR", "PROBAR", "RECIENTE")}
dd["AFUERA"] = np.sort(np.r_[dd["PROBAR"], dd["RECIENTE"]])
for g in q:
    for K, fr in ((7, .15), (7, 0), (7, .10), (3, .15), (14, .15)):
        w = q[g][(q[g].k < K) & (q[g].freno == fr)]
        R.append(dict(datos=g, regla="R6" if (K, fr) == (7, .15) else "vecina", K=K, freno=fr, **mide(w, dd[g])))
        if (K, fr) == (7, .15):
            w.assign(g=g).to_parquet(TMP / f"ops_R6_{g}.parquet")
R = pd.DataFrame(R).sort_values(["regla", "K", "freno"], kind="stable")
R.to_csv(AQUI / "PRUEBA_R6.csv", index=False, float_format="%.3f")
pd.set_option("display.width", 250)
print(R.round(2).to_string(index=False))
