"""K68: sin futuros. Lee las series de vida.py y mide si el resultado de una regla se repite dentro del semestre, después y mucho después, según cuántos factores tiene. Azar: signo de semanas enteras. Racimos: semanas mezcladas entre semestres. Uso: analiza.py 1|3"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent; TRAMOS = ((0, 0), (1, 1), (2, 3), (4, 7), (8, 40)); NT = ("mismo semestre", "siguiente", "1 a 2 años", "2 a 4 años", "más de 4 años"); GR = {"1 y 2 factores": (1, 2), "3 factores": (3, 3), "4 y 5 factores": (4, 5)}
class Datos:
    def __init__(s, plazo, propio=False, g=None):
        z = np.load(f"/dev/shm/bnf/VIDA{plazo}.npz"); F = pd.read_csv(f"/dev/shm/bnf/VIDA{plazo}.csv"); D = z["D"].astype(float); base = F.condiciones.isna().to_numpy()
        if propio: madre = {t: D[i] for t, i in zip(F.tesis[base], np.flatnonzero(base))}; D = np.array([D[i] - (0 if base[i] else madre[F.tesis[i]]) for i in range(len(F))])      # sólo lo que agregan las condiciones
        dias, sem = z["dias"], z["semana"]; u, w = np.unique(sem, return_inverse=True); a = np.isfinite(D); W = np.zeros((len(F), len(u))); C = np.zeros_like(W)
        for i in range(len(F)): W[i] = np.bincount(w, np.where(a[i], D[i], 0), len(u)); C[i] = np.bincount(w, a[i], len(u))
        s.act = C > 0; W = np.divide(W, C, out=np.zeros_like(W), where=s.act); f = pd.Series(dias).groupby(w).first(); s.fecha = f.to_numpy(); s.mes = (s.fecha // 10000) * 12 + s.fecha // 100 % 100 - 1; s.par = u % 2; sc = (W != 0).sum(1); q = (s.act.sum(1) >= 60) & (sc >= 60) & (~base if propio else True); s.F = F[q].reset_index(drop=True); s.bp = W[q] * 1e4; s.act = s.act[q]; m = s.act.sum(1); s.sd = np.sqrt((s.bp ** 2).sum(1) / m); s.X = s.bp / s.sd[:, None]; v = s.act.any(0); s.X, s.act, s.bp, s.mes, s.par, s.fecha = s.X[:, v], s.act[:, v], s.bp[:, v], s.mes[v], s.par[v], s.fecha[v]
        s.sm = s.mes // 6; s.S = np.unique(s.sm); s.G = [np.array([(s.sm == k) & (s.par == p) for k in s.S], float).T for p in (0, 1)]; d = abs(s.S[:, None] - s.S[None]); s.T = [(d >= a) & (d <= b) for a, b in TRAMOS]
    def persiste(s, X, act, filas):
        """Producto esperado del efecto real en dos momentos, en desvíos semanales al cuadrado. Las dos mitades no comparten semanas: el azar da cero."""
        A, B = X[filas] @ s.G[0], X[filas] @ s.G[1]; a, b = act[filas] @ s.G[0], act[filas] @ s.G[1]; ok = lambda n: n >= 3; za, zb = np.where(ok(a), A / np.sqrt(np.maximum(a, 1)), 0), np.where(ok(b), B / np.sqrt(np.maximum(b, 1)), 0); ra, rb = np.where(ok(a), np.sqrt(a), 0), np.where(ok(b), np.sqrt(b), 0); P, Q = za.T @ zb, ra.T @ rb; return np.array([P[t].sum() / Q[t].sum() for t in s.T])
def raiz(x): return np.sign(x) * np.sqrt(abs(x))
def main():
    pl = int(sys.argv[1]); g = np.random.default_rng(5 + pl); out = []
    for propio in (False, True):
        d = Datos(pl, propio); n = d.X.shape[1]; sel = {}
        for tipo in ("con razón", "al azar", "todas"):
            for k, (a, b) in GR.items():
                q = np.flatnonzero(d.F.factores.between(a, b) & ((d.F.tipo == tipo) | (tipo == "todas")))
                if len(q) > 4: sel[tipo, k] = q
        act = d.act.astype(float); real = {k: d.persiste(d.X, act, q) for k, q in sel.items()}; sg = {k: [] for k in sel}; pm = {k: [] for k in sel}
        cerca = lambda x: x[..., :3].mean(-1) - x[..., 3:].mean(-1)
        for _ in range(400):
            s = g.choice([-1.0, 1.0], n); XS = d.X * s; o = g.permutation(n); XP, AP = d.X[:, o], act[:, o]
            for k, q in sel.items(): sg[k].append(d.persiste(XS, act, q)); pm[k].append(d.persiste(XP, AP, q))
        for k, q in sel.items():
            s, p, r = np.array(sg[k]), np.array(pm[k]), real[k]; bp = np.median(d.sd[q]); lejos = lambda x: x[..., 0] - (x[..., 3] + x[..., 4]) / 2
            out.append(dict(mide="lo que agregan las condiciones" if propio else "regla entera", tipo=k[0], factores=k[1], reglas=len(q), **{t: raiz(r[i]) * bp for i, t in enumerate(NT)}, **{"p " + t: (s[:, i] >= r[i]).mean() for i, t in enumerate(NT)}, se_apaga=raiz(lejos(r)) * bp, p_se_apaga=(lejos(p) >= lejos(r)).mean(), cerca_menos_lejos=raiz(cerca(r)) * bp, p_cerca=(cerca(p) >= cerca(r)).mean()))
        for tipo in ("con razón", "todas"):
            if (tipo, "4 y 5 factores") in sel and (tipo, "1 y 2 factores") in sel:
                x, y = (tipo, "4 y 5 factores"), (tipo, "1 y 2 factores"); dif = lejos(real[x]) - lejos(real[y]); nu = lejos(np.array(pm[x])) - lejos(np.array(pm[y])); print("plazo", pl, "propio" if propio else "entera", tipo, "se apaga más con más factores: dif", round(dif, 4), "p", (nu >= dif).mean())
        if not propio:                                               # ¿lo habríamos visto? reglas inventadas sobre semanas con signo al azar
            q = sel["todas", "4 y 5 factores"]; nul0 = np.quantile(np.array(sg["todas", "4 y 5 factores"])[:, 0], .95); nulp = np.quantile(lejos(np.array(pm["todas", "4 y 5 factores"])), .95); X, ac = d.X[q], act[q]; f = np.arange(len(q)); t = np.arange(n)
            for nom, vida, ef in (("nulas", 0, 0), ("estables, 1 de 3 reglas", 999, .15), ("viven 6 meses", 26, .3), ("viven 1 año", 52, .3), ("viven 1 año, la mitad de fuertes", 52, .15), ("viven 2 años", 104, .15)):
                r = []
                for _ in range(60):
                    Y = X * g.choice([-1.0, 1.0], n); ini = g.integers(0, max(min(vida, n), 1), len(q))[:, None]; ciclo = (t + ini) // max(vida, 1) % 3 == 0 if 0 < vida < 999 else np.broadcast_to((g.random(len(q)) < 1 / 3)[:, None], X.shape) & (vida > 0); r.append(d.persiste(Y + ef * ciclo * ac, ac, f))
                r = np.array(r); print(f"control {nom:36s} efecto {ef:.2f} | mismo semestre {raiz(r[:, 0].mean()):+.3f} siguiente {raiz(r[:, 1].mean()):+.3f} >4 años {raiz(r[:, 4].mean()):+.3f} | detecta existe {(r[:, 0] > nul0).mean():.2f} se apaga {(lejos(r) > nulp).mean():.2f}")
        if not propio: usar(d, g, pl)
    D = pd.DataFrame(out); D.to_csv(AQUI / f"PERSISTENCIA_{pl}.csv", index=False, float_format="%.3f"); pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30); print(D.round(2).to_string())
def usar(d, g, pl):
    """Cada mes: el mejor 10 % de las reglas de cada tamaño según la memoria; qué ganan después (pb por semana activa, contra las demás acciones)."""
    M = np.unique(d.mes); M = M[M >= 2008 * 12]; ven = ((0, 2), (3, 5), (6, 11), (12, 23)); R = []; act = d.act.astype(float); n = d.X.shape[1]; signos = [np.ones(n)] + [g.choice([-1.0, 1.0], n) for _ in range(60)]; res = {}
    grupos = {k: np.flatnonzero(d.F.factores.between(a, b)) for k, (a, b) in GR.items()}
    for mem in (6, 12, 24, 48, 400):
        A = np.array([(d.mes >= m - mem) & (d.mes < m) for m in M], float); A[:, :-1] *= 1 - (np.diff(d.mes)[None] != 0) * (A[:, 1:] == 0); cu = act @ A.T
        fut = [np.array([(d.mes >= m + a) & (d.mes <= m + b) for m in M], float) for a, b in ven]; cf = [act @ f.T for f in fut]
        for i, s in enumerate(signos):
            t = np.where(cu >= min(max(6, mem / 2), 24), (d.X * s) @ A.T / np.sqrt(np.maximum(cu, 1)), -np.inf); B = d.bp * s; sf = [B @ f.T for f in fut]
            for k, q in grupos.items():
                tt = t[q]; vale = np.isfinite(tt).sum(0) >= 10; co = np.nanquantile(np.where(np.isfinite(tt), tt, np.nan)[:, vale], .9, axis=0); e = np.zeros(tt.shape, bool); e[:, vale] = (tt[:, vale] >= co) & (tt[:, vale] > 0)
                for v in range(4): res[mem, k, v, i] = (sf[v][q] * e).sum() / max((cf[v][q] * e).sum(), 1)
        for k in grupos: R.append(dict(memoria=mem, factores=k, **{f"meses {a + 1}-{b + 1}": res[mem, k, v, 0] for v, (a, b) in enumerate(ven)}, **{f"p {a + 1}-{b + 1}": np.mean([res[mem, k, v, i] >= res[mem, k, v, 0] for i in range(1, 61)]) for v, (a, b) in enumerate(ven)}))
    R = pd.DataFrame(R); R.to_csv(AQUI / f"USO_{pl}.csv", index=False, float_format="%.3f"); print(R.round(2).to_string())
if __name__ == "__main__": main()
