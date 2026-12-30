"""¿Qué huella del motivo, vista en la mitad de los años, anticipa lo ganado neto en la otra? ¿Cuántas buenas descarta la competencia? Uso: motivos.py REPASO_OPS.parquet (no va al repo).

K68: excluye — lee operaciones ya armadas por las fichas."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import en_cuenta as Q
from edgelab.sdk.tanda import exigir_subido

ACA = Path(__file__).resolve().parent; RASGOS = ["neto", "bruto", "contra_control", "se_mueve_mas", "mercados_a_favor"]


def orden(a, b): return float(np.corrcoef(pd.Series(np.asarray(a)).rank(), pd.Series(np.asarray(b)).rank())[0, 1])


def medio(o):
    e, n = (Q.por_dia(o[o.clase == c].assign(clase="EVENTO")) for c in ("EVENTO", "NADA"))
    if len(e) < 25: return None
    s = float((e.bruto - e.costo).std()); r = dict(neto=(e.bruto - e.costo).mean() / s, bruto=e.bruto.mean() / s, contra_control=np.nan, se_mueve_mas=np.nan, mercados_a_favor=np.nan, costo_mov=e.costo.mean() / s, dias=len(e))
    if len(n) >= 25: r |= dict(contra_control=(e.bruto.mean() - n.bruto.mean()) / (e.bruto.var() / len(e) + n.bruto.var() / len(n)) ** .5, se_mueve_mas=float(e.bruto.abs().median() / n.bruto.abs().median()))
    m = o[o.clase == "EVENTO"].groupby("mercado").bruto.mean(); r["mercados_a_favor"] = float((m > 0).mean()) if len(m) > 1 else np.nan; return r


def main():
    exigir_subido(ACA); P = pd.read_parquet(sys.argv[1]).query("fecha >= 20180101 and usd == usd"); q = []; az = np.random.default_rng(31)
    from edgelab.sdk import fichas as F
    grupo = {f"{p.parent.name}|{f['id']}": F.grupo(f) for p in sorted((ACA.parent).glob("*/FICHAS.json")) for l in [json.loads(p.read_text(encoding="utf-8"))] if isinstance(l, dict) for f in F.expandir(l)}
    for k, o in P.groupby("ficha"):
        par = (o.fecha // 10000) % 2 == 0; a, b, t = medio(o[par]), medio(o[~par]), medio(o)
        if a and b: q += [dict(ficha=k, senal=grupo[k], y=v["neto"], y_bruto=v["bruto"], total=t["neto"], t=t["neto"] * t["dias"] ** .5, costo_mov=t["costo_mov"], sentido=i, **{c: u[c] for c in RASGOS}) for i, (u, v) in enumerate(((a, b), (b, a)))]
    T = pd.DataFrame(q); S = T.groupby(["senal", "sentido"])[RASGOS + ["y", "costo_mov"]].mean().reset_index(); R = dict(fichas=int(T.ficha.nunique()), senales=int(S.senal.nunique()), rasgos={})
    for c in RASGOS + ["costo_mov"]:
        D = S.dropna(subset=[c, "y"]); sg = -1 if c == "costo_mov" else 1; r = np.mean([sg * orden(g[c], g.y) for _, g in D.groupby("sentido")]); nulo = [np.mean([orden(g[c], az.permutation(g.y)) for _, g in D.groupby("sentido")]) for _ in range(2000)]; k = D[c] * sg >= (D[c] * sg).quantile(2 / 3)
        u = D[D.neto > 0]; med = (u[c] * sg).median(); R["rasgos"][c] = dict(filas=len(D), orden=round(float(r), 3), p=round(float(np.mean(np.array(nulo) >= r)), 4), tercio_alto=round(float(D.y[k].mean()), 4), resto=round(float(D.y[~k].mean()), 4), entre_las_que_ganaban=[round(float(u.y[u[c] * sg > med].mean()), 4), round(float(u.y[u[c] * sg <= med].mean()), 4)])
    I = T[T.sentido == 0].sort_values("total", ascending=False).drop_duplicates("senal"); buena = I.t >= 2; fuera = I.costo_mov.rank() > len(I) / 3; R["competencia"] = dict(ideas=len(I), con_t_2=int(buena.sum()), de_esas_descartaba=int((buena & fuera).sum()), cuales=I.senal[buena & fuera].tolist())
    C = pd.DataFrame(json.loads((ACA.parents[2] / "config/conservacion.json").read_text(encoding="utf-8"))["lecturas"]); G = C.groupby("familia").agg(n=("desc", "size"), desc=("desc", "sum"), fuera=("fuera", "sum"), positivas=("fuera", lambda x: int((x > 0.02).sum()))); G["queda"] = (G.fuera / G.desc).round(2); R["lecturas_por_tipo"] = G.drop(columns=["desc", "fuera"]).to_dict("index")
    print(json.dumps(R, indent=1, ensure_ascii=False)); (ACA / "motivos.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__": main()
