#!/usr/bin/env python3
"""Gestión de la canasta CRIPTO_COMBO, sólo DESC. 14 variantes fijadas antes de mirar; ninguna cambia la señal.

Motor único en velas de 4 horas: posición = 0,5 x pesos diarios de ayer + 0,5 x pesos de 4 h de la vela previa. Costo 10 pb por lado sobre todo lo que se
mueve, incluida la cobertura; funding diario real. Toda regla decide con datos hasta la vela anterior
y sólo de días DESC: los otros días quedan vacíos (los pesos de la señal sí son los congelados, que se calientan con toda la historia).
Exposición (E): cuánto llevar. Moneda (M): qué hacer con cada una. Cobertura (C): con qué se cubre.
Placebo de E: el mismo calendario de exposición corrido en el tiempo (200 corrimientos). Placebo de M: la misma regla disparada en monedas al azar de la misma
vela y el mismo lado (40 sorteos). C se compara con la canasta original. p_no_mejora: bootstrap por meses de la diferencia de Sharpe."""
import multiprocessing as mp
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; ROOT = AQUI.parents[2]; sys.path[:0] = [str(ROOT)]
from edgelab.holdout import a5_bloque  # noqa: E402

rng = np.random.default_rng(20261224); COSTO = 10e-4
L1, L4 = pickle.load(open(ROOT / "data/cripto_tope_1m/pesos.pkl", "rb"))["sin_tope"]          # lo escribe cripto_tope_moneda_20261224/medir.py
G = L4["W"].index; COL = sorted(set(L1["W"].columns) | set(L4["W"].columns)); w1 = L1["W"].reindex(columns=COL).fillna(0.0); w4 = L4["W"].reindex(columns=COL).fillna(0.0)
C = L4["C"].reindex(columns=COL); falta = [c for c in COL if C[c].notna().sum() == 0]; C[falta] = L1["C"].reindex(columns=falta).set_axis(L1["C"].index + pd.Timedelta(hours=20)).reindex(G).ffill(limit=6)
W1 = w1.shift(1).reindex(G.normalize()).set_axis(G).fillna(0.0); P0 = (0.5 * W1 + 0.5 * w4.shift(1).fillna(0.0)).to_numpy()                      # posición que se tiene DURANTE la vela
R = C.ffill(limit=18).pct_change(fill_method=None).fillna(0.0).clip(-.95, 2.5).to_numpy(); FU = np.zeros_like(R)
for j, s in enumerate(COL):
    f = ROOT / f"data/crypto_binance_pit_1d/{s}_1d_funding.parquet"
    if f.exists(): q = pd.read_parquet(f, columns=["funding"]).funding; q.index = q.index.tz_localize(None) if q.index.tz is not None else q.index; FU[:, j] = q.reindex(G.normalize()).fillna(0.0).to_numpy() / 6
