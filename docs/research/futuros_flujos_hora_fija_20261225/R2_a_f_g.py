"""A (noche tras cierre vendedor extremo), F (oro y plata, noche contra día) y G (misma media hora). Uso: R2_a_f_g.py A|F|G (años impares)."""
import warnings; warnings.filterwarnings("ignore")
from R2_base import *


@functools.lru_cache(None)
def cierre(s):
    """Por sesión: volumen con signo 15:00-16:15 sobre su volumen medio, su puesto (0-1) entre las 250 sesiones previas, día 09:30-16:00 en ATR."""
    f = N3 / f"cierre_{s}.npz"
    if not f.exists():
        M = completo(s); a, b = 900 - M0, 975 - M0; O, C, V = (np.nan_to_num(M[k][:, a:b].astype("f8")) for k in "OCV"); sv = (np.sign(C - O) * V).sum(1); tot = V.sum(1); np.savez(f, sv=sv, tot=tot)
    z = np.load(f); sv, tot = z["sv"], pd.Series(z["tot"]).rolling(20, min_periods=10).mean().shift(1).to_numpy(); x = pd.Series(sv / tot)
    p = panel(s); puesto = x.rolling(250, min_periods=60).rank(pct=True).to_numpy(); return x.to_numpy(), puesto, (p.px(960) - p.px(570)) / p.u


@functools.lru_cache(None)
def vix():
    v = pd.read_parquet("/home/user/EdgeLab/data/m1nt8/cboe_volatility_daily.parquet"); return v


def noche(s, cond, ent, sal, atraso=0):
    """La condición es de la sesión anterior (cerrada 16:15 o 16:00); se opera la noche siguiente. Exige sesión contigua (p.mala la descarta)."""
    p = panel(s); x, r, dia = cierre(s); c = {"vol 20%": r <= .2, "vol 10%": r <= .1, "dia<-.5": dia < -.5, "vol 20% y dia<-.5": (r <= .2) & (dia < -.5), "vol 20% y VIX>20": (r <= .2) & (vixprev(p) > 20), "todas": np.isfinite(r), "compra 20%": r >= .8}[cond]
    return op(p, ent, sal, np.r_[0, np.where(c, 1, 0)[:-1]], atraso)


def vixprev(p):
    v = vix(); col = [c for c in v.columns if str(c).upper().startswith("VIX")]; f = pd.to_datetime(v["date"] if "date" in v else v.index)
    s = pd.Series(v[col[0]].to_numpy("f8"), pd.DatetimeIndex(f).tz_localize(None).normalize()).sort_index(); s = s[~s.index.duplicated()]
    return s.shift(1).reindex(p.q, method="ffill", limit=5).to_numpy()          # cierre del VIX de la víspera


IND = "ES NQ YM RTY".split(); VENT = {"18:05-09:25": (-355, 565), "18:05-03:30": (-355, 210), "00:00-09:25": (0, 565), "01:00-03:30": (60, 210)}


def fam_a():
    T = []
    for c in ("vol 20%", "vol 10%", "dia<-.5", "vol 20% y dia<-.5", "vol 20% y VIX>20", "todas", "compra 20%"):
        for v, (a, b) in VENT.items():
            d = pd.concat([noche(s, c, a, b) for s in IND]); d = d[IMPAR(d.ses)]; r = med(d, f"{c} {v}"); r["mes"] = round(len(d) / 60, 1); r["desde2017"] = round((d.g)[d.ses > 20170000].mean(), 4); T.append(r)
    return T


def fam_f():
    T = []
    for s in ("GC", "SI"):
        p = panel(s); cie = pd.Series(np.where(p.mala, 0, np.nan_to_num((p.px(1000, 10) - np.r_[np.nan, p.px(1000, 10)[:-1]]) / p.u))); t20 = np.sign(cie.rolling(20, min_periods=15).sum().shift(1)).to_numpy()
        for l, a, b in ((1, -355, 120), (1, -240, 180), (1, -355, 500), (-1, 180, 500), (-1, 500, 810), (-1, 600, 810)):
            for f, k in (("siempre", np.ones(p.n)), ("sube 20d", t20 > 0), ("baja 20d", t20 < 0)):
                d = op(p, a, b, l * np.where(k, 1, 0)); d = d[IMPAR(d.ses)]; r = med(d, f"{s} {'compra' if l > 0 else 'vende'} {a}->{b} {f}"); r["mes"] = round(len(d) / 60, 1); T.append(r)
    return T


def fam_g(corr=0, impar=True):
    """Señal = media del mismo tramo en k sesiones previas. corr = tramos de corrimiento de la señal (placebo)."""
    T = []; B = {"media hora": [(a, a + 30) for a in list(range(-360, 960, 30))], "bloque": [(-355, 120), (120, 480), (480, 720), (720, 1010)]}
    for nb, bs in B.items():
        G = {s: pd.DataFrame(np.c_[tuple(np.where(panel(s).mala, np.nan, panel(s).mv(a, b)) for a, b in bs)], index=panel(s).ses) for s in F14}; C = pd.DataFrame({s: pd.Series(panel(s).c, panel(s).ses) for s in F14})
        for k in (1, 5, 20, 60):
            sen = {s: g.rolling(k, min_periods=max(1, k // 2)).mean().shift(1) for s, g in G.items()}; top, sig = [], []
            for j in range(len(bs)):
                jj = (j + corr) % len(bs); S = pd.DataFrame({s: sen[s][jj] for s in F14}); R = pd.DataFrame({s: G[s][j] for s in F14}); S = S.where(R.notna()); n = S.notna().sum(1); o = S.rank(axis=1)
                L = (o.gt(n - 3, axis=0)).astype(int) - (o <= 3).astype(int); L = L.where(S.notna()).where(n >= 8)
                for lst, W in ((top, L), (sig, np.sign(S))):
                    x = (W * R).where(W != 0).stack(); lst.append(pd.DataFrame(dict(ses=x.index.get_level_values(0), g=x.to_numpy(), c=C.reindex(R.index).where(W.notna() & (W != 0) & R.notna()).stack().to_numpy()[:len(x)] if False else C.stack().reindex(x.index).to_numpy())))
            for nm, l in (("3 y 3", top), ("signo", sig)):
                d = pd.concat(l); d = d[IMPAR(d.ses) == impar]; T.append(med(d, f"{nb} {k}s {nm}"))
    return T


if __name__ == "__main__":
    q = sys.argv[1]; T = dict(A=fam_a, F=fam_f, G=fam_g)[q](); ver(T); pd.DataFrame(T).to_csv(f"R2_{q}_impares.csv", index=False)
    if q == "G": print("placebo: señal de otro tramo"); ver(fam_g(1))
