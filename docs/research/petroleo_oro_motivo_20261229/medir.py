"""Ocho ideas de petróleo y oro con motivo previo, una versión de cada una, contra su control. Uso: medir.py CARPETA [control]. Escribe TABLA.csv."""
# K68: ajusta — matrices sin el salto de contrato; la sesión del empalme y la siguiente no se operan. RECORRIDO: el rango de la vela de 10:30 sólo ubica el informe; las operaciones salen de `base.operar`.
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
AQ = Path(__file__).resolve().parent; sys.path[:0] = [str(AQ.parent / "momentum_con_motivo_20261226")]
import base as B
from edgelab.sdk import senales as S
USA = ("CL", "NG", "GC", "ES", "HG", "6E", "ZN"); J = lambda h: h - B.M0; REPS = 2000


def inventarios():
    d = pd.read_csv(AQ / "EIA_SEMANAL.csv"); d.index = pd.to_datetime(d.semana.astype(str)); out = {}
    for s, x in dict(CL=d.crudo + d.nafta + d.destilados, NG=d.gas_bcf).items():
        x = x.dropna(); c = x.diff(); prev = lambda y: pd.concat([y.shift(52 * k) for k in range(1, 6)], axis=1); hist = prev(c); e = c - hist.mean(axis=1).where(hist.notna().sum(axis=1) >= 3); n = prev(x)
        out[s] = pd.DataFrame(dict(z=e / e.rolling(52, min_periods=40).std().shift(1), nivel=x / n.mean(axis=1).where(n.notna().sum(axis=1) >= 3) - 1))
    return out


def vispera(M, x, dias=4):
    """Último valor diario de una fecha estrictamente anterior a la sesión."""
    t = pd.DataFrame(dict(f=M.fecha)); y = x.dropna().rename("v").rename_axis("f").reset_index(); y["f"] = y.f + pd.Timedelta(days=1); return pd.merge_asof(t, y, on="f", tolerance=pd.Timedelta(days=dias - 1)).v.to_numpy()


def informe(M, dia):
    """Sesiones del día de informe con la vela de 10:30 muy por encima de las de 10:15 a 10:28."""
    r = np.asarray(M.H - M.L, float); a, b, k = J(615), J(629), J(630); return (M.fecha.dayofweek == dia) & (r[:, k] > 2 * np.nanmean(r[:, a:b], 1)) & (M.V[:, k] > 3 * M.V[:, a:b].mean(1))


def curva(sym):
    """+1 si en el último cambio de contrato el siguiente estaba más barato (falta petróleo), −1 si estaba más caro. Se usa desde la sesión del cambio."""
    X = S.cargar_con_pasado(sym).S; k = (X.c - X.c_crudo).to_numpy(float); salto = np.r_[0., k[:-1] - k[1:]]; e = pd.Series(np.where(X.empalme.to_numpy(bool) & (np.abs(salto) > 1e-9), np.sign(salto), np.nan)); return -e.ffill().to_numpy()


def cboe(nombre):
    if nombre == "ovx": d = pd.read_csv(AQ / "OVX.csv"); return pd.Series(d.OVX.to_numpy(float), pd.to_datetime(d.DATE, format="%m/%d/%Y"))
    d = S._cboe()[f"{nombre}_close"]; return d


def senales(D, K):
    """(idea, clase 1 = regla o 0 = control, mercado, filas, entrada, salida, lado)"""
    L = []; inv = inventarios(); z0 = lambda x: np.nan_to_num(np.asarray(x, float))
    def f(k, c, s, on, ent, sal, g): g = z0(g); on = np.asarray(on, bool) & (g != 0); L.append((k, c, s, np.flatnonzero(on), ent, sal, g))
    hoy = lambda s, a, desde=960: (D[s].p(a) - D[s].ayer(D[s].p(desde))) / D[s].u; en = lambda s, x, M: pd.Series(x, D[s].ses).reindex(M.ses).to_numpy(float)
    with np.errstate(invalid="ignore"):
        for s, dia, atras in (("CL", 2, 5), ("NG", 3, 6)):
            M = D[s]; q = inv[s].reindex(M.fecha - pd.Timedelta(days=atras)); z = -q.z.to_numpy(); on = informe(M, dia); g1 = np.sign(M.p(636) - M.p(630)); g2 = np.sign(M.p(646) - M.p(630))   # z > 0: menos inventario que lo esperable, sube
            f("1 DATO_CONFIRMA", 1, s, on & (np.abs(z) > 1) & (g1 == np.sign(z)), 636, 868, g1); f("1 DATO_CONFIRMA", 0, s, on & (np.abs(z) < .5) & (g1 == np.sign(z)), 636, 868, g1)
            f("2 DATO_DESMENTIDO", 1, s, on & (np.abs(z) > 1) & (g2 == -np.sign(z)), 646, 868, g2); f("2 DATO_DESMENTIDO", 0, s, on & (np.abs(z) < .5) & (g2 == -np.sign(z)), 646, 868, g2)
            niv = inv[s].nivel.copy(); niv.index = niv.index + pd.Timedelta(days=atras); est = -np.sign(vispera(M, niv, 9)); c = M.p(960); r = M.ayer((c - M.ayer(c)) / M.u); fu = np.abs(r) > .5
            f("3 ESCASEZ", 1, s, fu & (est == -np.sign(r)), 541, 868, -np.sign(r)); f("3 ESCASEZ", 0, s, fu & (est == np.sign(r)), 541, 868, -np.sign(r))
            if s == "CL": f("4 CURVA", 1, s, fu & (K == -np.sign(r)), 541, 868, -np.sign(r)); f("4 CURVA", 0, s, fu & (K == np.sign(r)), 541, 868, -np.sign(r))
        for k, s, v, ent, sal in (("5 SUSTO_DE_OFERTA", "CL", "ovx", 541, 868), ("6 SUSTO_EN_ORO", "GC", "gvz", 501, 808)):
            M = D[s]; x = cboe(v); dv = vispera(M, x.diff()); c = M.p(960); r = M.ayer((c - M.ayer(c)) / M.u); f(k, 1, s, (r > .75) & (dv > 0), ent, sal, -np.ones(len(r))); f(k, 0, s, (r > .75) & (dv < 0), ent, sal, -np.ones(len(r)))
        M = D["GC"]; r, e, b = hoy("GC", 600), en("6E", hoy("6E", 600), M), en("ZN", hoy("ZN", 600), M); g = np.sign(r); f("7 ORO_SIN_MOTIVO", 1, "GC", (np.abs(r) > .3) & (np.sign(e) == -g) & (np.sign(b) == -g), 601, 808, g); f("7 ORO_SIN_MOTIVO", 0, "GC", (np.abs(r) > .3) & (np.sign(e) == g) & (np.sign(b) == g), 601, 808, g)
        M = D["CL"]; r, e, b = hoy("CL", 600, 870), en("ES", hoy("ES", 600, 870), M), en("HG", hoy("HG", 600, 870), M); g = np.sign(r); j = (g * e > .25) & (g * b > .25); f("8 DEMANDA", 1, "CL", (np.abs(r) > .5) & j, 601, 868, g); f("8 DEMANDA", 0, "CL", (np.abs(r) > .5) & ~j & np.isfinite(e + b), 601, 868, g)
    return L


