"""K68: excluye — `fichas.operar` deja afuera la sesión del empalme y la siguiente. Lee una vez REP y HOLDOUT de las diez celdas de PLAN.json, sin tocar nada de sus fichas.
Uso: leer.py desc CARPETA (ensayo: comprueba que DESC reproduce y mide la potencia, no abre nada) | leer.py nuevos CARPETA (la única lectura). Las operaciones quedan en CARPETA, fuera del repo."""
import hashlib, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import fichas as F, senales as S, traslado as T
AQUI = Path(__file__).parent; RAIZ = AQUI.parents[2]; VECES = 4000; NUEVOS = ("REP", "HOLDOUT"); MESES_NUEVOS = 100


def mercado(a):
    s, es, bl = a; M = S.cargar_con_pasado(s, bl); P = T.reloj_propio(M); return [F.operar(P if e["reloj"] == "propio" else M, e["ficha"]).assign(celda=e["n"], sd=e["desc"]["sd"]) for e in es]


def generar(E, bl):
    g = {}; [g.setdefault(e["sym"], []).append(e) for e in E]
    with ProcessPoolExecutor(3) as ex: return pd.concat([o for r in ex.map(mercado, [(s, v, bl) for s, v in g.items()]) for o in r], ignore_index=True)


def meses(x): m = x.groupby([x.fecha // 100]).agg(s=("z", "sum"), n=("z", "size")); return m.to_numpy(float)


def p_neto(A, g): i = g.integers(0, len(A), (VECES, len(A))); r = A[i].sum(1); d = r[:, 0] / r[:, 1]; obs = A[:, 0].sum() / A[:, 1].sum(); return float((1 + (d - obs >= obs).sum()) / (VECES + 1))


def p_placebo(o, g):
    """Mismos días de señal y mismo lado corridos en el calendario, todas las celdas a la vez, dentro de los bloques leídos."""
    f = np.unique(o.fecha); K = g.integers(10, len(f) - 10, 500); num, den = np.zeros(500), np.zeros(500)
    for _, x in o.sort_values("fecha").drop_duplicates(["celda", "fecha"]).groupby("celda"):
        j = np.searchsorted(f, x.fecha); G, C, L, E = (np.zeros(len(f)) for _ in range(4)); hay = np.zeros(len(f), bool); hay[j] = True
        G[j], C[j], L[j], E[j] = x.lado * x.bruto / x.sd, x.costo / x.sd, x.lado, x.clase == "EVENTO"
        for k, c in enumerate(K): w = (np.roll(E, c) > 0) & hay; num[k] += (G * np.roll(L, c) - C)[w].sum(); den[k] += w.sum()
    e = o[o.clase == "EVENTO"]; v = num / den; return float(v.mean()), float((1 + (v >= e.z.mean()).sum()) / 501)


def dictamen(z, conserva, p, p_pl): return "SOBREVIVEN" if z > 0 and p <= .05 and p_pl <= .05 else "NO_SOBREVIVEN" if z <= 0 or conserva < .25 else "NO_CONCLUYE"


def medir(o, base, g):
    x = o[o.clase == "EVENTO"]; A = meses(x); z = x.z.mean(); cen = A[:, 0] - A[:, 1] * z; pm, pp = p_neto(A, g), p_placebo(o, g); c = z / base
    return dict(ops=len(x), meses=len(A), neto=round(z, 4), bruto=round(float((x.bruto / x.sd).mean()), 4), t=round(float(A[:, 0].sum() / (cen ** 2).sum() ** .5), 2), p=round(pm, 4), placebo=round(pp[0], 4), p_placebo=round(pp[1], 4), conserva=round(float(c), 3), lectura=dictamen(z, c, pm, pp[1]))


def potencia(x, g):
    """Meses DESC remuestreados al largo de lo nuevo, con la ventaja achicada; el placebo entra por su media de DESC, no por su azar."""
    A = meses(x); z = x.z.mean(); out = {}
    for q in (1., .5, .3, .05, 0.):
        L = []
        for _ in range(400): B = A[g.integers(0, len(A), MESES_NUEVOS)]; B = np.c_[B[:, 0] - B[:, 1] * z * (1 - q), B[:, 1]]; m = B[:, 0].sum() / B[:, 1].sum(); s = ((B[:, 0] - B[:, 1] * m) ** 2).sum() ** .5; t = B[:, 0].sum() / s; L.append(dictamen(m, m / z, .04 if t > 1.645 else .5, .04))
        out[str(q)] = {k: round(L.count(k) / 400, 2) for k in ("SOBREVIVEN", "NO_CONCLUYE", "NO_SOBREVIVEN")}
    return out


def por_celda(o, E): return [dict(n=e["n"], mercado=e["sym"], ficha=e["ficha"]["id"], ops=len(x), desc=e["desc"]["neto"], neto=round(float(x.R.mean()), 4), bruto=round(float(x.bruto.mean()), 4), t=round(float(x.R.mean() / x.R.std() * len(x) ** .5), 2), **{b: round(float(x.R[x.bloque == b].mean()), 4) for b in NUEVOS if (x.bloque == b).any()}) for e in E for x in [o[(o.clase == "EVENTO") & (o.celda == e["n"])]]]


def main():
    modo, local = sys.argv[1], Path(sys.argv[2]); E = json.loads((AQUI / "PLAN.json").read_text(encoding="utf-8"))["elegidas"]; [e.update(n=i) for i, e in enumerate(E, 1)]; g = np.random.default_rng(20261229); base = sum(e["desc"]["neto"] / e["desc"]["sd"] * e["desc"]["ops"] for e in E) / sum(e["desc"]["ops"] for e in E)
    if modo == "nuevos":
        for p, h in json.loads((AQUI / "SELLOS.json").read_text(encoding="utf-8")).items():
            if hashlib.sha256((RAIZ / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p} después de congelar")
        if (AQUI / "RESULTADO.json").exists(): raise SystemExit("ya se leyó una vez")
    o = generar(E, ("DESC",) if modo == "desc" else ("DESC", *NUEVOS)); o["z"] = o.R / o.sd; d = o[o.bloque == "DESC"]
    for e in E:
        x = d[(d.celda == e["n"]) & (d.clase == "EVENTO")]
        if len(x) != e["desc"]["ops"] or abs(x.R.mean() - e["desc"]["neto"]) > 1e-4: raise SystemExit(f"celda {e['n']}: DESC no reproduce")
    R = dict(DESC=medir(d, base, g))
    if modo == "desc": R["potencia"] = potencia(d[d.clase == "EVENTO"], g); print(json.dumps(R, indent=1)); return
    q = o[o.bloque.isin(NUEVOS)]; assert q.fecha.max() < 20261001; o.to_pickle(local / "DIEZ.pkl"); vistas = {e["n"] for e in E if e["ficha"]["senal"] in ("OPCIONES", "CALENDARIO_FLUJO", "PRE_FOMC", "C2_VZ", "CAIDA_FUERTE")}
    R["NUEVOS"] = medir(q, base, g); R |= {b: medir(q[q.bloque == b], base, g) for b in NUEVOS}; R["familia_nunca_leida"] = medir(q[~q.celda.isin(vistas)], base, g); R["familia_ya_leida"] = medir(q[q.celda.isin(vistas)], base, g); R["desde_2020"] = medir(q[q.fecha >= 20200101], base, g)
    R["celdas"] = por_celda(q, E); R["ganan"] = sum(c["neto"] > 0 for c in R["celdas"]); (AQUI / "RESULTADO.json").write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"); print(json.dumps(R, ensure_ascii=False, indent=1))


if __name__ == "__main__": main()
