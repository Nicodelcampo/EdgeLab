"""¿Cuánta evidencia daban la meseta y los otros mercados? Sólo usa lo ya leído. Uso: robustez.py <sis.parquet de DESC> <desc.parquet de leer.py>.
K68: no aplica — trabaja sobre operaciones ya calculadas."""
import itertools, json, sys
from pathlib import Path
import numpy as np, pandas as pd
DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "picos_mecanismo_20261227")]
from elegir import corte, primera  # noqa: E402

g = np.random.default_rng(1); out = {}
Q = pd.read_parquet(sys.argv[1]).dropna(subset=["n0.5"]).sort_values(["sym", "dia", "h"]); Q = Q[Q.h.between(0, 8) & ~Q.sym.isin(["NKD", "ZN", "ZB"])]; dias = np.unique(Q.dia)
V = {c: primera(corte(Q, *c)).groupby("dia")["n0.5"].sum().reindex(dias).fillna(0).to_numpy() / .5 for c in itertools.product((.2, .25, .33, .5), (.33, .5, .67), (.25, .33, .5, .67))}; X = np.column_stack(list(V.values())); base = list(V).index((.25, .5, .33)); mes = dias // 100; M = pd.DataFrame(X).groupby(mes).sum().to_numpy()
c = np.corrcoef(M.T)[base]; out["meseta"] = dict(variantes=X.shape[1], a_favor=int((X.sum(0) > 0).sum()), correlacion_mensual_mediana_con_la_elegida=round(float(np.median(np.delete(c, base))), 2))
# Sin ninguna ventaja: a cada variante se le quita su promedio y cada mes entero cambia de signo al azar, igual para todas. ¿Cuántas acompañan cuando la mejor parece buena?
Z = M - M.mean(0); t = lambda A: A.mean(0) / A.std(0, ddof=1) * len(A) ** .5; F = np.array([t(Z * g.choice([-1, 1], len(Z))[:, None]) for _ in range(4000)]); b = F.max(1) >= 2; out["sin_ventaja"] = dict(la_mejor_con_t_2_o_mas=round(float(b.mean()), 3), variantes_a_favor_en_esos_casos=round(float((F[b] > 0).mean()), 2))
D = pd.read_parquet(sys.argv[2]); D = D[D.clase == "EVENTO"]; P = pd.read_csv(DIR.parent / "trabado_amplitud_rep_20261227/OPS.csv.gz"); H = pd.read_csv(DIR / "OPS_LECTURA.csv.gz"); B = dict(DESC=D[D.dos], REP=P[P.bloque == "REP"], HOLDOUT=H[H.dos])
out["mercados"] = {k: dict(a_favor=int((v.groupby("sym").R.mean() > 0).sum()), de=v.sym.nunique(), por_mercado=v.groupby("sym").R.mean().round(3).to_dict()) for k, v in B.items()}
d = D.groupby("fecha").agg(n=("R", "size"), s=("R", "sum")); w = D.merge(d, on="fecha"); v = w[w.n > 1]; out["mismo_dia"] = dict(ops=len(D), dias=len(d), dias_por_mes=round(len(d) / D.fecha.floordiv(100).nunique(), 1), correlacion_entre_operaciones_del_dia=round(float(np.corrcoef(v.R, (v.s - v.R) / (v.n - 1))[0, 1]), 2))
m = {k: v.groupby(v.fecha // 100).R.sum().to_numpy() for k, v in B.items()}; s = {k: v.std(ddof=1) / len(v) ** .5 for k, v in m.items()}; out["mensual"] = {k: dict(meses=len(v), R=round(float(v.mean()), 2), error=round(float(s[k]), 2)) for k, v in m.items()}
for a, k in (("DESC", "REP"), ("DESC", "HOLDOUT"), ("REP", "HOLDOUT")): out[f"{a} menos {k}, en errores"] = round(float((m[a].mean() - m[k].mean()) / np.hypot(s[a], s[k])), 2)
print(json.dumps(out, indent=1, ensure_ascii=False)); (DIR / "ROBUSTEZ.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
