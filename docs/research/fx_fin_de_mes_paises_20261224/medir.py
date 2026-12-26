#!/usr/bin/env python3
"""Divisas de fin de mes según qué bolsa subió más. Sólo DESC. Variantes fijadas antes de mirar: 3 formas x 3 ventanas = 9.

Mecanismo: los fondos con acciones extranjeras cubren la divisa; si la bolsa de un país subió, tienen más de esa moneda para vender en el fixing
de fin de mes (11:00 NY). Señal: rendimiento de la bolsa local desde la apertura del mes hasta las 07:30 NY del día operado, en moneda local.
Formas: DOS (vende las 2 divisas con más suba, compra las 2 con menos), PESO (proporcional a la diferencia con el promedio) y EEUU (cada divisa
contra el dólar según su bolsa contra el S&P). Ventanas NY: 08:00-11:00 (la del paper), 18:05-11:00 y la vuelta 11:00-15:55 con signo contrario.
Para 18:05 la señal se toma a las 17:30 del día anterior. Costo: spread bid/ask real de cada vela más comisión de 0,7 pb ida y vuelta.
Placebo A: la misma regla los otros días hábiles del mes. Placebo B: 5.000 repartos al azar de las bolsas entre las divisas del mismo día."""
from __future__ import annotations

import datetime as dt
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; ROOT = AQUI.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk.datos import raiz_datos  # noqa: E402

BOLSA = dict(EUR="FRAIDXEUR_m1", GBP="GBRIDXGBP_m1", JPY="JPNIDXJPY_m1", CHF="CHEIDXCHF_m1_jforex", AUD="AUSIDXAUD_m1", USD="USA500IDXUSD_m1_jforex")
PAR = dict(EUR=("EURUSD_m1_jforex", 1), GBP=("GBPUSD_m1_jforex", 1), JPY=("USDJPY_m1", -1), CHF=("USDCHF_m1_jforex", -1), AUD=("AUDUSD_m1_jforex", 1))
DIV = list(PAR); COMISION = 0.7; VENT = {"0800_1100": ("08:00", "11:00", 1), "1805_1100": ("18:05", "11:00", 1), "1100_1555": ("11:00", "15:55", -1)}


