"""E, segundo remate: ¿depende del minuto exacto de la referencia?, ¿es la hora de reapertura o cualquier hora?, otra fuente con las mismas fechas, fechas corridas y azar del lado."""
import warnings; warnings.filterwarnings("ignore")
from R2_remate_e import *

if __name__ == "__main__":
    MET = ("GC", "SI", "HG"); T = []; J = lambda ms=MET, **k: pd.concat([lim2(s, **k) for s in ms])

    def f(n, d):
        r = med(d, n); r["impar"], r["par"] = [round((x.g - x.c).mean(), 3) for x in (d[IMPAR(d.ses)], d[~IMPAR(d.ses)])]; r["17+"] = round((d.g - d.c)[d.ses > 20170000].mean(), 3); T.append(r)
    for a in range(-360, -345): f(f"referencia 18:{a + 360:02d}, vale hasta 20:00", J(ini=a, fin=-240))
    for k in (.2, .3):
        for a in (-360, -355): f(f"ref {a} k{k} hasta 18:30", J(ini=a, fin=-330, k=k)); f(f"ref {a} k{k} hasta 19:00", J(ini=a, fin=-300, k=k))
    for h in (-240, -180, -60, 0, 60, 120, 180, 480, 600, 780): f(f"misma orden a los {h} min, 2 h, sale +8 h o 15:55", J(ini=h, fin=h + 115, sal=min(h + 475, 955)))
    # misma regla en futuros sólo con aperturas y en las fechas del contado
    a, b = J(("GC", "SI"), solo_ap=True), pd.concat([lim2(s, solo_ap=True) for s in ("xauusd", "xagusd")]); f("GC y SI sólo aperturas", a)
    m = a.assign(k=a.sym.map(dict(GC="xauusd", SI="xagusd"))).merge(b, left_on=["k", "ses"], right_on=["sym", "ses"], suffixes=("", "_c")); print("mismas fechas:", len(a), len(b), len(m), "bruto futuro/contado", m.g.mean().round(4), m.g_c.mean().round(4), "mismo lado", (m.lado == m.lado_c).mean().round(3), "corr", np.corrcoef(m.g, m.g_c)[0, 1].round(3))
    print(pd.DataFrame(T).drop(columns=["dias"]).to_string(index=False)); pd.DataFrame(T).to_csv("R2_E_remate2.csv", index=False)
