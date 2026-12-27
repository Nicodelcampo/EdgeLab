"""Trabado con amplitud en 13 futuros, dos operaciones por día. Lectura única de REP con la regla congelada en DESC.

Uso: python leer.py preparar <matrices> <tmp> | ensayo <matrices> <tmp> <cot leg.csv> | leer <matrices> <tmp> <cot leg.csv>. `ensayo` sólo calcula DESC.
Una fila por operación, en R (1 R = distancia al stop). NADA: la misma noche movida, sin las condiciones de la regla.
K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente."""
from __future__ import annotations
import hashlib, json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "picos_mecanismo_20261227"), str(DIR.parent / "trabado_filtros_20261227")]
import panel as G  # noqa: E402
import trabado as TR  # noqa: E402
import factores as K  # noqa: E402
import juntar as J  # noqa: E402
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import fichas as F, senales as Q  # noqa: E402

B, M0, MKT = G.B, G.M0, G.B.Mkt; FUERA = ("NKD", "ZN", "ZB"); SEIS = [f"{a}{n}" for a in ("rango", "efic") for n in (10, 15, 20)]; ACT: dict = dict(blo=("DESC",), tmp=None)


class Mkt(MKT):
    """El mismo mercado, con las sesiones operables de los bloques pedidos."""
    def __init__(s, sym, d):
        super().__init__(sym, d); s.ok = np.load(Path(ACT["tmp"]) / f"{sym}_limpia.npy") & np.isin([a5_bloque(int(v)) for v in s.ses], ACT["blo"]) & np.isfinite(s.u)


def activar(blo, tmp): ACT.update(blo=blo, tmp=tmp); B.Mkt = Mkt; G.a5_bloque = lambda v: "DESC" if a5_bloque(v) in blo else a5_bloque(v)


def limpia(a):
    s, d, tmp = a; M = Q.cargar_con_pasado(s); x = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; z = np.load(Path(d) / f"{s}_s.npz"); assert (z["ses"] == M.ses).all() and ((x & M.pedidas() & np.isfinite(z["u"])) == z["ok"]).all(), s; np.save(Path(tmp) / f"{s}_limpia.npy", x); return s


def lugar(x, desc, minimo=120):
    """Lugar de cada valor entre los anteriores de DESC (0 a 1). Para un día DESC es lo mismo que `regla.previo`."""
    r = np.full(len(x), np.nan); a = np.empty(0)
    for i, v in enumerate(np.asarray(x, float)):
        if np.isfinite(v):
            if len(a) >= minimo: r[i] = (np.searchsorted(a, v) + np.searchsorted(a, v, "right")) / 2 / len(a)
            if desc[i]: a = np.insert(a, np.searchsorted(a, v), v)
    return r


def costo(s, a, b, esc):
    """Ida y vuelta en puntos, como `base.costo`, en el escenario pedido."""
    k = Q.MICRO.get(s, s)
    try: return np.broadcast_to(np.asarray(F.costo_puntos(k, esc, a, b), float), np.shape(a))
    except ValueError: return np.full(np.shape(a), float(costos.friccion_rt_puntos(k, esc)))


def noche(a):
    s, d = a; T = G.uno((s, d, "")); T.to_parquet(Path(ACT["tmp"]) / f"pan_{s}.parquet"); T = T[T.noche != 0].sort_values(["hora", "dia"])[["sym", "dia", "hora", "noche"]].reset_index(drop=True); X = TR.diario((s, d, "")); X = X[X.rango20.notna()].copy(); X["trab"] = np.mean([lugar(X[c].astype("float32"), np.ones(len(X), bool)) for c in SEIS], axis=0); T = T.merge(X[["dia", "trab"]], on="dia", how="left"); T["g"] = np.sign(T.noche).astype(int); T["desc"] = [a5_bloque(int(v)) == "DESC" for v in T.dia]; T["mov"] = np.nan
    for _, i in T.groupby("hora").groups.items(): T.loc[i, "mov"] = lugar(T.noche[i].abs(), T.desc[i].to_numpy())
    return T


def resolver(a):
    s, q, d, st = a; M = Mkt(s, Path(d)); f = np.searchsorted(M.ses, q.dia); O, H, L, C = (np.asarray(z, float) for z in (M.O, M.H, M.L, M.C)); g = q.g.to_numpy(np.int64); na = np.full(len(q), np.nan); q = q.reset_index(drop=True); c = {}
    for k, w in (("", 0), ("t", 5)): c[k] = G.N.salir(O, H, L, C, M.u, f, q.ent.to_numpy(np.int64) + w, g, G.FIN, np.full(len(q), st), na, 0., 0)
    r = c[""]; j = np.isfinite(r[:, 0]); q, r, rt, f = q[j].copy(), r[j], c["t"][j], f[j]; b, ad = (costo(s, r[:, 1] + M0, r[:, 2] + M0, e) / M.u[f] / st for e in ("base", "adverso")); q["bruto"] = r[:, 0] / st; q["costo"] = b; q["R"] = q.bruto - b; q["R_adv"] = q.bruto - ad; q["tarde"] = rt[:, 0] / st - b; q["stop"] = (r[:, 2] < G.FIN - 1).astype(float); q["pe"] = r[:, 3]; return q


