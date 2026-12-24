import json
from pathlib import Path
import numpy as np, pandas as pd
import senales_vol as Z
from edgelab.sdk.stats import bh_fdr
AQUI = Path(__file__).parent; X = pd.read_parquet(AQUI / "R_SESIONES.parquet"); X = X[X.st == 1.0]
CAN = {"IDX4": ["ES", "NQ", "YM", "RTY"], "GC": ["GC"], "BONOS": ["ZN", "ZB"]}
a = Z.panel(); S = Z.senales(a); P = Z.aperturas(a)
P0 = pd.concat({s: pd.read_parquet(AQUI / f"_prev_{s}.parquet").set_index("fecha").ibs_prev for s in CAN["IDX4"]}, axis=1)
def base(can, v, lado, k):
    x = X[X.m.isin(CAN[can]) & (X.v == v) & (X.lado == lado)]; return x.pivot(index="fecha", columns="m", values=k)
ibsR = base("IDX4", "S", 1, "R"); e = (P0.reindex(ibsR.index)[ibsR.columns] < .1); ibsD = (ibsR.where(e).fillna(0)).mean(axis=1); MES = lambda f: np.asarray(f) // 100
ibsM = ibsD.groupby(MES(ibsD.index)).sum()
def medir(r, g, act):
    ok = np.isfinite(act) & np.isfinite(r); r, g, a1 = r[ok], g[ok], act[ok] > 0; n = int(a1.sum())
    if n < 40: return None
    f = r.index.to_numpy(); m = pd.Series(np.where(a1, r, 0.), index=f).groupby(MES(f)).sum(); t = m.mean() / m.std(ddof=1) * len(m) ** .5; x, y = r[a1], r[~a1]
    tw = (x.mean() - y.mean()) / (x.var() / len(x) + y.var() / len(y)) ** .5; rec = m[m.index >= 202200]
    from math import erfc; p = lambda z: .5 * erfc(z / 2 ** .5); c = pd.concat([m, ibsM], axis=1).dropna()
    return dict(n=n, dm=n / len(m), bruto=g[a1].mean(), neto=x.mean(), resto=y.mean(), sh=m.mean() / m.std() * 12 ** .5, sh22=rec.mean() / rec.std() * 12 ** .5 if rec.std() > 0 else 0, sin3=m.sort_values()[:-3].sum() / len(m), p=p(t), p_dif=p(tw), corr_ibs=c.corr().iloc[0, 1])
F = []
if __name__ == "__main__":
    for can in CAN:
        for v in ("S", "R", "T"):
            for lado in (1, -1):
                Rm, Gm = base(can, v, lado, "R"), base(can, v, lado, "bruto"); r, g = Rm.mean(axis=1), Gm.mean(axis=1); fe = r.index.to_numpy()
                for k, x in ({**S} if v != "T" else P).items():
                    o = medir(r, g, pd.Series(Z.a_sesion(a, x, fe, v == "T"), index=r.index))
                    if o: F.append(dict(can=can, v=v, lado=lado, sen=k, **o))
    D = pd.DataFrame(F); D["q"] = bh_fdr(D.p.tolist(), .1)[1]; D["q_dif"] = bh_fdr(D.p_dif.tolist(), .1)[1]
    D.round(4).to_csv(AQUI / "TANDA1.csv", index=False); print(len(D), "variantes; netas>0:", (D.neto > 0).sum(), "p<.05:", (D.p < .05).sum(), "p_dif<.05:", (D.p_dif < .05).sum())
    pd.set_option("display.width", 250); print(D.sort_values("p").head(35).round(3).to_string()); print(D[D.sen.str.contains("CRUZA_ABAJO|^DESC") & (D.can == "IDX4") & (D.lado == 1)].round(3).to_string())
