"""Segunda ronda: las pistas de la primera (VIX, cuántos índices avisan, salida común, versión plana al cierre), con costo por hora, placebo de fechas y elección en una mitad y examen en la otra.
Sólo DESC. Uso: segunda.py <carpeta de trabajo>. K68: excluye — no se opera si dentro del tope cae un cambio de contrato."""
from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd

import medir as A
from analizar import US4, res, sem, t_sem

F, S = A.F, A.S


def base(sym):
    """Todo lo que hace falta de un mercado, en columnas por sesión."""
    m = A.Mdo(sym); M = m.M; m.x_hoy = S.ibs_al(M, 955); c = S.MICRO.get(sym, sym); m.ch = float(F.costo_puntos(c, "base", *(() if sym == "EMD" else (-355, 955)))); ult = M.ultimo(956); m.f2 = np.where(np.isfinite(m.sal), m.sal, ult); f1 = M.primera(M.O, 1015, 3); m.f1 = np.where(np.isfinite(f1), f1, m.f2)      # medio feriado: último precio antes de las 15:55
    m.M = SimpleNamespace(**dict(ses=M.ses, sym=sym, empalme=M.empalme, bloque=M.bloque)); return m


def operar(m, act, regla, thr, tope, plano=None, d=None):
    if d is None: d, s = m.elegir(act, thr, tope).T
    else: s = m.salidas(thr, tope)[d]
    u = m.u[regla][d]; g = (m.sal[s] - m.ent[d + 1]) / u; k = m.ch / u
    if plano:      # cierra 15:55 (o 16:55) y vuelve a comprar 18:05 mientras no haya salido
        fin = {"15:55": m.f2, "16:55": m.f1}[plano]; g = np.zeros(len(d)); k = np.zeros(len(d))
        for j in range(1, tope + 1):
            i = d + j; v = i <= s; i = np.minimum(i, m.n - 1); p = np.where(i == s, m.sal[i], fin[i]); r = (p - m.ent[i]) / u; r = np.where(v & np.isfinite(r), r, 0); g += r; k += np.where(v, m.ch / u, 0)
    return pd.DataFrame(dict(mercado=m.M.sym, senal=m.M.ses[d], fecha=m.M.ses[d + 1], bruto=g, costo=k, R=g - k, dias=s - d))[np.isfinite(g - k)]


def fila(n, x, **k):
    r = res(x); a = x.groupby("fecha").R.mean(); return dict(variante=n, ops=r["ops"], por_mes=round(r["ops"] / MESES, 1), dias=r["dias"], bruto=r["bruto"], neto=r["neto"], por_op=x.R.mean(), t=r["t"], pares=r["pares"], impares=r["impares"], h2012=r["hasta2012"], a13_19=r["a2013_19"], d2020=r["desde2020"], sin10=r["sin10"], peor_dia=a.min(), total=a.sum(), dias_dentro=x.dias.mean(), **k)


