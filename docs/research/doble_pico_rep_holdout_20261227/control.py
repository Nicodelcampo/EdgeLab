"""Control previo del doble pico, sólo DESC: ¿cuánta evidencia es independiente y cuánto queda al elegir en unos meses y medir en otros? Uso: control.py <matrices> <tmp>.
K68: ajusta — usa la tabla de operaciones de `leer.py`."""
import itertools, json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import leer as K
V, T = K.V, K.T; g = np.random.default_rng(3)


def tabla(a):
    s, nm, d = a; P = V.panel(s, d); f, e, l, _ = V.senal(P, nm); x = T.resolver((s, pd.DataFrame(dict(sym=s, dia=P.ses[f], g=l.astype(int), ent=e, mom=nm)), d, K.STOP)); f = np.searchsorted(P.ses, x.dia); k = P.cad[f]; x, f = x[k].reset_index(drop=True), f[k]
    R = V.puntajes(P, V.marcos(P), f, x.ent.to_numpy(float), x.pe.to_numpy(), x.g.to_numpy(np.int64)); Q = {v: (lambda q: np.where(np.isfinite(q), q > np.nanmedian(q), False))(R[v][:, 1]) for v in V.VER}; return s, nm, x, Q


def t(x): return x.mean() / x.std(ddof=1) * len(x) ** .5


if __name__ == "__main__":
    d, tmp = sys.argv[1:3]; T.activar(("DESC",), tmp); out = {}
    with Pool(3) as p: Z = {(s, n): (x, Q) for s, n, x, Q in p.map(tabla, [(s, n, d) for s, n in K.PATAS])}
    par = [(v,) for v in V.VER] + list(itertools.combinations(V.VER, 2)); mia = par.index((K.RE, K.VI)) if (K.RE, K.VI) in par else par.index((K.VI, K.RE))
    for nm, patas in (("oro Shanghái", [("GC", "Asia")]), ("las tres patas", list(Z))):
        X = pd.concat([Z[p][0] for p in patas], ignore_index=True); S = np.column_stack([np.concatenate([np.logical_and.reduce([Z[p][1][v] for v in c]) for p in patas]) for c in par]); y = X.R.to_numpy(); me = X.dia.to_numpy() // 100; U, im = np.unique(me, return_inverse=True); n = np.stack([np.bincount(im, S[:, j], len(U)) for j in range(S.shape[1])], 1); w = np.stack([np.bincount(im, S[:, j] * y, len(U)) for j in range(S.shape[1])], 1); ok = n.sum(0) >= .2 * len(X); tot = w.sum(0) / np.maximum(n.sum(0), 1); C = np.corrcoef(w[:, ok].T); r = np.corrcoef(w[:, mia], w[:, ok].T)[0, 1:]
        dentro, fuera, prop = [], [], []
        for _ in range(4000):
            h = np.zeros(len(U), bool); h[g.permutation(len(U))[:len(U) // 2]] = True; a, b = n[h].sum(0), n[~h].sum(0); q = np.where(ok & (a >= 20) & (b >= 20), w[h].sum(0) / np.maximum(a, 1) * np.sqrt(a), -9); j = q.argmax(); dentro.append(w[h, j].sum() / a[j]); fuera.append(w[~h, j].sum() / b[j]); prop.append(j == mia)
        base = y.mean(); al = []                       # azar: los resultados se barajan entre noches; se repite toda la búsqueda
        for _ in range(3000): z = g.permutation(y); s = np.array(S[:, ok].T @ z) / n[:, ok].sum(0) ** .5; al.append(s.max())
        out[nm] = dict(noches=len(X), meses=len(U), filtros=int(ok.sum()), sin_filtro=round(float(base), 3), doble_pico=round(float(tot[mia]), 3), ops=int(n[:, mia].sum()), filtros_mejores_que_no_filtrar=int((tot[ok] > base).sum()), correlacion_mediana_entre_filtros=round(float(np.median(C[np.triu_indices(len(C), 1)])), 2), correlacion_mediana_con_el_doble_pico=round(float(np.median(r)), 2), elegido_en_una_mitad=dict(alli=round(float(np.mean(dentro)), 3), en_la_otra=round(float(np.mean(fuera)), 3), veces_que_supera_a_no_filtrar=round(float(np.mean(np.array(fuera) > base)), 2), veces_que_sale_el_doble_pico=round(float(np.mean(prop)), 3)), p_contra_toda_la_busqueda_al_azar=round(float(np.mean(np.array(al) >= tot[mia] * n[:, mia].sum() ** .5)), 4))
    o = pd.read_parquet(Path(tmp) / "picos_desc.parquet"); e = K.por_dia(o); e = e[e.clase == "EVENTO"]; m = e.groupby(e.fecha // 100).R.sum(); v = o[o.clase == "EVENTO"].pivot_table(index="fecha", columns="sym", values="R").dropna(); out["regla"] = dict(dias=len(e), meses_con_operaciones=len(m), meses_a_favor=round(float((m > 0).mean()), 2), sin_los_5_mejores_meses=round(float(np.sort(m)[:-5].sum() / len(e)), 3), dias_en_que_operan_los_dos=len(v), correlacion_oro_plata_esos_dias=round(float(v.corr().iloc[0, 1]), 2))
    print(json.dumps(out, indent=1, ensure_ascii=False)); (K.DIR / "CONTROL.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
