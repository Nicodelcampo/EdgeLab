"""Tanda 1: mecanismos entre mercados y de volumen en futuros. Reglas escritas antes de medir."""
import sys, json
from base import *
W = sys.argv[1]; P = {s: Panel(W, s) for s in FUT + ["ES"]}; MS = meses_de([P[s] for s in FUT]); rng = np.random.default_rng(7); FILAS = []
def otro(z, x): return pd.Series(x[1], x[0].f).reindex(z.f).to_numpy()
def sg(x, u): return np.where(np.abs(x) > u, np.sign(x), 0.0)
def corre(idea, var, mk, fn):
    L, PL = [], []
    for s in mk:
        r = fn(P[s])
        if r is None: continue
        L.append(P[s].mide(*r)); PL.append(placebo(P[s], *r, rng))
    d = pd.concat(L); q = resumen(d, MS)
    if "bruto" in q:
        pl = np.array([np.concatenate([a[i] for a in PL]).mean() for i in range(100)]); q["p_plac"] = round((1 + (pl >= d.g.mean()).sum()) / 101, 3)
        q["por_mk"] = {a: round(b, 3) for a, b in d.groupby("s").R.mean().items()}
    FILAS.append(dict(idea=idea, var=var, **q)); print(idea, var, {a: b for a, b in q.items()}, flush=True)
def dos(idea, var, mk, fn):                                             # mide a favor; el lado contrario se lee del bruto (cuenta como otra variante)
    corre(idea, var + " a favor", mk, fn); corre(idea, var + " en contra", mk, lambda z: (lambda r: None if r is None else (-r[0], r[1], r[2]))(fn(z)))
# 1. Repreciación de tasas y dólar coherente: bono, euro y oro van juntos; siguen los más lentos
def coh(z, T, u, x):
    q = [otro(z, (P[a], P[a].zs(P[a].mv("08:20", T)))) for a in ("ZN", "6E", "GC")]; Z = np.array(q); m = Z.mean(0)
    return np.where((np.abs(np.sign(Z).sum(0)) == 3) & (np.abs(m) > u), np.sign(m), 0.0), T, x
for T in ("09:00", "10:30"):
    for u in (.5, 1.): dos("1 tasas-dólar-oro coherentes", f"{T} u{u}", ["GC", "SI", "6E", "6B"], lambda z: coh(z, T, u, "14:30"))
# 2. Residuo propio frente a los mercados que lo explican (beta móvil de 120 sesiones previas)
EXPL = {"GC": ["ZN", "6E"], "SI": ["GC"], "HG": ["ES", "6E"], "CL": ["ES", "6E"], "6B": ["6E"], "6E": ["ZN", "6B"]}
def resid(z, a, T):
    y = z.mv(a, T); X = np.column_stack([otro(z, (P[q], P[q].mv(a, T))) for q in EXPL[z.s]]); r = np.full(len(y), np.nan); ok = np.isfinite(y) & np.isfinite(X).all(1); ix = np.where(ok)[0]
    for j in range(120, len(ix)):
        w = ix[j - 120:j]; b = np.linalg.lstsq(X[w], y[w], rcond=None)[0]; r[ix[j]] = y[ix[j]] - X[ix[j]] @ b
    return z.zs(r)
for a, T in (("18:00", "09:00"), ("08:00", "10:30")):
    R = {s: resid(P[s], a, T) for s in EXPL}
    for u in (1., 2.): dos("2 residuo contra su explicación", f"{a}-{T} u{u}", list(EXPL), lambda z: (sg(R[z.s], u), T, "14:30"))
# 3. Movimiento con mucho o poco volumen (futuros: volumen real)
def volu(z, T, alto, x):
    m = z.zs(z.mv("08:00", T)); v = z.vol("08:00", T); rel = v / pd.Series(v).rolling(20, min_periods=10).median().shift(1).to_numpy()
    return np.where(rel > 1.4 if alto else rel < .8, sg(m, .8), 0.0), T, x
for T in ("10:30", "12:00"):
    for al in (True, False): dos("3 volumen del movimiento", f"{T} {'mucho' if al else 'poco'}", FUT, lambda z: volu(z, T, al, "15:55"))
# 4. Salto del domingo en energía, cobre y plata
def gap(z, u, e, x): return np.where(z.cont & (z.dow == 0), sg((z.o[:, 0] - z.prev(z.ccrudo)) / z.atr, u), 0.0), e, x
for u in (.15, .4):
    for e in ("18:30", "09:00"): dos("4 salto del domingo", f"u{u} {e}", ["CL", "NG", "HG", "SI"], lambda z: gap(z, u, e, "14:25"))
# 5. Gas: pronóstico nocturno (modelos 00z) y llegada de la mesa de EE. UU.
for inv in (True, False):
    for u in (.8, 1.5): dos("5 gas: noche de pronósticos", f"{'nov-mar' if inv else 'todo el año'} u{u}", ["NG"], lambda z: (np.where(z.fd.month.isin([11, 12, 1, 2, 3]) if inv else True, sg(z.zs(z.mv("18:00", "08:00")), u), 0.0), "08:00", "14:25"))
# 6. Golpe de riesgo en la apertura de acciones: seguidores
for T in ("10:00", "11:00"):
    for u in (1., 2.): dos("6 la bolsa golpea en la apertura", f"{T} u{u}", ["CL", "HG", "SI", "6B", "6E"], lambda z: (sg(otro(z, (P["ES"], P["ES"].zs(P["ES"].mv("09:30", T)))), u), T, "14:30"))
# 7. Movimiento posterior a la liquidación de ayer (cuentas marcadas a esa hora, coberturas que esperan)
LQ = {"CL": "14:30", "NG": "14:30", "GC": "13:30", "SI": "13:25", "HG": "13:00"}
for e in ("18:30", "09:00"):
    for u in (.8, 1.5): dos("7 tras la liquidación de ayer", f"{e} u{u}", list(LQ), lambda z: (sg(z.prev(z.zs((z.px("16:55") - z.px(LQ[z.s])) / z.atr)), u), e, "12:55"))
# 8. Día ya grande y en el extremo: cobertura de gamma y stops hacia el final
def grande(z, T, u, x):
    H = np.nanmax(z.h[:, :k(T)], 1); L = np.nanmin(z.l[:, :k(T)], 1); q = (z.px(T) - L) / np.maximum(H - L, 1e-9); return np.where((H - L) / z.atr > u, np.where(q > .85, 1., np.where(q < .15, -1., 0.)), 0.), T, x
for T in ("10:30", "12:00"):
    for u in (.9, 1.4): dos("8 día grande en el extremo", f"{T} u{u}", FUT, lambda z: grande(z, T, u, "15:55"))
json.dump(FILAS, open(Path(__file__).parent / "TANDA1.json", "w"), ensure_ascii=False, indent=0); print(len(FILAS))
