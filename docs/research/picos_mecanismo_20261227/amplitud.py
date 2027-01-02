"""Vuelta 3: ¿se mueve solo o con los demás? Uso: amplitud.py <tabla de regla.py>. La reescribe con `ampl`, `ampl_fam` y `tl`."""
# K68: no aplica — usa el panel ya ajustado.
import sys
import numpy as np, pandas as pd
import fenomeno as E
FAM = {**dict.fromkeys(("ES", "NQ", "YM", "RTY", "EMD", "NKD"), "índices"), **dict.fromkeys(("GC", "SI", "HG"), "metales"), **dict.fromkeys(("CL", "NG"), "energía"), **dict.fromkeys(("ZN", "ZB"), "bonos")}


def ts(x, c):
    """t agrupado por día sobre la suma del día."""
    s = x[c].groupby(x.dia).sum(); return s.sum() / np.sqrt((s ** 2).sum()) if len(s) > 15 else np.nan


if __name__ == "__main__":
    pd.set_option("display.width", 230); pd.set_option("display.max_rows", 200); Q = pd.read_parquet(sys.argv[1]); Q["fam"] = Q.sym.map(FAM).fillna("divisas"); Q["h"] = (Q.hora + 19) % 24; f = Q[Q.sym.isin([*E.FUT, *E.MET]) & Q.mov.notna()]; k = ["dia", "hora"]; a = f.groupby(k).mov.agg(["sum", "count"]).reset_index(); b = f.groupby([*k, "fam"]).mov.agg(["sum", "count"]).reset_index(); Q = Q.drop(columns=[c for c in ("ampl", "ampl_fam", "otros") if c in Q]).merge(a.rename(columns={"sum": "s", "count": "n"}), on=k, how="left").merge(b.rename(columns={"sum": "sf", "count": "nf"}), on=[*k, "fam"], how="left"); pro = Q.sym.isin(f.sym.unique()) & Q.mov.notna(); m0 = Q.mov.where(pro, 0).fillna(0); n0 = pro.astype(int)
    Q["nf"] = Q.nf.fillna(0); Q["sf"] = Q.sf.fillna(0); of = Q.n - Q.nf; Q["otros"] = np.where(of >= 4, (Q.s - Q.sf) / of, np.nan); n1 = Q.n - n0; Q["ampl"] = np.where(n1 >= 5, (Q.s - m0) / n1, np.nan); Q = Q.drop(columns=["s", "n", "sf", "nf"]); Q["tl"] = Q.groupby(["sym", "h"]).trab.rank(pct=True); Q.to_parquet(sys.argv[1]); Q = Q[Q.trab.notna() & (Q.mov >= .5) & Q.h.between(0, 8) & Q.ampl.notna()].copy(); Q["im"] = Q.dia // 10000 % 2 == 1
    for nom, c in (("todos los otros mercados", "ampl"), ("sólo otras familias", "otros")):
        x = Q[Q[c].notna()].copy(); x["A"] = pd.cut(x[c].groupby(x.h).rank(pct=True), [0, 1 / 3, 2 / 3, 1], labels=["solo", "medio", "muchos"]); x["T"] = pd.cut(x.tl, [0, 1 / 3, 2 / 3, 1], labels=["trabado", "medio", "tendencia"]); print("\n== amplitud:", nom)
        for g, l in E.GR.items():
            z = x[x.sym.isin(l)]; q = z.groupby(["T", "A"], observed=True); print(g); print(pd.concat([q.bruto.mean().unstack().add_prefix("b "), q.apply(lambda v: ts(v, "bruto"), include_groups=False).unstack().add_prefix("t "), z[z.im].groupby(["T", "A"], observed=True).bruto.mean().unstack().add_prefix("imp "), z[~z.im].groupby(["T", "A"], observed=True).bruto.mean().unstack().add_prefix("par ")], axis=1).round(3).to_string())
