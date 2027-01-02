"""Sólo describe, después de la lectura única: la lista exacta que se le había pasado a Nico (sin PCR30 ni TERCER_VIERNES), con y sin PÁNICO, el peor mes y las correlaciones.
No decide nada ni cambia el veredicto de RESULTADO.json. K68: excluye — hereda las sesiones del lector."""
import json

import numpy as np

import leer

if __name__ == "__main__":
    d = leer.por_dia(leer.operaciones(("DESC", *leer.NUEVOS))); W = json.loads((leer.DIR / "PESOS.json").read_text(encoding="utf-8"))["sin_leer"]; R = {}
    T = {k: leer.tabla(d, b) for k, b in dict(NUEVOS=leer.NUEVOS, DESC=("DESC",), REP=("REP",), HOLDOUT=("HOLDOUT",), TOTAL=("DESC", *leer.NUEVOS)).items()}; L = [k for k in leer.SIN_LEER if k not in ("PCR30", "TERCER_VIERNES")]
    for n, p in (("lista", L), ("lista_con_panico", [*L, "PANICO"])): w = leer.pesos(T["DESC"], p); R[n] = {k: leer.resumen(leer.canasta(t, p, w)) for k, t in T.items()}
    z = leer.canasta(T["NUEVOS"], leer.SIN_LEER, W); m = int(z.idxmin()); R["peor_mes"] = dict(mes=m, total=round(float(z[m]), 2), patas={k: round(float(v * W[k]), 2) for k, v in T["NUEVOS"].loc[m, leer.SIN_LEER].items() if v == v and v}, sin_ese_mes=leer.resumen(z.drop(m)))
    C = T["TOTAL"][leer.SIN_LEER].corr(min_periods=24); q = C.where(np.triu(np.ones(C.shape), 1) > 0).stack().dropna().sort_values(ascending=False); c = leer.canasta(T["TOTAL"], leer.SIN_LEER, W); b = T["TOTAL"][leer.SIN_LEER][c <= c.quantile(.1)].corr().to_numpy()
    R["correlacion"] = dict(mas_altas={f"{a} y {b}": round(float(v), 2) for (a, b), v in q.head(8).items()}, mas_baja=round(float(q.min()), 2), pares=len(q), sobre_03=int((q > .3).sum()), media_peores_meses=round(float(np.nanmean(b[~np.eye(len(b), dtype=bool)])), 3))
    (leer.DIR / "DESCRIPTIVO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(R["correlacion"], R["lista"]["NUEVOS"])
