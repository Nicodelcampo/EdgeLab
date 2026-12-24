"""T-2 (anteúltimo hábil) por la mañana de NY en ZN+ZB: vecinos, placebos, épocas, solapes."""
# K68: excluye — vía base.Mk.limpia.
from base import *
import json
from edgelab.sdk.stats import bootstrap_p_mensual, sharpe_ic90_bloques, bh_fdr
MK = {s: Mk(s) for s in ["ZN","ZB"]}; A0 = calendario(); nom = A0[~A0.tips & ~A0.frn]
from edgelab.sdk.datos import cargar_sesiones_nt8
from edgelab.holdout import a5_bloque
# meses DESC con algún día de sesión en ZN, para contar los meses sin operación como 0
MESES = np.unique(MK["ZN"].ses // 100)
def serie(dias, a, b, stop=None, lado=1, costo="c", dt=0):
    """Filas por mercado-día con neto en ATR20 (o R de stop)."""
    F = []
    for s, M in MK.items():
        r = M.tramo(a, b, stop, lado); u = M.u * (stop or 1); e = dias(M) & np.isfinite(r)
        F.append(pd.DataFrame(dict(f=M.ses[e], s=s, b=r[e], c=(getattr(M, costo) / u)[e])))
    F = pd.concat(F); F["n"] = F.b - F.c; return F
def resumen(F):
    d = F.groupby("f")[["b","n"]].sum() / 2; m = d.n.groupby(d.index // 100).sum().reindex(MESES, fill_value=0.0); v = m.to_numpy(); sh, ic = sharpe_ic90_bloques(v, seed=1)
    m22 = m[m.index >= 202200].to_numpy(); o = np.sort(v)[:-3]; an = d.n.groupby(d.index // 10000).sum(); sh_ = lambda x: x.mean() / x.std(ddof=1) * 12 ** .5
    return dict(dias=len(d), dm=round(len(d) / len(MESES), 2), bruto=round(F.b.mean(), 3), costo=round(F.c.mean(), 3), neto=round(F.n.mean(), 3), ZN=round(F[F.s == "ZN"].n.mean(), 3), ZB=round(F[F.s == "ZB"].n.mean(), 3), sharpe=round(sh, 2), sh22=round(sh_(m22), 2), sin3=round(sh_(o), 2), p=round(bootstrap_p_mensual(v, seed=1), 4), anios=f"{(an > 0).sum()}/{len(an)}", peor=round(d.n.min(), 2))
if __name__ == "__main__":
    P = {}; T2 = lambda M: M.fin == 2
    print("vecinos de ventana, T-2, sin stop")
    for a in ("18:30","03:00","07:00","08:20","09:00","10:00"):
        for b in ("10:00","11:30","13:00","14:00","15:00","15:55"):
            if minuto(b) > minuto(a): P[f"T-2 {a}-{b}"] = resumen(serie(T2, a, b))
    for st in (0.5, 0.75, 1.0, 1.5): P[f"T-2 08:20-13:00 stop{st}"] = resumen(serie(T2, "08:20", "13:00", st))
    for q in (1, 3, 4, 5, 6, 7, 8): P[f"T-{q} 08:20-13:00"] = resumen(serie(lambda M: M.fin == q, "08:20", "13:00"))
    P["T-2,T-1 08:20-13:00"] = resumen(serie(lambda M: M.fin <= 2, "08:20", "13:00")); P["T-3..T-1 08:20-13:00"] = resumen(serie(lambda M: M.fin <= 3, "08:20", "13:00")); P["T-5..T-1 08:20-13:00"] = resumen(serie(lambda M: M.fin <= 5, "08:20", "13:00"))
    P["T-2 con subasta"] = resumen(serie(lambda M: (M.fin == 2) & np.isin(M.ses, nom.a.to_numpy()), "08:20", "13:00")); P["T-2 sin subasta"] = resumen(serie(lambda M: (M.fin == 2) & ~np.isin(M.ses, nom.a.to_numpy()), "08:20", "13:00"))
    P["T-2 adverso"] = resumen(serie(T2, "08:20", "13:00", costo="ca"))
    print(pd.DataFrame(P).T.to_string()); (D / "eom_vecinos.json").write_text(json.dumps(P, indent=1, default=str), encoding="utf-8")
    F = serie(T2, "08:20", "13:00"); an = F.groupby(F.f // 10000).n.agg(["mean","count"]); print(an.T.round(2).to_string())
    # placebo: mismo número de días tomados al azar por mes (un día por mes con T-2 operable), y corrimiento de calendario
    obs = F.groupby("f").n.sum().sum() / 2; todos = serie(lambda M: M.fin > 0, "08:20", "13:00").groupby("f").n.sum() / 2; g = {m: x.to_numpy() for m, x in todos.groupby(todos.index // 100)}; me = np.unique(F.f // 100); rng = np.random.default_rng(7)
    S = np.zeros(5000)
    for m in me: S += rng.choice(g[m], 5000)
    print("placebo día al azar del mismo mes: observado", round(obs, 2), "media", round(S.mean(), 2), "p", (1 + (S >= obs).sum()) / 5001)
    h = {M: None for M in MK}; por = [serie(lambda M: M.fin == q, "08:20", "13:00").n.mean() for q in range(1, 19)]; por2 = [serie(lambda M: M.ini == q, "08:20", "13:00").n.mean() for q in range(1, 19)]
    print("neto por posición desde el final", np.round(por, 3)); print("neto por posición desde el inicio", np.round(por2, 3))
