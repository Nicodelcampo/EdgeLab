"""K68: excluye — cada motor deja afuera la sesión del empalme y la siguiente. Lee una vez REP y HOLDOUT de las treinta reglas de PLAN.json, sin tocar nada de ellas.
Uso: leer.py desc OPERACIONES MATRICES (ensayo: DESC tiene que reproducir y se mide la potencia; no abre nada) | leer.py nuevos OPERACIONES MATRICES (la única lectura). Las operaciones quedan en OPERACIONES, fuera del repo.
Cada operación va en desvíos de su regla en DESC y pesa 1/raíz(n) de las que su regla tuvo ahí: ninguna de mucha frecuencia tapa a las demás."""
import hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parents[2]; VECES, CORRIDAS, MESES_NUEVOS, NUEVOS = 4000, 400, 104, ("REP", "HOLDOUT")


def mercado(a):
    import universo, propias                                        # noqa: F401 — universo agrega las señales de la tanda de la Fed
    from edgelab.sdk import fichas as F, senales as S, traslado as T
    s, es, bl, mat = a; L = []; M = P = None
    for e in es:
        if e["motor"] == "propias": from edgelab.holdout import a5_bloque; o = propias.operar(e["regla"], s, mat, bl); o["bloque"] = [a5_bloque(int(x)) for x in o.fecha]
        else:
            if M is None: M = S.cargar_con_pasado(s, bl); P = T.reloj_propio(M)
            o = F.operar(P if e["reloj"] == "propio" else M, e["ficha"])[["fecha", "bloque", "clase", "lado", "bruto", "costo", "R"]]
        L.append(o.assign(sym=s, n=e["n"], sd=e["desc"]["sd"], w=e["desc"]["ops"] ** -.5))
    return pd.concat(L, ignore_index=True)


def generar(E, bl, mat):
    g = {}; [g.setdefault(s, []).append(e) for e in E for s in e["mercados"]]
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex: o = pd.concat(ex.map(mercado, [(s, v, bl, mat) for s, v in sorted(g.items(), key=lambda x: -len(x[1]))]), ignore_index=True)
    return o.assign(z=o.R / o.sd)


