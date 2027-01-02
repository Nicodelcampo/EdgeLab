"""K68: excluye — sólo repasa operaciones ya leídas. Rehace desde velas crudas, sin los motores, las reglas sin stop ni disparador, y calcula cuánto del bruto queda. RECORRIDO: no compara máximos ni mínimos con el precio de entrada. Uso: verificar.py CARPETA"""
import importlib.util, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent; _s = importlib.util.spec_from_file_location("diez", D.parent / "diez_mejores_rep_holdout_20261229" / "verificar.py"); V = importlib.util.module_from_spec(_s); _s.loader.exec_module(V)


def mercado(a):
    s, L = a; v = V.velas(s); out = []; C = v.groupby("d").agg(h=("high", "max"), l=("low", "min")); rg = (C.h - C.l).rolling(20).mean().shift(1)
    for n, ini, fin, y in L:
        y = y.set_index("fecha"); p = v[(v.mi >= ini) & (v.mi <= ini + 15)].groupby("d").open.first(); q = v[(v.mi >= fin) & (v.mi <= fin + 15)].groupby("d").open.first(); u = v[v.mi < fin].groupby("d").close.last()
        r = (q.reindex(y.index).fillna(u.reindex(y.index)) - p.reindex(y.index)) * y.lado; out.append(pd.DataFrame(dict(n=n, r=r / rg.reindex(y.index), b=y.bruto)))
    return pd.concat(out)


def main():
    o = pd.read_pickle(Path(sys.argv[1]) / "TREINTA.pkl"); E = json.loads((D / "PLAN.json").read_text(encoding="utf-8"))["elegidas"]; x = o[(o.clase == "EVENTO") & o.bloque.isin(["REP", "HOLDOUT"])]; g = {}
    for e in E:
        f = e.get("ficha", {}); ho = f.get("ventana") if e["motor"] == "fichas" and e["reloj"] == "NY" and not f.get("stop_atr") and not f.get("entrada") and not f.get("zona") and not f.get("salida_dias") else ["18:05", "11:00"] if e["nombre"] == "FIN_DE_MES_DIVISAS" else None
        if ho: [g.setdefault(s, []).append((e["n"], *map(V.a_min, ho), x[(x.n == e["n"]) & (x.sym == s)])) for s in e["mercados"]]
    with ProcessPoolExecutor(4) as ex: z = pd.concat(ex.map(mercado, g.items()))
    out = dict(ultima_fecha=int(x.fecha.max()), neto_es_bruto_menos_costo=bool(np.allclose(x.R, x.bruto - x.costo, atol=1e-6)), reglas_rehechas={int(n): dict(ops=len(k), mismo_signo=round(float((np.sign(k.r) == np.sign(k.b))[k.b.abs() > .02].mean()), 4), correlacion=round(float(k.r.fillna(0).corr(k.b)), 4)) for n, k in z.groupby("n")})
    d = o[(o.clase == "EVENTO") & (o.bloque == "DESC")]; bru = lambda t: t.assign(a=t.bruto / t.sd * t.w).groupby(t.fecha // 100).agg(s=("a", "sum"), w=("w", "sum")).to_numpy(float); A, B = bru(x), bru(d); m, mb = A[:, 0].sum() / A[:, 1].sum(), B[:, 0].sum() / B[:, 1].sum()
    out["bruto_afuera"] = round(m, 4); out["t_bruto_afuera"] = round(A[:, 0].sum() / ((A[:, 0] - A[:, 1] * m) ** 2).sum() ** .5, 2); out["conserva_bruto"] = round(m / mb, 3); r = json.loads((D / "RESULTADO.json").read_text())["reglas"]; q = pd.DataFrame(r); q["c"] = q.neto / q.desc
    out["orden_t_desc_contra_t_afuera"] = round(float(q.t_desc.rank().corr(q.t.rank())), 3); out["reglas_con_t_mayor_que_2"] = int((q.t > 2).sum()); out["mejor_t"] = float(q.t.max())
    k = {e["n"]: e["desc"]["bruto"] / (e["desc"]["bruto"] - e["desc"]["neto"]) for e in E}; c = x.n.map(k); out["neto_por_bruto_sobre_costo_en_desc"] = {n: dict(reglas=int(y.n.nunique()), neto=round(float(np.average(y.z, weights=y.w)), 4)) for n, y in (("menos_de_2.5", x[c < 2.5]), ("de_2.5_a_3.5", x[(c >= 2.5) & (c < 3.5)]), ("mas_de_3.5", x[c >= 3.5]))}
    (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
