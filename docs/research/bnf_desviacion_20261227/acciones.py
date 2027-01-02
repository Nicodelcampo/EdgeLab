"""K68: sin futuros. BNF en todas las acciones: umbrales, plazos, caída compartida o propia, volumen, noticia, espejo. Costo 20 pb ida y vuelta. Una por evento, entrada a las 09:35 del día siguiente, salida al cierre. Uso: acciones.py PANEL.npz pres.parquet earn.parquet"""
import sys
import numpy as np, pandas as pd
AQUI = __file__.rsplit("/", 1)[0]; COSTO = .0020; PLAZOS = (1, 2, 3, 5, 10); g = np.random.default_rng(7)
def corre(a, n): z = np.full(a.shape, np.nan, a.dtype); z[:-n] = a[n:]; return z
class Panel:
    def __init__(s, ruta):
        z = np.load(ruta); s.dias, s.nom, s.tramo, s.desc, s.uni, s.dev, s.z, s.dvp, s.dv = (z[x] for x in ("dias", "nom", "tramo", "desc", "uni", "dev", "z", "dvp", "dv")); e = np.exp(-z["aj"]); s.c, s.o, s.h, s.l, s.e, s.s = (z[x] * e for x in ("c", "o", "h", "l", "e", "s")); s.e = np.where(np.isfinite(s.e) & (abs(np.log(s.e / s.c)) < .7), s.e, s.o); n = len(s.dias)
        T, val = len(s.dias), np.isfinite(s.c); c = s.c.copy(); vivo = np.zeros_like(val)                       # último precio conocido si deja de cotizar; 30 % menos si no vuelve en el tramo
        for t in np.unique(s.tramo): q = np.flatnonzero(s.tramo == t); vivo[q] = val[q][::-1].cumsum(0)[::-1] > 0
        for i in range(1, T):
            if s.tramo[i] == s.tramo[i - 1]: f = ~val[i] & np.isfinite(c[i - 1]); c[i, f] = c[i - 1, f] * np.where(~vivo[i, f] & vivo[i - 1, f], .7, 1)
        ent = corre(s.e, 1); s.R = {}
        for h in PLAZOS:
            ok = np.zeros(n, bool); ok[:-h] = (s.tramo[h:] == s.tramo[:-h]); 
            for k in range(1, h + 1): ok[:-k] &= s.desc[k:]; ok[-k:] = False
            r = corre(c, h) / ent - 1; r[~(ok & s.desc)] = np.nan; s.R[h] = r
        s.noche = np.where((s.desc & np.isfinite(s.R[1][:, 0]) | True)[:, None], corre(s.o, 1) / s.c - 1, np.nan); s.noche[~np.isfinite(s.R[1])] = np.nan
        u = np.where(s.uni, 1.0, np.nan).astype(np.float32); s.MR = {h: np.nanmean(r * u, 1) for h, r in s.R.items()}; s.mnoche = np.nanmean(s.noche * u, 1); s.hund = {q: ((s.dev < q) & s.uni).sum(1) / np.maximum(s.uni.sum(1), 1) for q in (-.1, -.15, -.2)}
        s.pos = (s.c - s.l) / np.where(s.h > s.l, s.h - s.l, np.nan); s.anio = s.dias // 10000; s.mes = s.dias // 100
    def primero(s, m): p = np.vstack([np.zeros((1, m.shape[1]), bool), m[:-1]]); p[np.r_[True, s.tramo[1:] != s.tramo[:-1]]] = False; return m & ~p & s.uni
    def mide(s, m, h=2, signo=1, costo=COSTO):
        r, mr = (s.noche, s.mnoche) if h == "noche" else (s.R[h], s.MR[h]); f, k = np.nonzero(m); v = r[f, k]; q = np.isfinite(v); f, v = f[q], v[q]; n = np.bincount(f, minlength=len(s.dias)); d = n > 0; me_ = np.bincount(f, v, len(s.dias))[d] / n[d]
        if d.sum() < 15: return dict(ops=int(n.sum()), dias=int(d.sum()))
        x = signo * me_ - costo; e = signo * (me_ - mr[d]); w = pd.DataFrame(dict(x=x, e=e, m=s.mes[d])).groupby("m").agg(x=("x", "sum"), e=("e", "sum"), n=("x", "size")); t = lambda c, me: me * w.n.sum() / np.sqrt(((w[c] - me * w.n) ** 2).sum()); a = s.anio[d]; par = a % 2 == 0; o = signo * v - costo
        return dict(ops=int(n.sum()), dias=int(d.sum()), op_neto=o.mean() * 1e4, op_mediana=np.median(o) * 1e4, gana=(o > 0).mean(), dia_neto=x.mean() * 1e4, t=t("x", x.mean()), contra_mercado=e.mean() * 1e4, t_mercado=t("e", e.mean()), par=x[par].mean() * 1e4, impar=x[~par].mean() * 1e4, sin5=np.sort(x)[:-5].mean() * 1e4, d2015=x[a >= 2015].mean() * 1e4 if (a >= 2015).any() else np.nan)
