"""K68: ajusta — matrices de base.py; entra y sale en la misma sesión. Caja del Tesoro y ETF de oro. Uso: medir.py MATRICES [--cuenta | --futuro] -> TABLA.csv y REPLICAS.csv. Sólo DESC."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import causa as K, flujos_publicos as P
AQ = Path(__file__).resolve().parent; _s = spec_from_file_location("base_mom", AQ.parent / "momentum_con_motivo_20261226/base.py"); B = module_from_spec(_s); sys.modules["base_mom"] = B; _s.loader.exec_module(B)
REGLAS = {"caja": (572, 955, 0, "09:32-15:55"), "caja_favor": (601, 955, 600, "10:01-15:55"), "subasta": (785, 955, 0, "13:05-15:55"), "gld": (500, 808, 0, "08:20-13:28"), "gld_favor": (501, 808, 500, "08:21-13:28"), "prima": (-330, 500, 0, "18:30-08:20")}      # entrada, salida, hora en que se mira el precio
IDEAS = {"1 LIQUIDACION": ("RTY", "caja"), "2 LIQUIDACION a favor": ("RTY", "caja_favor"), "3 DESPUES DE SUBASTA": ("RTY", "subasta"), "4 ORO ENTRA SALE": ("GC", "gld"), "5 ORO ENTRA SALE a favor": ("GC", "gld_favor"), "6 PRIMA DEL ETF": ("GC", "prima")}
REPLICAS = {**{f"{n} en {s}": (s, q) for s in ("ES", "NQ", "YM") for n, q in ((1, "caja"), (2, "caja_favor"), (3, "subasta"))}, **{f"{n} en SI": ("SI", q) for n, q in ((4, "gld"), (5, "gld_favor"), (6, "prima"))}}


def tercios(x, n):
    """+1 en el tercio alto y −1 en el bajo contra los n datos previos, sin contar el de hoy."""
    g = x.shift(1).rolling(n, min_periods=n // 2); return pd.Series(np.where(x > g.quantile(2 / 3), 1., np.where(x < g.quantile(1 / 3), -1., 0.)), x.index)


def lados(ses, que):
    """Lado crudo de cada sesión, sin mirar precios de futuros: 0 si no hay señal."""
    if que.startswith("caja"): return -tercios(P.caja(P.tesoro()), 120).reindex(ses).fillna(0.).to_numpy()
    if que == "subasta": return np.isin(ses, P.subastas_largas(P.tesoro())).astype(float)
    g = P.gld(); s = tercios(g.prima, 60) if que == "prima" else np.sign(g.toneladas.pct_change()).where(g.toneladas.pct_change().abs() > .001, 0.)
    k = np.searchsorted(s.index.to_numpy(), ses, side="left") - 1; f = lambda z: pd.to_datetime(pd.Series(z).astype(str)); v = (k >= 0) & ((f(ses) - f(s.index.to_numpy()[np.maximum(k, 0)])).dt.days <= 5).to_numpy(); return np.where(v, s.to_numpy()[k], 0.)


def tablero(M, que):
    """Bruto y costo de comprar y de vender en cada sesión, y qué lado admite el precio al mirar."""
    ent, sal, mira, _ = REGLAS[que]; T = []
    for g in (1., -1.): x = B.operar(M, np.arange(len(M.ses)), ent, sal, np.full(len(M.ses), g), .5); T.append(x.set_index("fecha")[["bruto", "costo", "u"]].reindex(M.ses))
    x = (M.p(mira) - M.ayer(M.p(960))) / M.u if mira else None; return T[0], T[1], x


def elegir(w, x): return np.where(w * x > .2, w, 0.) if x is not None else w


def correr(M, que):
    a, b, x = tablero(M, que); w = lados(M.ses, que); s = elegir(w, x); br = np.where(s > 0, a.bruto, b.bruto); q = (s != 0) & np.isfinite(br)
    e = pd.DataFrame(dict(fecha=M.ses, clase=1, bruto=br, costo=np.where(s > 0, a.costo, b.costo), u=a.u.to_numpy(), tam=1.))[q].reset_index(drop=True)
    def mide(v):
        z = elegir(v, x); r = np.where(z > 0, a.bruto, np.where(z < 0, b.bruto, np.nan)); return float(np.nanmean(r)) if np.isfinite(r).any() else np.nan
    return e, K.p_corrida(w, np.arange(len(w)), mide)[1], int((s[q] > 0).sum())


def futuro(dir_):
    """Alterar los precios desde la hora en que se mira no puede cambiar ningún lado de esa sesión."""
    d = n = 0
    for s, que in IDEAS.values():
        mira = REGLAS[que][2]
        if not mira: continue                                    # sin precio en la señal no hay qué alterar
        M = B.Mkt(s, dir_); w = lados(M.ses, que); a = elegir(w, tablero(M, que)[2]); m = B.Mkt(s, dir_); F = np.array(m.F); F[:, mira - B.M0:] *= 1.5; ay = M.p(960); v = m.p; m.F = F; m.p = lambda h: ay if h == 960 else v(h); b = elegir(w, (m.p(mira) - m.ayer(m.p(960))) / m.u); d += int((a != b).sum()); n += len(a)
    return d, n


def tabla(I, dir_, az):
    F, L = [], []
    for k, (s, que) in I.items():
        M = B.Mkt(s, dir_); e, p, c = correr(M, que); r = K.resumen(e, s, REGLAS[que][3], M.ses[M.ok], az); r.pop("n_control"); r.pop("control_bruto"); r["p_causa"] = p; F.append(dict(idea=k, compras=c, **r)); L.append(e.bruto)
    return pd.DataFrame(F), L


def main():
    dir_ = Path(sys.argv[1]); az = np.random.default_rng(30)
    if "--futuro" in sys.argv: print("lados distintos al alterar el precio de hoy, y sesiones miradas:", *futuro(dir_)); return
    if "--cuenta" in sys.argv:
        for k, (s, que) in IDEAS.items(): M = B.Mkt(s, dir_); w = elegir(lados(M.ses, que), tablero(M, que)[2]); print(k, K.alcanza(M.ses[M.ok & (w != 0)], M.ses[M.ok], s, REGLAS[que][3]))
        return
    T, L = tabla(IDEAS, dir_, az); T["tope_azar_t"] = K.tope_azar(L, az); T.round(4).to_csv(AQ / "TABLA.csv", index=False); print(T.round(3).T.to_string()); R, _ = tabla(REPLICAS, dir_, az); R.round(4).to_csv(AQ / "REPLICAS.csv", index=False); print(R.round(3).T.to_string())


if __name__ == "__main__": main()
