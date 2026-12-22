"""Auditoría de la pista A: el yen (y los bonos) devuelven tras un choque de la bolsa. Corrección por búsqueda, control por el retorno propio, concentración, años, día 2 y confirmación."""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); from paso2_grilla import *
Z["RIESGO"] = Z[["SPY", "HYGIEF", "CICLICO", "EEMSPY"]].mean(axis=1); Z["RIESGO"] /= Z.RIESGO.std()
ZZ = {c: np.nan_to_num(MA.a_sesion(Z[c], SES)) for c in Z}; pd.set_option("display.width", 220)
CL = {"IDX": IDX, "BONOS": ["ZN", "ZB"], "ORO": ["GC"], "CRUDO": ["CL"], "EURO": ["6E"], "YEN": ["6J"], "COBRE": ["HG"]}; U = (1.0, 1.25, 1.5, 1.75, 2.0); w0 = ("NOCHE_DIA", 1.5)
def fam(k=0):
    """Sharpe medio en los 5 umbrales, por clase x choque x signo; k corre el calendario del choque."""
    o = {}
    for g, S in CL.items():
        for c, x in ZZ.items():
            x = np.roll(x, k); M = np.zeros((2, len(MES)));  sh = {1: [], -1: []}
            for u in U:
                s = np.where(abs(x) >= u, np.sign(x), 0.0)
                for q in (1, -1): sh[q].append(sharpe(np.bincount(gm, dia(q * s, *w0, S)[0], len(MES))))
            for q in (1, -1): o[(g, c, q)] = np.nanmean(sh[q])
    return pd.Series(o)
ob = fam(); print("familias:", len(ob)); print(ob.sort_values(ascending=False).head(12).round(2).to_string())
mx = [fam(int(k)).max() for k in rng.integers(40, len(SES) - 40, 150)]; pb = {str(k): round((1 + sum(m >= v for m in mx)) / 151, 3) for k, v in ob.sort_values(ascending=False).head(6).items()}; print("p corregida por el máximo de todas las familias:", pb, "p95 del máximo", round(np.quantile(mx, .95), 2))
lr, lb, cr, cb = res(*w0, ["6J"]); lr0, lb0, _, _ = res("NOCHE_DIA", 0.0, ["6J"]); ci = pd.read_parquet(AQ / "cache/cierres_6J.parquet").set_index("fecha"); r1 = np.log(ci.c).diff().where(ci.contigua & ~ci.empalme); sd = r1.rolling(60, min_periods=30).std().shift(1); own = (r1 / sd).shift(1).where(ci.contigua).reindex(SES).to_numpy()
y = lb0[:, 0]
for c in ("SPY", "CICLICO", "RIESGO"):
    x = ZZ[c]; k = np.isfinite(y) & np.isfinite(own) & (x != 0); xs, os_ = np.clip(x, -4, 4), np.clip(np.nan_to_num(own), -4, 4)
    def ols(X, yy): b, *_ = np.linalg.lstsq(X, yy, rcond=None); e = yy - X @ b; V = np.linalg.inv(X.T @ X); H = V @ (X.T * e**2 @ X) @ V; return (b / np.sqrt(np.diag(H))).round(2), b.round(4)
    one = np.ones(k.sum()); print(c, "corr con el propio", round(np.corrcoef(xs[k], os_[k])[0, 1], 2), "t sólo choque", ols(np.c_[one, xs[k]], y[k])[0][1], "| t choque y propio juntos", ols(np.c_[one, xs[k], os_[k]], y[k])[0][1:], "| extremos", ols(np.c_[one, np.where(abs(xs[k]) >= 1.5, np.sign(xs[k]), 0), np.where(abs(os_[k]) >= 1.5, np.sign(os_[k]), 0)], y[k])[0][1:])
F = []
def add(n, s, w=w0, S=["6J"]):
    r = medir(n, s, *w, S)
    if r: F.append(r)
for c in ("SPY", "RIESGO"):
    x = ZZ[c]
    for u in (1.0, 1.5, 2.0):
        s = np.where(abs(x) >= u, np.sign(x), 0.0); oo = np.nan_to_num(own); m2 = np.r_[0, s[:-1]] * (s == 0); m2[~np.isfinite(own)] = 0
        for w in (w0, ("NOCHE_DIA", 0.0), ("DIA", 1.5)):
            add(f"todo|{c}{u}", s, w); add(f"yen_fue_refugio|{c}{u}", s * (s * oo < 0), w); add(f"yen_no_reacciono|{c}{u}", s * (s * oo >= 0), w); add(f"yen_exagero>1|{c}{u}", s * (s * oo < -1), w); add(f"dia2|{c}{u}", m2, w); add(f"dias1y2|{c}{u}", s + m2, w)
        add(f"MANANA|{c}{u}", s, ("MANANA", 0.0)); add(f"TARDE|{c}{u}", s, ("TARDE", 0.0))
        w = ("NOCHE_DIA", 1.5); d6, _, a = dia(s, *w, ["6J"]); db = dia(s, *w, ["ZN", "ZB"])[0]; add(f"REFUGIO|{c}{u}", s, w, ["6J", "ZN", "ZB"])
for u in (0.75, 1.0, 1.5, 2.0): s = np.where(abs(np.nan_to_num(own)) >= u, -np.sign(np.nan_to_num(own)), 0); add(f"CONTROL_reversion_propia|{u}", s); add(f"CONTROL_reversion_propia_sin_choque|{u}", s * (abs(ZZ["SPY"]) < 1))
G = pd.DataFrame(F); G["q"] = bh_fdr(G.p.tolist(), .1)[1]; G.to_csv(AQ / "refugio.csv", index=False); print(G.drop(columns=["plac_med"]).to_string())
for c, u in (("SPY", 1.0), ("SPY", 1.5), ("SPY", 2.0), ("RIESGO", 1.0)):
    s = np.where(abs(ZZ[c]) >= u, np.sign(ZZ[c]), 0.0); x, b, a = dia(s, *w0, ["6J"]); d = x[a.any(1)]; an = pd.Series(d).groupby(SES[a.any(1)] // 10000).agg(["size", "sum"]).round(2)
    print(c, u, "n", len(d), "media", d.mean().round(3), "mediana", np.median(d).round(3), "acierto", (d > 0).mean().round(2), "sin 5 mejores", np.sort(d)[:-5].mean().round(3), "peor", d.min().round(2), "años+", (an["sum"] > 0).sum(), "/", len(an), dict(an["sum"]))
