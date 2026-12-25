"""Segunda ronda: volumen, máximos y mínimos por minuto, e índices de fuera de EE. UU. por minuto. Sólo DESC."""
from flujos import *

F14 = "ES NQ YM RTY EMD CL NG GC SI HG ZN ZB 6E 6B".split()
OHLCV = N3 / "ohlcv"; OHLCV.mkdir(exist_ok=True); IDX = N3 / "idx"; IDX.mkdir(exist_ok=True)
IMPAR = lambda s: (np.asarray(s) // 10000) % 2 == 1


@functools.lru_cache(3)
def completo(sym):
    """dict O,H,L,C,V [sesión × minuto] en las mismas filas que panel(sym)."""
    f = OHLCV / f"{sym}.npz"
    if not f.exists():
        from edgelab.sdk.senales import cargar
        M = cargar(sym, ("DESC",)); assert (M.ses == panel(sym).ses).all()
        np.savez_compressed(f, **{k: getattr(M, k)[:, :NM].astype("f4") for k in "OHLCV"})
    z = np.load(f); return {k: z[k] for k in "OHLCV"}


@functools.lru_cache(None)
def volcum(sym):
    """Volumen acumulado desde 18:00 hasta cada media hora T (velas con etiqueta < T) y su media de 20 sesiones previas."""
    f = N3 / f"vc_{sym}.npz"
    if not f.exists():
        V = np.nan_to_num(completo(sym)["V"]).cumsum(1); T = np.arange(-330, 1016, 15); np.savez_compressed(f, v=V[:, T - M0 - 1], T=T)
    z = np.load(f); v = pd.DataFrame(z["v"], columns=z["T"]); v = v.where(v > 0); return v, v / v.rolling(20, min_periods=10).mean().shift(1)


RUTA = dict(DAX=("m1dk/DEUIDXEUR-M1-.csv", "Europe/Berlin", 9, 0, 17, 30), CAC=("dukascopy_m1/FRAIDXEUR_m1.parquet", "Europe/Paris", 9, 0, 17, 30), NIK=("dukascopy_m1/JPNIDXJPY_m1.parquet", "Asia/Tokyo", 9, 0, 15, 0),
            FTSE=("dukascopy_m1/GBRIDXGBP_m1.parquet", "Europe/London", 8, 0, 16, 30), ASX=("dukascopy_m1/AUSIDXAUD_m1.parquet", "Australia/Sydney", 10, 0, 16, 0))


class Local:
    """Índice en su hora local: P[día, minuto del día 0-1439] (medio, apertura), sp = spread en pb por minuto, u = rango medio de su sesión en 20 días previos."""


@functools.lru_cache(None)
def local(nombre):
    ruta, tz, h1, m1, h2, m2 = RUTA[nombre]; f = IDX / f"{nombre}.npz"
    if not f.exists():
        D = Path("/home/user/EdgeLab/data") / ruta
        if ruta.endswith("csv"):
            d = pd.read_csv(D, usecols=["Date", "Time", "Open"]); t = pd.to_datetime(d.Date.astype(str) + " " + d.Time) - pd.Timedelta(hours=7)   # sello de la fuente = hora de NY + 7
            d = pd.DataFrame(dict(t=t.dt.tz_localize("America/New_York", ambiguous="NaT", nonexistent="NaT"), o=d.Open, sp=np.nan)).dropna(subset=["t"])
        else:
            d = pd.read_parquet(D, columns=["time_utc_ns", "bid_open", "ask_open"]); o = (d.bid_open + d.ask_open) / 2
            d = pd.DataFrame(dict(t=pd.to_datetime(d.time_utc_ns, utc=True), o=o, sp=(d.ask_open - d.bid_open) / o * 1e4))
        ny = d.t.dt.tz_convert("America/New_York").dt.tz_localize(None); ses = (ny + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int)
        loc = d.t.dt.tz_convert(tz).dt.tz_localize(None); dia = loc.dt.strftime("%Y%m%d").astype(int); m = (loc.dt.hour * 60 + loc.dt.minute).to_numpy()
        B = {s: a5_bloque(int(s)) == "DESC" for s in set(ses) | set(dia)}; k = ses.map(B).to_numpy() & dia.map(B).to_numpy() & (dia.to_numpy() < 20260930)
        q, i = np.unique(dia.to_numpy()[k], return_inverse=True); P = np.full((len(q), 1440), np.nan, "f4"); S = P.copy(); P[i, m[k]] = d.o.to_numpy()[k]; S[i, m[k]] = d.sp.to_numpy()[k]
        np.savez_compressed(f, q=q, P=P, S=S)
    z = np.load(f); L = Local(); L.q, L.P, L.S = z["q"], z["P"].astype("f8"), z["S"]; L.a, L.z = h1 * 60 + m1, h2 * 60 + m2; L.nombre, L.n = nombre, len(L.q)
    W = L.P[:, L.a:L.z]; bien = np.isfinite(W).mean(1) > .8; L.q, L.P, L.S = L.q[bien], L.P[bien], L.S[bien]; L.n = len(L.q); W = L.P[:, L.a:L.z]
    r = np.nanmax(W, 1) - np.nanmin(W, 1); L.u = pd.Series(r).rolling(20, min_periods=8).mean().shift(1).to_numpy(); d = pd.to_datetime(L.q.astype(str)); L.cont = np.r_[False, (d[1:] - d[:-1]) <= pd.Timedelta(days=4)]
    return L


def lpx(L, m, espera=5):
    o = np.full(L.n, np.nan)
    for k in range(espera): o = np.where(np.isnan(o), L.P[:, m + k], o)
    return o


def lop(L, ent, sal, lado, atraso=0):
    """Operación en un índice local. Costo: 1,25 × spread propio (mediana del mes a esa hora) + 0,6 pb; DAX, sin spread en la fuente, 2 pb."""
    a, b = lpx(L, ent + atraso), lpx(L, sal); lado = np.nan_to_num(np.asarray(lado, float)); g = lado * (b - a) / L.u
    s = pd.Series(np.nanmedian(np.c_[L.S[:, ent:ent + 10], L.S[:, sal:sal + 10]], 1) if L.nombre != "DAX" else np.full(L.n, np.nan)); s = s.groupby(L.q // 100).transform("median").to_numpy()
    pb = np.where(np.isfinite(s), 1.25 * s + .6, 2.0); c = pb * 1e-4 * a / L.u; k = (lado != 0) & np.isfinite(g) & (L.u > 0) & (np.abs(b / a - 1) < .15)
    return pd.DataFrame(dict(sym=L.nombre, ses=L.q[k], g=g[k], c=c[k], pts=(b - a)[k] * lado[k]))


def ver(T, orden="bruto", n=60):
    T = pd.DataFrame(T); print(T.sort_values(orden, ascending=False).head(n).to_string(index=False))