def regla(d, p) -> pd.DataFrame:
    T = pd.concat(p.map(noche, [(s, d) for s in G.FUT]), ignore_index=True); k = ["dia", "hora"]; z = T[T.mov.notna()].groupby(k).mov.agg(["sum", "count"]).reset_index(); T = T.merge(z, on=k, how="left"); n = T["count"] - T.mov.notna(); T["ampl"] = np.where(n >= 5, (T["sum"] - T.mov.fillna(0)) / n, np.nan); T = T.sort_values(["sym", "dia", "hora"]).reset_index(drop=True); T["trabp"] = np.nan; T["amp"] = np.nan
    for _, i in T.groupby("sym").groups.items(): x = T.loc[i].groupby("dia").agg(t=("trab", "first"), d=("desc", "first")); T.loc[i, "trabp"] = T.dia[i].map(pd.Series(lugar(x.t, x.d.to_numpy()), x.index)).to_numpy()
    for _, i in T.groupby(["sym", "hora"]).groups.items(): T.loc[i, "amp"] = lugar(T.ampl[i], T.desc[i].to_numpy())
    T["h"] = (T.hora + 19) % 24; T = T[T.trabp.notna() & T.mov.notna() & T.amp.notna() & T.h.between(0, 8)]; T["mas"] = T.mov - T.groupby(k).mov.transform("mean"); T = T[~T.sym.isin(FUERA)]; T["ent"] = G.HOR[T.hora]; si = (T.trabp <= .25) & (T.mov >= .5) & (T.amp >= 1 - .33); T["pr"] = T.trabp - T.mov - T.amp; L = []
    for cl, q in (("EVENTO", T[si]), ("NADA", T[(T.mov >= .5) & ~si])):
        q = pd.concat(p.map(resolver, [(s, x, d, .5) for s, x in q.groupby("sym")])); q = q.sort_values(["sym", "dia", "h"]).drop_duplicates(["sym", "dia"]); L.append(q.assign(clase=cl))
    e = L[0]; e["dos"] = e.index.isin([]); e = e.reset_index(drop=True); o = e.sort_values(["dia", "hora", "pr"]).groupby("dia").head(2).index; e["dos"] = e.index.isin(o); y = L[1][~(L[1].sym + L[1].dia.astype(str)).isin(set(e.sym + e.dia.astype(str)))].assign(dos=True); return pd.concat([e, y], ignore_index=True)


def operaciones(d, blo) -> pd.DataFrame:
    with Pool(4) as p: T = regla(d, p)
    T["fecha"] = T.dia; T["bloque"] = [a5_bloque(int(v)) for v in T.dia]; assert set(T.bloque) <= set(blo); return T[["fecha", "bloque", "clase", "sym", "g", "ent", "bruto", "costo", "R", "R_adv", "tarde", "stop", "dos", "hora", "mas"]].sort_values(["fecha", "ent", "sym"]).reset_index(drop=True)


def mira(a): s, q, d, tmp = a; return K.mercado((s, q, f"{tmp}/pan_{s}.parquet", d))[0].assign(ent=q.ent.to_numpy(), mas=q.mas.to_numpy())


def condiciones(e, d, tmp, cot) -> pd.Series:
    """Cuántas de las cuatro condiciones de `trabado_filtros_20261227` cumple cada operación; cortes con la historia DESC. Secundario."""
    e = e.assign(dia=e.fecha, h=(e.hora + 19) % 24, zona=0.).sort_values(["sym", "dia"]).reset_index(drop=True)
    with Pool(4) as p: X = pd.concat(p.map(mira, [(s, q, d, tmp) for s, q in e.groupby("sym")]), ignore_index=True)
    X["g"] = e.g; assert (X.dia == e.dia).all() and (X.sym == e.sym).all(); X["se mueve más que los demás"] = X.mas; v, k = K.externos(X, cot); X = X.merge(v[["dia", "f", "cambio del VIX"]], on="dia", how="left"); X["f"] = X.f.astype("datetime64[ns]"); X = pd.merge_asof(X.sort_values("f"), k.sort_values("f"), on="f", by="sym", tolerance=pd.Timedelta(days=21)).sort_values(["sym", "dia"]).reset_index(drop=True); X["especuladores cargados"] = X.cot * X.g; X["n"] = 0.
    for l in J.GRU.values():
        for _, i in X.groupby("sym").groups.items(): b = np.array([a5_bloque(int(s)) == "DESC" for s in X.dia[i]]); q = np.mean([lugar(X.loc[i, c] * K.SIGNO[c], b, 40) for c in l], axis=0); m = pd.Series(np.where(b, q, np.nan)).expanding(40).median().shift(1).to_numpy(); X.loc[i, "n"] += np.where(np.isnan(q) | np.isnan(m), np.nan, q >= m)
    return X.set_index(["sym", "dia"]).n


def sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def con_n(e, d, tmp, cot): return e.join(condiciones(e, d, tmp, cot), on=["sym", "fecha"])


def cortes(e: pd.DataFrame) -> dict:
    """Descriptivo, no decide. `t` sobre la suma de cada día, que es lo que cobra una cuenta."""
    import amplitud as AM
    C = {}; fam = e.sym.map(AM.FAM).fillna("divisas")
    for b in sorted(set(e.bloque)):
        z = e[e.bloque == b]; x = z[z.dos]; f = fam[x.index]; q = {"decide": x, "todas": z, "oro": x[x.sym == "GC"], "sin oro": x[x.sym != "GC"], "oro, todas": z[z.sym == "GC"], "sin oro, todas": z[z.sym != "GC"], **{k: x[f == k] for k in sorted(set(fam))}, "comprar": x[x.g > 0], "vender": x[x.g < 0], "hasta2015": x[x.fecha < 20160101], "de2016a2019": x[x.fecha.between(20160101, 20191231)], "desde2020": x[x.fecha >= 20200101], "0 a 2 condiciones": x[x.n <= 2], "3 o 4 condiciones": x[x.n >= 3]}
        for n, y in q.items():
            if len(y) < 5: continue
            s = y.groupby("fecha").R.sum(); m = y.groupby(y.fecha // 100).R.sum().reindex(np.unique(e.fecha[e.bloque == b] // 100)).fillna(0); c = s.cumsum(); C[f"{b}_{n}"] = dict(ops=len(y), dias=len(s), bruto=round(float(y.bruto.mean()), 4), neto=round(float(y.R.mean()), 4), t=round(float(s.sum() / np.sqrt((s ** 2).sum())), 2), adverso=round(float(y.R_adv.mean()), 4), tarde=round(float(y.tarde.mean()), 4), R_mes=round(float(m.mean()), 2), meses_a_favor=round(float((m > 0).mean()), 2), peor_mes=round(float(m.min()), 1), caida=round(float((c - c.cummax()).min()), 1), sin10=round(float(np.sort(y.R)[:-10].mean()), 4))
    return C


def main(modo, d, tmp, cot=None):
    activar(("DESC",) if modo != "leer" else ("DESC", "REP"), tmp)
    if modo == "preparar":
        Path(tmp).mkdir(exist_ok=True)
        with Pool(3) as p: print(p.map(limpia, [(s, d, tmp) for s in G.FUT]))
        return
    from edgelab.sdk import regla_fija as RF
    if modo == "ensayo":
        T = operaciones(d, ("DESC",)); T.to_parquet(Path(tmp) / "desc.parquet"); x = T[T.dos]; z = RF.medir(x, "EVENTO", "DESC"); print(json.dumps(z)); e = con_n(T[T.clase == "EVENTO"], d, tmp, cot); e.to_parquet(Path(tmp) / "desc_n.parquet"); print(pd.DataFrame(cortes(e)).T.to_string()); m = RF.mensual(x[x.clase == "EVENTO"], np.unique(x.fecha // 100)); g = np.random.default_rng(1); n = sum(a5_bloque(a * 10000 + k * 100 + 15) == "REP" for a in range(2009, 2027) for k in range(1, 13) if a * 100 + k <= 202609); print("meses REP", n)
        for c in (1, .5, 0): s = g.choice(m - m.mean() * (1 - c), (20000, n)); print("efecto", c, "potencia", round(float(np.mean(s.mean(1) / s.std(1, ddof=1) * n ** .5 > 1.282)), 2))
        return
    if modo == "simulacro":                       # todo el camino de la lectura sin REP: los meses DESC terminados en múltiplo de 3 hacen de REP
        global a5_bloque
        real = a5_bloque; a5_bloque = lambda v: ("REP" if int(v) // 100 % 100 % 3 == 0 else "DESC") if real(v) == "DESC" else "FUERA"; activar(("DESC", "REP"), tmp); T = operaciones(d, ("DESC", "REP")); print(json.dumps(RF.medir(T[T.dos], "EVENTO", "REP"))); print(pd.DataFrame(cortes(con_n(T[T.clase == "EVENTO"], d, tmp, cot))).T.to_string()); return
    if modo != "leer": raise SystemExit(__doc__)
    sellos()
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    from edgelab.funnel.libro_lord import LibroLord
    guarda = {}

    def ops(): guarda["T"] = operaciones(d, ("DESC", "REP")); return {"TRABADO_DOS_POR_DIA": guarda["T"][guarda["T"].dos]}
    L = LibroLord(); L.reservar("TRABADO_CON_AMPLITUD", DIR.name); R = RF.correr(DIR, ops); R["cortes"] = cortes(con_n(guarda["T"][guarda["T"].clase == "EVENTO"], d, tmp, cot)); p = R["REP"].get("TRABADO_DOS_POR_DIA", {}).get("p", 1.); R["lord"] = L.resolver("TRABADO_CON_AMPLITUD", DIR.name, [("TRABADO_DOS_POR_DIA", p)]); (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(*sys.argv[1:])
