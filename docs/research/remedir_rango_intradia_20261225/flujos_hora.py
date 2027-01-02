"""Yen (25 y último hábil) y futuros en juego a las 10:00, rango viejo y por tramo. Uso: S=<temporal> python flujos_hora.py"""
from comun import *
import pickle, warnings; warnings.filterwarnings("ignore"); os.chdir(TMP / "remedir")
sys.path.insert(0, str(R / "futuros_flujos_hora_fija_20261225")); import flujos as FL, R2_base as RB, R2_d as RD, R2_vuelta2 as V2, yen2 as Y; from edgelab import costos
T = []; SER = {}
# yen
p = FL.panel("usdjpy"); K = Y.pagos(p, (25,), True); g_ = tramo(p.ses); viejo = p.u.copy(); assert np.allclose(viejo, media(p.r, np.zeros(p.n), minimo=8), equal_nan=True); px = p.px(480, 60); hoy = px[np.isfinite(px)][-1]


def yen(u, at=0):
    p.u = u; d = Y.reg(p, k=K, at=at); i = np.searchsorted(p.ses, d.ses); fx = p.hora("Asia/Tokyo", 9, 55); e, x = p.px(fx)[i], p.px(120)[i]; a = np.nan_to_num(fx[i], nan=0).astype(int) - FL.M0; mx = np.array([np.nanmax(p.P[k, j:120 - FL.M0]) for k, j in zip(i, a)]); c = costos.friccion_rt_usd("6J"); U = lambda q: 12.5e6 * (1 / q - 1 / e) * e / hoy
    return pd.DataFrame(dict(sym="6J", f=d.ses.to_numpy(), lado=1, g=d.g.to_numpy(), c=d.c.to_numpy(), esc=1 / np.where(np.isfinite(px[i]), px[i], e) * hoy, bruto_usd=U(x), neto_usd=U(x) - c, minimo_usd=np.minimum(U(mx), np.minimum(U(x), 0)) - c))


N = media(p.r, g_, minimo=8); v = yen(viejo); n = yen(N); print("tramos yen", g_.max() + 1, "| sin rango por hueco", int((np.isfinite(viejo) & ~np.isfinite(N)).sum()), "| sin dolar por ATR", n[["g", "c"]].isna().sum().to_dict())
for a, d in (("VIEJO", v), ("VIEJO MISMOS DIAS", v[v.f.isin(p.ses[np.isfinite(N)])]), ("NUEVO", n), ("NUEVO min 10", yen(media(p.r, g_, minimo=10))), ("NUEVO 1 min tarde", yen(N, 1)), ("VIEJO 1 min tarde", yen(viejo, 1))): T.append(fila("YEN 25 y ultimo", a, d))
SER["YEN"] = yen(np.where(np.isfinite(N), N, np.nan)); print("USD por 6J, precio de hoy, todos los dias:", round(v.neto_usd.mean(), 1), "| desde 2019", round(v.neto_usd[v.f > 20190000].mean(), 1), "t", round(t(v.neto_usd[v.f > 20190000]), 2))
# en juego
P = {s: FL.panel(s) for s in RB.F14}; U0 = {s: q.u.copy() for s, q in P.items()}; VC0 = {s: RB.volcum(s) for s in P}; GR = {s: tramo(q.ses) for s, q in P.items()}
for s, q in P.items(): assert np.allclose(U0[s], media(q.r, np.zeros(q.n), minimo=8), equal_nan=True)


def juego(U, vol):
    for s, q in P.items(): q.u = U[s]; q.c = costos.friccion_rt_puntos(FL.MICRO.get(s, s)) / q.u
    vc = VC0 if not vol else {s: (a, a.div(a.apply(lambda x: media(x, GR[s], minimo=10)).to_numpy())) for s, (a, _) in VC0.items()}
    RD.volcum = lambda s: vc[s]; RD.tabla_d.cache_clear(); d = V2.d2(rv=1.25, mov=.5, cmax=.04); L = []
    for s, x in d.groupby("sym"): e = P[s].px(600); L.append(pd.DataFrame(dict(sym=s, f=x.ses.to_numpy(), lado=np.sign(x.dia).to_numpy(), g=x.g.to_numpy(), c=x.c.to_numpy(), esc=e[np.searchsorted(P[s].ses, x.ses)] / e[np.isfinite(e)][-1])))
    return pd.concat(L, ignore_index=True)


UN = {s: media(P[s].r, GR[s], minimo=8) for s in P}; U10 = {s: media(P[s].r, GR[s], minimo=10) for s in P}; v = juego(U0, False); k = {(s, int(f)) for s in P for f in P[s].ses[np.isfinite(UN[s])]}
for a, d in (("VIEJO", v), ("VIEJO MISMOS DIAS", v[[(s, int(f)) in k for s, f in zip(v.sym, v.f)]]), ("NUEVO", juego(UN, False)), ("NUEVO min 10", juego(U10, False)), ("NUEVO y volumen por tramo", juego(UN, True))):
    T.append(fila("EN JUEGO 10H", a, d)); y = d.f // 10000 % 2; T.append(fila("EN JUEGO 10H impares (eleccion)", a, d[y == 1])); T.append(fila("EN JUEGO 10H pares (reserva)", a, d[y == 0]))
    if a == "NUEVO y volumen por tramo": SER["JUEGO"] = d
T = pd.DataFrame(T); T.to_csv(AQUI / "T_FLUJOS.csv", index=False); pickle.dump(SER, open("flujos.pkl", "wb")); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40); print(T.to_string(index=False))
