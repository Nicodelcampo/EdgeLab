"""K68: excluye — `fichas.operar` deja afuera la sesión del empalme y la siguiente. Elige, sólo con DESC, las diez mejores celdas del traslado y congela sus fichas en PLAN.json.
Regla: orden por t de meses de CELDAS.csv; se saltea la que se parece a una ya elegida (correlación diaria mayor que 0,5: es la misma apuesta). Uso: elegir.py"""
import json
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import pandas as pd
from edgelab.sdk import fichas as F, senales as S, traslado as T
AQUI = Path(__file__).parent; TR = AQUI.parent / "traslado_nq_20261228"; CUANTAS, MIRA, TOPE = 10, 60, .5


def mercado(a):
    s, fs, frec = a; M = S.cargar_con_pasado(s, ("DESC",)); P = T.reloj_propio(M); L = {}
    for f in fs: g, reloj, _ = T.trasladar(f, s, frec); o = F.operar(P if reloj == "propio" else M, g); L[f["id"], s] = (g, reloj, o[o.clase == "EVENTO"])
    return L


def main():
    C = pd.read_csv(TR / "CELDAS.csv").sort_values("t_mes", ascending=False).head(MIRA); ori = {x["id"]: {k: v for k, v in x.items() if k != "lote"} for x in json.loads((TR / "ORIGEN.json").read_text(encoding="utf-8"))}
    frec = T.frecuencias(S.cargar_con_pasado("NQ", ("DESC",)), [ori[i] for i in C.id.unique()]); X = {}
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(mercado, [(s, [ori[i] for i in g.id], frec) for s, g in C.groupby("sym")]): X |= r
    E, V, dudas = [], [], []
    for r in C.itertuples():
        g, reloj, o = X[r.id, r.sym]
        if len(o) != r.ops or abs(o.R.mean() - r.neto) > 1e-3: raise SystemExit(f"{r.id} {r.sym}: no reproduce lo publicado ({len(o)}, {o.R.mean():.4f})")
        x = o.groupby("fecha").R.sum(); c = [(pd.concat([x, y], axis=1).fillna(0).corr().iloc[0, 1], k) for k, y in V]; m = max(c, default=(0, ""))
        if m[0] > TOPE: dudas.append(dict(id=r.id, sym=r.sym, se_parece_a=m[1], correlacion=round(m[0], 2))); continue
        V.append((f"{r.id}/{r.sym}", x)); E.append(dict(sym=r.sym, reloj=reloj, ficha=g, desc=dict(ops=len(o), neto=round(float(o.R.mean()), 4), bruto=round(float(o.bruto.mean()), 4), sd=round(float(o.R.std()), 4), t_mes=round(r.t_mes, 2))))
        if len(E) == CUANTAS: break
    (AQUI / "PLAN.json").write_text(json.dumps(dict(elegidas=E, salteadas=dudas), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for e in E: print(e["sym"], e["ficha"]["id"], e["desc"], e["ficha"]["senal"], e["ficha"]["parametros"], e["ficha"]["ventana"], e["ficha"].get("stop_atr"))
    print("salteadas", len(dudas)); print(pd.concat([v for _, v in V], axis=1).fillna(0).corr().round(2).to_string(header=False, index=False))


if __name__ == "__main__": main()
