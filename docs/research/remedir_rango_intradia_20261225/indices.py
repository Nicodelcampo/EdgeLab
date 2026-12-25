"""DEVUELVE, reversión de día, tercer viernes y control de PÁNICO, con rango viejo y por tramo. Uso: S=<temporal> INTA=<S>/intA python indices.py"""
from comun import *
import importlib.util, pickle
sys.path.insert(0, str(R / "s2i_reversion_20261224")); import medir as SR
B = SR.B; from edgelab.costos import friccion_rt_puntos
VP = dict(NQ=2., ES=5., YM=.5, RTY=5.); MIC = dict(NQ="MNQ", ES="MES", YM="MYM", RTY="M2K"); h = SR.hm
CAL = pd.read_parquet(B.ROOT / "data/m1nt8/us_market_events_calendar_2006_2026.parquet", columns=["is_monthly_opex"]); CAL.index = pd.DatetimeIndex(CAL.index).strftime("%Y%m%d").astype(int)


def reglas(p):
    w = p.prev(np.where(p.entera, (p.sig("15:50") - p.sig("15:30")) / p.atr, np.nan)); S, E, X = SR.estados(p); v = X["v"]; o = {}
    o["DEVUELVE ventana unica"] = (-np.sign(w) * (np.abs(w) > .15), "09:31", "15:55", w); o["DEVUELVE congelada"] = (-np.sign(v) * (np.abs(v) > .14), "09:31", "15:55", v)
    o["REVERSION DE DIA"] = (((S["IBS10"] | S["PANICO_AMPLIO"]) & E["cierre cayo"]) * 1., "09:31", "15:55", v)
    if p.sym == "NQ": o["TERCER VIERNES"] = (-1. * CAL.is_monthly_opex.reindex(p.fe).eq(True).to_numpy(), "09:31", "11:00", np.zeros(p.n))
    o["control PANICO sesion"] = (S["PANICO"] * 1., "18:05", "15:55", p.prev(p.atr)); return o


def ops(p, lado, a, b):
    x = B.ops(p, lado, a, b); i = np.searchsorted(p.fe, x.f); e, s = p.px(a)[i], p.px(b)[i]; hoy = p.sig("15:55"); hoy = hoy[np.isfinite(hoy)][-1]; l = x.lado.to_numpy(); ca, cb = B.col(a), B.col(b)
    W = np.where(l[:, None] > 0, p.L[i][:, ca:cb], p.H[i][:, ca:cb]); mae = np.nanmin(l[:, None] * (W - e[:, None]), 1); k = hoy / e; c = friccion_rt_puntos(MIC[p.sym]) * VP[p.sym]; pts = l * (s - e)
    return pd.DataFrame(dict(sym=p.sym, f=x.f.to_numpy(), lado=l, g=x.bruto.to_numpy(), c=(x.bruto - x.neto).to_numpy(), esc=e / hoy, bruto_usd=pts * k * VP[p.sym], neto_usd=pts * k * VP[p.sym] - c, minimo_usd=np.minimum(mae, np.minimum(pts, 0)) * k * VP[p.sym] - c))


O = {}
for s in ("NQ", "ES", "YM", "RTY"):
    p = B.P(s); z = np.load(TMP / f"remedir/{s}.npz"); assert (z["fe"] == p.fe).all(); viejo = p.atr.copy(); assert np.allclose(viejo, pd.Series(z["tr"]).rolling(20, min_periods=15).mean().shift(1), equal_nan=True); p.tick = 0
    N = {"NUEVO": media(z["tr"], z["bid"]), "NUEVO min 10": media(z["tr"], z["bid"], minimo=10)}; print(s, "tramos", z["bid"].max() + 1, "| sesiones con rango viejo", np.isfinite(viejo).sum(), "nuevo", np.isfinite(N["NUEVO"]).sum(), "| cambio mediano y p95 donde difieren", np.nanquantile(np.abs(N["NUEVO"] / viejo - 1)[np.abs(N["NUEVO"] / viejo - 1) > 1e-6], [.5, .95]).round(3), flush=True)
    p.atr = N["NUEVO"]; q = reglas(p); mide = {k: p.fe[np.isfinite(p.atr) & np.isfinite(np.asarray(x[3], float))] for k, x in q.items()}
    for ver, u in {"VIEJO": viejo, **N}.items():
        p.atr = u
        for k, (l, a, b, _) in reglas(p).items():
            d = ops(p, l, a, b); O.setdefault((k, ver), []).append(d)
            if ver == "VIEJO": O.setdefault((k, "VIEJO MISMOS DIAS"), []).append(d[d.f.isin(mide[k])])
    del p
T = []
for (k, v), L in O.items():
    d = pd.concat(L, ignore_index=True); T.append(fila(k + (" (4 indices)" if len(L) > 1 else " (NQ)"), v, d))
    if k.startswith("DEV") : T.append(fila(k + " (NQ)", v, d[d.sym == "NQ"]))
T = pd.DataFrame(T).sort_values(["regla", "version"]); T.to_csv(AQUI / "T_INDICES.csv", index=False); pickle.dump({k[0]: pd.concat(L, ignore_index=True) for k, L in O.items() if k[1] == "NUEVO"}, open(TMP / "remedir/indices.pkl", "wb"))
pd.set_option("display.width", 300); pd.set_option("display.max_columns", 40); print(T.to_string(index=False))