def main():
    S = Panel(sys.argv[1]); F = []; an = lambda tabla, nombre, m, h=2, **k: F.append(dict(tabla=tabla, regla=nombre, plazo=h, **S.mide(m, h, **k))); hun = S.hund[-.15]; print("hundidas 15 %: percentiles", np.nanpercentile(hun[S.desc], [50, 75, 90, 95, 99]).round(3))
    for u in (-.10, -.15, -.20, -.25, -.30, -.35):
        m = S.primero(S.dev <= u)
        for h in PLAZOS + ("noche",): an("umbral", f"{u:.0%}", m, h)
    for u in (-2, -2.5, -3, -4, -5):
        m = S.primero(S.z <= u)
        for h in (1, 2, 5, 10, "noche"): an("normalizado", f"z {u}", m, h)
    nv = S.dv / S.dvp
    for nom, b in (("-20%", S.dev <= -.2), ("-25%", S.dev <= -.25), ("z -3", S.z <= -3)):
        m = S.primero(b)
        for a, z in ((0, .01), (.01, .03), (.03, .10), (.10, 1.01)):
            for h in (1, 2, 5, "noche"): an("compartida", f"{nom} · hundidas {a:.0%} a {min(z, 1):.0%}", m & ((hun >= a) & (hun < z))[:, None], h)
        for k, q in (("volumen > 3x", nv > 3), ("volumen < 1,5x", nv < 1.5), ("cierra arriba", S.pos > .6), ("cierra en el piso", S.pos < .1), ("giro: hoy sube", S.c > np.vstack([S.c[:1] * np.nan, S.c[:-1]]))):
            for h in (1, 2, 5): an("forma", f"{nom} · {k}", m & q, h)
        q = S.uni & b & (S.c > np.vstack([S.c[:1] * np.nan, S.c[:-1]]) * 1.03) & (S.pos > .6)
        for h in (1, 2, 5): an("rebote", f"{nom} · sigue hundida y rebota 3 % fuerte", q, h)
    p = pd.read_parquet(sys.argv[2], columns=["cik", "acceptanceDateTime"]); m = pd.read_parquet(sys.argv[3]).drop_duplicates("ticker").set_index("ticker").cik.astype(int); con = np.zeros(len(S.nom), bool); sal = np.zeros(S.uni.shape, bool); t = pd.to_datetime(p.acceptanceDateTime, utc=True).dt.tz_convert("America/New_York"); p["f"] = t.dt.year * 10000 + t.dt.month * 100 + t.dt.day; G = p.groupby("cik").f.apply(lambda x: x.to_numpy())
    for j, x in enumerate(S.nom):
        if x in m.index and m[x] in G.index: con[j] = True; i = np.searchsorted(S.dias, G[m[x]]); i = i[(i < len(S.dias))]; sal[i, j] = True
    rec = np.logical_or.reduce([np.vstack([np.zeros((k, sal.shape[1]), bool), sal[:len(sal) - k]]) for k in range(6)])
    for nom, b in (("-20%", S.dev <= -.2), ("z -3", S.z <= -3)):
        m_ = S.primero(b)
        for k, q in (("presentó algo en 5 días", rec & con), ("no presentó", ~rec & con), ("sin datos de la SEC", np.broadcast_to(~con, rec.shape))):
            for c, w in (("", np.ones(len(hun), bool)), (" · caída compartida", hun >= .05), (" · caída propia", hun < .02)):
                for h in (2, 5): an("noticia", f"{nom} · {k}{c}", m_ & q & w[:, None], h)
    for u in (.15, .2, .25, .35):
        for h in (1, 2, 5, 10, "noche"): an("espejo, vender", f"+{u:.0%}", S.primero(S.dev >= u), h, signo=-1)
    D = pd.DataFrame(F); D.round(3).to_csv(AQUI + "/ACCIONES.csv", index=False); pd.set_option("display.width", 250); print(D.round(2).to_string())
if __name__ == "__main__": main()
