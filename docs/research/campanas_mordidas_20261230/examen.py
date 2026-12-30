"""K68: delega en `edgelab.sdk.ticks` por medio de extraer.py: una sesión, un contrato. Aprende la forma de las campanas en 2025 y examina el reconocedor en 2026. Uso: examen.py CARPETA_PV candidatas | examen. Sólo DESC. RECORRIDO: no aplica, no hay operaciones."""
import sys
from pathlib import Path
import numba, numpy as np, pandas as pd
from edgelab.sdk import campanas as C
AQ = Path(__file__).resolve().parent
SYM = ("NQ", "ES", "YM", "RTY", "GC", "6E", "6J", "6B", "ZB", "MBT"); LARGO = (60, 120, 240, 480); APRENDE_HASTA = 20251231


@numba.njit(cache=True)
def _una(mi, p, v):
    """Candidatas de una sesión: cada 30 minutos, cuatro ventanas."""
    L = []; base = p.min(); alto = p.max() - base + 1
    for t in range(60, 1380, 30):
        for n in (60, 120, 240, 480):
            if t < n: continue
            i, j = np.searchsorted(mi, t - n), np.searchsorted(mi, t)
            if j - i < 24: continue
            a = p[i:j].min(); h = np.zeros(p[i:j].max() - a + 1)
            for k in range(i, j): h[p[k] - a] += v[k]
            F, E = C.candidatas(h)
            for c in range(len(F)): L.append((t, n, a + E[c, 0], a + E[c, 1], F[c]))
    return L


def candidatas(D):
    for s in SYM:
        f = D / f"{s}_pv.npz"
        if not f.exists() or (D / f"{s}_c.npz").exists(): continue
        d = np.load(f); c = np.r_[0, np.cumsum(d["n"])]; ses, mi, p, v = d["ses"], d["mi"].astype(np.int64), d["p"].astype(np.int64), d["v"].astype(np.float64); L = [(int(x), *r) for k, x in enumerate(ses) for r in _una(mi[c[k]:c[k + 1]], p[c[k]:c[k + 1]], v[c[k]:c[k + 1]])]
        np.savez(D / f"{s}_c.npz", ses=[x[0] for x in L], t=[x[1] for x in L], n=[x[2] for x in L], a=[x[3] for x in L], b=[x[4] for x in L], F=np.array([x[5] for x in L], np.float32)); print(s, len(ses), len(L), flush=True)


def cargar(D):
    T, F = [], []
    for s in SYM:
        if (D / f"{s}_c.npz").exists(): d = np.load(D / f"{s}_c.npz"); T.append(pd.DataFrame({k: d[k] for k in ("ses", "t", "n", "a", "b")}).assign(sym=s)); F.append(d["F"])
    return pd.concat(T, ignore_index=True), C.alisar(np.concatenate(F).astype(np.float64))


def red(F, az, pasos=6000, ancho=128):
    """Rival: red de dos capas que completa el pedazo tapado. Entra lo de afuera (suma 1) y qué se tapó."""
    A = np.arange(C.N); W = [az.normal(0, (2 / a) ** .5, (a, b)) for a, b in ((2 * C.N, ancho), (ancho, ancho), (ancho, C.N))]; W[2] *= .1; b = [np.zeros(ancho), np.zeros(ancho), F.mean(0).copy()]; P = W + b; m = [np.zeros_like(x) for x in P]; s = [np.zeros_like(x) for x in P]
    def pasa(x): h1 = np.maximum(x @ P[0] + P[3], 0); h2 = np.maximum(h1 @ P[1] + P[4], 0); return h1, h2, h2 @ P[2] + P[5]
    def entra(f, w): t = (A >= C.VENTANAS[w, 0][:, None]) & (A < C.VENTANAS[w, 1][:, None]); o = np.where(t, 0, f); s = o.sum(1, keepdims=True); return np.hstack([o / s * C.N, t]), f / s, t
    for k in range(1, pasos + 1):
        x, y, t = entra(F[az.integers(len(F), size=256)], az.integers(len(C.VENTANAS), size=256)); h1, h2, z = pasa(x); e = (z - y) * t * 100 / 256; g3 = h2.T @ e; d2 = (e @ P[2].T) * (h2 > 0); d1 = (d2 @ P[1].T) * (h1 > 0); G = [x.T @ d1, h1.T @ d2, g3, d1.sum(0), d2.sum(0), e.sum(0)]; lr = 2e-3 * (1 - k / pasos) + 1e-5
        for i, g in enumerate(G): m[i] = .9 * m[i] + .1 * g; s[i] = .999 * s[i] + .001 * g ** 2; P[i] = P[i] - lr * (m[i] / (1 - .9 ** k)) / (np.sqrt(s[i] / (1 - .999 ** k)) + 1e-8)
    return lambda f, w: (lambda x: np.maximum((pasa(x[0])[2] * x[2]).sum(1), 1e-4) / np.maximum((x[1] * x[2]).sum(1), 1e-4))(entra(f, w))