dn = G.normalize(); VIS = dn.isin([d for d in dn.unique() if a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC"]); OK = VIS & (G >= "2022-01-01"); CV = C.where(pd.Series(VIS, G), axis=0); RV = np.where(VIS[:, None], R, 0.0)
N0 = max(int(np.argmax(OK)) - 1, 0)          # antes de esta vela no se mide nada
b = COL.index("BTCUSDT"); et = COL.index("ETHUSDT"); lag = lambda x, n=1: pd.DataFrame(x).shift(n).fillna(0.0).to_numpy()

NETO = (R - FU)[N0:]


def pnl(P, det=False):
    Q = P[N0:]; ok = OK[N0:]; t = np.abs(np.diff(Q, axis=0, prepend=np.zeros((1, P.shape[1])))).sum(1); x = np.einsum("ij,ij->i", Q, NETO) - t * COSTO
    s = pd.Series(x[ok], G[N0:][ok]); s = s.groupby(s.index.normalize()).sum(); return (s, t[ok].sum() / len(s), np.abs(Q).sum(1)[ok].mean()) if det else s


sh = lambda x: float(x.mean() / x.std() * 365 ** .5)
BASE = pnl(P0); base4 = pd.Series((P0 * (R - FU)).sum(1), G).where(VIS); btc = pd.Series(R[:, b], G).where(VIS)
mom = pd.DataFrame(np.log(CV)).diff(84).where(w4.abs().rolling(180, min_periods=1).sum() > 0); disp = mom.std(axis=1); bm = lambda s, n: s.rolling(n, min_periods=n // 3)
E = {"E1 volatilidad pareja (30 días)": (bm(base4, 180).std().rolling(2190, min_periods=360).median() / bm(base4, 180).std()).clip(.33, 1.5), "E2 mitad si perdió en 60 días": 1 - .5 * (bm(base4, 360).sum() < 0),
     "E3 mitad si las monedas se mueven parejo": 1 - .5 * (disp < bm(disp, 2190).median()), "E4 mitad con BTC bajo su media de 100 días": 1 - .5 * (CV.BTCUSDT < bm(CV.BTCUSDT, 600).mean()),
     "E5 mitad con BTC más volátil que su mediana": 1 - .5 * (bm(btc, 180).std() > bm(bm(btc, 180).std(), 2190).median()), "E6 mitad 5 días tras perder 5 % en 5 días": 1 - .5 * ((bm(base4, 30).sum() < -.05).rolling(30, min_periods=1).max() > 0)}
E = {k: v.astype(float).shift(1).fillna(1.0).to_numpy() for k, v in E.items()}


def por_moneda(regla, azar=False):
    """Recorre la canasta: `regla` marca monedas a apagar; siguen apagadas hasta que la señal cambia de lado o se va."""
    P = P0.copy(); lado = np.sign(P0); acum = np.zeros(P.shape[1]); off = np.zeros(P.shape[1], bool); ant = np.zeros(P.shape[1]); r1 = np.vstack([np.zeros(P.shape[1]), RV[:-1]]); d1, d3 = DIA, TRES
    for i in range(len(P)):
        nuevo = lado[i] != ant; acum = np.where(nuevo, 0.0, (1 + acum) * (1 + r1[i]) - 1); off &= ~nuevo; m = regla(lado[i] * acum, lado[i], d1[i], d3[i]) & (lado[i] != 0) & ~off
        if azar and m.any():
            z = np.zeros_like(m)
            for l in (1, -1):
                c = np.flatnonzero((lado[i] == l) & ~off); k = int((m & (lado[i] == l)).sum()); z[rng.choice(c, min(k, len(c)), replace=False)] = True
            m = z
        off |= m; P[i] = np.where(off, 0.0, P0[i]); ant = lado[i]
    return P


def neutral(P):          # lo apagado se compensa achicando el lado que quedó más grande
    l, s = np.clip(P, 0, None), np.clip(-P, 0, None); a, c = l.sum(1), s.sum(1); m = np.minimum(a, c); return l * (m / np.where(a > 0, a, 1))[:, None] - s * (m / np.where(c > 0, c, 1))[:, None]


DIA = lag(pd.DataFrame(CV.ffill(limit=3).pct_change(6, fill_method=None)).fillna(0).to_numpy()); TRES = lag(pd.DataFrame(CV.ffill(limit=3).pct_change(18, fill_method=None)).fillna(0).to_numpy())
M = {"M1 cortar la moneda que pierde 15 %": lambda g, l, d, t: g < -.15, "M2 cobrar la moneda que gana 30 %": lambda g, l, d, t: g > .30, "M3 no vender lo que subió 20 % en un día": lambda g, l, d, t: (l < 0) & (d > .20), "M4 no comprar lo que subió 50 % en 3 días": lambda g, l, d, t: (l > 0) & (t > .50)}


def beta(ref):           # beta de cada moneda contra la referencia, 60 días
    x = pd.DataFrame(R, G).where(pd.Series(VIS, G), axis=0); r = pd.Series(ref, G); return lag((x.mul(r, axis=0).rolling(360, min_periods=120).mean().sub(x.rolling(360, min_periods=120).mean().mul(r.rolling(360, min_periods=120).mean(), axis=0))).div(r.rolling(360, min_periods=120).var(), axis=0).clip(-1, 4).to_numpy())


def con(P, h, j, q=1.0):  # agrega la cobertura h (vector) en la moneda j; se ajusta una vez por día para no gastar
    h = pd.Series(h, G).where(G.hour == 0).ffill().fillna(0).to_numpy(); X = P.copy(); X[:, j] += q * h; return X


Pl, Ps = np.clip(P0, 0, None), np.clip(P0, None, 0); COB = {"C1 beta cero contra BTC": con(P0, -(P0 * beta(btc)).sum(1), b), "C2 beta cero contra BTC y ETH": con(con(P0, -(P0 * beta((btc + RV[:, et]) / 2)).sum(1), b, .5), -(P0 * beta((btc + RV[:, et]) / 2)).sum(1), et, .5),
       "C3 sólo compras, cubiertas con BTC y ETH": con(con(Pl, -Pl.sum(1), b, .5), -Pl.sum(1), et, .5), "C4 sólo ventas, cubiertas con BTC y ETH": con(con(Ps, -Ps.sum(1), b, .5), -Ps.sum(1), et, .5)}


def placebo_e(a):
    n, d = a; e = E[n]; i0 = N0 + 1; z = e.copy(); z[i0:] = np.roll(e[i0:], d); return sh(pnl(P0 * z[:, None]))


def placebo_m(a):
    global rng
    n, k = a; rng = np.random.default_rng([20261224, k]); return sh(pnl(neutral(por_moneda(M[n], True))))


def main():
    i0 = N0 + 1; te = [(n, int(d)) for n in E for d in np.linspace(180, len(G) - i0 - 180, 200)]; tm = [(n, k) for n in M for k in range(40)]
    with mp.get_context("fork").Pool() as po: qm = po.map_async(placebo_m, tm, chunksize=2); qe = po.map_async(placebo_e, te, chunksize=10); re, rm = qe.get(), qm.get()
    PL = {}
    for (n, _), v in zip(te + tm, re + rm): PL.setdefault(n, []).append(v)
    mes = BASE.index.to_period("M"); um = mes.unique(); ix = {m: np.flatnonzero(mes == m) for m in um}; S = [np.concatenate([ix[m] for m in rng.choice(um, len(um))]) for _ in range(1500)]; filas = []; ser = {"base": BASE}
    def fila(n, P, plac=()):
        x, rot, br = pnl(P, True); v = x / x.std() * .15 / 365 ** .5; q = v.cumsum(); a, z = x.to_numpy(), BASE.to_numpy(); ser[n[:2] if n != "base" else n] = x
        filas.append(dict(regla=n, sharpe=round(sh(x), 2), sin_2026=round(sh(x[x.index.year < 2026]), 2), suma_pct=round(x.sum() * 100, 1), peor_dia=round(x.min() * 100, 1), caida_a_15_vol=round(float((q - q.cummax()).min()) * 100, 1), cinco_mejores=round(x.nlargest(5).sum() / x.sum(), 2), exposicion=round(br, 2), rotacion_dia=round(rot, 2),
                          correl=round(float(np.corrcoef(a, z)[0, 1]), 2), p_no_mejora=round(float(np.mean([a[i].mean() / a[i].std() <= z[i].mean() / z[i].std() for i in S])), 3), placebo_media=round(float(np.mean(plac)), 2) if len(plac) else None, p_placebo=round(float(np.mean(np.array(plac) >= sh(x))), 3) if len(plac) else None))
    fila("base", P0); pub = pd.read_csv(ROOT / "docs/research/cripto_tope_moneda_20261224/SERIES_DESC.csv.gz", index_col=0, parse_dates=True).sin_tope; k = BASE.index.intersection(pub.index); print("contra la serie publicada: correlación", round(BASE[k].corr(pub[k]), 4), "Sharpe", round(sh(BASE[k]), 2), round(sh(pub[k]), 2))
    for n, e in E.items(): fila(n, P0 * e[:, None], PL[n])
    for n, r in M.items(): fila(n, neutral(por_moneda(r)), PL[n])
    for n, P in COB.items(): fila(n, P)
    T = pd.DataFrame(filas); pd.set_option("display.width", 300); print(T.to_string()); T.to_csv(AQUI / "GESTION.csv", index=False); pd.DataFrame(ser).round(6).to_csv(AQUI / "SERIES_GESTION.csv.gz")
    print("beta media a BTC de la canasta", round(float((P0 * beta(btc)).sum(1)[OK].mean()), 3), "correlación diaria con BTC", round(float(np.corrcoef(BASE, btc[OK].groupby(G[OK].normalize()).sum())[0, 1]), 3))


if __name__ == "__main__": main()
