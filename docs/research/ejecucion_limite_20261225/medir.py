"""Mide las 36 variantes, elige en años impares por neto por señal y prueba en pares. Uso: medir.py  (escribe VARIANTES.csv, FINAL.csv, CONTROLES.csv y SERIES_DIARIAS.csv)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from pistas import *

pd.set_option("display.width", 250); pd.set_option("display.max_columns", 40)


def neto(d, x=1., aprecio=False): return ((d.pts - x * d.cp * (hoy(d) if aprecio else 1.)) / d.u).to_numpy()


def dia(d, x): return pd.Series(np.asarray(x), index=d.index).groupby(d.ses).mean()


def tg(d, x):
    """t de la media por operación con error agrupado por día."""
    x = np.asarray(x, float); n = len(x)
    if n < 5: return np.nan
    e = pd.Series(x - x.mean()).groupby(d.ses.to_numpy()).sum().to_numpy(); s = (e ** 2).sum() ** .5; return x.mean() * n / s if s > 0 else np.nan


def meses(ses): return max(1, len(np.unique(np.asarray(ses) // 100)))


def fila(p, i, V, corte):
    d, b = V[i], V[0]; assert (d.id.to_numpy() == b.id.to_numpy()).all(); a = (d.ses // 10000).to_numpy(); L = d.lleno.to_numpy(); n, nb = neto(d), neto(b); B = (b.pts / b.u).to_numpy(); r = dict(pista=p, variante=i, corte=corte)
    k = {"todo": a > 0, "impares": a % 2 == 1, "pares": a % 2 == 0, "2019+": a >= 2019, "2019-24": (a >= 2019) & (a < 2025), "hasta 2018": a < 2019}[corte]; D = (n - nb)[k]; l = k & L
    r.update(señales=int(k.sum()), llenado=round(L[k].mean(), 3), bruto_op=round((d.pts / d.u)[l].mean(), 4), costo_op=round((d.cp / d.u)[l].mean(), 4), neto_op=round(n[l].mean(), 4), t_op=round(tg(d[l], n[l]), 2), neto_señal=round(n[k].mean(), 4), t_señal=round(tg(d[k], n[k]), 2),
             dif_base=round(D.mean(), 4), t_dif=round(tg(d[k], D), 2), base_llenadas=round(B[l].mean(), 4), base_no_llenadas=round(B[k & ~L].mean(), 4) if (k & ~L).any() else np.nan)
    us = usd(d) * (d.pts - d.cp).to_numpy(); r.update(usd_op=round(us[l].mean(), 2), usd_señal=round(us[k].mean(), 2)); return r


def pesimista(d, semilla=7):
    """Pierde al azar la mitad de las llenadas que terminan ganando."""
    g = np.random.default_rng(semilla); d = d.copy(); w = np.flatnonzero(d.lleno.to_numpy() & (neto(d) > 0)); q = g.permutation(w)[:len(w) // 2]; d.iloc[q, d.columns.get_indexer(["pts", "cp"])] = 0.; d.iloc[q, d.columns.get_loc("lleno")] = False; return d


def main():
    T, FN, CT, SD = [], [], [], []
    for p, f in PISTAS.items():
        V = f(detalle=True) if p.startswith("V") else f(); corte, ns = saltea(V, SEIS_SOBRE.get(p, 0), p); print(f"\n### {p}: señales {len(V[0])}, corte de costo {corte:.4f} ATR, salteadas {ns}", flush=True)
        X = [fila(p, i, V, c) for i in range(7) for c in ("todo", "impares", "pares", "2019+", "2019-24", "hasta 2018")]; T += X; Q = pd.DataFrame(X); print(Q[Q.corte.isin(("impares", "pares", "2019+"))].drop(columns=["pista"]).to_string(index=False), flush=True)
        im = Q[(Q.corte == "impares") & (Q.variante > 0)].set_index("variante").neto_señal; e = int(im.idxmax()); print("elegida en impares:", e)
        W = f(tk=2); saltea(W, SEIS_SOBRE.get(p, 0), p); pes = pesimista(W[e]) if W[e].lleno.mean() < 1 and e != 6 or p.startswith("metales") else W[e]
        for nom, d in (("base", V[0]), ("elegida", V[e]), ("elegida, 2 ticks", W[e]), ("elegida, pesimista", pes)):
            a = (d.ses // 10000).to_numpy(); L = d.lleno.to_numpy(); us = usd(d) * (d.pts - d.cp).to_numpy(); s = a >= 2019; v = a < 2025; n = neto(d); h = neto(d, 1, True); dd = dia(d[L], n[L]); y = dd.groupby(dd.index // 10000).mean()
            FN.append(dict(pista=p, version=nom, variante=0 if nom == "base" else e, llenado=round(L.mean(), 3), neto_op=round(n[L].mean(), 4), t=round(tg(d[L], n[L]), 2), neto_señal=round(n.mean(), 4), pares_señal=round(n[a % 2 == 0].mean(), 4), t_pares=round(tg(d[a % 2 == 0], n[a % 2 == 0]), 2),
                hoy_sin2526=round(h[v].mean(), 4), t_hoy=round(tg(d[v], h[v]), 2), doble=round(neto(d, 2).mean(), 4), sin10=round(dd.sort_values().iloc[:-10].mean(), 4), años=f"{(y > 0).sum()}/{len(y)}",
                usd_op_2019=round(us[s & L].mean(), 1), usd_op_2019_24=round(us[s & v & L].mean(), 1), usd_total_2019=round(us[s].sum()), usd_total_2019_24=round(us[s & v].sum()), ops_mes=round(L[s].sum() / meses(MESES[p](d)), 1)))
            if nom in ("base", "elegida"): SD.append(pd.DataFrame(dict(fecha=d.ses, pista=p, version=nom, bruto=d.pts / d.u, neto=n, usd=us, ops=L.astype(int))).groupby(["fecha", "pista", "version"], as_index=False).agg(bruto=("bruto", "sum"), neto=("neto", "sum"), usd=("usd", "sum"), ops=("ops", "sum")))
        for nom, kw in (("un minuto tarde", dict(atraso=1)), ("placebo", dict(placebo=True))):
            Z = f(**kw); saltea(Z, SEIS_SOBRE.get(p, 0), p); CT += [dict(control=nom, **fila(p, i, Z, c)) for i in sorted({0, e}) for c in ("todo", "pares")]
        if p.startswith("metales"): Z = metales(.2 if "2" in p[8:] else .3, estricto=True); CT.append(dict(control="nivel k, sólo vela posterior al cruce", **fila(p, 1, Z, "todo")))
    for n, X in (("VARIANTES", T), ("FINAL", FN), ("CONTROLES", CT)): pd.DataFrame(X).to_csv(AQUI / f"{n}.csv", index=False)
    print("\n", pd.DataFrame(FN).to_string(index=False)); print("\n", pd.DataFrame(CT).drop(columns=["señales", "usd_op", "usd_señal"]).to_string(index=False)); S = pd.concat(SD); S = S[S.ops > 0].pivot(index=["fecha", "pista"], columns="version", values=["bruto", "neto", "usd", "ops"]).fillna(0); S.columns = [f"{a}_{b}" for a, b in S.columns]; S = S.round({"bruto_base": 3, "bruto_elegida": 3, "neto_base": 4, "neto_elegida": 4, "usd_base": 1, "usd_elegida": 1}).astype({"ops_base": int, "ops_elegida": int}); S.reset_index().to_csv(AQUI / "SERIES_DIARIAS.csv", index=False); print(len(S))


def _meses_desc(d): return np.array([y * 10000 + m * 100 + 1 for y in range(2019, 2027) for m in range(1, 13) if y * 100 + m <= 202609 and a5_bloque(y * 10000 + m * 100 + 15) == "DESC"])


MESES = {p: _meses_desc for p in PISTAS}
if __name__ == "__main__": main()