def operar(D, L):
    T = pd.concat([B.operar(D[s], i, a, b, g[i], 1.0, c).assign(idea=k) for k, c, s, i, a, b, g in L], ignore_index=True); T["n"] = T.bruto - T.costo; T["y"] = T.fecha // 10000; return T


def control(D, K, T):
    """Altera todo precio desde cada hora de decisión en sesiones salteadas: ninguna señal de esas sesiones puede cambiar."""
    for corte, ideas in ((501, "6"), (541, "345"), (601, "78"), (636, "1"), (646, "2")):
        E = {}; fs = np.unique(T.fecha)[::9]
        for s in D:
            M = B.Mkt(s, Path(sys.argv[1])); i = np.isin(M.ses, fs)
            for k in "OHLCFV": z = np.array(getattr(M, k)); z[np.ix_(i, np.arange(J(corte) - (corte in (601,)) * 0, z.shape[1]))] *= 1.03; setattr(M, k, z)
            E[s] = M
        U = operar(E, senales(E, K)); h = lambda A: set(map(tuple, A[A.fecha.isin(fs) & A.idea.str[0].isin(list(ideas))][["idea", "clase", "sym", "fecha", "lado"]].to_numpy())); print(f"{corte // 60}:{corte % 60:02d} ideas {ideas}: revisadas {len(h(T))}, distintas {len(h(T) ^ h(U))}")


def main():
    d = Path(sys.argv[1]); D = {s: B.Mkt(s, d) for s in USA}; K = curva("CL"); T = operar(D, senales(D, K)); assert not T.est.any() or print("con costo estimado:", T[T.est].sym.unique())
    if len(sys.argv) > 2: return control(D, K, T)
    a = T[T.clase == 1]; ds = np.unique(a.fecha); C = np.random.default_rng(29).choice([-1., 1.], (REPS, len(ds))); F, Z = [], []
    def tm(x): g = x.groupby("fecha").bruto.agg(["sum", "size"]); X = C[:, np.searchsorted(ds, g.index)] * g["sum"].to_numpy(); m = X.sum(1) / g["size"].sum(); return X.sum(1) / np.sqrt(((X - m[:, None] * g["size"].to_numpy()) ** 2).sum(1))
    for k, x in [*T.groupby("idea"), ("LAS OCHO JUNTAS", T)]:
        p, c = x[x.clase == 1], x[x.clase == 0]; F.append(dict(idea=k, ops=len(p), mes=p.fecha.nunique() / 144, bruto=p.bruto.mean(), t_bruto=B.t_dia(p.bruto, p.fecha), costo=p.costo.mean(), neto=p.n.mean(), t_neto=B.t_dia(p.n, p.fecha), control=c.bruto.mean(), ops_control=len(c), pares=p.n[p.y % 2 == 0].mean(), impares=p.n[p.y % 2 == 1].mean(), desde_2020=p.n[p.y >= 2020].mean(), **{s: p.n[p.sym == s].mean() for s in ("CL", "NG", "GC")}))
        if k[0].isdigit(): Z.append(tm(p))
    F = pd.DataFrame(F); mx = np.max(Z, 0); F["p_mejor_de_8"] = [(mx >= t).mean() for t in F.t_bruto]; F.round(4).to_csv(AQ / "TABLA.csv", index=False); pd.set_option("display.width", 260); pd.set_option("display.max_columns", 40); print(F.round(3).to_string(index=False)); print("tope 95 % del mejor de ocho", round(float(np.quantile(mx, .95)), 2), "| curva: sesiones con falta", round(float((K > 0).mean()), 2))


if __name__ == "__main__": main()
