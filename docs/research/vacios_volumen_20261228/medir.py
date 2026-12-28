"""Cada variante contra tres controles. Uso: medir.py <carpeta de eventos> <chica|grande>. Escribe VARIANTES_<escala>.csv."""
# K68: ajusta — eventos armados con matrices sin el salto de contrato.
import sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; REG = ("PARED", "PARED_SIEMPRE", "SIN_PARED", "ESCAPE", "SEGUNDO", "SEGUNDO_CORTO"); SAL = {"chica": ("10", "30", "60", "120", "niv"), "grande": ("30", "120", "240", "cierre", "niv")}; PER = {"chica": ("mañana", "noche", "ayer", "120 min", "240 min"), "grande": ("5 días", "20 días")}; COLS = ("1", "2", "3", "4", "niv"); MED = {"volumen": ("d", "df", "db", "poc"), "tiempo": ("t", "tf", "tb", "poc_t"), "otro día": ("s", "sf", "sb", "poc_s"), "normal": ("d", "df", "db", "poc")}


def reglas(T: pd.DataFrame, med: str) -> dict[str, np.ndarray]:
    """Máscara de cada regla con el perfil de volumen, el de tiempo o el de otro día. «normal»: misma regla en zona de densidad media."""
    a, f, b, p = (T[c].to_numpy() for c in MED[med]); v = (a >= .5) & (a < 1.5) if med == "normal" else (a > 0) & (a < .5); h = v & (p > 0); s = h & (T.orden.to_numpy() >= 2); o = T.hondo.to_numpy()
    return {"PARED": h & (f >= 1.5) & (T.dir.to_numpy() != 0), "PARED_SIEMPRE": h & (f >= 1.5), "SIN_PARED": h & (f < 1.5) & ((T["min"].to_numpy() % 3 == 0) | (med != "normal")), "ESCAPE": v & (p < 0) & (b >= 1.5), "SEGUNDO": s & (o == 1), "SEGUNDO_CORTO": s & (o == 0)}


def sumar(x):
    ruta, esc = x; T = pd.read_parquet(ruta); L = []; fe, inv = np.unique(T.fecha, return_inverse=True); per = T.perfil.to_numpy(str)
    for med in MED:
        for r, q in reglas(T, med).items():
            for p in PER[esc]:
                z = q & (per == p); n = np.bincount(inv[z], minlength=len(fe)); k = n > 0
                for c, x in zip(COLS, SAL[esc]): L.append(pd.DataFrame(dict(med=med, regla=r, perfil=p, sal=x, sym=ruta.stem, fecha=fe[k], n=n[k], b=np.bincount(inv[z], T[f"b{c}"].to_numpy()[z].astype(float), len(fe))[k], c=np.bincount(inv[z], T[f"c{c}"].to_numpy()[z].astype(float), len(fe))[k])))
    X = T[T.perfil == "mañana"]; X = X[(X.d < .5) & (X.d > 0) & (X.df >= 1.5) & (X.poc > 0) & (X.dir != 0)][["fecha", "av10", "av3", "paso", "orden", "hondo", "wu", "c1"]].assign(sym=ruta.stem); return pd.concat(L), X


def t_dia(n, x):
    """Media por operación y su t con el error agrupado por día."""
    m = x.sum() / n.sum(); e = x - m * n; return m, m * n.sum() / np.sqrt((e ** 2).sum())


