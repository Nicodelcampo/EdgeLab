"""K68: ajusta — matrices de base.py; nada queda abierto en un empalme. El oro como refugio: nueve reglas intradía y cuatro de varios días. Uso: medir.py MATRICES [--antes | intradia | juntos | dias]. Sólo DESC. RECORRIDO: sólo cierres por minuto; el stop lo cuida `operar`."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226" / "base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
from edgelab.sdk import barrido as R, causa as K, china as C, contexto_minuto as CM, senales as Q  # noqa: E402
from edgelab.sdk.datos import cargar_vix_dtb3_causal  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, minuto_utc, usa_futuro  # noqa: E402
m = Q.minuto
REFUGIO = {"ZN": 1, "6E": 1, "6J": 1, "ES": -1}


def en(M, x, ses):
    i = np.searchsorted(M.ses, ses); q = (i < len(M.ses)) & (M.ses[np.minimum(i, len(M.ses) - 1)] == ses); return np.where(q, np.asarray(x, float)[np.minimum(i, len(M.ses) - 1)], np.nan)


def atras(M, x, k):
    """x menos lo que valía k sesiones antes, en rangos."""
    x = np.asarray(x, float); z = np.full(len(x), np.nan); z[k:] = x[k:] - x[:-k]; return z / M.u


def voto(x):
    """+1, −1 o 0: el cambio tiene que pasar un cuarto de su desvío de las 250 sesiones previas."""
    x = pd.Series(np.asarray(x, float)); s = x.rolling(250, min_periods=100).std().shift(1); return np.where(np.abs(x) > .25 * s, np.sign(x), 0.)


def motivos(X, ses, hora=960):
    """Seis votos con lo sabido a `hora` de cada sesión. Los datos diarios son del día anterior; el geopolítico, de ocho días antes."""
    d = lambda k, n, g=1: g * en(X[k], atras(X[k], X[k].p(hora), n), ses); v = cargar_vix_dtb3_causal().set_index("fecha").vc; r = C.leer("real").real10; q = C.leer("geopolitica").riesgo
    x = {"acciones en baja": d("ES", 20, -1), "miedo": C.vispera(np.log(v / v.rolling(20).mean()), ses), "tasa real en baja": -C.vispera(r.diff(20), ses), "dólar en baja": d("6E", 20), "bono en alza": d("ZN", 20), "riesgo geopolítico": C.vispera(np.log(q.rolling(7).mean() / q.rolling(60).mean()), ses, 8)}
    return pd.DataFrame({k: voto(z) for k, z in x.items()}), pd.DataFrame({k: R.causal(z, 250, True) for k, z in x.items()})


def previo(M, x): return np.nan_to_num(M.ayer(x))


def mov(X, ses, k, a, b): return en(X[k], (X[k].p(b) - X[k].p(a)) / X[k].u, ses)


def votan(X, G, b, propio=True):
    s = sum(np.nan_to_num(np.where(np.abs(z := mov(X, G.ses, k, -354, b)) > .1, np.sign(z), 0.)) * g for k, g in REFUGIO.items()); return s + (np.where(np.abs(z := mov(X, G.ses, "GC", -354, b)) > .1, np.sign(z), 0.) if propio else 0)


def reglas(X):
    """nombre -> (lado, entrada, salida, lado de control, entrada de control)."""
    G = X["GC"]; n = len(G.ses); H = {}; P = previo(G, motivos(X, G.ses)[0].sum(axis=1, min_count=1).to_numpy()); c = lambda x: np.full(n, m(x) if isinstance(x, str) else x)
    e = np.full(n, 840); hay = np.zeros(n); e0 = np.full(n, 840); hay0 = np.zeros(n)
    for t in range(840, 510, -1):                                  # hacia atrás: queda la primera vez
        cae = mov(X, G.ses, "ES", t - 30, t) <= -.35; sube = mov(X, G.ses, "GC", t - 30, t) > 0; q = cae & sube; w = cae & ~sube; e[q] = t; hay[q] = 1; e0[w] = t; hay0[w] = 1
    dia = previo(G, mov(X, G.ses, "ES", -354, 955)); H["I1 HUIDA"] = (hay, e, "16:30", hay0, e0); H["I2 DESPUES DEL DERRUMBE"] = ((dia <= -.8) * 1., c(-354), "08:15", (dia > -.8) * 1., c(-354))
    for nom, a, b in (("I3 REFUGIO EN ASIA", -299, "03:00"), ("I4 REFUGIO EN EUROPA", 181, "08:15"), ("I5 REFUGIO EN NUEVA YORK", 496, "15:55")): H[nom] = ((P >= 2) * 1., c(a), b, (P < 2) * 1., c(a))
    for nom, a, b in (("I6 VOTO DE LA MAÑANA", 586, "15:55"), ("I7 VOTO DE MADRUGADA", 181, "08:15")): s = votan(X, G, a); g = np.sign(np.nan_to_num(mov(X, G.ses, "GC", -354, a))); H[nom] = (np.where(np.abs(s) >= 3, np.sign(s), 0.), c(a), b, np.where(np.abs(s) < 3, g, 0.), c(a))
    a = minuto_utc(G.ses, "07:05"); s = np.zeros(n); g = np.zeros(n)
    for t in np.unique(a): q = a == t; z = mov(X, G.ses, "GC", -299, t - 5); g[q] = np.where(np.abs(z) > .3, np.sign(z), 0.)[q]; s[q] = votan(X, G, t - 5, False)[q]
    H["I8 ORO_MADRUGADA ACOMPAÑADA"] = (np.where(g * s > 0, g, 0.), a, "16:30", np.where(g * s <= 0, g, 0.), a); return H


def fila(o, G, ventana, az):
    f = K.resumen(o, "GC", ventana, G.ses[G.ok], az); x = o[o.clase == 1]; z = (x.bruto - x.costo).to_numpy(); y = x.fecha // 10000; return f | dict(impares=z[y % 2 == 1].mean(), pares=z[y % 2 == 0].mean(), desde_2022=z[y >= 2022].mean(), sin_10=np.sort(z)[:-10].mean(), compra=z[x.lado > 0].mean(), vende=z[x.lado < 0].mean() if (x.lado < 0).any() else np.nan)


def intradia(X, antes):
    G = X["GC"]; H = reglas(X); az = np.random.default_rng(30); n = np.arange(len(G.ses)); F, L = [], []
    for k, (w, e, s, v, d) in H.items():
        hm = int(np.median(e[w != 0])) % 1440; ventana = f"{hm // 60:02d}:{hm % 60:02d}-{s}"
        if antes: F.append(dict(regla=k, ventana=ventana, **K.alcanza(G.ses[G.ok & (w != 0)], G.ses[G.ok], "GC", ventana), control=int((G.ok & (v != 0)).sum()), cambian=usa_futuro(lambda k=k: reglas(X)[k][0], list(X.values()), G.ses, e, 6))); print(F[-1], flush=True); continue
        o = pd.concat([B.operar(G, n, a, np.full(len(n), m(s)), g, .75 if k[:2] == "I8" else .5, np.full(len(n), c)) for a, g, c in ((e, w, 1), (d, v, 0))], ignore_index=True); o["tam"] = 1.
        lg, ct = (B.operar(G, n, e, np.full(len(n), m(s)), np.full(len(n), g), .5).set_index("fecha").bruto.reindex(G.ses).to_numpy() for g in (1., -1.)); mide = lambda z, lg=lg, ct=ct: float(np.nanmean(np.where(z > 0, lg, np.where(z < 0, ct, np.nan)))); F.append(dict(regla=k, ventana=ventana, **fila(o, G, ventana, az), p_corrida=K.p_corrida(w, n, mide)[1])); L.append(o.bruto[o.clase == 1])
    if antes: return
    T = pd.DataFrame(F); T["tope_azar_t"] = K.tope_azar(L, az); T.round(4).to_csv(AQ / "INTRADIA.csv", index=False); print(T.round(3).T.to_string())


def juntos(X):
    G = X["GC"]; az = np.random.default_rng(30); F = []; _, crudo = motivos(X, G.ses); crudo = pd.DataFrame({f"motivo {k}": previo(G, z) for k, z in crudo.items()})
    for h in ("03:01", "08:16", "09:46", "11:31"):
        a = m(h); y = (G.p(955) - G.p(a)) / G.u; k = np.flatnonzero(G.ok & np.isfinite(y) & (G.ses >= 20090101)); T = pd.DataFrame(dict(mercado="GC", ses=G.ses[k], minuto=a, lado=1.)); s, e = CM.contexto(X, T, 250); W = pd.concat([s, e, crudo.iloc[k].reset_index(drop=True)], axis=1); an = G.ses[k] // 10000
        j = R.juzgar(W, y[k], an, az, veces=200, aprende_min=800, dia=None); p = pd.Series(j["pronostico"]); med = p.abs().rolling(250, min_periods=60).median().shift(1); w = np.zeros(len(G.ses)); v = np.zeros(len(G.ses)); w[k] = np.where(p.abs() >= med, np.sign(p), 0.); v[k] = np.where(p.abs() < med, np.sign(p), 0.); n = np.arange(len(G.ses)); o = pd.concat([B.operar(G, n, np.full(len(n), a), np.full(len(n), 955), g, .5, np.full(len(n), c)) for g, c in ((w, 1), (v, 0))], ignore_index=True); o["tam"] = 1.
        F.append(dict(regla=f"I9 JUNTOS {h}", corr=j["corr"], p_corr=j["p"], **fila(o, G, f"{h}-15:55", az))); print(h, round(j["corr"], 4), round(j["p"], 3), flush=True)
    T = pd.DataFrame(F); T.round(4).to_csv(AQ / "JUNTOS.csv", index=False); print(T.round(3).T.to_string())


def dias(X):
    """Decide 15:45, cambia de posición 15:55. Fuera de DESC, en un hueco y en un empalme está afuera y paga la salida y la vuelta."""
    G = X["GC"]; n = len(G.ses); az = np.random.default_rng(30); c = G.p(955); sig = np.full(n, np.nan); sig[:-1] = (c[1:] - c[:-1]) / G.u[:-1]; vale = np.zeros(n, bool); vale[:-1] = G.ok[:-1] & G.ok[1:] & G.cont[1:]; vale &= np.isfinite(sig) & (G.ses >= 20090101); costo = np.broadcast_to(B.costo("GC", np.full(n, 955), np.full(n, 955))[0], n) / G.u; P = motivos(X, G.ses, 945)[0].sum(axis=1).to_numpy()
    sube = lambda k, d: en(X[k], atras(X[k], X[k].p(945), d), G.ses) > 0
    S = {f"S1 ORO Y BONOS {d}": sube("GC", d) & sube("ZN", d) for d in (20, 40, 60, 120, 250)} | {f"S2 PUNTAJE {u}": P >= u for u in (1, 2, 3)} | {"S3 PUNTAJE Y TENDENCIA": (P >= 2) & sube("GC", 60)}
    k = np.flatnonzero(vale); T = pd.DataFrame(dict(mercado="GC", ses=G.ses[k], minuto=945, lado=1.)); s, e = CM.contexto(X, T, 250); W = pd.concat([s, e, motivos(X, G.ses, 945)[1].iloc[k].reset_index(drop=True)], axis=1); j = R.juzgar(W, sig[k], G.ses[k] // 10000, az, veces=200, aprende_min=800, dia=None); p = pd.Series(j["pronostico"]); z = np.zeros(n, bool); z[k] = (p > p.rolling(250, min_periods=60).median().shift(1)).to_numpy(); S["S4 JUNTOS"] = z; print("S4 correlación", round(j["corr"], 4), "p", round(j["p"], 3)); S["siempre comprado"] = np.ones(n, bool); an = G.ses // 10000; usd = 10.; F = []
    for nom, w in S.items():
        q = vale & (G.ses >= 20120101) if nom != "S4 JUNTOS" else vale & (G.ses >= int(G.ses[k][p.notna().to_numpy()][0])); w = w & q; giro = np.abs(np.diff(np.r_[0, w.astype(int)])); g = np.where(w, sig, 0.) - giro * costo / 2; gana = sig[w].mean(); base = sig[q].mean(); i = np.flatnonzero(q); nulo = np.array([sig[i][np.roll(w[i], r)].mean() for r in R.corridas(len(i), 500, az)]); x = pd.Series(g[q], G.fecha[q]); u = pd.Series((g * G.u * usd)[q], G.fecha[q]); acum = x.cumsum(); sh = lambda b: float(g[q & b].mean() / g[q & b].std() * 252 ** .5)
        F.append(dict(regla=nom, dias=int(q.sum()), comprado=w[q].mean(), entradas_mes=giro[q].sum() / 2 / (q.sum() / 21), bruto_dia=gana, siempre=base, excedente=gana - base, t_excedente=(gana - base) / sig[w].std() * w.sum() ** .5, p_corrida=(1 + (nulo >= gana).sum()) / 501, sharpe=sh(q), impares=sh(an % 2 == 1), pares=sh(an % 2 == 0), hasta_2019=sh(an < 2020), desde_2020=sh(an >= 2020), desde_2022=sh(an >= 2022), sin_10=np.sort(g[w])[:-10].sum() / w.sum(), peor_caida=float((acum - acum.cummax()).min()), usd_mes_2020=float(u[an[q] >= 2020].sum() / ((an[q] >= 2020).sum() / 21))))
    T = pd.DataFrame(F).round(4); T.to_csv(AQ / "DIAS.csv", index=False); print(T.T.to_string())


if __name__ == "__main__":
    que = sys.argv[2]
    if que != "--antes": exigir_subido(AQ)
    X = {s: B.Mkt(s, Path(sys.argv[1])) for s in B.TODOS if s != "EMD"}; {"--antes": lambda x: intradia(x, True), "intradia": lambda x: intradia(x, False), "juntos": juntos, "dias": dias}[que](X)
