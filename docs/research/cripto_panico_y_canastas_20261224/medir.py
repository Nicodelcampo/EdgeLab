#!/usr/bin/env python3
"""Tres pruebas en cripto, sólo DESC, 10 variantes fijadas antes de mirar.

1 y 2. PÁNICO: señal del ES y del VIX conocida a las 17:00 NY; se entra a las 18:00 NY de la víspera y se sale a las 16:00 NY (1 o 2 sesiones).
   A = 3 o más de 10 motivos de caída y 2 o más de 4 de miedo; B = 2 o más de caída y VIX sobre 1,2 veces su media de 10.
   Prueba 1: comprar BTC y ETH por mitades. Prueba 2: lo mismo contra una venta pareja de las otras monedas del top 25 del mes.
   Falta el quinto motivo de miedo (prima de opciones del QQQ), que no está acá: A es una versión con uno menos.
3. CRIPTO_COMBO con y sin la ruptura de Nueva York, con riesgo 2 a 1 y 1 a 1.
Costos ida y vuelta: BTC/ETH 12 pb, otras 20 pb; las compras pagan 1 pb cada 8 horas de funding y las ventas no cobran nada."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; ROOT = AQUI.parents[2]; sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
from cripto_pit_v2 import TRADFI_EXCLUDE  # noqa: E402
from edgelab.sdk.datos import sesiones_y_velas_nt8  # noqa: E402

rng = np.random.default_rng(20261224)


def senales():
    S, D = sesiones_y_velas_nt8("ES", ("DESC",)); S["c55"] = D[D.m == 955].set_index("f").c; S["e"] = D[D.m == 1085].set_index("f").o; S = S.dropna(subset=["c55", "e", "atr"]); q = pd.DatetimeIndex(pd.to_datetime(S.index.astype(str))); g = S.bid
    r = (S.c55 - S.c55.shift(1)).where(g == g.shift(1)) / S.atr; tr = lambda f: r.groupby(g).transform(f); d = r.fillna(0).groupby(g).cumsum(); td = lambda f: d.groupby(g).transform(f); ibs = (S.c55 - S.l) / (S.h - S.l); rg = (S.h - S.l) / S.atr
    up, dn = tr(lambda x: x.clip(lower=0).ewm(alpha=.5).mean()), tr(lambda x: (-x).clip(lower=0).ewm(alpha=.5).mean()); m7 = d <= td(lambda x: x.rolling(7).min())
    ca = pd.DataFrame({"ibs": ibs < .15, "r1": r < -.7, "r3": tr(lambda x: x.rolling(3).sum()) < -1.2, "rsi": 100 * up / (up + dn) < 15, "min7": m7, "min7t": m7 & (tr(lambda x: x.rolling(200, min_periods=60).sum()) > 0),
                       "d10": td(lambda x: x - x.rolling(10).mean()) < -1.5, "ancha": (rg > 1.5) & (r < 0), "lunes": (q.dayofweek == 0) & (r < -.2), "rojas": tr(lambda x: (x < 0).rolling(3).sum()) == 3}).sum(axis=1)
    V = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_high", "vix_low", "vix_close"]); V.index = V.index.astype("datetime64[ns]"); V = V[V.index < "2026-10-01"]; X = pd.read_csv(AQUI / "VOL.csv", index_col=0, parse_dates=True)
    media = V.vix_close / V.vix_close.rolling(10).mean(); mi = pd.DataFrame({"curva": V.vix_close / X.VIX3M.reindex(V.index) > 1, "media": media > 1.1, "vvix": X.VVIX.dropna().rolling(252, min_periods=120).rank(pct=True).reindex(V.index) > .9,
                                                                             "max": (V.vix_close - V.vix_low) / (V.vix_high - V.vix_low) > .9}).sum(axis=1)
    T = pd.DataFrame(dict(ca=ca.to_numpy(), mi=mi.reindex(q).to_numpy(), vm=media.reindex(q).to_numpy()), index=q)     # lo sabido al cierre de la fecha del índice
    y = ((S.c55.shift(-1) - S.e.shift(-1)) / S.atr.shift(-1)).where(g == g.shift(-1)).to_numpy(); T["es_sig"] = y; T["sig"] = pd.Series(q).shift(-1).to_numpy(); return T.dropna(subset=["mi", "vm"])


def precios():
    C = {}
    for f in (ROOT / "data/cripto_1h_desc").glob("*.parquet"): C.setdefault(f.stem.rsplit("_", 1)[0], []).append(pd.read_parquet(f, columns=["o"]).o)
    return pd.DataFrame({s: pd.concat(v).sort_index() for s, v in C.items()}).sort_index()


def main():
    T = senales(); A, B = (T.ca >= 3) & (T.mi >= 2), (T.ca >= 2) & (T.vm > 1.2); R = {"control_ES": {}}
    for n, m in (("A", A), ("B", B), ("caida_sin_miedo", (T.ca >= 3) & (T.mi == 0)), ("resto", ~A & ~B)):
        x = T.es_sig[m].dropna(); R["control_ES"][n] = dict(n=len(x), bruto_atr=round(x.mean(), 3), t=round(x.mean() / x.std() * len(x) ** .5, 2))
    print(json.dumps(R["control_ES"]))
    O = precios(); u = pd.read_csv(ROOT / "docs/research/cripto_pit_20261127/UNIVERSO_PIT.csv"); dias = pd.bdate_range("2020-01-02", "2026-09-30")
    ny = lambda d, h: (d + pd.Timedelta(hours=h)).tz_localize("America/New_York").tz_convert("UTC").tz_localize(None)
    top = {m: [s for s in g.simbolo if s in O.columns and s not in TRADFI_EXCLUDE and s not in ("BTCUSDT", "ETHUSDT")] for m, g in u.groupby("mes")}; F = []
    prev = {d: dias[i - 1] for i, d in enumerate(dias) if i}
    for i, d in enumerate(dias[1:-1], 1):
        e = O.reindex([ny(d - pd.Timedelta(days=1), 18)]).iloc[0]; fila = dict(dia=d)
        for k, z in ((1, d), (2, dias[i + 1])):
            x = O.reindex([ny(z, 16)]).iloc[0] / e - 1; alt = x[top.get(d.strftime("%Y-%m"), [])].dropna(); fila[f"p1_{k}"] = x[["BTCUSDT", "ETHUSDT"]].mean(skipna=False); fila[f"alt_{k}"] = alt.mean() if len(alt) >= 8 else np.nan
        F.append(fila)
    F = pd.DataFrame(F).set_index("dia"); F["vispera"] = [prev[d] for d in F.index]; filas = []
    J = F.join(T[["ca", "mi", "vm"]], on="vispera").dropna(subset=["ca", "p1_1"]); sa = {"A": (J.ca >= 3) & (J.mi >= 2), "B": (J.ca >= 2) & (J.vm > 1.2)}; ctl = {"caida_sin_miedo": (J.ca >= 3) & (J.mi == 0), "miedo_sin_caida": (J.ca == 0) & (J.mi >= 2)}
    for k in (1, 2):
        J[f"b_BTCETH_{k}"] = J[f"p1_{k}"]; J[f"b_CONTRA_ALT_{k}"] = J[f"p1_{k}"] - J[f"alt_{k}"]
        for p, c in ((f"BTCETH_{k}", 12 + 3 * k), (f"CONTRA_ALT_{k}", 32 + 3 * k)):
            b = J["b_" + p] * 1e4; ok = b.notna()
            for n, m in {**sa, **ctl}.items():
                x = b[m & ok]; al = np.array([rng.choice(b[ok].to_numpy(), len(x), replace=False).mean() for _ in range(5000)])
                filas.append(dict(prueba=p, senal=n, n=len(x), bruto_pb=round(x.mean(), 1), neto_pb=round(x.mean() - c, 1), t=round((x.mean() - c) / x.std() * len(x) ** .5, 2), aciertos=round((x > c).mean(), 2), mediana_pb=round(x.median(), 1), sin_3_mejores=round(x.sort_values().iloc[:-3].mean() - c, 1),
                                  todos_los_dias_pb=round(b[ok].mean(), 1), p_al_azar=round((al >= x.mean()).mean(), 3), hasta_2022=round(x[x.index.year <= 2022].mean() - c, 1), desde_2023=round(x[x.index.year > 2022].mean() - c, 1), n_desde_2023=int((x.index.year > 2022).sum())))
    P = pd.DataFrame(filas); print(P.to_string()); P.to_csv(AQUI / "PANICO.csv", index=False)
    J[sa["A"] | sa["B"]].assign(A=sa["A"], B=sa["B"])[["A", "B", "p1_1", "alt_1", "p1_2", "alt_2"]].round(5).to_csv(AQUI / "EVENTOS.csv")
    c = pd.read_csv(ROOT / "docs/research/cripto_tope_moneda_20261224/SERIES_DESC.csv.gz", index_col=0, parse_dates=True).sin_tope; r = pd.read_csv(ROOT / "docs/research/opus_nuevo_cripto_20261222/SERIE_RUPTURA_NY_DESC.csv", index_col=0, parse_dates=True).neto; Z = pd.concat([c, r], axis=1, keys=["combo", "ruptura"]).dropna()
    N = Z / Z.std() * .15 / 365 ** .5; sh = lambda x: x.mean() / x.std() * 365 ** .5; dd = lambda x: (x.cumsum() - x.cumsum().cummax()).min(); M = {"combo": N.combo, "ruptura": N.ruptura, "mezcla_2_1": (2 * N.combo + N.ruptura), "mezcla_1_1": N.combo + N.ruptura}; mes = N.index.to_period("M"); um = mes.unique(); idx = {m: np.flatnonzero(mes == m) for m in um}
    bs = {k: [] for k in ("mezcla_2_1", "mezcla_1_1")}
    for _ in range(2000):
        i = np.concatenate([idx[m] for m in rng.choice(um, len(um))]); a = N.to_numpy()[i]; s0 = sh(a[:, 0]); bs["mezcla_2_1"].append(sh(2 * a[:, 0] + a[:, 1]) - s0); bs["mezcla_1_1"].append(sh(a[:, 0] + a[:, 1]) - s0)
    R["mezcla"] = dict(dias=len(N), correlacion=round(N.corr().iloc[0, 1], 3), **{k: dict(sharpe=round(sh(x), 2), sin_2026=round(sh(x[x.index.year < 2026]), 2), caida_max_a_15_vol=round(dd(x / x.std() * .15 / 365 ** .5), 3), p_no_mejora=round(float(np.mean(np.array(bs[k]) <= 0)), 3) if k in bs else None) for k, x in M.items()})
    print(json.dumps(R["mezcla"], indent=1)); json.dump(R | dict(variantes=10), open(AQUI / "RESULTADO.json", "w"), indent=1)


if __name__ == "__main__": main()
