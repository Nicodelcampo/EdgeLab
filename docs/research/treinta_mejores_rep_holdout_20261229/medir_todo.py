"""K68: excluye — `fichas.operar` deja afuera la sesión del empalme y la siguiente. Rehace TODAS las fichas del repo en sus mercados, las del catálogo ya leídas y las mejores celdas del traslado, sólo en DESC. Deja las operaciones en CARPETA (fuera del repo); lo ya hecho no se repite. Uso: medir_todo.py CARPETA"""
import json, pickle, sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
import universo
from edgelab.sdk import fichas as F, senales as S, traslado as T
RAIZ = universo.RAIZ; CELDAS = 200


def tareas():
    """{mercado: [(clave, ficha, reloj)]}. Clave: huella, o «id/mercado» si viene del traslado."""
    U, _ = universo.fichas(); g = {}
    for x in json.loads((RAIZ.parents[1] / "config" / "estrategias.json").read_text(encoding="utf-8"))["estrategias"]:
        if x.get("ficha"): f = F.completar({k: v for k, v in x["ficha"].items() if k != "desde"} | {"id": x["id"]}); U.setdefault(F.huella(f), ("config", f))
    for h, (_, f) in U.items(): [g.setdefault(s, []).append((h, f, "NY")) for s in f["mercados"]]
    ori = {x["id"]: {k: v for k, v in x.items() if k != "lote"} for x in json.loads((RAIZ / "traslado_nq_20261228" / "ORIGEN.json").read_text(encoding="utf-8"))}; C = pd.read_csv(RAIZ / "traslado_nq_20261228" / "CELDAS.csv").sort_values("t_mes", ascending=False).head(CELDAS)
    frec = T.frecuencias(S.cargar_con_pasado("NQ", ("DESC",)), [ori[i] for i in C.id.unique()])
    for r in C.itertuples(): f, reloj, _ = T.trasladar(ori[r.id], r.sym, frec); g.setdefault(r.sym, []).append((f"{r.id}/{r.sym}", f, reloj))
    return g


def mercado(a):
    s, L, d = a; t0 = time.time(); p = d / f"{s}.pkl"; R, mal = pickle.load(open(p, "rb")) if p.exists() else ({}, {}); L = [x for x in L if x[0] not in R and x[0] not in mal]; M = S.cargar_con_pasado(s, ("DESC",)); P = T.reloj_propio(M)
    for h, f, reloj in L:
        try: o = F.operar(P if reloj == "propio" else M, f)
        except (FileNotFoundError, KeyError, ValueError, IndexError) as e: mal[h] = repr(e)[:160]; continue
        R[h] = o[["fecha", "clase", "lado", "bruto", "costo", "R"]] if len(o) else o
    pickle.dump((R, mal), open(p, "wb")); return s, len(L), len(R), len(mal), round(time.time() - t0)


if __name__ == "__main__":
    d = Path(sys.argv[1]); d.mkdir(parents=True, exist_ok=True); g = tareas()
    with ProcessPoolExecutor(4, max_tasks_per_child=1) as ex:
        for r in ex.map(mercado, sorted(((s, L, d) for s, L in g.items()), key=lambda x: -len(x[1]))): print(*r, flush=True)
