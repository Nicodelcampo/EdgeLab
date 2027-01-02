"""Vuelta 2 en años impares: D con hora más temprana, umbrales más altos y costo previsto bajo; E por mercado y época."""
import warnings; warnings.filterwarnings("ignore")
from R2_c_e import *
from R2_d import tabla_d


def d2(T=600, rv=1.5, mov=.5, cmax=9., sal=955, atraso=0, base="dia", tope=99, rvmax=99.):
    """Sigue el movimiento de base hasta sal, en mercados con volumen relativo entre rv y rvmax, movimiento > mov y costo previsto < cmax ATR; hasta `tope` mercados por día, los de más volumen."""
    d = tabla_d(T, atraso, sal); m = d[base]; k = (d.rv > rv) & (d.rv < rvmax) & (m.abs() > mov) & (d.c < cmax); x = d[k].assign(g=np.sign(m[k]) * d.g1[k], mov=m[k].abs())
    x["puesto"] = x.groupby("ses").rv.rank(ascending=False); return x[x.puesto <= tope]


if __name__ == "__main__":
    T = []
    V = [dict(), *[dict(T=t) for t in (570, 585, 615, 630)], dict(rv=2.), dict(rv=1.25), dict(mov=.35), dict(mov=.75), dict(cmax=.04), dict(cmax=.03), dict(cmax=.04, tope=2), dict(cmax=.04, sal=720), dict(cmax=.04, sal=840), dict(cmax=.04, sal=1010), dict(cmax=.04, base="ayer"), dict(cmax=.04, atraso=1), dict(cmax=.04, atraso=5)]
    for v in V:
        d = d2(**v); d = d[IMPAR(d.ses)]; z = d2(**{**v, "rv": .7, "rvmax": 1.1, "tope": 99}); z = z[IMPAR(z.ses)]; r = med(d, str(v)); r["mes"] = round(len(d) / 60, 1); r["placebo"] = med(z)["bruto"]; r["desde2017"] = round((d.g - d.c)[d.ses > 20170000].mean(), 4); T.append(r)
    ver(T); d = d2(cmax=.04); d = d[IMPAR(d.ses)]; print(d.assign(n=d.g - d.c).groupby("sym").agg(g=("g", "mean"), n=("n", "mean"), ops=("g", "size")).round(3).T.to_string())
    T = []
    for nombre, kw in (("lista", {}), ("hasta 19:00", dict(fin=-300)), ("k .3", dict(k=.3))):
        a = dict(ini=-355, fin=-240, k=.2, sal=120); a.update(kw); e = pd.concat([limite(s, a["ini"], a["fin"], a["k"], a["sal"]) for s in ELIGE_E]); e = e[IMPAR(e.ses)].assign(n=lambda x: x.g - x.c)
        ep = np.where(e.ses < 20120000, "06-11", np.where(e.ses < 20170000, "12-16", "17-25")); print(nombre, med(e)); print(e.pivot_table(index="sym", columns=ep, values="n", aggfunc=["mean", "size"]).round(3).to_string())