def main():
    global MESES
    with ProcessPoolExecutor(3) as ex: X = dict(zip(A.IDX, ex.map(base, A.IDX)))
    ses = np.unique(np.concatenate([m.M.ses[m.desc] for m in X.values()])); MESES = len(np.unique(ses // 100)); print("meses DESC", MESES)
    # cuántos de los cuatro índices avisan el mismo día (con lo que se sabe a las 15:55)
    cuenta = {}
    for r in ("IBS", "NOCHE"):
        c = pd.concat([pd.Series(A.senal(m, r) if r == "NOCHE" else (m.x_hoy < .3), index=m.M.ses).astype(float).where(np.isfinite(m.x_hoy)) for s, m in X.items() if s in US4], axis=1); cuenta[r] = c.mean(axis=1)
    def corre(r, thr=None, tope=5, vix=0, prop=1, plano=None, merc=US4, act=None, **g):
        o = []
        for s in merc:
            m = X[s]; a = (act(m, r) if act else A.senal(m, r, **g)); a = a & (np.nan_to_num(m.vol["vix"], nan=-1) >= vix) & (cuenta[r].reindex(m.M.ses).to_numpy() >= prop - 1e-9 if prop < 1 else True); o.append(operar(m, a, r, thr or A.BASE[r]["thr"], tope, plano))
        return pd.concat(o, ignore_index=True)
    T = []; guard = {}
    def ag(n, *a, **k): x = corre(*a, **k); T.append(fila(n, x, emd=corre(*a, merc=("EMD",), **k).R.mean())); guard[n] = x
    for r in ("IBS", "NOCHE"): ag(f"{r} base", r)
    for h in (.5, .6, .7, .8): ag(f"IBS salida {h}", "IBS", h)
    for v in (.95, 1.0, 1.05, 1.1, 1.15): ag(f"NOCHE vix>={v}", "NOCHE", vix=v)
    for r, l in (("IBS", (.5, .75, .99)), ("NOCHE", (.5, .75, .99))):
        for p in l: ag(f"{r} avisan {p}", r, prop=p)
    solo = lambda x: x[np.nan_to_num(cuenta["NOCHE"].reindex(x.senal).to_numpy()) < .5]; T.append(fila("NOCHE avisa menos de la mitad", solo(guard["NOCHE base"]), emd=np.nan)); ag("NOCHE avisan .5 y vix>=1", "NOCHE", vix=1.0, prop=.5); ag("NOCHE avisan .5 y vix>=.95", "NOCHE", vix=.95, prop=.5)
    for a in (.2, .25, .3, .35, .4, .5):
        for b in (.2, .3, .4): ag(f"NOCHE avisan .5 noche>{a} dia>{b}", "NOCHE", prop=.5, noche=a, dia=b)
    for t in (2, 3, 5, 8):
        for h in (.6, .7, .8): ag(f"NOCHE avisan .5 sal {h} tope {t}", "NOCHE", h, t, prop=.5)
    ag("NOCHE vix>=1 y avisan .75", "NOCHE", vix=1.0, prop=.75); ag("IBS salida .7 avisan .75", "IBS", .7, prop=.75)
    for r, h in (("IBS", .5), ("IBS", .7), ("NOCHE", .7)):
        for t in (1, 2, 3, 5):
            for pl in (None, "15:55", "16:55"): ag(f"{r} sal {h} tope {t} plano {pl or 'no'}", r, h, t, plano=pl)
    for pl in ("15:55", "16:55"): ag(f"NOCHE vix>=1 plano {pl}", "NOCHE", vix=1.0, plano=pl)
    # las dos juntas como un módulo: caída con miedo o caída que deshizo la noche
    union = lambda m, r: A.senal(m, "IBS") | (A.senal(m, "NOCHE") & (np.nan_to_num(m.vol["vix"], nan=-1) >= 1.0)); inter = lambda m, r: A.senal(m, "IBS") & A.senal(m, "NOCHE")
    un = lambda m, r: A.senal(m, "IBS") | A.senal(m, "NOCHE")
    for n, a in (("LAS DOS (o)", un), ("LAS DOS, noche con vix>=1", union), ("LAS DOS a la vez", inter), ("IBS sin noche arriba", lambda m, r: A.senal(m, "IBS") & ~A.senal(m, "NOCHE"))):
        for pl in (None, "15:55"): ag(f"{n} plano {pl or 'no'}", "NOCHE", .7, act=a, plano=pl)
    T = pd.DataFrame(T); pd.set_option("display.width", 260, "display.max_rows", 200, "display.max_columns", 30); print(T.round(3).to_string(index=False)); T.round(4).to_csv(Path(A.__file__).parent / "SEGUNDA.csv", index=False, lineterminator="\n")
    # placebo: la misma cantidad de días de caída parecida, sin el ingrediente
    pl = {"IBS bajo sin miedo (vix<1)": corre("IBS", act=lambda m, r: (m.x_hoy < .3) & (m.vol["vix"] < 1)), "IBS bajo sin miedo, salida .7": corre("IBS", .7, act=lambda m, r: (m.x_hoy < .3) & (m.vol["vix"] < 1)), "misma caida, noche no subió": corre("NOCHE", act=lambda m, r: (m.dia < -.3) & (m.noche <= 0)), "misma caida, noche no subió, vix>=1": corre("NOCHE", act=lambda m, r: (m.dia < -.3) & (m.noche <= 0) & (m.vol["vix"] >= 1)), "noche arriba y dia abajo, vix<1": corre("NOCHE", act=lambda m, r: A.senal(m, r) & (m.vol["vix"] < 1)), "vix>=1 cualquier dia": corre("NOCHE", act=lambda m, r: m.vol["vix"] >= 1), "vix>=1.1 cualquier dia": corre("NOCHE", act=lambda m, r: m.vol["vix"] >= 1.1)}
    P = pd.DataFrame([fila(n, x) for n, x in pl.items()]); print("PLACEBOS"); print(P.round(3).to_string(index=False)); P.round(4).to_csv(Path(A.__file__).parent / "PLACEBOS.csv", index=False, lineterminator="\n")
    # elegir en una mitad y examinar en la otra
    dia = lambda x: x.groupby("fecha").R.mean(); print("ELEGIR EN UNA MITAD (por t) Y EXAMINAR EN LA OTRA")
    for r, G in (("IBS", [dict(ibs=i, veces=v, thr=h) for i in (.2, .3, .4) for v in (1.05, 1.1, 1.15, 1.2) for h in (.5, .6, .7, .8)]), ("NOCHE", [dict(noche=a, dia=b, thr=h, vix=v) for a in (.2, .3, .4, .5) for b in (.2, .3, .4) for h in (.6, .7, .8) for v in (0, .95, 1.0, 1.05, 1.1)])):
        R = [dia(corre(r, **g)) for g in G]; b = dia(corre(r)); A2 = {"pares": lambda f: f // 10000 % 2 == 0, "impares": lambda f: f // 10000 % 2 == 1, "hasta 2016": lambda f: f < 20170000, "2017 en adelante": lambda f: f >= 20170000}
        for e, x in (("pares", "impares"), ("impares", "pares"), ("hasta 2016", "2017 en adelante"), ("2017 en adelante", "hasta 2016")):
            q = lambda s, k: s[A2[k](s.index.to_numpy())]; t = [t_sem(q(s, e)) for s in R]; top = np.argsort(t)[-5:][::-1]; print(r, f"{e} -> {x}: elegida", G[top[0]], f"dentro {q(R[top[0]], e).mean():+.3f}; afuera {q(R[top[0]], x).mean():+.3f} (t {t_sem(q(R[top[0]], x)):.1f}, días {len(q(R[top[0]], x))}); 5 mejores afuera {np.mean([q(R[i], x).mean() for i in top]):+.3f}; base afuera {q(b, x).mean():+.3f}")
    # VIX corrido: el mismo filtro de VIX con las fechas movidas entre 20 y 400 sesiones
    rng = np.random.default_rng(7); D0 = dia(guard["NOCHE base"]); m = X["ES"]; v = pd.Series(m.vol["vix"], index=m.M.ses); senal = pd.Series(np.r_[v.index[1:], 0], index=v.index); vv = pd.Series(v.to_numpy(), index=senal.to_numpy())
    pos = pd.Series(np.arange(len(vv)), index=vv.index).reindex(D0.index).dropna().astype(int); y = D0.reindex(pos.index).to_numpy(); ok = lambda s: np.nan_to_num(vv.to_numpy()[(pos.to_numpy() + s) % len(vv)], nan=0) >= 1
    real = y[ok(0)].mean() - y[~ok(0)].mean(); nul = np.array([(lambda z: y[z].mean() - y[~z].mean())(ok(s)) for s in rng.integers(20, len(vv) - 20, 4000)]); print(f"NOCHE: con VIX>=media menos sin: {real:+.3f}; fechas corridas p = {(nul >= real).mean():.4f}")
    m7 = [X[s] for s in US4]; a = pd.concat([pd.merge(operar(m, None, "IBS", .5, 5, d=(d := m.elegir(A.senal(m, "IBS"), .5, 5)[:, 0])), operar(m, None, "IBS", .7, 5, d=d), on=["mercado", "senal", "fecha"]) for m in m7]); z = (a.R_y - a.R_x).groupby(a.fecha).mean(); print(f"IBS mismas operaciones, salir en 0,7 menos salir en 0,5: {z.mean():+.3f}, t {t_sem(z):.2f}")
    # correlación entre las dos y años
    a, b = dia(guard["IBS salida 0.7"]), dia(guard["NOCHE vix>=1.0"]); M2 = pd.concat([z.groupby(z.index // 100).sum() for z in (a, b)], axis=1, keys=["IBS", "NOCHE"]).reindex(np.unique(ses // 100)).fillna(0); print("correlación mensual", M2.corr().iloc[0, 1].round(2), "| días en común", len(set(a.index) & set(b.index)), "de", len(a), "y", len(b)); print(M2.groupby(M2.index // 100).sum().round(2).T.to_string())
    for n in ("IBS base", "IBS salida 0.7", "NOCHE base", "NOCHE vix>=1.0"): z = dia(guard[n]); c = z.cumsum(); print(n, "caída máxima", round((c.cummax().clip(lower=0) - c).max(), 2), "peores", z.nsmallest(4).round(2).to_dict())
    pd.to_pickle(guard, Path(sys.argv[1]) / "seg.pkl")


if __name__ == "__main__": main()