def leer(n: str) -> pd.DataFrame:
    """Cierre bid/ask por minuto en hora NY, sólo sesiones DESC. La vela se fecha por su cierre: a las 08:00 se conoce la de 07:59."""
    d = pd.read_parquet(raiz_datos() / "dukascopy_m1" / f"{n}.parquet", columns=["time_utc_ns", "bid_close", "ask_close"])
    t = (pd.to_datetime(d.time_utc_ns.to_numpy(np.int64), utc=True) + pd.Timedelta(minutes=1)).tz_convert("America/New_York").tz_localize(None)
    s = (t + pd.Timedelta(hours=6)).normalize(); u = s.unique(); ok = {x for x in u if a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC"}; k = s.isin(ok)
    x = pd.DataFrame(dict(b=d.bid_close.to_numpy()[k], a=d.ask_close.to_numpy()[k]), index=t[k]).sort_index()
    return pd.concat([yen_viejo(x), x]) if n == "USDJPY_m1" else x


def yen_viejo(x: pd.DataFrame) -> pd.DataFrame:
    """2016-2022 desde el CSV de Dukascopy: reloj NY + 7 h, hora de apertura, precio bid. En 758.136 minutos comunes de 2023+ coincide exacto. No trae ask: se usa el spread mediano de esa hora en 2023+."""
    c = pd.read_csv(raiz_datos() / "m1dk/USDJPY_M1_dukas-M1-.csv", usecols=["Date", "Time", "Close"], dtype={"Date": str}); c = c[(c.Date >= "20160101") & (c.Date < "20230104")]
    t = pd.DatetimeIndex(pd.to_datetime(c.Date + " " + c.Time, format="%Y%m%d %H:%M:%S")) - pd.Timedelta(hours=7) + pd.Timedelta(minutes=1); b = c.Close.to_numpy()
    s = (t + pd.Timedelta(hours=6)).normalize(); ok = {y for y in s.unique() if a5_bloque(int(y.strftime("%Y%m%d"))) == "DESC"}; k = s.isin(ok) & (t < x.index[0]); t, b = t[k], b[k]
    sp = (x.a - x.b).groupby(x.index.hour).median().reindex(range(24)).ffill().bfill().to_numpy(); return pd.DataFrame(dict(b=b, a=b + sp[t.hour]), index=t)


def en(D: pd.DataFrame, t: pd.DatetimeIndex, tol: str) -> pd.DataFrame:
    """Última cotización conocida en cada instante; NaN si es más vieja que `tol`."""
    x = pd.merge_asof(pd.DataFrame(index=t), D, left_index=True, right_index=True, tolerance=pd.Timedelta(tol)); return x


def main() -> None:
    P = {c: leer(n) for c, n in BOLSA.items()}; F = {c: leer(PAR[c][0]) for c in DIV}
    dias = pd.bdate_range(max(x.index[0] for x in [*P.values(), *F.values()]), "2026-09-30"); dias = pd.DatetimeIndex([d for d in dias if a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC"])
    ult = {p: g[-1] for p, g in pd.Series(pd.bdate_range("2012-01-01", "2026-09-30"), pd.bdate_range("2012-01-01", "2026-09-30")).groupby(lambda x: x.to_period("M")).agg(list).items()}
    hh = lambda h, v=0: dias - pd.Timedelta(days=v) + pd.Timedelta(hours=int(h[:2]), minutes=int(h[3:]))
    # la noche anterior a un lunes es la del viernes (cierre) para la bolsa y la del domingo para la divisa
    prev = pd.DatetimeIndex([d - pd.Timedelta(days=3 if d.dayofweek == 0 else 1) for d in dias])
    mid = lambda D: (D.a + D.b) / 2; ini = {}
    for c, D in P.items():
        m = mid(D); ini[c] = m.groupby((m.index + pd.Timedelta(hours=6)).to_period("M")).first()       # primera cotización DESC del mes
    S = {}
    for nom, t in (("dia", hh("07:30")), ("noche", prev + pd.Timedelta(hours=17, minutes=30))):
        S[nom] = pd.DataFrame({c: mid(en(D, t, "20h")).to_numpy() / ini[c].reindex(dias.to_period("M")).to_numpy() - 1 for c, D in P.items()}, index=dias)
    R = {}; C = {}
    for v, (h0, h1, _) in VENT.items():
        r = {}; k = {}
        for c in DIV:
            sg = PAR[c][1]; e = en(F[c], hh(h0, 1 if h0 == "18:05" else 0), "10min"); s = en(F[c], hh(h1), "10min"); me, ms = mid(e).to_numpy(), mid(s).to_numpy()
            r[c] = sg * np.log(ms / me) * 1e4; k[c] = ((e.a - e.b).to_numpy() / me + (s.a - s.b).to_numpy() / ms) / 2 * 1e4 + COMISION
        R[v] = pd.DataFrame(r, dias); C[v] = pd.DataFrame(k, dias)
    U = pd.Series([d == ult[d.to_period("M")] for d in dias], dias); nd = pd.Series(dias.day, dias); otros = (~U) & (nd >= 8) & (nd <= 24)

    def pesos(s: pd.DataFrame, forma: str) -> pd.DataFrame:
        x = s[DIV]
        if forma == "EEUU": w = -np.sign(x.sub(s["USD"], axis=0)) / len(DIV)
        else:
            z = x.sub(x.mean(axis=1), axis=0)
            if forma == "PESO": w = -z.div(z.abs().sum(axis=1), axis=0)
            else: k = x.rank(axis=1, method="first"); w = -((k >= 4).astype(float) - (k <= 2).astype(float)) / 4
        return w.where(s.notna().all(axis=1), np.nan)

    def resumen(x: pd.Series) -> dict: return dict(n=len(x), media=round(x.mean(), 2), t=round(x.mean() / x.std(ddof=1) * len(x) ** 0.5, 2))
    rng = np.random.default_rng(20261224); perm = np.array(list(itertools.permutations(range(5)))); filas = []
    for forma in ("DOS", "PESO", "EEUU"):
        for v, (_, _, sg) in VENT.items():
            s = S["noche" if v == "1805_1100" else "dia"]; W = sg * pesos(s, forma); b = (W * R[v]).sum(axis=1, min_count=5); n = b - (W.abs() * C[v]).sum(axis=1); ok = b.notna()
            x, y = n[U & ok], n[otros & ok]; xb = b[U & ok]; w, r = W[U & ok].to_numpy(), R[v][U & ok].to_numpy(); al = np.zeros(5000)
            for i in range(len(w)): al += (w[i][perm] @ r[i])[rng.integers(0, len(perm), 5000)]
            mit = [round(g.mean(), 2) for g in (x[: len(x) // 2], x[len(x) // 2:])]
            filas.append(dict(forma=forma, ventana=v, **resumen(x), bruto=round(xb.mean(), 2), costo=round((xb - x).mean(), 2), mitades=mit, mejores5=round(x.sort_values().iloc[:-5].mean(), 2),
                              otros_dias_bruto=round(b[otros & ok].mean(), 2), otros_n=len(y), p_al_azar=round(float((al / len(w) >= xb.mean()).mean()), 3), desde=str(x.index[0].date()), sd=round(x.std(ddof=1), 1)))
    T = pd.DataFrame(filas); T.to_csv(AQUI / "TABLA.csv", index=False); print(T.to_string()); disp = S["dia"][DIV][U].sub(S["dia"][DIV][U].mean(axis=1), axis=0).abs().mean(axis=1)
    json.dump(dict(variantes=len(T), meses=int(U.sum()), dispersion_media_pct=round(float(disp.mean()) * 100, 2), filas=filas), open(AQUI / "RESULTADO.json", "w"), indent=1); print("dispersión media %", round(float(disp.mean()) * 100, 2))


if __name__ == "__main__": main()
