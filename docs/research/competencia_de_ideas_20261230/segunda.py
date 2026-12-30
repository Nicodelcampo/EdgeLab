"""Segunda ronda: qué criterio aguanta en las dos mitades de años y en las dos épocas. Uso: segunda.py REPASO_OPS.parquet

K68: excluye — lee operaciones ya armadas por las fichas."""
import json
import sys

import numpy as np
import pandas as pd
from medir import ACA, F, Q, RAIZ, minuto, spearman
from edgelab.sdk.tanda import exigir_subido

CORTES = {"todo": lambda a: a > 0, "pares": lambda a: a % 2 == 0, "impares": lambda a: a % 2 == 1, "2018-2021": lambda a: a <= 2021, "2022+": lambda a: a >= 2022}


def dia(o): e = o.dropna(subset=["usd"]); return pd.DataFrame(dict(b=e.bruto * e.usd, c=e.costo_usd)).groupby(e.fecha).sum()


def y(d, corte, col="n"):
    d = d[corte(d.index // 10000)]; s = d.b - d.c if col == "n" else d.b; return float(s.mean() / s.std()) if len(s) > 9 and s.std() > 0 else np.nan


def costo_mov(d): return float(d.c.mean() / (d.b - d.c).std())


def main():
    exigir_subido(ACA); ops = pd.read_parquet(sys.argv[1]); ops = ops[ops.fecha >= 20180101]; G = dict(tuple(ops.groupby("ficha"))); az = np.random.default_rng(31); fichas = {}
    for p in sorted((RAIZ / "docs/research").glob("*/FICHAS.json")):
        l = json.loads(p.read_text(encoding="utf-8"))
        for f in F.expandir(l) if isinstance(l, dict) else []:
            if not f.get("salida_dias") and f"{p.parent.name}|{f['id']}" in G: fichas[f"{p.parent.name}|{f['id']}"] = F.completar(f)
    D = {k: dia(G[k]) for k in fichas}; D = {k: d for k, d in D.items() if len(d) >= 30}; h = lambda f: (minuto(f["ventana"][1]) - minuto(f["ventana"][0])) / 60
    T = pd.DataFrame([dict(ficha=k, senal=F.grupo(fichas[k]), idea=json.dumps([F.grupo(fichas[k]), fichas[k]["parametros"], fichas[k]["invertir"], fichas[k]["condicion"]], sort_keys=True, default=str), menos_costo=-costo_mov(d), mas_horas=h(fichas[k]), dias=len(d), **{f"n_{c}": y(d, q) for c, q in CORTES.items()}, **{f"b_{c}": y(d, q, "b") for c, q in CORTES.items()}) for k, d in D.items()])
    S = T.groupby("senal").mean(numeric_only=True); R = dict(entre_ideas={}, entre_versiones={}, entre_mercados={}, repartir={})
    def azar(a, b): r = spearman(a, b); return round(r, 3), round(float(np.mean([spearman(a, az.permutation(b)) >= r for _ in range(2000)])), 4)
    for c in CORTES:
        x = S.dropna(subset=[f"n_{c}"]); R["entre_ideas"][c] = dict(senales=len(x), neto=azar(x.menos_costo, x[f"n_{c}"].to_numpy()), bruto=azar(x.menos_costo, x[f"b_{c}"].to_numpy()), sharpe_anual=azar(x.menos_costo, (x[f"n_{c}"] * np.sqrt(x.dias)).to_numpy()))
    def elige(V, grupo, crit, col):
        dif, nu = [], []
        for _, v in V.dropna(subset=[crit, col]).groupby(grupo):
            q, yy = v[crit].to_numpy(), v[col].to_numpy(); top = q >= q.max() - 1e-9
            if top.all(): continue
            dif.append(yy[top].mean() - yy.mean()); nu.append([yy[az.permutation(len(yy))[:int(top.sum())]].mean() - yy.mean() for _ in range(1000)])
        return dict(casos=len(dif), gana_mas=round(float(np.mean(dif)), 4), a_favor=round(float(np.mean(np.array(dif) > 0)), 3), p=round(float((np.array(nu).mean(0) >= np.mean(dif)).mean()), 4))
    for k in ("menos_costo", "mas_horas"): R["entre_versiones"][k] = {c: elige(T, "idea", k, f"n_{c}") for c in CORTES}
    q = []
    for k in D:
        for m, o in G[k].groupby("mercado"):
            d = dia(o)
            if len(d) >= 30: q.append(dict(ficha=k, senal=F.grupo(fichas[k]), menos_costo=-costo_mov(d), **{f"n_{c}": y(d, x) for c, x in CORTES.items()}))
    M = pd.DataFrame(q); M = M[M.groupby("ficha").ficha.transform("size") >= 2]          # un voto por señal: las versiones de una misma señal repiten mercados
    M = M.assign(mercado=0).groupby(["senal", M.groupby("ficha").cumcount()]).mean(numeric_only=True).reset_index(); R["entre_mercados"] = {c: elige(M, "senal", "menos_costo", f"n_{c}") for c in CORTES}
    sh = lambda s, c: float((x := s[c(s.index // 10000)]).mean() / x.std()) if s[c(s.index // 10000)].std() > 0 else np.nan; fechas = Q._orb()[0]
    for c, x in CORTES.items():
        dif = []
        for _, v in T.groupby("idea"):
            if len(v) < 3: continue
            P = pd.DataFrame({k: ((D[k].b - D[k].c) / (D[k].b - D[k].c).std()).reindex(fechas).fillna(0.) for k in v.ficha}); u = [sh(P[k], x) for k in P]; dif.append((sh(P.mean(axis=1), x) - np.nanmean(u)) * 252 ** .5)
        R["repartir"][c] = dict(ideas=len(dif), sharpe_anual_de_mas=round(float(np.nanmean(dif)), 3), a_favor=round(float(np.mean(np.array(dif) > 0)), 3))
    (ACA / "segunda.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    for k, v in R.items():
        print(k)
        for a, b in v.items(): print("  ", a, json.dumps(b, ensure_ascii=False))


if __name__ == "__main__": main()
