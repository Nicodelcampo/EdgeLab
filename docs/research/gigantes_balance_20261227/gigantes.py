"""Rupturas y seguimiento en la acción gigante después de su balance. Uso: gigantes.py <carpeta con p_*.npz> → GIGANTES.csv, CONTEXTO.csv, AZAR.json. Sólo DESC.

K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parent / "balances_intradia_20261227"))
import lados as Z  # noqa: E402

K, M = Z.K, Z.M


def puesto(x):
    """Puesto por dólares operados contra lo último visto de cada acción en los 12 meses previos."""
    f = pd.to_datetime(x.dia.astype(str)); mes = f.dt.year * 12 + f.dt.month; r = np.full(len(x), np.nan)
    for m in np.unique(mes):
        a = x[(mes < m) & (mes >= m - 12)].drop_duplicates("tk", keep="last"); k = (mes == m).to_numpy(); tk = x.tk[k].to_numpy(); dv = x.dv14[k].to_numpy(); v = np.sort(a.dv14.to_numpy())
        if len(v) < 200: continue
        prop = a.set_index("tk").dv14.reindex(tk).to_numpy(); r[k] = len(v) - np.searchsorted(v, dv, "right") - (prop > dv) + 1
    return r


def dia(x, r, q):
    k = q & np.isfinite(r); return pd.Series(r[k] - x.costo.to_numpy()[k]).groupby(x.dia.to_numpy()[k]).mean()


def fila(x, T, T1, q, **n):
    d = dia(x, T.r.to_numpy(), q); k = q & np.isfinite(T.r).to_numpy()
    if len(d) < 30: return dict(**n, ops=int(k.sum()), dias=len(d))
    par = d.index // 100 % 2 == 0; return dict(**n, ops=int(k.sum()), dias=len(d), bruto=T.r[k].mean(), costo=x.costo[k].mean(), neto=d.mean(), t=M.t(d), tarde=dia(x, T1.r.to_numpy(), q).mean(), par=d[par].mean(), impar=d[~par].mean(), hasta_2016=d[d.index < 20170101].mean(), desde_2017=d[d.index >= 20170101].mean(), sin10=np.sort(d)[:-10].mean())


if __name__ == "__main__":
    tmp = sys.argv[1]; G = M.cargar(tmp, None, sorted(f.stem[2:] for f in Path(tmp).glob("p_*.npz"))); x = G["x"]; x["bal"], _, _ = K.W.fundamentales(tmp, x); x["puesto"] = puesto(x)
    q = (x.puesto <= 60).to_numpy() | (x.bal == 1).to_numpy(); G["x"] = x[q].reset_index(drop=True); [G.__setitem__(k, G[k][q]) for k in ("p", "v", "pic")]; x = G["x"]
    x["salto"] = (x.base / x.ay - 1) / x.atr; dv = np.nan_to_num(G["v"]); tp = G["p"][:, 1:4].mean(1); G["vw"] = np.cumsum(tp * dv, 1) / np.maximum(np.cumsum(dv, 1), 1e-9)
    b = (x.bal == 1).to_numpy(); g = {n: (x.puesto <= n).to_numpy() for n in (15, 30, 60)}; print("acciones-día gigantes con balance", {n: int((b & v).sum()) for n, v in g.items()}, "nombres", x.tk[b & g[30]].nunique()); print(x.tk[b & g[30]].value_counts().head(25).to_dict())
    L, D = [], {}; S = Z.reglas(G); guarda = {}
    for st in (1., .4):
        casos = {f"ruptura {n}": lambda a, n=n: M.simular(G, n, tarde=a, st=st) for n in ("R15", "R5", "R30", "VELA5", "PRE", "AYER")} | {n: lambda a, n=n: M.simular(G, ent=Z.entrada(G, *S[n], a), st=st) for n in ("sigue el salto 09:35", "sigue el salto 10:00", "sigue lo hecho 09:35", "sigue lo hecho 10:00", "sigue lo hecho 11:30")}
        for n, f in casos.items():
            (T, e), (T1, _) = f(0), f(1)
            if n == "ruptura R15" and st == 1.: guarda = dict(T=T, T1=T1, e=e)
            for gn, qq in {"gigantes 30": b & g[30], "gigantes 15": b & g[15], "gigantes 60": b & g[60], "gigantes 30 sin balance": (x.bal == 0).to_numpy() & g[30], "balance, no gigante": b & ~g[60]}.items():
                L.append(fila(x, T, T1, qq, regla=n, stop=st, grupo=gn))
                if gn == "gigantes 30": D[n, st] = dia(x, T.r.to_numpy(), qq)
    L = pd.DataFrame(L); L.round(2).to_csv(DIR / "GIGANTES.csv", index=False, lineterminator="\n"); pd.set_option("display.width", 250); pd.set_option("display.max_rows", 200); print(L[L.grupo == "gigantes 30"].round(1).to_string(index=False)); print(L[L.regla.isin(["ruptura R15", "sigue el salto 09:35", "sigue lo hecho 09:35"]) & (L.stop == 1)].round(1).to_string(index=False))
    T, T1, e = guarda["T"], guarda["T1"], guarda["e"]; s = e[:, 0]; ok = np.isfinite(s); j = np.where(ok, np.maximum(np.nan_to_num(e[:, 1]) - 1, 0), 0).astype(int); sp = G["spy"][x.cj, 3, j] / G["spy"][x.cj, 0, 0] - 1
    C = {"a favor del salto": s * x.salto.to_numpy() > 0, "a favor del S&P": s * sp > 0, "a favor de los 20 días": s * x.r20.to_numpy() > 0}; C["2 de 3"] = sum(c.astype(int) for c in C.values()) >= 2; H = []
    for n, c in C.items():
        for sg, k in ((n, c), ("NO " + n, ~c)):
            for gn, qq in {"gigantes 30": b & g[30], "gigantes 30 sin balance": (x.bal == 0).to_numpy() & g[30], "balance, no gigante": b & ~g[60]}.items(): H.append(fila(x, T, T1, qq & k, contexto=sg, grupo=gn))
            if not sg.startswith("NO"): D["ctx " + n, 1.] = dia(x, T.r.to_numpy(), b & g[30] & k)
    H = pd.DataFrame(H); H.round(2).to_csv(DIR / "CONTEXTO.csv", index=False, lineterminator="\n"); print(H.round(1).to_string(index=False))
    P = pd.DataFrame(D); B = P.to_numpy() ; tt = lambda A: np.nanmean(A, 0) / np.nanstd(A, 0) * np.isfinite(A).sum(0) ** .5; r = np.random.default_rng(7); c = B - np.nanmean(B, 0); mx = [np.nanmax(tt(c * r.choice([-1, 1], len(B))[:, None])) for _ in range(2000)]; o = tt(B); k = int(np.nanargmax(o))
    J = dict(columnas=B.shape[1], mejor=str(P.columns[k]), t_mejor=round(float(o[k]), 2), p_mejor_de_todas=round(float((1 + sum(m >= o[k] for m in mx)) / 2001), 3), filas=len(L) + len(H)); (DIR / "AZAR.json").write_text(json.dumps(J, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(J)