def razones(F, quien, modelo=None, red_=None):
    """[casos, ventanas] volumen pedido sobre volumen que hay, según cada competidor."""
    V = C.VENTANAS; c = np.cumsum(np.pad(F, ((0, 0), (1, 0))), 1); hay = np.maximum(c[:, V[:, 1]] - c[:, V[:, 0]], 1e-4)
    if quien == "aprendida": return np.exp(C._razon(F, modelo.B))
    if quien == "red": return np.column_stack([red_(F, np.full(len(F), w)) for w in range(len(V))])
    if quien == "recta": izq = (F[:, V[:, 0] - 1] + F[:, V[:, 0] - 2]) / 2; der = (F[:, V[:, 1]] + F[:, V[:, 1] + 1]) / 2; return np.maximum((izq + der) / 2 * (V[:, 1] - V[:, 0]), 1e-4) / hay
    x = np.linspace(-1, 1, C.N); X = np.column_stack([np.ones(C.N), x, x ** 2]); O = []                              # curva normal: parábola del logaritmo, pesada por volumen
    for a, b in V: q = np.r_[0:a, b:C.N]; w = F[:, q]; l = np.log(np.maximum(w, 1e-5)); g = np.einsum("ij,jk,jl->ikl", w, X[q], X[q]) + 1e-9 * np.eye(3); k = np.linalg.solve(g, np.einsum("ij,ij,jk->ik", w, l, X[q])[..., None])[..., 0]; O.append(np.exp(np.clip(k @ X[a:b].T, -20, 5)).sum(1))
    return np.maximum(np.column_stack(O), 1e-4) / hay


def main(D):
    az = np.random.default_rng(30); T, F = cargar(D); R = C.rasgos(F); e = (T.ses <= APRENDE_HASTA).to_numpy(); print("candidatas", len(T), "para aprender", e.sum(), "sesiones", T.groupby("sym").ses.nunique().to_dict())
    i = np.flatnonzero(e); M, k = C.aprender(F[i], R[i]); C.guardar(M, AQ / "MODELO.npz"); buenas = F[i][k]; j = np.flatnonzero(~e); q = (M.calidad(F[j]) <= M.nota) & C._bien(R[j]) & (R[j, 0] <= np.quantile(R[i][k, 0], .9)); ex = j[q]; ex = np.sort(az.choice(ex, min(4000, len(ex)), replace=False)); H = F[ex]; print("buenas para aprender", len(k), "de examen", int(q.sum()), "corte", round(M.corte, 2), "nota", round(M.nota, 3))
    r = red(buenas[::2], az); L = []; med = {}
    for n in ("aprendida", "red", "recta", "normal"): a = np.log(razones(buenas[1::2], n, M, r)); m, s = a.mean(0), a.std(0); z = (a - m) / s; med[n] = m, s; b = np.log(razones(H, n, M, r)); L.append(dict(quien=n, error_aprendiendo=np.abs(a).mean(), error_examen=np.abs(b - m).mean()))
    viejo = T.sym.isin(['NQ', 'ES']).to_numpy()[ex][mit_:] if (mit_ := len(H) // 2) else None
    print(pd.DataFrame(L).round(4).to_string()); S = []
    mit = len(H) // 2; aj, pr = H[:mit], H[mit:]                                                                          # el corte de cada uno sale de una mitad y se prueba en la otra
    for hondo in (.4, .6, .8):
        w = az.integers(4, 11, size=len(pr)); a = np.array([az.integers(6, C.N - 6 - x) for x in w]); x = np.arange(C.N); d = np.clip(np.minimum(x - a[:, None] + 1, a[:, None] + w[:, None] - x) / 2, 0, 1); P = C.alisar(pr * (1 - hondo * d))
        for n in med:
            m, s = med[n][:2]; c = np.quantile(((np.log(razones(aj, n, M, r)) - m) / s)[:, M.ve].max(1), .99); f = ((np.log(razones(pr, n, M, r)) - m) / s)[:, M.ve].max(1) > c; z = np.where(M.ve, (np.log(razones(P, n, M, r)) - m) / s, -9); g = z.argmax(1); v = C.VENTANAS[g]; hay = z.max(1) > c; comun = np.clip(np.minimum(v[:, 1], a + w) - np.maximum(v[:, 0], a), 0, None); sitio = comun / (np.maximum(v[:, 1], a + w) - np.minimum(v[:, 0], a))
            S.append(dict(saca=hondo, quien=n, falsas=f.mean(), encuentra=hay.mean(), en_su_lugar=(hay & (sitio >= .5)).mean(), encuentra_nuevos=hay[~viejo].mean(), en_su_lugar_nuevos=(hay & (sitio >= .5))[~viejo].mean()))
        Q0, Q1 = C.buscar(M, pr), C.buscar(M, P); v0, v1 = np.maximum(Q1['a'], a), np.minimum(Q1['b'], a + w); sitio = np.clip(v1 - v0, 0, None) / (np.maximum(Q1['b'], a + w) - np.minimum(Q1['a'], a)); g = Q1['mordida']; S.append(dict(saca=hondo, quien='final, falta la mitad', falsas=Q0['mordida'].mean(), encuentra=g.mean(), en_su_lugar=(g & (sitio >= .5)).mean(), encuentra_nuevos=g[~viejo].mean(), en_su_lugar_nuevos=(g & (sitio >= .5))[~viejo].mean()))
    E = pd.DataFrame(S).round(3); E.to_csv(AQ / "EXAMEN.csv", index=False); pd.DataFrame(L).round(4).to_csv(AQ / "ERRORES.csv", index=False); print(E.pivot(index="quien", columns="saca").to_string())
    B = C.buscar(M, F); T = T.assign(falta=B["falta"], hondo=B["hondo"], da=B["a"], db=B["b"], calidad=B["calidad"], limpia=B["limpia"], mordida=B["mordida"], pico=R[:, 2]); T.to_pickle(D / "MORDIDAS.pkl"); t = T[~e]; m = t[t.mordida]; print("mordidas en el examen", len(m), "de", len(t), "sesiones con alguna", m.groupby("sym").ses.nunique().to_dict()); print(m.groupby("sym").agg(casos=("ses", "size"), hondo=("hondo", "median"), ancho=("db", lambda x: (x - m.loc[x.index, "da"]).median())).round(2).T.to_string())


if __name__ == "__main__": {"candidatas": candidatas, "examen": main}[sys.argv[2]](Path(sys.argv[1]))
