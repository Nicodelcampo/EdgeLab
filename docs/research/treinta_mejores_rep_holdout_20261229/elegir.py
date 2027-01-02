"""K68: excluye — sólo lee operaciones DESC ya armadas. Elige las treinta mejores reglas del repo que nunca se leyeron en REP ni HOLDOUT y congela sus definiciones en PLAN.json.
Orden por t de meses, con todos los mercados de la regla juntos; mínimo 30 operaciones. Se saltea la que correlaciona más de 0,5 por día con una ya leída (sería leerla dos veces) o con una ya elegida (es la misma apuesta).
Uso: elegir.py OPERACIONES MATRICES (las carpetas de medir_todo.py y de base.py)"""
import collections, json, pickle, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import medir_todo, propias, universo
from edgelab.sdk import fichas as F
AQUI = Path(__file__).resolve().parent; CUANTAS, TOPE, MINIMO = 30, .5, 30
ABIERTAS = {"PRE_FOMC"}             # la previa de la Fed ya se leyó en HOLDOUT en índices y en seis mercados más (`holdout_a6_prefomc_no_equity_20261214`): no se vuelve a abrir en ninguno


def senales(f): return {f["senal"]} if f["senal"] != "COMBINADA" else {x if isinstance(x, str) else x["senal"] for x in f["parametros"]["de"]}


def propia(x): return x[0], x[1], propias.operar(*x)


def juntar(ops, mat):
    """{clave: operaciones EVENTO de todos sus mercados} y {clave: definición}."""
    O, D = collections.defaultdict(list), {}
    for s, L in medir_todo.tareas().items():
        R = pickle.load(open(ops / f"{s}.pkl", "rb"))[0]
        for h, f, reloj in L:
            if h in R and len(R[h]): O[h].append(R[h][R[h].clase == "EVENTO"].assign(sym=s)); D.setdefault(h, dict(motor="fichas", reloj=reloj, ficha=f, mercados=[]))["mercados"].append(s)
    with Pool(4) as p: Z = p.map(propia, [(k, s, str(mat)) for k, (_, m) in propias.REGLAS.items() for s in m], chunksize=2)
    for k, s, o in Z: O[k].append(o.assign(sym=s)); D.setdefault(k, dict(motor="propias", regla=k, mercados=[]))["mercados"].append(s)
    return {h: pd.concat(L, ignore_index=True) for h, L in O.items()}, D


def t_meses(e): m = e.groupby(e.fecha // 100).R.agg(["sum", "size"]); n = e.R.mean(); return float(m["sum"].sum() / ((m["sum"] - m["size"] * n) ** 2).sum() ** .5)


def main():
    O, D = juntar(Path(sys.argv[1]), Path(sys.argv[2])); U, _ = universo.fichas(); cat = json.loads((AQUI.parents[2] / "config" / "estrategias.json").read_text(encoding="utf-8"))["estrategias"]
    CH = {F.huella(F.completar({k: v for k, v in x["ficha"].items() if k != "desde"} | {"id": x["id"]})): x["id"] for x in cat if x.get("ficha")}; diez = {e["ficha"]["id"].replace("@", "/") for e in json.loads((AQUI.parent / "diez_mejores_rep_holdout_20261229" / "PLAN.json").read_text(encoding="utf-8"))["elegidas"]}
    leida = lambda h: (h in CH and CH[h] != "BCE_SIGUE") or h in diez or (h in U and ("_rep_" in U[h][0] or "holdout" in U[h][0])); assert diez <= set(O), diez - set(O)
    X = {h: o for h, o in O.items() if len(o) >= MINIMO or leida(h)}; T = {h: t_meses(o) for h, o in X.items()}; idx = pd.Index(sorted(set().union(*(o.fecha for o in X.values()))))
    def z(h): v = X[h].groupby("fecha").R.sum().reindex(idx).fillna(0).to_numpy(); return (v - v.mean()) / v.std()
    V = [(h, z(h), True) for h in X if leida(h)]; print("ya leídas:", len(V), sorted(CH.get(h, h) for h, _, _ in V)); E, sal = [], collections.Counter(); vistas = set().union(*(senales(D[h]["ficha"]) for h, _, _ in V)) - {"SIEMPRE"}
    for h in sorted((h for h in X if not leida(h)), key=lambda h: -T[h]):
        if "ficha" in D[h] and senales(D[h]["ficha"]) & ABIERTAS: sal["ya abierta en otra lectura"] += 1; continue
        x = z(h); m = max((float((x * y).mean()), k, l) for k, y, l in V)
        if m[0] > TOPE: sal["se parece a una ya leída" if m[2] else "se parece a una ya elegida"] += 1; continue
        o = X[h]; V.append((h, x, False)); d = D[h]; de = "celda del traslado" if "/" in h else U[h][0] if h in U else "obligados_nuevos_20261226" if CH.get(h) == "BCE_SIGUE" else "momentum_con_motivo_20261226" if h != "FIN_DE_MES_DIVISAS" else "futuros_flujos_hora_fija_20261225"
        E.append(dict(n=len(E) + 1, clave=h, nombre=d["ficha"]["id"] if "ficha" in d else h, de=de, familia_leida=bool("ficha" in d and senales(d["ficha"]) & vistas), **d, parecido=dict(corr=round(m[0], 2), con=CH.get(m[1], m[1])), desc=dict(ops=len(o), bruto=round(float(o.bruto.mean()), 4), neto=round(float(o.R.mean()), 4), sd=round(float(o.R.std()), 5), t_mes=round(T[h], 2))))
        if len(E) == CUANTAS: break
    (AQUI / "PLAN.json").write_text(json.dumps(dict(miradas=len(X), con_neto_positivo=int(sum(o.R.mean() > 0 for o in X.values())), salteadas=dict(sal), elegidas=E), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(len(X), "reglas y celdas miradas;", dict(sal)); [print(e["n"], e["nombre"], "+".join(e["mercados"]), e["desc"], e["de"], e["parecido"]) for e in E]


if __name__ == "__main__": main()
