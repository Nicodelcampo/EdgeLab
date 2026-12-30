"""¿Qué criterios que se conocen ANTES de medir sirven para elegir entre ideas y entre versiones de una idea? Sólo DESC, con las fichas ya medidas.

Uso: medir.py REPASO_OPS.parquet  (sale de `python -m edgelab en-cuenta --repasar`; no va al repo)
K68: excluye — lee operaciones ya armadas por las fichas."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(RAIZ))
from edgelab.sdk import en_cuenta as Q, fichas as F  # noqa: E402
from edgelab.sdk.senales import minuto  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402

ACA = Path(__file__).resolve().parent


def pide(x):
    r = Q.exigencia(x["dias_mes"], x["desvio"], x["costo"], x["familia"], ("al_lado",))["al_lado"]; return r["bruto_desc"] / x["desvio"]


def rango(x): return pd.Series(np.asarray(x, float)).rank().to_numpy()


def spearman(a, b): return float(np.corrcoef(rango(a), rango(b))[0, 1])


def filas(ops):
    B = {}
    for p in sorted((RAIZ / "docs/research").glob("*/FICHAS.json")):
        l = json.loads(p.read_text(encoding="utf-8"))
        for f in F.expandir(l) if isinstance(l, dict) else []:
            if not f.get("salida_dias"): B.setdefault(F.huella(f), (p.parent.name, f))
    fechas = Q._orb()[0]; q = []; G = dict(tuple(ops.groupby("ficha"))); L = pd.read_csv(RAIZ / "docs/estrategias/YA_LEIDAS.csv.gz"); col = next(c for c in L if c not in ("fecha", "bruto")); I = L.assign(v=1.).pivot_table(index="fecha", columns=col, values="v").reindex(fechas).fillna(0.); I = I.loc[:, I.sum() >= 30].to_numpy()
    for lote, f in B.values():
        k = f"{lote}|{f['id']}"; f = F.completar(f)
        if k not in G or "usd" not in G[k]: continue
        d = Q.por_dia(G[k].assign(clase="EVENTO")).reindex(fechas); h = d.bruto.notna().to_numpy(); n = int(h.sum())
        if n < 30: continue
        s = (d.bruto - d.costo)[h].to_numpy(); par = (fechas[h] // 10000) % 2 == 0; sd = float(s.std()); a, b = map(minuto, f["ventana"]); en = f["entrada"] or {}; z = h.astype(float)
        q.append(dict(ficha=k, senal=F.grupo(f), idea=json.dumps([F.grupo(f), f["parametros"], f["invertir"], f["condicion"]], sort_keys=True, default=str), familia=Q.familia(f), dias_mes=n / len(fechas) * 21, desvio=sd, costo=float(d.costo[h].mean()), y=s.mean() / sd,
                      y_par=s[par].mean() / sd if par.sum() > 9 else np.nan, y_impar=s[~par].mean() / sd if (~par).sum() > 9 else np.nan, horas=(b - a) / 60, noche=float(a < 0), stop=float(bool(f["stop_atr"])), stop_corto=float(isinstance(f["stop_atr"], (int, float)) and f["stop_atr"] <= 1), disparador=float("disparador" in en), limite=float("limite_atr" in en), objetivo=float(bool(f["objetivo_r"])), mercados=float(len(f["mercados"])),
                      parecida=max(float(np.corrcoef(z, I[:, j])[0, 1]) for j in range(I.shape[1])) if 0 < n < len(fechas) else 0.))
    T = pd.DataFrame(q)
    with ProcessPoolExecutor(3) as ex: T["punteria"] = list(ex.map(pide, T.to_dict("records"), chunksize=8))
    return T.assign(costo_mov=T.costo / T.desvio)


def main():
    exigir_subido(ACA); T = filas(pd.read_parquet(sys.argv[1])); az = np.random.default_rng(30); R = dict(fichas=len(T), senales=int(T.senal.nunique()), con_versiones=0)
    # Competencia: una fila por señal, para que la que se probó cien veces no pese cien
    S = T.replace(np.inf, 9.).groupby("senal").agg(y=("y", "mean"), punteria=("punteria", "median"), costo_mov=("costo_mov", "median"), dias_mes=("dias_mes", "median"), parecida=("parecida", "median"), familia=("familia", "first")); S["conserva"] = S.familia.map(Q.conservacion())
    R["competencia"] = {}
    for c, signo in (("punteria", -1), ("costo_mov", -1), ("dias_mes", 1), ("parecida", 1), ("conserva", 1)):
        r = signo * spearman(S[c], S.y); nulo = [signo * spearman(S[c], az.permutation(S.y)) for _ in range(2000)]; k = S[c].rank(ascending=signo < 0) <= len(S) / 3; R["competencia"][c] = dict(rango=round(r, 3), p=round(float(np.mean(np.array(nulo) >= r)), 4), tercio_elegido=round(float(S.y[k].mean()), 4), resto=round(float(S.y[~k].mean()), 4), ganan_elegidas=round(float((S.y[k] > 0).mean()), 3), ganan_resto=round(float((S.y[~k] > 0).mean()), 3))
    # Mejora: dentro de la misma idea
    V = T[T.groupby("idea").ficha.transform("size") >= 2].copy(); R["con_versiones"] = int(V.idea.nunique()); X = ["horas", "noche", "stop", "stop_corto", "disparador", "limite", "objetivo", "mercados"]
    D = V[X] - V.groupby("idea")[X].transform("mean"); e = V.y - V.groupby("idea").y.transform("mean"); w = 1 / V.groupby("idea").ficha.transform("size"); V["aprendido"] = 0.; V["alterna"] = 0.
    esc = D.std().replace(0, 1); Z = (D / esc).to_numpy(); co = lambda m: np.linalg.solve((Z[m] * w[m].to_numpy()[:, None]).T @ Z[m] + 3 * np.eye(len(X)), (Z[m] * w[m].to_numpy()[:, None]).T @ e[m].to_numpy())
    for s in V.senal.unique(): m = (V.senal != s).to_numpy(); V.loc[~m, "aprendido"] = Z[~m] @ co(m)
    R["efectos"] = {k: round(float(v), 4) for k, v in zip(X, co(np.ones(len(V), bool)))}; V["menos_punteria"] = -V.punteria.replace(np.inf, 9.); V["mas_horas"] = V.horas; V["sin_stop"] = -V.stop; V["mejor_en_pares"] = V.y_par
    def suma(crit, y):
        x = V.dropna(subset=[crit, y]); x = x[x.groupby("idea").ficha.transform("size") >= 2]; g = x.groupby("idea"); dif = []; nu = []
        for _, v in g:
            c, yy = v[crit].to_numpy(), v[y].to_numpy(); top = c >= c.max() - 1e-12
            if top.all(): continue
            dif.append(yy[top].mean() - yy.mean()); k = int(top.sum()); nu.append([yy[az.permutation(len(yy))[:k]].mean() - yy.mean() for _ in range(1000)])
        d, n = np.array(dif), np.array(nu).mean(0); return dict(ideas=len(d), gana_mas=round(float(d.mean()), 4), a_favor=round(float((d > 0).mean()), 3), p=round(float((n >= d.mean()).mean()), 4))
    R["mejora"] = {c: suma(c, "y") for c in ("menos_punteria", "aprendido", "mas_horas", "sin_stop")} | {"mejor_en_pares_medida_en_impares": suma("mejor_en_pares", "y_impar"), "aprendido_medida_en_impares": suma("aprendido", "y_impar")}
    R["tipico"] = dict(y_media=round(float(T.y.mean()), 4), separacion_entre_versiones=round(float(V.groupby("idea").y.std().mean()), 4)); (ACA / "medidas.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); print(json.dumps(R, indent=1, ensure_ascii=False))


if __name__ == "__main__": main()
