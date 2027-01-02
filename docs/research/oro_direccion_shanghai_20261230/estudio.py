"""K68: ajusta — matrices de base.py; la prima china usa el precio crudo del contrato y se mide contra su propia mediana de 20 días. Qué decide la dirección del oro en los saltos de volumen de Shanghái.
Uso: estudio.py MATRICES [--antes]. Con --antes cuenta factores y prueba que no usan futuro, sin mirar ganancias. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
from edgelab.sdk import barrido as R, causa as K, china as C, cot, datos, flujos_publicos as P, senales as S  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402
from edgelab.sdk.tanda import exigir_subido, minuto_utc  # noqa: E402
VENTANAS = (5, 15, 30, 60, 90, 120, 180, 240); SALE = S.minuto("08:15")
MOMENTOS = {"ANTES_0230": ("05:30", 0), "DESPUES_0230": ("05:30", 6), "ANTES_2200": ("01:00", 0)}      # hora UTC del salto y minutos después en que se decide

MOTIVOS = {"prima china, mañana de hoy": 1, "prima china, tarde de ayer": 1, "GC desde la referencia china": 1, "GC volumen firmado 120m": 1, "yuan 5d": 1, "AU0 interés abierto con el signo del día": 1, "GLD toneladas 1d": 1, "tasa real 10a 1d": -1}      # signo esperado, escrito antes de medir


def en(M, m, F=None): F = np.asarray(M.F) if F is None else F; j = m - S.M0 - 1; q = (j >= 0) & (j < F.shape[1]); return np.where(q, F[np.arange(len(m)), np.clip(j, 0, F.shape[1] - 1)], np.nan).astype(float)      # último precio antes del minuto


def diario(ses):
    """Lo que se publica una vez por día: (con signo, estados)."""
    v = lambda x, d=1: C.vispera(x, ses, d); s, e = {}, {}
    for n in ("AU0", "AG0", "CU0"):
        x = C.leer(n); q = x.liquida > 0; dp = np.log(x.cierra / x.liquida.where(q)); io, vol = np.log(x.interes).diff().clip(-.2, .2), np.log(x.volumen.where(x.volumen > 0)); cu = np.log(x.cierra / x.abre)
        s |= {f"{n} cierre contra liquidación": v(dp), f"{n} de apertura a cierre": v(cu), f"{n} interés abierto con el signo del día": v(io * np.sign(cu)), f"{n} volumen con el signo del día": v((vol - vol.rolling(20).mean()) * np.sign(cu))}
        e |= {f"{n} interés abierto": v(io), f"{n} volumen": v(vol - vol.rolling(20).mean()), f"{n} rango": v(np.log(x.alto / x.bajo))}
    y = np.log(C.leer("yuan").yuan); r = C.leer("real")
    for k in (1, 5, 20): s[f"yuan {k}d"] = v(y.diff(k)); s[f"tasa real 10a {k}d"] = v(r.real10.diff(k)); s[f"tasa real 5a {k}d"] = v(r.real5.diff(k))
    g = P.gld(); s |= {f"GLD toneladas {k}d": v(np.log(g.toneladas).diff(k), 2) for k in (1, 5, 20)}; s["GLD prima"] = v(g.prima, 2)
    for m in ("GC", "SI", "HG"):
        for c in ("especulador", "institucional"): z = cot.cambio_z(m, c); z.index = z.index.strftime("%Y%m%d").astype(int); s[f"COT {m} {c}"] = v(z)
    z = datos.cargar_vix_dtb3_causal().set_index("fecha"); s["VIX 1d"] = v(np.log(z.vc).diff()); s["VIX 5d"] = v(np.log(z.vc).diff(5)); e["VIX"] = v(np.log(z.vc)); e["tasa real"] = v(r.real10); e["GLD prima nivel"] = v(g.prima, 2)
    ref = C.leer("referencia"); s["referencia china tarde contra mañana, ayer"] = v(np.log(ref.pm / ref.am)); return s, e


def factores(X, salto, espera, D, q):
    """Una fila por sesión de GC con lo conocido antes de `salto + espera`. `D` es `diario` y `q` el escalón de contrato de GC."""
    G = X["GC"]; ses, u = G.ses, G.u; v = minuto_utc(ses, salto); s, e = {}, {}; f = pd.to_datetime(ses.astype(str))
    pone = lambda M, x: pd.Series(x, M.ses).reindex(ses).to_numpy(float)
    for n, M in X.items():
        w = minuto_utc(M.ses, salto) + espera; y = np.asarray(M.p(960)); a = en(M, w); hoy = (y - M.ayer(y)) / M.u; prev = M.ayer(hoy)
        for k in VENTANAS: s[f"{n} {k}m"] = pone(M, (a - en(M, w - k)) / M.u)
        s[f"{n} desde las 18"] = pone(M, (a - M.p(S.minuto("18:06"))) / M.u); s[f"{n} desde las 16 de ayer"] = pone(M, (a - M.ayer(y)) / M.u); s[f"{n} día previo"] = pone(M, prev); s[f"{n} tarde previa"] = pone(M, M.ayer((y - M.p(720)) / M.u)); s[f"{n} de noche previa"] = pone(M, M.ayer((M.p(500) - M.p(S.minuto("18:06"))) / M.u))
        for k in (5, 20): s[f"{n} {k}d"] = pone(M, pd.Series(prev).fillna(0).rolling(k).sum().to_numpy())
        if espera: b = minuto_utc(M.ses, salto); s[f"{n} en el salto"] = pone(M, (a - en(M, b)) / M.u)
    F, V = np.asarray(G.F), np.asarray(G.V); i = np.arange(len(ses)); t = v + espera; a = en(G, t); paso = np.sign(np.diff(F, axis=1, prepend=np.nan)); firmado = np.nan_to_num(paso) * V
    def bloque(x, k, fun): return fun(np.column_stack([np.where(t - j - S.M0 >= 0, x[i, np.maximum(t - j - S.M0, 0)], np.nan) for j in range(1, k + 1)]).astype(float), axis=1)
    with np.errstate(all="ignore"):
        for k in (15, 60, 120):
            tot = bloque(V, k, np.nansum); s[f"GC volumen firmado {k}m"] = bloque(firmado, k, np.nansum) / np.maximum(tot, 1); hi, lo = bloque(F, k, np.nanmax), bloque(F, k, np.nanmin); s[f"GC lugar en el rango {k}m"] = (2 * a - hi - lo) / np.maximum(hi - lo, 1e-9); e[f"rango GC {k}m"] = (hi - lo) / u; e[f"volumen GC {k}m"] = np.log1p(tot)
        w = 960 - S.M0; ah, al, ac = (G.ayer(z) for z in (np.nanmax(F[:, 500 - S.M0:w], 1), np.nanmin(F[:, 500 - S.M0:w], 1), G.p(960))); s |= {"GC contra el máximo de ayer": (a - ah) / u, "GC contra el mínimo de ayer": (a - al) / u, "GC contra el medio de ayer": (a - (ah + al) / 2) / u}
        if espera: vv = bloque(V, espera, np.nansum); s["GC salto por su volumen"] = s["GC en el salto"] * np.log1p(vv); e["volumen del salto"] = np.log1p(vv) - np.log1p(bloque(V, 60, np.nansum))
    for p in ("SI", "HG", "6E", "6J", "NKD", "ZN"): s[f"GC menos {p} 120m"] = s["GC 120m"] - s[f"{p} 120m"]
    ds, de = D; s |= ds; e |= de; yu = C.vispera(C.leer("yuan").yuan, ses); ref = C.leer("referencia")
    crudo = lambda m: en(G, m) + q; am = minuto_utc(ses, "02:15") if salto == "05:30" else None
    pm = C.vispera(np.log(ref.pm), ses) - np.log(yu / C.ONZA) - np.log(G.ayer(crudo(minuto_utc(ses, "06:15")))); d1 = lambda x: x - pd.Series(x).rolling(20, min_periods=10).median().shift(1).to_numpy(); s["prima china, tarde de ayer"] = d1(pm); e["prima china nivel"] = pm
    if am is not None: h = pd.Series(np.log(ref.am)).reindex(ses).to_numpy() - np.log(yu / C.ONZA) - np.log(crudo(am)); s["prima china, mañana de hoy"] = d1(h); s["prima china, cambio desde ayer"] = h - pm; s["GC desde la referencia china"] = (a - en(G, am)) / u
    abre = C.abre_china(ses); n = pd.Series(abre).rolling(5).sum().to_numpy(); e["China opera"] = np.where(abre > 0, 1., -8.); e["China recién vuelve"] = np.where((abre > 0) & (pd.Series(abre).shift(1) == 0).to_numpy(), 8., 0.)
    for k in range(5): s[f"día {k}"] = (f.dayofweek == k) * 1.
    for k in range(1, 13): s[f"mes {k}"] = (f.month == k) * 1.
    s["primeros días del mes"] = (f.day <= 5) * 1.; s["últimos días del mes"] = (f.day >= 26) * 1.; e["año"] = np.arange(len(ses)) * 1.; fijos = [c for c in s if c.startswith(("día ", "mes ", "primeros", "últimos"))]; ex = {"China opera", "China recién vuelve"}
    s = {c: x for c, x in s.items() if np.isfinite(np.asarray(x, float)).mean() > .3}; A = pd.DataFrame({c: (np.asarray(x, float) if c in fijos and "previo" not in c else R.causal(x, signo=True)) for c, x in s.items()}, index=ses); E = pd.DataFrame({c: (np.asarray(x) if c in ex else R.causal(x)) for c, x in e.items() if c != "año"}, index=ses); return A, E


def objetivos(G, salto, espera):
    t = minuto_utc(G.ses, salto) + espera; a = en(G, t); return {"120 minutos": (en(G, t + 120) - a) / G.u, "hasta las 08:15": (np.asarray(G.p(SALE)) - a) / G.u}


def sin_futuro(X, D, q, salto, espera, n=6):
    """Cambia todos los precios y volúmenes desde la decisión en adelante en `n` días y recalcula: la fila de ese día no puede moverse."""
    base = pd.concat(factores(X, salto, espera, D, q), axis=1); az = np.random.default_rng(3); G = X["GC"]; mal = 0
    for i in az.choice(np.flatnonzero(G.ok & (G.ses > 20170101)), n, replace=False):
        Y = {}
        for s, M in X.items():
            N = object.__new__(type(M)); N.__dict__.update(M.__dict__); j = int(np.searchsorted(M.ses, G.ses[i])); N.F, N.V = np.array(M.F), np.array(M.V); N.F[j + 1:] *= 1.1; N.V[j + 1:] = 7
            if j < len(M.ses) and M.ses[j] == G.ses[i]: c = int(minuto_utc([G.ses[i]], salto)[0]) + espera - S.M0; N.F[j, c:] *= 1.1; N.V[j, c:] = 7
            Y[s] = N
        mal += int(not np.allclose(pd.concat(factores(Y, salto, espera, D, q), axis=1).iloc[i], base.iloc[i], atol=1e-6))
    return mal


def principal(d, solo):
    if not solo: exigir_subido(AQ)
    X = {s: B.Mkt(s, d) for s in B.TODOS if s != "EMD"}; G = X["GC"]; D = diario(G.ses); q = corrimiento(S.cargar_con_pasado("GC")); az = np.random.default_rng(30); J, L, H = [], [], []
    for m, (salto, espera) in MOMENTOS.items():
        A, E = factores(X, salto, espera, D, q); Z = pd.concat([A, R.cruces(A, E)], axis=1)
        if solo: print(m, f"{A.shape[1]} factores, {E.shape[1]} estados, {Z.shape[1]} en total; días {int(G.ok.sum())}; cambian con futuro: {sin_futuro(X, D, q, salto, espera)} de 6; vacíos: {[c for c in A if (A[c] != 0).mean() < .05]}", flush=True); continue
        for h, y in objetivos(G, salto, espera).items():
            k = G.ok & np.isfinite(y) & (G.ses >= 20090101); x = Z[k]; T, j = R.barrer(x, y[k], az, 300, dia=None); solos = R.barrer(A[k], y[k], az, 300, dia=None)[1]; o = R.eligen_afuera(x, y[k], G.ses[k] // 10000 % 2 == 1, az, dia=None)
            J.append(dict(momento=m, sale=h, dias=int(k.sum()), **j, solos_mejor_t=solos["mejor_t"], solos_tope=solos["tope_azar"], solos_p=solos["p_conjunto"], **o)); print({a: round(b, 3) if isinstance(b, float) else b for a, b in J[-1].items()}, flush=True)
            for n, g in MOTIVOS.items():
                if n in A and h == "hasta las 08:15": z = A[n][k].to_numpy(); an = G.ses[k] // 10000; t = lambda w: g * float(R._tes(z[w][:, None], y[k][w][:, None], 1)[0, 0]); H.append(dict(momento=m, factor=n, espera=g, dias=int((z != 0).sum()), t=t(z != 0), t_impares=t((z != 0) & (an % 2 == 1)), t_pares=t((z != 0) & (an % 2 == 0)), t_2020=t((z != 0) & (an >= 2020))))
            T = T.head(25).copy(); c = (0.692 / G.u)[k]
            for r in T.index:
                w, g = x[T.factor[r]].to_numpy(), np.sign(T.t[r]); a = np.quantile(np.abs(w[w != 0]), .5); lado = np.where(np.abs(w) >= a, np.sign(w) * g, 0.); b = lado * y[k]; s = lado != 0; an = G.ses[k] // 10000
                T.loc[r, ["ops", "bruto", "neto", "neto_impares", "neto_pares", "neto_2020"]] = [s.sum(), b[s].mean(), (b - c)[s].mean(), (b - c)[s & (an % 2 == 1)].mean(), (b - c)[s & (an % 2 == 0)].mean(), (b - c)[s & (an >= 2020)].mean()]
            L.append(T.assign(momento=m, sale=h))
    if not solo: pd.DataFrame(J).round(4).to_csv(AQ / "CONJUNTO.csv", index=False); H = pd.DataFrame(H).round(3); H.to_csv(AQ / "MOTIVOS.csv", index=False); print(H.to_string()); T = pd.concat(L); T.round(4).to_csv(AQ / "MEJORES.csv", index=False); print(T.groupby(["momento", "sale"]).head(6).round(3).to_string())


if __name__ == "__main__": principal(Path(sys.argv[1]), "--antes" in sys.argv)
