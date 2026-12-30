"""K68: delega en `edgelab.sdk.ticks` por medio de extraer.py: una sesión, un contrato. ¿La mordida sirve según el contexto? 14 contextos por 2 momentos, contra campanas iguales sin mordida. Uso: contexto.py CARPETA_PV casos | juzgar. Sólo DESC.
RECORRIDO: máximos y mínimos sólo para saber en qué minuto se toca el borde; se entra al cierre de ese minuto o después."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import barrido, campanas as C, tanda
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("utilidad", AQ.parent / "campanas_mordidas_20261230" / "utilidad.py"); U = module_from_spec(_s); sys.modules["utilidad"] = U; _s.loader.exec_module(U)
HERMANO = {"NQ": "ES", "YM": "ES", "RTY": "ES", "ES": "NQ", "6B": "6E", "6J": "6E", "GC": "6E", "ZB": "6E", "6E": "6B", "MBT": "NQ"}; FX = ["empuje60", "empuje_dia", "veloz10", "neta30", "neta_mordida", "paso_unico", "edad", "hondura", "dentro", "hacia_centro", "actividad", "ny", "hermano", "tamano"]


def contextos(V, S, W, t, n, a, b, za, zb, lado, hondo, cost):
    """Los 14, en el minuto t (no incluido). V velas propias, W del hermano, S = (minuto, precio, volumen, compra) de la sesión."""
    c = V[2]; w = b - a; mi, p, v, k = S; f = np.searchsorted(mi, t); i, j = np.searchsorted(mi, max(0, t - n)), np.searchsorted(mi, max(0, t - 30)); z = (p[i:f] >= za) & (p[i:f] <= zb); vz, kz, mz = v[i:f][z], k[i:f][z], mi[i:f][z]; pm = np.bincount(mz - max(0, t - n), vz) if len(mz) else np.zeros(1); q = (p[i:f] >= a) & (p[i:f] <= b); poc = np.average(p[i:f][q], weights=v[i:f][q]) if q.any() else (a + b) / 2; atras = lambda x, m: x[max(t - m, 0)] if np.isfinite(x[max(t - m, 0)]) else x[t - 1]; ini = c[np.flatnonzero(np.isfinite(c))[0]]; v30 = v[j:f].sum(); pr = c[t - 1]; h = np.nan
    if W is not None and np.isfinite(W[2][t - 1]) and np.isfinite(W[2][max(t - 31, 0)]): h = lado * (W[2][t - 1] / W[2][max(t - 31, 0)] - 1) * 1e3
    return dict(empuje60=lado * (pr - atras(c, 61)) / w, empuje_dia=lado * (pr - ini) / w, veloz10=lado * (pr - atras(c, 11)) / w, neta30=lado * (2 * k[j:f].sum() / v30 - 1) if v30 else 0., neta_mordida=lado * (2 * kz.sum() / vz.sum() - 1) if vz.sum() else 0., paso_unico=np.sort(pm)[-5:].sum() / max(pm.sum(), 1), edad=np.log1p(t - mz.max()) if len(mz) else np.log1p(n), hondura=hondo, dentro=float(a <= pr <= b), hacia_centro=float((poc - pr) * lado > (zb - za) / 2), actividad=np.log((v30 / 30 + 1) / (v[i:f].sum() / n + 1)), ny=float(930 <= t < 1320), hermano=h, tamano=np.log((zb - za) / cost))


def casos(D):
    tanda.exigir_subido(AQ); T = pd.read_pickle(D / "MORDIDAS.pkl"); M = C.abrir(U.AQ / "MODELO.npz"); T = T[T.t < 1260]; an = (T.b - T.a) / C.N; T["za"], T["zb"] = T.a + an * T.da, T.a + an * T.db; T["si"] = (T.falta > M.corte) & (T.hondo >= .4) & (T.calidad <= M.nota) & (T.limpia <= .15); T["sana"] = (T.calidad <= M.nota) & (T.falta < 2.5) & (T.limpia <= .15); L = []; az = np.random.default_rng(30); Q = {s: U.velas(D, s) for s in U.X.SYM}
    for s in U.X.SYM:
        V = Q[s]; d = np.load(D / f"{s}_pv.npz"); c0 = np.r_[0, np.cumsum(d["n"])]; ks = {int(x): i for i, x in enumerate(d["ses"])}; cost = costos.friccion_rt_ticks(U.MICRO[s]); A = [d[x].astype(float) if x in "vc" else d[x].astype(np.int64) for x in ("mi", "p", "v", "c")]; t = T[T.sym.eq(s) & (T.si | T.sana)].copy(); t["p"] = [V[x][2][y - 1] for x, y in zip(t.ses, t.t)]; t["pos"] = (t.p - t.a) / (t.b - t.a); ya = {}; sanas = t[t.sana & ~t.si]
        def uno(ses, t0, n, a, b, za, zb, hondo, tipo, g):
            v = V[ses]; pr = v[2][t0 - 1]; lado = 1 if (za + zb) / 2 > pr else -1; sl = slice(c0[ks[ses]], c0[ks[ses] + 1]); S = [x[sl] for x in A]; W = Q[HERMANO[s]].get(ses); w = b - a; base = dict(sym=s, ses=ses, n=n, tipo=tipo, id=g, hondo=hondo, costo=cost / w, lado=lado, larga=lambda t: lado * (v[2][U.FIN - 1] - v[2][t - 1]) / w); larga = base.pop("larga")
            fin = min(t0 + 120, U.FIN); L.append(base | dict(momento="verla", t=t0, y=lado * (v[2][fin - 1] - pr) / w, y_fin=larga(t0)) | contextos(v, S, W, t0, n, a, b, za, zb, lado, hondo, cost)); k = U.toca(v, t0, za if pr < za else zb, pr, U.FIN)
            if k >= 0 and t0 + k + 31 < U.FIN: t1 = t0 + k + 1; L.append(base | dict(momento="tocarla", t=t1, y=lado * (v[2][min(t1 + 60, U.FIN) - 1] - v[2][t1 - 1]) / w, y_fin=larga(t1)) | contextos(v, S, W, t1, n, a, b, za, zb, lado, hondo, cost))
        for r in t[t.si & ~t.p.between(t.za, t.zb)].sort_values(["ses", "t", "falta"], ascending=[True, True, False]).itertuples():
            if any(min(r.zb, y) - max(r.za, x) > .5 * min(r.zb - r.za, y - x) for x, y in ya.get(r.ses, [])): continue
            ya.setdefault(r.ses, []).append((r.za, r.zb)); g = f"{s}{len(L)}"; uno(r.ses, r.t, r.n, r.a, r.b, r.za, r.zb, r.hondo, 1, g); q = sanas[(sanas.n == r.n) & ((sanas.pos - r.pos).abs() <= .08) & ((sanas.t - r.t).abs() <= 180) & (sanas.ses != r.ses) & (((sanas.b - sanas.a) / (r.b - r.a)).between(.8, 1.25))]
            for z in q.sample(min(3, len(q)), random_state=int(az.integers(1 << 30))).itertuples():
                u = (z.b - z.a) / C.N; a, b = z.a + u * r.da, z.a + u * r.db
                if not a <= z.p <= b: uno(z.ses, z.t, z.n, z.a, z.b, a, b, r.hondo, 0, g)
    pd.DataFrame(L).to_pickle(D / "CONTEXTO.pkl"); print(pd.DataFrame(L).groupby(["momento", "tipo"]).agg(casos=("y", "size"), dias=("ses", "nunique"), y=("y", "mean")).round(3))


def prepara(Q):
    """Cada contexto en su rango dentro del mercado, de −1 a 1 (casos y controles juntos); lo que falta, 0. El resultado, sin la media de su grupo."""
    X = Q.groupby("sym")[FX].rank(pct=True).mul(2).sub(1).fillna(0.); y = Q.y.clip(-2, 2); return X, y - y.groupby(Q.tipo).transform("mean")


def ts(X, y, tipo, dia, giros=None):
    """t por día de (pendiente en casos − pendiente en controles). `giros` [sorteos, días] da vuelta días enteros."""
    d, _ = pd.factorize(dia); Z = X.to_numpy() - X.groupby(tipo).transform("mean").to_numpy(); y = y.to_numpy(); G = np.zeros((d.max() + 1, X.shape[1]))
    for g, s in ((1, 1), (0, -1)): q = (tipo == g).to_numpy(); b = (Z[q] * y[q, None]).sum(0) / (Z[q] ** 2).sum(0); np.add.at(G, d[q], s * (Z[q] * (y[q, None] - (b * Z[q] if giros is not None else 0))) / (Z[q] ** 2).sum(0))
    return G.sum(0) / np.sqrt((G ** 2).sum(0)) if giros is None else (giros @ G) / np.sqrt((G ** 2).sum(0))


def juzgar(D):
    Q = pd.read_pickle(D / "CONTEXTO.pkl"); az = np.random.default_rng(31); F, tope = [], []
    for m in ("verla", "tocarla"):
        q = Q[Q.momento == m].reset_index(drop=True); X, y = prepara(q); nd = q.ses.nunique(); tope.append(np.abs(ts(X, y, q.tipo, q.ses, az.choice([-1., 1.], (1000, nd)))).max(1)); o = {"t": ts(X, y, q.tipo, q.ses)}
        for nom, z in (("t_50", (q.hondo >= .5)), ("t_indices", q.sym.isin(U.INDICES)), ("t_resto", ~q.sym.isin(U.INDICES)), ("t_2025", q.ses < 20260101), ("t_2026", q.ses >= 20260101)): z = z.to_numpy(); o[nom] = ts(X[z], y[z], q.tipo[z], q.ses[z])
        for g, nom in ((1, "caso"), (0, "control")): z = (q.tipo == g).to_numpy(); o |= {f"{nom}_alto": [q.y.clip(-2, 2)[z & (X[c] > 1 / 3)].mean() for c in FX], f"{nom}_bajo": [q.y.clip(-2, 2)[z & (X[c] < -1 / 3)].mean() for c in FX]}
        F.append(pd.DataFrame(o, index=FX).rename_axis("contexto").reset_index().assign(momento=m)); B = q.ses // 100
        for g in (1, 0):
            z = (q.tipo == g).to_numpy(); i = np.argsort(q.ses[z].to_numpy(), kind="stable"); x, yy, bb, s, co = X[z].iloc[i].reset_index(drop=True), y[z].to_numpy()[i], B[z].to_numpy()[i], q.ses[z].to_numpy()[i], q.costo[z].to_numpy()[i]; bb = np.where(bb <= 202508, 202508, np.where(bb <= 202603, np.where(bb < 202600, 202511, 202602), bb)); P = barrido.adelante(x, yy[:, None], bb, "juntos", freno=10., aprende_min=150)[:, 0]; k = np.isfinite(P); r = np.corrcoef(P[k], yy[k])[0, 1]; e = pd.Series((P[k] - P[k].mean()) * (yy[k] - yy[k].mean())).groupby(s[k]).sum(); fu = np.abs(P[k]) >= np.median(np.abs(P[k])); pl = np.sign(P[k]) * q.y[z].to_numpy()[i][k] - co[k]; print(m, "casos" if g else "controles", "todos juntos", k.sum(), "acierto", round(r, 3), "t", round(e.sum() / np.sqrt((e ** 2).sum()), 2), "| mitad fuerte neto", round(pl[fu].mean(), 3), "bruto", round((pl + co[k])[fu].mean(), 3))
    F = pd.concat(F).round(3); top = float(np.quantile(np.maximum(*tope), .95)); F["pasa"] = F.t.abs() > top; F.to_csv(AQ / "CONTEXTOS.csv", index=False); print("tope del azar", round(top, 2)); print(F.sort_values("t", key=np.abs, ascending=False).to_string())


if __name__ == "__main__": {"casos": casos, "juzgar": juzgar}[sys.argv[2]](Path(sys.argv[1]))
