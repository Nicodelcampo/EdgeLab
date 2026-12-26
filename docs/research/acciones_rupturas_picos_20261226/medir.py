"""Mide la lista cerrada en los meses de elegir. Uso: python -I medir.py <tmp> <salida.csv>. Placebo de filtros: sacar al azar, por día, la misma cantidad."""
import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pathlib import Path
import numpy as np, pandas as pd
import motor as M
G = None


def fundamentales(tmp, x):
    e = pd.read_parquet(Path(tmp) / "f/earn.parquet"); a = pd.to_datetime(e.accepted_et); ds = np.unique(x.dia); hoy = a.dt.strftime("%Y%m%d").astype(int).to_numpy(); mi = (a.dt.hour * 60 + a.dt.minute).to_numpy()
    k = np.searchsorted(ds, hoy + (mi >= 570)); vale = k < len(ds); e = e[vale].assign(dia=ds[k[vale]], pres=pd.to_datetime(hoy[vale].astype(str))); e = e[(pd.to_datetime(e.dia.astype(str)) - e.pres).dt.days <= 4]
    B = set(zip(e.ticker, e.dia)); con = set(pd.read_parquet(Path(tmp) / "f/earn.parquet").ticker); bal = np.array([1 if (t, d) in B else (0 if t in con else -1) for t, d in zip(x.tk, x.dia)])
    ck = pd.read_parquet(Path(tmp) / "f/earn.parquet").drop_duplicates("ticker").set_index("ticker").cik.astype(int); c = x.tk.map(ck).fillna(-1).astype(int); s = json.loads((Path(tmp) / "sector.json").read_text()) if (Path(tmp) / "sector.json").exists() else {}
    q = pd.read_parquet(Path(tmp) / "acciones.parquet"); q["f"] = pd.to_datetime(q.fin) + pd.Timedelta(days=60); q = q.sort_values("f"); z = pd.DataFrame(dict(i=np.arange(len(x)), cik=c.astype("int64"), f=pd.to_datetime(x.dia.astype(str)))).sort_values("f")
    q["cik"] = q.cik.astype("int64"); q["f"] = q.f.astype(z.f.dtype); w = pd.merge_asof(z, q[["cik", "f", "acc"]], on="f", by="cik", tolerance=pd.Timedelta(days=400)).sort_values("i"); cap = w.acc.to_numpy() * x.ay.to_numpy() / 1e6
    n = pd.to_numeric(c.astype(str).map(s), errors="coerce").to_numpy(); sec = np.select([np.isin(n // 10, [283, 384, 873]) | (n // 100 == 80), np.isin(n // 10, [357, 367, 737, 366]), (n // 100 == 13) | (n // 100 == 29) | (n // 100 == 10), (n // 1000 == 6), (n // 1000 == 5)], ["salud", "tecnologia", "energia_mineria", "finanzas", "comercio"], np.where(np.isfinite(n), "otros", "sin_dato")); return bal, cap, sec


def main():
    global G
    tmp, sal = sys.argv[1:3]; G = M.cargar(tmp, "eleccion"); x = G["x"]; at = x["at"].to_numpy(); top = (x.pos <= 20).to_numpy(); F = []; add = lambda f, n, T, q=None, **k: F.append({"familia": f, **M.res(G, T, top if q is None else q, n), **k})
    print("filas", len(x), "días", x.dia.nunique(), "costo mediano en las 20", x.costo[top].median().round(1), flush=True)
    # 1 y 2: nivel y confirmación, a tiempo y un minuto tarde
    for niv in M.NIV:
        for mo, nm in enumerate(("toca", "cierra 1", "cierra 5", "volumen", "segunda")):
            for ta in (0, 1):
                T, _ = M.simular(G, niv, mo, ta); add("nivel", f"{niv} {nm}", T, tarde=ta)
    b, ent = M.simular(G); b1, ent1 = M.simular(G, tarde=1); e = ent[:, 2]; s = ent[:, 0]
    # cuántos niveles de varios días quedan rotos al entrar
    k = sum(((s > 0) & (e >= a - 1e-9)) | ((s < 0) & (e <= c + 1e-9)) for a, c, _ in (M.niveles(G, z) for z in ("PRE", "AYER", "D5", "D20"))); C = {}
    for i in range(5): C[f"relevancia: {i} niveles rotos"] = k == i
    # 5: salidas
    for z in (2, 4, 8):
        P = M.picos(G["p"], G["pic"], at, ent, z, 1.); d = P[:, 9]; o = np.where(d >= .15, d, np.nan); q = P[:, 4] + .05; st = np.where((q >= .2) & (q <= 1.5), q, 1.)
        for nom, kw in ((f"cobra en el pico previo k{z}", dict(ob=o)), (f"stop detrás del pico k{z}", dict(st=st)), (f"stop sigue los picos k{z}", dict(sigue=z))):
            for ta, en in ((0, ent), (1, ent1)): add("salida", nom, M.simular(G, ent=en, **kw)[0], tarde=ta)
    for nom, kw in [(f"cobra estirón {a}", dict(estira=a)) for a in (.3, .5, .8)] + [(f"cobra pico de volumen {a}", dict(vol=a)) for a in (2., 3., 5.)] + [(f"objetivo {a} ATR", dict(ob=a)) for a in (.5, 1., 2.)] + [(f"stop {a} ATR", dict(st=a)) for a in (.25, .5, 2.)] + [(f"sale minuto {a}", dict(fin=a)) for a in (60, 120, 240)]:
        for ta, en in ((0, ent), (1, ent1)): add("salida", nom, M.simular(G, ent=en, **kw)[0], tarde=ta)
    # 3, 4 y el reparto forzado
    J = top & np.isfinite(b.r); PU = {}
    for z in (2, 4, 8):
        for lim in (.5, 1.):
            P = M.picos(G["p"], G["pic"], at, ent, z, lim)
            for w, wn in ((0, "hacia el stop"), (1, "hacia adelante")):
                for c, cn in ((0, "suma"), (1, "mayor"), (2, "cuantos")): PU[f"{wn} {cn} k{z} {lim}"] = P[:, 5 * w + c]
                if z == 2: PU[f"{wn} velas {lim}"] = P[:, 5 * w + 3]
    rng = np.random.default_rng(4); cortes = {}
    for nom, v in PU.items():
        w = v + rng.random(len(v)) * 1e-9; a, m, c = np.nanquantile(w[J], [1 / 3, .5, 2 / 3]); cortes[nom] = [float(a), float(m), float(c)]
        for q, qn in ((w <= a, "33 no hay"), ((w > a) & (w <= c), "33 indeterminado"), (w > c, "33 hay"), (w <= m, "50 no hay"), (w > m, "50 hay")): C[f"pico {nom}: {qn}"] = q & np.isfinite(v)
    json.dump(cortes, open(Path(sal).with_name("CORTES.json"), "w"), indent=0)
    # 6 y 7
    g0 = ((x.base / x.ay - 1) / x.atr).to_numpy() * s; sp = (G["spy"][x.cj, 3, 4] - 1) * s; pr = G["p"][:, 3, 4] - 1
    for n, c in (("5 días", x.q5), ("20 días", x.q20)):
        c = c.to_numpy(); C[f"fuerza {n}: la más fuerte, comprar"] = (c >= .8) & (s > 0); C[f"fuerza {n}: la más débil, vender"] = (c <= .2) & (s < 0); C[f"fuerza {n}: la más fuerte, vender"] = (c >= .8) & (s < 0); C[f"fuerza {n}: la más débil, comprar"] = (c <= .2) & (s > 0); C[f"fuerza {n}: del medio"] = (c > .2) & (c < .8)
    C.update({"SPY a favor en 5 min": sp > 0, "SPY en contra en 5 min": sp < 0, "comprar": s > 0, "vender": s < 0, "salto a favor > 1 ATR": g0 > 1, "salto a favor 0 a 1": (g0 > 0) & (g0 <= 1), "salto en contra": g0 < 0, "salto en contra > 1 ATR": g0 < -1})
    for n, c in (("ATR %", x.atr), ("volumen de apertura", x.rv5), ("volumen previo a abrir", x.rvpre), ("rango de ayer / ATR", x.rango_ay / x.atr), ("vela de 5 min / ATR", (G["p"][:, 1, :5].max(1) - G["p"][:, 2, :5].min(1)) / x["at"]), ("dólares por día", x.dv14), ("precio", x.ay), ("minuto de entrada", pd.Series(ent[:, 1])), ("costo", x.costo)):
        c = c.to_numpy(); a, d = np.nanquantile(c[J], [1 / 3, 2 / 3]); C[f"{n}: bajo"] = c <= a; C[f"{n}: medio"] = (c > a) & (c <= d); C[f"{n}: alto"] = c > d
    bal, cap, sec = fundamentales(tmp, x); C.update({"con balance": bal == 1, "sin balance": bal == 0, "sin dato de balance": bal < 0, "con balance, comprar": (bal == 1) & (s > 0), "con balance, vender": (bal == 1) & (s < 0), "sin balance, comprar": (bal == 0) & (s > 0), "sin balance, vender": (bal == 0) & (s < 0)})
    for a, d in ((0, 2000), (2000, 10000), (10000, 1e9)): C[f"empresa {a} a {d} M USD"] = (cap >= a) & (cap < d)
    for z in ("salud", "tecnologia", "energia_mineria", "finanzas", "comercio", "otros"): C[f"sector {z}"] = sec == z
    r0 = (b.r - x.costo).to_numpy(); j0 = np.flatnonzero(J); base = r0[j0]
    for n, q in C.items():
        q = q & J; m = q.sum()
        if m < 150: continue
        az = np.array([base[rng.random(len(base)) < m / len(base)].mean() for _ in range(300)]); zz = (r0[q].mean() - az.mean()) / az.std()
        for ta, T in ((0, b), (1, b1)): add("filtro", n, T, q, tarde=ta, z_azar=zz)
    R = pd.DataFrame(F).round(2); R.to_csv(sal, index=False); return R


if __name__ == "__main__":
    R = main(); pd.set_option("display.width", 250); c = ["var", "ops", "dias", "bruto", "exceso", "t_e", "neto", "t_n", "neto_op", "sin10", "hasta16", "desde17"]; Q = R.pivot_table(index=["familia", "var"], columns="tarde", values=["neto", "t_n"])
    R = R.merge(R[R.tarde == 1][["familia", "var", "neto", "t_n"]].rename(columns=dict(neto="neto_1min", t_n="t_1min")), on=["familia", "var"]); A = R[R.tarde == 0].drop(columns="tarde"); print("variantes", len(A), "x 2")
    for f in ("nivel", "salida"): print("\n==", f); print(A[A.familia == f][c + ["neto_1min", "t_1min"]].to_string(index=False))
    z = A[(A.familia == "filtro") & ~A["var"].str.startswith("pico")]; print("\n== filtros"); print(z[c + ["neto_1min", "z_azar"]].to_string(index=False)); z = A[A["var"].str.startswith("pico")]; print("\n== picos, los de mayor |z|"); print(z.reindex(z.z_azar.abs().sort_values(ascending=False).index)[c + ["neto_1min", "z_azar"]].head(30).to_string(index=False))