if __name__ == "__main__":
    t0 = time.time(); esc = sys.argv[2]; pd.set_option("display.width", 250); pd.set_option("display.max_rows", 300)
    with Pool(4) as p: R = p.map(sumar, [(f, esc) for f in sorted(Path(sys.argv[1]).glob("*.parquet"))], chunksize=1)
    S = pd.concat(r[0] for r in R); X = pd.concat(r[1] for r in R); q = X[X.sym.isin(["ES", "NQ", "YM", "RTY", "GC", "CL"])]
    print("== Repetición de Codex, mañana direccional, vacío con pared hacia el POC: avance a 10 min en anchos, promedio por fecha (él: +0,184 sin volumen creciente y +0,326 con)")
    for nm, z in () if esc == "grande" else (("seis mercados", q), ("los otros nueve", X[~X.sym.isin(q.sym.unique())]), ("seis, desde 2020", q[q.fecha >= 20200101]), ("seis, segundo tras uno hondo", q[(q.orden >= 2) & (q.hondo == 1)]), ("nueve, segundo tras uno hondo", X[(X.orden >= 2) & (X.hondo == 1) & ~X.sym.isin(q.sym.unique())])):
        g = z.groupby("fecha").av10.mean(); print(f"{nm:32s} n {len(z):5d} fechas {len(g):4d} avance {g.mean():+.3f} (t {g.mean() / g.std() * len(g) ** .5:+.1f}) | en ATR {(z.av10 * z.wu).mean():+.4f} contra costo {z.c1.mean():.4f}")
    S["y"] = S.fecha // 10000; meses = len(np.unique(S.fecha // 100)); F = []; K = ["regla", "perfil", "sal"]; dias = np.unique(S.fecha); az = np.random.default_rng(7).choice([-1., 1.], (500, len(dias))); mejor = np.zeros(500)
    G = {k: g for k, g in S.groupby(["med", *K])}
    for r in REG:
        for p in PER[esc]:
            for x in SAL[esc]:
                f = dict(regla=r, perfil=p, sal=x); g = G.get(("volumen", r, p, x))
                if g is None or g.n.sum() < 100: continue
                d = g.groupby("fecha")[["n", "b", "c"]].sum(); d["neto"] = d.b - d.c; f["n"] = int(d.n.sum()); f["mes"] = f["n"] / meses; f["bruto"], f["t_b"] = t_dia(d.n, d.b); f["costo"] = d.c.sum() / d.n.sum(); f["neto"], f["t_n"] = t_dia(d.n, d.neto)
                for m, c in (("tiempo", "tiempo"), ("otro día", "otro_dia"), ("normal", "normal")): h = G[(m, r, p, x)]; f[c] = h.b.sum() / h.n.sum()
                nt = lambda z: (z.b.sum() - z.c.sum()) / max(1, z.n.sum()); f["impar"], f["par"], f["de20"] = nt(g[g.y % 2 == 1]), nt(g[g.y % 2 == 0]), nt(g[g.y >= 2020]); s = g.groupby("sym")[["n", "b", "c"]].sum(); f["merc"] = int((s.b > s.c).sum()); f["merc_b"] = int((s.b > 0).sum()); F.append(f)
                a = az[:, np.searchsorted(dias, d.index)] * d.b.to_numpy(); mejor = np.maximum(mejor, np.abs(a.sum(1)) / np.sqrt((a ** 2).sum(1)))
    F = pd.DataFrame(F); F.round(5).to_csv(AQ / f"VARIANTES_{esc}.csv", index=False); print("\nvariantes", len(F), "| |t| del mejor por azar, 95 %:", round(float(np.quantile(mejor, .95)), 2), "| neto positivo:", int((F.neto > 0).sum()), "| bruto positivo:", int((F.bruto > 0).sum()))
    pasa = (F.bruto > F.costo) & (F.bruto > F[["tiempo", "otro_dia", "normal"]].max(axis=1)) & (F[["impar", "par", "de20"]].min(axis=1) > 0) & (F.merc >= 8) & (F.t_b > np.quantile(mejor, .95)) & (F.mes >= 4); print("cumplen todo:", int(pasa.sum()))
    print("\n== mejores por bruto sobre costo"); print(F.assign(rel=F.bruto / F.costo).nlargest(15, "rel").round(3).to_string(index=False)); print("\n== mayores |t| de bruto"); print(F.reindex(F.t_b.abs().sort_values(ascending=False).index).head(20).round(4).to_string(index=False))
    print("\n== por regla y perfil, segunda salida, bruto contra controles"); print(F[F.sal == SAL[esc][1]][["regla", "perfil", "mes", "bruto", "t_b", "costo", "tiempo", "otro_dia", "normal"]].round(4).to_string(index=False)); print(round(time.time() - t0), "s")
