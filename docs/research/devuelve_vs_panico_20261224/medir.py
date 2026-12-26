#!/usr/bin/env python3
"""¿La devolución del movimiento de 15:30 a 15:50 agrega algo sobre PÁNICO e IBS_US2? Sólo DESC; reglas ya escritas, nada se elige acá.

DEVUELVE: NQ, ES, YM y RTY; si ayer se movió más de 0,15 ATR de 15:30 a 15:50, al revés hoy de 09:31 a 15:55. SUAVE: promedio de 121 ventanas vecinas, igual cantidad de operaciones.
PÁNICO: compra de 18:05 a 15:55 con 3 o más de 10 motivos de caída (propios de cada índice) y 2 o más de 4 de miedo (falta la prima del QQQ, que no está acá).
IBS_US2: YM y RTY, compra a las 15:55 con IBS menor que 0,10 y cierra a las 15:55 con IBS mayor que 0,50; ganancia diaria, costo repartido entre entrada y salida.
Todo en ATR de 20 sesiones, neto con edgelab.costos. Uso: INTA=<carpeta temporal> python medir.py"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; sys.path[:0] = [str(AQUI.parent / "intradia_nuevas_indices_20261224")]
import base as B  # noqa: E402

rng = np.random.default_rng(20261224); h = lambda m: f"{m // 60:02d}:{m % 60:02d}"


def miedo(q):
    V = pd.read_parquet(B.ROOT / "data/m1nt8/cboe_volatility_daily.parquet", columns=["vix_high", "vix_low", "vix_close"]); V.index = V.index.astype("datetime64[ns]"); V = V[V.index < "2026-10-01"]
    X = pd.read_csv(AQUI.parent / "cripto_panico_y_canastas_20261224/VOL.csv", index_col=0, parse_dates=True).reindex(V.index); c = V.vix_close
    return ((c / X.VIX3M > 1).astype(int) + (c / c.rolling(10).mean() > 1.1) + (X.VVIX.rolling(252, min_periods=120).rank(pct=True) > .9) + ((c - V.vix_low) / (V.vix_high - V.vix_low) > .9)).reindex(q).to_numpy(float)


def caida(p):
    c = p.sig("15:56"); H, L = np.nanmax(p.H[:, :B.col("16:00")], 1), np.nanmin(p.L[:, :B.col("16:00")], 1); g = pd.Series(np.cumsum(~p.contig)); r = pd.Series(np.where(p.contig, np.r_[np.nan, np.diff(c)], np.nan) / p.atr)
    tr = lambda f: r.groupby(g).transform(f); d = r.fillna(0).groupby(g).cumsum(); td = lambda f: d.groupby(g).transform(f); ibs, rg = pd.Series((c - L) / (H - L)), pd.Series((H - L) / p.atr); up, dn = tr(lambda x: x.clip(lower=0).ewm(alpha=.5).mean()), tr(lambda x: (-x).clip(lower=0).ewm(alpha=.5).mean()); m7 = d <= td(lambda x: x.rolling(7).min())
    k = [ibs < .15, r < -.7, tr(lambda x: x.rolling(3).sum()) < -1.2, 100 * up / (up + dn) < 15, m7, m7 & (tr(lambda x: x.rolling(200, min_periods=60).sum()) > 0), td(lambda x: x - x.rolling(10).mean()) < -1.5, (rg > 1.5) & (r < 0), pd.Series(p.dow == 0) & (r < -.2), tr(lambda x: (x < 0).rolling(3).sum()) == 3]
    return sum(x.astype(int) for x in k).to_numpy(float), ibs.to_numpy(), c


def ibs_us2(p, ibs, c):
    pos = np.zeros(p.n); g = np.full(p.n, 0.0); a = 0
    for i in range(1, p.n):
        if not p.contig[i]: a = 0                      # tras un hueco o empalme se abandona sin contar el salto
        if a: g[i] = (c[i] - c[i - 1]) / p.atr[i]
        pos[i] = a
        if a and ibs[i] > .5: a = 0; g[i] -= p.cost / 2 / p.atr[i]
        elif not a and ibs[i] < .1: a = 1; g[i] -= p.cost / 2 / p.atr[i]
    return pos, np.nan_to_num(g)


def tt(v): v = np.asarray(v, float); return round(float(v.mean() / v.std(ddof=1) * len(v) ** .5), 2) if len(v) > 15 else None
def sh(v): return float(v.mean() / v.std() * 252 ** .5)
def fila(o): return dict(ops=len(o), dias=int(o.f.nunique()), neto=round(float(o.neto.mean()), 3), t=tt(o.groupby("f").neto.mean())) if len(o) else dict(ops=0)


def main():
    O, U, K, PA, IB, CO = {"DEVUELVE": [], "SUAVE": []}, [], [], [], {}, []
    for s in ("NQ", "ES", "YM", "RTY"):
        p = B.P(s); q = pd.DatetimeIndex(p.dt); ca, ibs, c = caida(p); mi = miedo(q); pan = (p.prev(ca) >= 3) & (p.prev(mi) >= 2); po, gi = ibs_us2(p, ibs, c); bajo = p.prev(ibs) < .1
        if s in ("YM", "RTY"): IB[s] = pd.Series(gi, p.fe)
        W = lambda a, b: p.prev(np.where(p.entera, (b - a) / p.atr, np.nan)); w = W(p.sig("15:30"), p.sig("15:50")); v = W(np.mean([p.sig(h(a)) for a in range(925, 936)], 0), np.mean([p.sig(h(b)) for b in range(945, 956)], 0)); u = np.nanquantile(np.abs(v), 1 - (np.abs(w) > .15).sum() / np.isfinite(v).sum())
        PA.append(B.ops(p, pan * 1.0, "18:05", "15:55")); E = pd.DataFrame(dict(sym=s, f=p.fe, pan=pan, ibs_abierta=po > 0, ibs_bajo=bajo)); K.append(E)
        for n, x, z in (("DEVUELVE", w, .15), ("SUAVE", v, u)): O[n].append(B.ops(p, -np.sign(x) * (np.abs(x) > z), "09:31", "15:55").assign(w=1))
        CO.append(B.ops(p, np.where(np.isfinite(w), 1.0, 0.0), "09:31", "15:55").merge(E))
    K, PA, CO = pd.concat(K), pd.concat(PA), pd.concat(CO); dias = np.unique(K.f); serie = lambda o: (o.groupby("f").neto.sum() / 4).reindex(dias).fillna(0)
    ib = (pd.DataFrame(IB).sum(axis=1) / 2).reindex(dias).fillna(0); pa = serie(PA); R = {"PANICO": {**fila(PA), "sharpe": round(sh(pa), 2)}, "IBS_US2": dict(neto_dia=round(ib.mean(), 4), t=tt(ib), sharpe=round(sh(ib), 2))}
    ix = np.arange(len(dias)); BL = 21; I = [(rng.integers(0, len(ix), len(ix) // BL + 1)[:, None] + np.arange(BL)).ravel()[:len(ix)] % len(ix) for _ in range(2000)]
    for n, L in O.items():
        o = pd.concat(L).merge(K); e = o.pan | o.ibs_abierta | o.ibs_bajo; y = serie(o); X = np.c_[np.ones(len(y)), pa, ib]; b = np.linalg.lstsq(X, y, rcond=None)[0]; e2 = y - X @ b; V = np.linalg.inv(X.T @ X); se = np.sqrt((V @ (X.T * e2.to_numpy() ** 2) @ X @ V)[0, 0])
        r = dict(total={**fila(o), "sharpe": round(sh(y), 2)}, dias_compartidos_pct=round(100 * o.pan.mean(), 1), con_panico=fila(o[o.pan]), sin_panico=fila(o[~o.pan]), con_ibs=fila(o[o.ibs_abierta]), sin_ninguna=fila(o[~e]), sin_ninguna_compras=fila(o[~e & (o.lado > 0)]), sin_ninguna_ventas=fila(o[~e & (o.lado < 0)]), sin_ninguna_2018=fila(o[~e & (o.f > 20180000)]))
        r["por_indice_sin_ninguna"] = {s: fila(g) for s, g in o[~e].groupby("sym")}
        r["correlacion"] = dict(panico=round(float(np.corrcoef(y, pa)[0, 1]), 2), ibs=round(float(np.corrcoef(y, ib)[0, 1]), 2)); r["regresion"] = dict(alfa_conservada_pct=round(100 * b[0] / y.mean(), 0), t_alfa=round(float(b[0] / se), 2), beta_panico=round(b[1], 2), beta_ibs=round(b[2], 2))
        # azar por día: cada día con señal se cambia por otro día sin señal del mismo estado, con los mismos índices y lados
        def azar(z, c0):
            c0 = c0[~c0.f.isin(o.f)].pivot(index="f", columns="sym", values="bruto").dropna(); Z = z.pivot(index="f", columns="sym", values="lado").reindex(columns=c0.columns).fillna(0).to_numpy(); C = c0.to_numpy()
            if len(C) < 15: return dict(dias_control=len(C))
            T = np.array([(Z * C[rng.integers(0, len(C), len(Z))]).sum() for _ in range(4000)]); return dict(bruto=round(z.bruto.mean(), 3), azar=round(T.mean() / len(z), 3), p=round(float((T >= z.bruto.sum()).mean()), 4), dias_control=len(C))
        ec = CO.pan | CO.ibs_abierta | CO.ibs_bajo; limpio = CO.groupby("f").sym.transform("size").eq(4) & ~ec.groupby(CO.f).transform("any"); r["azar_sin_ninguna"] = azar(o[~e], CO[limpio]); r["azar_con_panico"] = azar(o[o.pan], CO[CO.pan.groupby(CO.f).transform("any")])
        r["t_suma_diaria"] = dict(total=tt(o.groupby("f").neto.sum()), con_panico=tt(o[o.pan].groupby("f").neto.sum()), sin_ninguna=tt(o[~e].groupby("f").neto.sum())); cp = CO[CO.pan].merge(o[["sym", "f", "w"]], how="left"); r["panico_solo_de_dia_sin_senal"] = fila(cp[cp.w.isna()])
        r["con_panico_por_lado"] = {str(int(l)): fila(g) for l, g in o[o.pan].groupby("lado")}
        M = np.c_[pa / pa.std(), ib / ib.std(), y / y.std()]; s2 = lambda m: sh(m[:, 0] + m[:, 1]); s3 = lambda m: sh(m.sum(1)); dl = [s3(M[i]) - s2(M[i]) for i in I]; r["cartera"] = dict(dos=round(s2(M), 2), tres=round(s3(M), 2), p_no_mejora=round(float(np.mean(np.array(dl) <= 0)), 3)); R[n] = r
    (AQUI / "resultados.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float), encoding="utf-8"); print(json.dumps(R, indent=None, ensure_ascii=False, default=float).replace('"DEVUELVE"', '\n"DEVUELVE"').replace('"SUAVE"', '\n"SUAVE"').replace("}, ", "},\n "))


if __name__ == "__main__":
    main()
