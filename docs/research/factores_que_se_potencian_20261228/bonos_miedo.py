"""Con miedo, los bonos mandan sobre el índice: el par que más cerca quedó. Con stop, vecinas, gemelos y solapamiento. Uso: bonos_miedo.py <matrices>. Escribe BONOS_MIEDO.csv."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan.
import sys, time
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path.insert(0, str(AQ))
import matriz as MA
B, U = MA.B, MA.U; d = Path(sys.argv[1]); t0 = time.time(); IX = ("ES", "NQ", "YM", "RTY"); D = {s: B.Mkt(s, d) for s in (*IX, "ZN", "ZB", "GC", "6E")}; P = {s: U.previos({s: M})[s] for s, M in D.items()}; VX = {s: U.vix(D[s]) for s in IX}


def ops(hora=600, corte=2 / 3, piso=.2, pa=.25, modo="juntos", otro="ZN", stop=1., corre=0, sale=955, sm=IX, bajo=False):
    """`juntos`: ayer y los bonos de hoy para el mismo lado, se opera el índice al revés. `bonos`: sólo contra los bonos. `ayer`: sólo contra ayer. `peleados`: ayer y bonos opuestos, contra los bonos."""
    L = []
    for s in sm:
        M, N = D[s], D[otro]; z = (N.p(hora) - P[otro]["ay"]) / N.u; b = U.llevar(M, N, z)
        if corre: b = pd.Series(b).shift(corre).to_numpy()
        a = M.ayer(P[s]["dia"]); sb, sa = np.where(np.abs(np.nan_to_num(b)) > piso, np.sign(np.nan_to_num(b)), 0), np.where(np.abs(np.nan_to_num(a)) > pa, np.sign(np.nan_to_num(a)), 0); v = VX[s] < 1 - corte if bajo else VX[s] > corte
        g = dict(juntos=np.where(sa * sb > 0, -sb, 0), bonos=-sb, ayer=-sa, peleados=np.where(sa * sb < 0, -sb, 0))[modo]; i = np.flatnonzero(v & (g != 0)); L.append(B.operar(M, i, hora + 1, sale, g[i], stop))
    T = pd.concat(L, ignore_index=True); T["n"], T["y"] = T.bruto - T.costo, T.fecha // 10000; return T


def res(T):
    q = T.groupby("fecha").n.sum().sort_values(); return dict(ops=len(T), dias=len(q), mes=len(q) / 135, bruto=T.bruto.mean(), costo=T.costo.mean(), neto=T.n.mean(), t=B.t_dia(T.n, T.fecha), par=T.n[T.y % 2 == 0].mean(), impar=T.n[T.y % 2 == 1].mean(), h19=T.n[T.y < 2020].mean(), de20=T.n[T.y >= 2020].mean(), compra=T.n[T.lado > 0].mean(), vende=T.n[T.lado < 0].mean(), sin5=q.iloc[:-5].sum() / len(T), merc=(T.groupby("sym").n.mean() > 0).sum())


base = {}; F = []  # variantes
def pon(n, **k): F.append(dict(regla=n, **res(ops(**{**base, **k}))))
for h in (570, 600, 630, 660, 720, 780, 840): pon(f"juntos {h // 60}:{h % 60:02d}", hora=h)
for m in ("bonos", "ayer", "peleados"): pon(f"{m} 10:00", modo=m)
pon("juntos sin miedo 10:00", bajo=True)
for v in (.5, .6, .75, .8): pon(f"VIX sobre {v}", corte=v)
for v in (.1, .3, .4): pon(f"bonos más de {v}", piso=v)
for v in (0, .5): pon(f"ayer más de {v}", pa=v)
for v in ("ZB", "GC", "6E"): pon(f"{v} en vez de ZN", otro=v)
for v in (.4, .6): pon(f"stop {v}", stop=v)
for v in (720, 840): pon(f"sale {v // 60}:00", sale=v)
F = pd.DataFrame(F); F.round(4).to_csv(AQ / "BONOS_MIEDO.csv", index=False); pd.set_option("display.width", 230); print(F.round(3).to_string(index=False))
T = ops(); r = T.bruto.mean(); az = np.array([ops(corre=k).bruto.mean() for k in (*range(5, 65), *range(-64, -4))]); print(f"bonos de otra fecha (120 corridas): real {r:.3f}, media {az.mean():.3f}, 95 % {np.quantile(az, .95):.3f}, le gana a {(az < r).mean():.0%}")
dd = T.groupby("fecha").n.sum(); print("correlación diaria (días en común) y reparto:"); 
for p in sorted((AQ.parents[1] / "estrategias").glob("*.csv.gz")):
    e = pd.read_csv(p).groupby("sesion").R_bruto.sum(); e.index = e.index.astype(int); c = dd.index.intersection(e.index)
    if len(c) > 25: x = dd.reindex(dd.index.union(e.index)).fillna(0); print(f"  {p.name[:-7]:24} en común {len(c):4} de {len(dd)}  corr {np.corrcoef(x, e.reindex(x.index).fillna(0))[0, 1]:+.2f}  mis días sin ella: neto {T.n[~T.fecha.isin(c)].mean():+.3f}")
print(round(time.time() - t0), "s")
