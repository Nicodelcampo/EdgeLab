"""Idea 7 a fondo: gas. Origen horario de la información, empalme cercano, estación, y nulo que repite la selección sobre toda la malla."""
import sys
from base import *
from fondo7 import P, MS, LQ, sen, fila, sg
z = P["NG"]; b = sen(z, "14:30", "16:55", .8); mes = z.fd.month.to_numpy(); E, X = "18:30", "14:25"
print("== gas c: hora en que nace la señal (ayer), 18:30-14:25")
for a, c in (("08:00", "10:00"), ("10:00", "12:00"), ("12:00", "13:30"), ("13:30", "14:30"), ("14:30", "15:00"), ("15:00", "15:30"), ("15:30", "16:55"), ("08:00", "14:30"), ("12:00", "16:55"), ("13:30", "16:55"), ("18:00", "14:30"), ("18:00", "16:55")): fila(f"{a}-{c}", [z.mide(sen(z, a, c, .8), E, X)])
dia = np.sign(z.prev(z.mv("18:00", "14:30"))); fila("mismo lado que el día", [z.mide(np.where(b == dia, b, 0), E, X)]); fila("lado contrario al día", [z.mide(np.where(b == -dia, b, 0), E, X)])
v = z.prev(z.vol("14:30", "16:55") / pd.Series(z.vol("14:30", "16:55")).rolling(20, min_periods=10).median().shift(1).to_numpy()); fila("volumen > mediana x1,3", [z.mide(np.where(v > 1.3, b, 0), E, X)]); fila("volumen <= x1,3", [z.mide(np.where(v <= 1.3, b, 0), E, X)])
em = z.emp.copy(); cerca = np.convolve(em, np.ones(5), "same") > 0; fila("sin 2 sesiones junto a empalme", [z.mide(np.where(cerca, 0, b), E, X)]); print("empalmes", int(em.sum()), "de", len(em))
d = z.mide(b, E, X); print("percentiles del neto", d.R.quantile([0, .05, .25, .5, .75, .95, 1]).round(2).tolist(), "acierto", round((d.R > 0).mean(), 3)); print("por año", d.groupby(d.f // 10000).R.agg(["size", "sum"]).round(2).T.to_dict())
w = d.copy(); w["R"] = w.R.clip(-2, 2); fila("recortada a ±2", [w])
for esc in ("adverso", "severo"): q = d.copy(); q["R"] = q.g - costos.friccion_rt_puntos("NG", esc) / pd.Series(z.atr, z.f).reindex(q.f).to_numpy(); fila(f"costo {esc}", [q])
print("== nulo de selección: 9 mercados × 5 finales × 3 entradas × 3 salidas × 3 umbrales × 2 lados = 2.430 celdas")
FIN = ("15:00", "15:30", "16:00", "16:30", "16:55"); ENT = ("18:30", "20:00", "08:00"); SAL = ("10:00", "12:55", "14:25"); UM = (.8, 1.2, 1.6); mi = {m: i for i, m in enumerate(MS)}; rng = np.random.default_rng(3)
G = {}
for s, y in P.items():
    m = np.array([mi.get(int(f) // 100, -1) for f in y.f]); r = np.stack([(y.crudo[:, k(x) - 1] - y.o[:, k(e)]) / y.atr for e in ENT for x in SAL], 1); S = np.stack([sen(y, LQ[s] if LQ[s] < c else "14:30", c, u) for c in FIN for u in UM], 1)
    mal = y.emp | ~(y.atr > 0) | (m < 0); r[mal] = np.nan; G[s] = (np.nan_to_num(S), r, y.fr / y.atr, m)
def tmax(corr):
    best = {}
    for s, (S, r, fr, m) in G.items():
        S1 = np.roll(S, corr, 0) if corr else S; mejor = -9
        for i in range(S.shape[1]):
            for l in (1, -1):
                g = l * S1[:, [i]] * r - (np.abs(S1[:, i]) * fr)[:, None]; g = np.where((S1[:, [i]] != 0) & np.isfinite(g), g, 0.); o = m >= 0
                for j in range(9): M = np.bincount(m[o], g[o, j], len(MS)); mejor = max(mejor, M.mean() / M.std() * np.sqrt(len(M)))
        best[s] = mejor
    return best
real = tmax(0); N = [tmax(int(c)) for c in rng.integers(7, 1500, 120)]; mx = np.array([max(n.values()) for n in N]); ng = np.array([n["NG"] for n in N])
print("mejor t neto por mercado", {a: round(c, 2) for a, c in real.items()}); print("NG: p dentro de NG", (1 + (ng >= real["NG"]).sum()) / 121, "| p contra el máximo de los 9 mercados", (1 + (mx >= real["NG"]).sum()) / 121, "| p95 del máximo nulo", round(np.quantile(mx, .95), 2))
