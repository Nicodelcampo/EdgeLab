import json, math, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk.stats import bh_fdr
AQ = Path(__file__).parent; sys.path.insert(0, str(AQ)); import macro as MA
IDX = ["ES", "NQ", "YM", "RTY"]; P, T = MA.cargar(); E, Z, R = MA.estados(P, T); rng = np.random.default_rng(20261222)
D = pd.concat([pd.read_parquet(f) for f in sorted((AQ / "cache").glob("sesiones_*.parquet"))])
SES = np.unique(D.fecha.to_numpy()); mes = SES // 100; MES = np.unique(mes); gm = np.searchsorted(MES, mes); anio = MES // 100
def mat(v, st, lado, col, S): return D[(D.ventana == v) & (D.stop == st) & (D.lado == lado)].pivot(index="fecha", columns="mercado", values=col).reindex(index=SES, columns=S).to_numpy(float)
W = [("NOCHE_DIA", 0.0), ("NOCHE_DIA", 1.5), ("DIA", 0.0), ("DIA", 1.5), ("TARDE", 0.0)]
C = {}
def res(v, st, S):
    k = (v, st, tuple(S))
    if k not in C: C[k] = tuple(mat(v, st, l, c, S) for l in (1, -1) for c in ("R", "bruto"))
    return C[k]
ibs = D[(D.ventana == "NOCHE_DIA") & (D.stop == 0) & (D.lado == 1)].pivot(index="fecha", columns="mercado", values="ibs").reindex(index=SES, columns=IDX).to_numpy(float)
def dia(s, v, st, S):
    """s: lado por sesión (n,) o (n,k). R del día = promedio de los mercados disponibles."""
    lr, lb, cr, cb = res(v, st, S); s = np.repeat(s[:, None], len(S), 1) if s.ndim == 1 else s; s = np.nan_to_num(s); hay = np.isfinite(lr) & np.isfinite(cr); n = np.maximum(hay.sum(1), 1)
    x = np.where(hay, np.where(s > 0, lr, np.where(s < 0, cr, 0.0)), 0.0) ; b = np.where(hay, np.where(s > 0, lb, np.where(s < 0, cb, 0.0)), 0.0); return x.sum(1) / n, b.sum(1) / n, (s != 0) & hay
def sharpe(m): return float(m.mean() / m.std(ddof=1) * math.sqrt(12)) if len(m) > 5 and m.std() > 0 else np.nan
IBSm = np.bincount(gm, dia(np.where(ibs == 1, 1.0, 0.0), "NOCHE_DIA", 0.0, IDX)[0], len(MES))
def medir(nombre, s, v, st, S, plac=200):
    x, b, a = dia(s, v, st, S); ops = int(a.sum()); d = int(a.any(1).sum())
    if ops < 60 or d < 40: return None
    act = MES >= 200801; m = np.bincount(gm, x, len(MES)); t = m.mean() / m.std(ddof=1) * math.sqrt(len(m)); n = max(ops, 1); k = a.any(1)
    obs = x.sum(); pl = []
    for q in rng.integers(40, len(SES) - 40, plac): pl.append(dia(np.roll(s, int(q), 0), v, st, S)[0].sum())
    # cuánto rinde esa misma exposición sin elegir días
    m3 = np.sort(m)[:-3]; r22 = m[anio >= 2022]
    return dict(id=nombre, ventana=v, stop=st, dias_mes=round(d / len(MES), 2), bruto=round(b[k].mean(), 4), neto=round(x[k].mean(), 4), sharpe=round(sharpe(m), 2), sh22=round(sharpe(r22), 2), sin3=round(sharpe(m3), 2),
                p=0.5 * math.erfc(t / math.sqrt(2)), p_plac=round((1 + sum(q >= obs for q in pl)) / (plac + 1), 4), plac_med=round(np.median(pl) / max(d, 1), 4), corr_ibs=round(float(np.corrcoef(m, IBSm)[0, 1]), 2))
if __name__ == "__main__":
    F = []; add = lambda *a: (lambda r: F.append(r) if r else None)(medir(*a))
    for v, st in W: add("BASE_LARGO", np.ones(len(SES)), v, st, IDX); add("BASE_IBS10", np.where(ibs == 1, 1.0, 0.0), v, st, IDX)
    EE = {c: MA.a_sesion(E[c], SES) for c in E}; ZZ = {c: MA.a_sesion(Z[c], SES) for c in Z}
    for c, x in EE.items():
        sg = np.sign(x); sg[~np.isfinite(x)] = 0
        cambio = np.r_[0, (sg[1:] != sg[:-1]) & (sg[1:] != 0) & (sg[:-1] != 0)]; ev = np.zeros(len(sg)); 
        for i in np.flatnonzero(cambio): ev[i:i + 3] = np.where(sg[i:i + 3] == sg[i], sg[i], 0)
        for v, st in W:
            add(f"LADO+|{c}", sg, v, st, IDX); add(f"LADO-|{c}", -sg, v, st, IDX); add(f"LARGO_SI+|{c}", (sg > 0) * 1.0, v, st, IDX); add(f"LARGO_SI-|{c}", (sg < 0) * 1.0, v, st, IDX)
            add(f"GIRO3+|{c}", ev, v, st, IDX); add(f"GIRO3-|{c}", -ev, v, st, IDX)
        for v, st in W[:2] + W[3:4]:
            for q in (1, -1): add(f"IBS_SI{'+' if q > 0 else '-'}|{c}", np.where((ibs == 1) & (sg == q)[:, None], 1.0, 0.0), v, st, IDX)
    for c, x in ZZ.items():
        for u in (1.0, 1.75):
            for q in (1, -1):
                a = np.where(np.nan_to_num(q * x) >= u, 1.0, 0.0)
                for v, st in W: add(f"CHOQUE{'+' if q > 0 else '-'}{u}_COMPRA|{c}", a, v, st, IDX); add(f"CHOQUE{'+' if q > 0 else '-'}{u}_VENTA|{c}", -a, v, st, IDX)
    G = pd.DataFrame(F); G["q"] = bh_fdr(G.p.tolist(), 0.10)[1]; G["fam"] = G.id.str.split("|").str[0]; G.to_csv(AQ / "grilla_indices.csv", index=False)
    print(len(G), "variantes; p<0,05:", (G.p < .05).sum(), " q<0,10:", (G.q < .1).sum(), " p_plac<0,05:", (G.p_plac < .05).sum())
    pd.set_option("display.width", 230); print(G[G.id.str.startswith("BASE")].to_string())
    print(G[~G.id.str.startswith("BASE")].sort_values("p").head(45).drop(columns="fam").to_string())
    print(G.groupby("fam").agg(n=("neto", "size"), pos=("neto", lambda x: (x > 0).mean()), sh=("sharpe", "median"), mx=("sharpe", "max"), plac=("p_plac", lambda x: (x < .05).mean())).round(2).to_string())
