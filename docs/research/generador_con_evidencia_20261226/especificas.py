"""Lo que quedó de `periodo.py`: elegir con toda la historia entre reglas más específicas. Años recientes con más peso, misma cantidad de datos, de dónde sale la mejora y prueba en ETF 1993-2005. Agregado después de mirar periodo.py.
K68: excluye — una operación no se abre si dentro del tope cae un cambio de contrato. Uso: especificas.py <carpeta de Yahoo>."""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import generar as G
import periodo as P


def _lista(a): return P.caidas(G.preparar(a))
def shm(x): return float(x.mean() / x.std() * 12 ** .5) if x.std() > 0 else np.nan


def canasta(N, S, k, en): """Neto por día de señal, días por mes y R por mes con 1/n de riesgo en cada regla."""; i = en > 0; r = S[i][:, k].mean(axis=1); return dict(neto=S[i][:, k].sum() / max(N[i][:, k].sum(), 1), dias_mes=N[i][:, k].sum() / len(k) / i.sum(), R_mes=r.mean(), sharpe=shm(r))


def main():
    pd.set_option("display.width", 230, "display.max_rows", 200, "display.max_columns", 30); C = sys.argv[1]
    with ProcessPoolExecutor(3) as ex: T = dict(ex.map(G.futuro, G.US4))
    with ProcessPoolExecutor(2) as ex: R, V = ex.map(_lista, [T, {s: G.etf(C, s) for s in G.ETF}])
    Nn, Ss, Qq = P.tabla(R); mes = Nn.index.to_numpy(); anio = mes // 100; N, S, Q = (x.to_numpy(float) for x in (Nn, Ss, Qq)); rng = np.random.default_rng(5); per = np.array([next(i for i, (a, b) in enumerate(P.PERIODOS.values()) if a <= m < b) for m in mes])
    print("misma cantidad de meses para elegir: del propio período contra de otros años"); F = []
    for p, n in enumerate(P.PERIODOS):
        i, o = np.flatnonzero(per == p), np.flatnonzero(per != p); z = []
        for _ in range(400):
            q = rng.permutation(i); h = len(i) // 2; a, b, c = np.zeros((3, len(mes))); a[q[:h]] = 1; b[q[h:]] = 1; c[rng.choice(o, h, replace=False)] = 1; z.append((P.fuera(N, S, P.elegir(N, S, Q, a)[0], b)[0], P.fuera(N, S, P.elegir(N, S, Q, c)[0], b)[0]))
        F.append((n, *np.nanmean(z, axis=0)))
    print(pd.DataFrame(F, columns=["periodo", "propia", "otros"]).round(3).to_string(index=False))
    print("\nen vivo, eligiendo antes de cada año (2011-2026): peso de los años recientes"); L = []; pareja = np.array([" y " in c for c in Nn.columns]); sola = np.arange(N.shape[1])[~pareja]; X = {}
    for w in (3, 6, 12, 1e9):
        r, n, d = [], 0, 0
        for y in range(2011, 2027): k, _ = P.elegir(N, S, Q, np.where(anio < y, .5 ** ((y - anio) / w), 0) * (1 if w > 1e6 else 1 / .5 ** (1 / w))); i = anio == y; r.append(pd.Series(S[i][:, k].mean(axis=1), index=mes[i])); n += N[i][:, k].sum() / len(k); d += S[i][:, k].sum() / len(k)
        r = pd.concat(r); X[w] = r; L.append(dict(regla="toda la historia" if w > 1e6 else f"pesa la mitad cada {w} años", neto=d / n, dias_mes=n / len(r), R_mes=r.mean(), sharpe=shm(r)))
    en = (anio >= 2011).astype(float); L += [dict(regla=n, **canasta(N, S, k, en)) for n, k in (("las 126, sin elegir", np.arange(N.shape[1])), ("las 66 parejas, sin elegir", np.flatnonzero(pareja)), ("las 60 de una forma, sin elegir", sola), ("las 12 formas solas", np.array([Nn.columns.get_loc(f) for f in G.FORMAS])))]
    print(pd.DataFrame(L).round(3).to_string(index=False)); hay = np.flatnonzero(N[anio < 2011].sum(0) >= P.MINIMO); az = np.array([list(canasta(N, S, rng.choice(hay, P.ELEGIDAS, replace=False), en).values()) for _ in range(5000)]); z = np.array([L[3]["neto"], L[3]["dias_mes"], L[3]["R_mes"], L[3]["sharpe"]])
    print("cinco al azar: neto", np.quantile(az[:, 0], [.5, .95]).round(3), "R por mes", np.quantile(az[:, 2], [.5, .95]).round(3), "Sharpe", np.quantile(az[:, 3], [.5, .95]).round(2), "| le gana lo elegido", (az < z).mean(0).round(3))
    Nv, Sv, _ = (x.reindex(columns=Nn.columns, fill_value=0) for x in P.tabla(V)); k, _ = P.elegir(N, S, Q, np.ones(len(mes))); NV, SV = Nv.to_numpy(float), Sv.to_numpy(float); t = np.ones(len(NV)); print("\nETF 1993-2005, elegidas con todo DESC:", list(Nn.columns[k]))
    E = pd.DataFrame([dict(regla=n, **canasta(NV, SV, q, t)) for n, q in (("elegidas", k), ("las 126", np.arange(126)), ("las 66 parejas", np.flatnonzero(pareja)), ("las 60 de una forma", sola))]); print(E.round(3).to_string(index=False)); hay = np.flatnonzero(NV.sum(0) >= P.MINIMO); az = np.array([canasta(NV, SV, rng.choice(hay, 5, replace=False), t)["neto"] for _ in range(5000)]); print("azar 50 % y 95 %", np.quantile(az, [.5, .95]).round(3), "le gana", (az < E.neto[0]).mean().round(3))
    mm = S.sum(0) / np.maximum(N.sum(0), 1); mv = SV.sum(0) / np.maximum(NV.sum(0), 1); ok = (N.sum(0) >= 40) & (NV.sum(0) >= 40); print("parecido entre épocas del neto de cada regla (rango):", round(pd.Series(mm[ok]).rank().corr(pd.Series(mv[ok]).rank()), 2), "con", ok.sum(), "reglas; con días por mes:", round(pd.Series(mm[ok]).rank().corr(pd.Series(N.sum(0)[ok]).rank()), 2))
    for j in k: print(f"  {Nn.columns[j]}: DESC {mm[j]:+.2f} ({int(N[:, j].sum())} días), 1993-2005 {mv[j]:+.2f} ({int(NV[:, j].sum())})")
    pd.concat([pd.DataFrame(L).assign(donde="en vivo 2011-2026"), E.assign(donde="ETF 1993-2005")]).round(4).to_csv(Path(__file__).parent / "ESPECIFICAS.csv", index=False, lineterminator="\n")


if __name__ == "__main__": main()