def suma_meses(x): return x.assign(a=x.z * x.w).groupby(x.fecha // 100).agg(s=("a", "sum"), w=("w", "sum")).to_numpy(float)


def p_neto(A, g): i = g.integers(0, len(A), (VECES, len(A))); r = A[i].sum(1); d = r[:, 0] / r[:, 1]; obs = A[:, 0].sum() / A[:, 1].sum(); return float((1 + (d - obs >= obs).sum()) / (VECES + 1)), [round(float(q), 4) for q in np.quantile(d, [.05, .95])]


def placebo(o, dias, g):
    """Los mismos lados corridos en el calendario de días operables de los bloques leídos, todas las reglas y mercados a la vez. Sólo reglas con días sin señal medidos (motor de fichas)."""
    K = g.integers(10, len(dias) - 10, CORRIDAS); num, den = np.zeros(CORRIDAS), np.zeros(CORRIDAS)
    for _, x in o[o.n.isin(o.n[o.clase == "NADA"].unique())].sort_values("fecha").drop_duplicates(["n", "sym", "fecha"]).groupby(["n", "sym"]):
        j = np.searchsorted(dias, x.fecha); G, C, L, E = (np.zeros(len(dias)) for _ in range(4)); hay = np.zeros(len(dias), bool); hay[j] = True; w = x.w.iloc[0]; e = (x.clase == "EVENTO").to_numpy()
        G[j], C[j], E[j] = x.lado * x.bruto / x.sd, x.costo / x.sd, e; L[j] = np.where(e, x.lado, 0)
        for k, c in enumerate(K): q = (np.roll(E, c) > 0) & hay; num[k] += w * (G * np.roll(L, c) - C)[q].sum(); den[k] += w * q.sum()
    e = o[(o.clase == "EVENTO") & o.n.isin(o.n[o.clase == "NADA"].unique())]; v = num / np.maximum(den, 1e-9); return float(v.mean()), float((1 + (v >= np.average(e.z, weights=e.w)).sum()) / (CORRIDAS + 1))


def dictamen(z, conserva, p, p_pl): return "SOBREVIVEN" if z > 0 and p <= .05 and p_pl <= .05 else "NO_SOBREVIVEN" if z <= 0 or conserva < .25 else "NO_CONCLUYE"


def base(o, E): d = {e["n"]: (e["desc"]["neto"] / e["desc"]["sd"]) for e in E}; w = o.groupby("n").w.sum(); return float(sum(d[k] * v for k, v in w.items()) / w.sum())


def medir(o, E, g, con_placebo=True):
    x = o[o.clase == "EVENTO"]; A = suma_meses(x); z = A[:, 0].sum() / A[:, 1].sum(); p, ic = p_neto(A, g); pl = placebo(o, np.unique(o.fecha), g) if con_placebo else (np.nan, np.nan); b = base(x, E); m = x.groupby("n").R.mean()
    d = dict(reglas=int(x.n.nunique()), ops=len(x), meses=len(A), bruto=round(float(np.average(x.bruto / x.sd, weights=x.w)), 4), neto=round(float(z), 4), t=round(float(A[:, 0].sum() / ((A[:, 0] - A[:, 1] * z) ** 2).sum() ** .5), 2), p=round(p, 4), ic90=ic, en_desc=round(b, 4), conserva=round(float(z / b), 3), conserva_ic90=[round(q / b, 2) for q in ic], ganan=int((m > 0).sum()))
    return d | (dict(placebo=round(pl[0], 4), p_placebo=round(pl[1], 4), lectura=dictamen(z, z / b, p, pl[1])) if con_placebo else {})


def potencia(x, g):
    A = suma_meses(x); z = A[:, 0].sum() / A[:, 1].sum(); out = {}
    for q in (1., .5, .3, .15, .05, 0.):
        L = []
        for _ in range(400): B = A[g.integers(0, len(A), MESES_NUEVOS)]; s0 = B[:, 0] - B[:, 1] * z * (1 - q); m = s0.sum() / B[:, 1].sum(); s = ((s0 - B[:, 1] * m) ** 2).sum() ** .5; L.append(dictamen(m, m / z, .04 if s0.sum() / s > 1.645 else .5, .04))
        out[str(q)] = {k: round(L.count(k) / 400, 2) for k in ("SOBREVIVEN", "NO_CONCLUYE", "NO_SOBREVIVEN")}
    return out


def por_regla(o, E):
    F = []
    for e in E:
        x = o[(o.clase == "EVENTO") & (o.n == e["n"])]; m = x.groupby(x.fecha // 100).R.agg(["sum", "size"]); r = dict(n=e["n"], regla=e["nombre"], mercados="+".join(e["mercados"]) if len(e["mercados"]) < 16 else "16 futuros", ops=len(x), desc=e["desc"]["neto"], t_desc=e["desc"]["t_mes"])
        if len(x): a = x.R.mean(); r |= dict(neto=round(float(a), 4), bruto=round(float(x.bruto.mean()), 4), t=round(float(m["sum"].sum() / ((m["sum"] - m["size"] * a) ** 2).sum() ** .5), 2), **{b: round(float(x.R[x.bloque == b].mean()), 4) for b in NUEVOS if (x.bloque == b).any()}, desde_2020=round(float(x.R[x.fecha >= 20200101].mean()), 4) if (x.fecha >= 20200101).any() else None)
        F.append(r)
    return F


def main():
    modo, local, mat = sys.argv[1], Path(sys.argv[2]), sys.argv[3]; E = json.loads((AQUI / "PLAN.json").read_text(encoding="utf-8"))["elegidas"]; g = np.random.default_rng(20261229)
    if modo == "nuevos":
        for p, h in json.loads((AQUI / "SELLOS.json").read_text(encoding="utf-8")).items():
            if hashlib.sha256((RAIZ / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p} después de congelar")
        if (AQUI / "RESULTADO.json").exists(): raise SystemExit("ya se leyó una vez")
    o = generar(E, ("DESC",) if modo == "desc" else ("DESC", *NUEVOS), mat); d = o[o.bloque == "DESC"]
    for e in E:
        x = d[(d.n == e["n"]) & (d.clase == "EVENTO")]
        if len(x) != e["desc"]["ops"] or abs(x.R.mean() - e["desc"]["neto"]) > 1e-4: raise SystemExit(f"regla {e['n']}: DESC no reproduce ({len(x)}, {x.R.mean():.4f})")
    R = dict(DESC=medir(d, E, g))
    if modo == "desc": R["potencia"] = potencia(d[d.clase == "EVENTO"], g); print(json.dumps(R, indent=1)); return
    q = o[o.bloque.isin(NUEVOS)]; assert q.fecha.max() < 20261001; o.to_pickle(local / "TREINTA.pkl"); vistas = {e["n"] for e in E if e["familia_leida"]}
    R["NUEVOS"] = medir(q, E, g); cortes = {**{b: q[q.bloque == b] for b in NUEVOS}, "desde_2020": q[q.fecha >= 20200101], "familia_nunca_leida": q[~q.n.isin(vistas)], "familia_ya_leida": q[q.n.isin(vistas)], "primeras_15": q[q.n <= 15], "ultimas_15": q[q.n > 15], "sin_fin_de_mes": q[q.n != 1], "indices": q[q.sym.isin(["ES", "NQ", "YM", "RTY", "EMD", "NKD"])], "no_indices": q[~q.sym.isin(["ES", "NQ", "YM", "RTY", "EMD", "NKD"])]}
    R |= {k: medir(v, E, g) for k, v in cortes.items()}; R["reglas"] = por_regla(q, E); (AQUI / "RESULTADO.json").write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(json.dumps(R, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
