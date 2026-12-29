"""K68: ajusta — la misma regla de medir.py, revisada: días que Codex no contó, demora, costo adverso, en rangos, futuro borrado y años de a uno. Uso: revisar.py MATRICES OPERACIONES14.csv.gz"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import medir as R
from edgelab import costos
from edgelab.holdout import a5_bloque


def main():
    M = R.B.Mkt("NQ", Path(sys.argv[1])); X = R.regla(M); X = X[X.y >= 2020]; E = X[X.te].copy(); F = [R.fila("regla", E)]
    c = pd.read_csv(sys.argv[2]); c = c[(c.mercado == "NQ") & (c.regla == "cierre") & (c.sesion >= 20200101) & (c.alto | c.curva)].set_index("sesion"); com = E[E.fecha.isin(c.index)]; k = c.loc[com.fecha]
    print("Codex", len(c), "comunes", len(com), "mismo lado", int((com.lado.to_numpy() == k.lado.to_numpy()).sum()), "diferencia media USD", round(float((com.neto.to_numpy() - k.neto.to_numpy()).mean()), 3), "mayor", round(float(np.abs(com.neto.to_numpy() - k.neto.to_numpy()).max()), 2))
    F += [R.fila("días que también contó Codex", com), R.fila("días que Codex no contó", E[~E.fecha.isin(c.index)])]
    ad = costos.friccion_rt_usd("MNQ", "adverso") - costos.friccion_rt_usd("MNQ", "base"); F.append(R.fila("costo adverso", E.assign(neto=E.neto - ad)))
    i = pd.Series(np.arange(len(M.ses)), M.ses).reindex(E.fecha).to_numpy(int)
    for d in (1, 3, 5, 10): x = R.B.operar(M, i, 902 + d, 955, E.lado.to_numpy(), stop=118. / M.u[i]); F.append(R.fila(f"entra {d} min más tarde", x.assign(bruto=x.bruto * x.u * 2, neto=(x.bruto - x.costo) * x.u * 2)))
    x = R.B.operar(M, i, 902, 955, E.lado.to_numpy(), stop=9.); F.append(R.fila("sin stop", x.assign(bruto=x.bruto * x.u * 2, neto=(x.bruto - x.costo) * x.u * 2)))
    F.append(R.fila("en centésimas de rango diario", E.assign(bruto=100 * E.bruto / E.u / 2, neto=100 * E.neto / E.u / 2)))
    e = np.asarray(M.O[i, 902 - R.B.M0], float) / 1e4; F.append(R.fila("en puntos básicos aprox. (precio ajustado)", E.assign(bruto=E.bruto / 2 / e, neto=E.neto / 2 / e)))
    q = X.te.to_numpy(); print("en rangos: sin tensión", round(float((X.neto / X.u / 2)[~q].mean()), 4), "con", round(float((X.neto / X.u / 2)[q].mean()), 4))
    for y in range(2020, 2027): F.append(R.fila(f"sin {y}", E[E.y != y]))
    # la señal con el futuro borrado: 40 ruedas al azar con las velas desde las 15:00 hechas vacías salvo la apertura de esa vela
    az = np.random.default_rng(3); s = az.choice(i, 40, replace=False); O = np.array(M.O[s], float); O[:, 901 - R.B.M0:] = np.nan; print("futuro borrado, lados distintos:", int((np.sign(O[:, 900 - R.B.M0] - O[:, 570 - R.B.M0]) != E.lado.to_numpy()[[int(np.flatnonzero(i == z)[0]) for z in s]]).sum()))
    F = pd.DataFrame(F); F.round(3).to_csv(R.AQ / "REVISION.csv", index=False); print(F.round(2).to_string())
    m = pd.period_range("2020-01", "2026-09", freq="M"); b = pd.Series([a5_bloque(int(f"{p.year}{p.month:02d}15")) for p in m]).value_counts(); por = len(E) / b["DESC"]; sd = E.neto.std(); print(b.to_dict(), "por mes", round(por, 2))
    from statistics import NormalDist
    for nom, me in (("REP", b["REP"]), ("REP + HOLDOUT", b["REP"] + b["HOLDOUT"])):
        n = por * me; print(nom, "operaciones", round(n), "potencia si queda", {f"{h:.0%}": round(1 - NormalDist().cdf(1.645 - h * E.neto.mean() / sd * np.sqrt(n)), 2) for h in (1, .5, .3)})


if __name__ == "__main__": main()
