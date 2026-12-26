"""Paso 2: qué filtro ayuda a qué grupo de reglas, contra el azar de mirar tantos y contra zonas falsas. Uso: analizar.py <carpeta del paso 1>"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import filtros as FI

AQUI = Path(__file__).resolve().parent; TICKS = ("BT2", "AVCL", "AVZP2", "AVZRG", "HFTNQ", "HFT2", "HFT2_TODAS", "DELTA", "BT2_ABSORCION")


def leer(c: Path):
    syms = sorted(f.stem[2:] for f in c.glob("T_*.parquet")); j = lambda p: pd.concat([pd.read_parquet(c / f"{p}_{s}.parquet") for s in syms], ignore_index=True)
    return j("T"), j("X"), [j(f"F{k}") for k in range(4)]


def grupos(T: pd.DataFrame, minimo: int) -> dict[str, np.ndarray]:
    g = T.tipo.eq("generica").to_numpy(); out = {}
    for f in ("ruptura", "reversión"): out[f"genéricas de {f}"] = g & T.familia.eq(f).to_numpy()
    for f in T.familia.unique(): out[f"auditadas de {f}"] = ~g & T.familia.eq(f).to_numpy()
    for r in T.regla.unique(): out[r] = T.regla.eq(r).to_numpy()
    return {k: v for k, v in out.items() if v.sum() >= minimo}


def ridge(T, X, nombre):
    """Todos los rasgos juntos: aprende en unos años de las genéricas y filtra otros, y también las auditadas que nunca vio."""
    X = X.loc[:, X.notna().mean() > 0.6]; gr = T.regla + T.mercado; P = FI.puestos(X, gr); y = T.bruto.clip(-2, 2); y = (y - y.groupby(gr).transform("mean")).to_numpy(); g = T.tipo.eq("generica").to_numpy(); un = np.unique(T.ses); parte = np.searchsorted(np.quantile(un, [0.2, 0.4, 0.6, 0.8]), T.ses.to_numpy()); out = []
    for f in ("ruptura", "reversión"):
        fam = T.familia.eq(f).to_numpy(); pr = np.full(len(T), np.nan)
        for k in range(5): a = g & fam & (parte != k); q = fam & (parte == k); Z = P[a].astype(float); pr[q] = P[q] @ np.linalg.solve(Z.T @ Z + 0.3 * len(Z) * np.eye(Z.shape[1]), Z.T @ y[a])
        for tipo, q in (("genéricas", g & fam), ("auditadas", ~g & fam)):
            q &= np.isfinite(pr)
            if q.sum() < 50: continue
            pu = pd.Series(pr[q]).groupby(gr[q].to_numpy()).rank(pct=True).to_numpy(); b, c = T.bruto.to_numpy()[q], T.costo.to_numpy()[q]; top = pu > 0.7; t = FI.examinar((2 * pu - 1)[:, None], y[q], T.ses.to_numpy()[q], 0)[0][0]
            out.append(dict(panel=nombre, familia=f, reglas=tipo, n=q.sum(), t=t, bruto_todas=b.mean(), bruto_mejor_30=b[top].mean(), costo=c.mean(), neto_mejor_30=(b - c)[top].mean(), neto_todas=(b - c).mean()))
    return pd.DataFrame(out)


if __name__ == "__main__":
    c = Path(sys.argv[1]); T, X, falsas = leer(c); pd.set_option("display.width", 260, "display.max_columns", 40, "display.max_colwidth", 60); de_tick = np.array([k.split(":")[0] in TICKS for k in X]); r = X["BT2:libre"].notna().to_numpy()
    A, za = FI.comparar_filtros(T, X.loc[:, ~de_tick], falsas, grupos(T, 60)); q = lambda D: D[r].reset_index(drop=True); B, zb = FI.comparar_filtros(q(T), q(X), [q(f) for f in falsas], grupos(q(T), 60))
    R = pd.concat([ridge(T, X.loc[:, ~de_tick], "minuto 2006-26"), ridge(q(T), q(X), "ticks 2025-26")]); G = pd.concat([A.assign(panel="minuto 2006-26"), B.assign(panel="ticks 2025-26")], ignore_index=True); G["indicador"] = G.rasgo.str.split(":").str[0]; G["logica"] = G.rasgo.str.split(":").str[1]; G.to_csv(AQUI / "celdas.csv.gz", index=False, float_format="%.4f"); R.to_csv(AQUI / "todo_junto.csv", index=False, float_format="%.4f")
    print(len(T), "operaciones;", len(G), "celdas"); print(za.round(2).to_string()); print(zb.round(2).to_string()); print(R.round(4).to_string())
    for p, H in G.groupby("panel"):
        print("\n#####", p, "| lo que queda fuera de muestra del efecto visto:", round(H.efecto_fuera.mean() / H.efecto.mean(), 3)); gen = H[H.grupo.str.startswith("genéricas") | H.grupo.str.startswith("auditadas")]
        print(gen.groupby("indicador").agg(celdas=("t", "size"), t_medio=("t", "mean"), t_falsa=("t_mejor_falsa", "mean"), efecto=("efecto", "mean"), fuera=("efecto_fuera", "mean")).sort_values("fuera", ascending=False).round(4).to_string()); print(H.groupby("logica").agg(celdas=("t", "size"), t_medio=("t", "mean"), fuera=("efecto_fuera", "mean")).sort_values("fuera", ascending=False).round(4).head(45).to_string())
        for g, h in H.groupby("grupo"): print("\n--", g, "límite del azar", round(h.limite_azar.iloc[0], 2)); print(h.sort_values("t", ascending=False).head(6 if g.startswith(("gen", "aud")) else 3)[["rasgo", "conviene", "n", "dias", "t", "t_mejor_falsa", "t_mitad1", "t_mitad2", "mercados_a_favor", "efecto", "efecto_fuera", "base_bruto", "costo", "neto_filtrado"]].round(3).to_string(index=False))
