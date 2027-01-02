"""K68: rehace aparte, desde las velas crudas y sin `puntaje.py` ni `medir.py`, las diez causas de las operaciones leídas; las sesiones de empalme no están entre ellas. Sólo repasa lo ya leído. Uso: verificar.py CARPETA_LOCAL"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import senales as S
D = Path(__file__).resolve().parent; RAIZ = D.parents[2]; T = pd.read_pickle(Path(sys.argv[1]) / "T_LECTURA.pkl").reset_index(drop=True); LEIDO = json.loads((D / "RESULTADO.json").read_text())["NUEVOS"]; CAUSAS = ["ida_y_vuelta", "abrio_a_favor", "acompanan", "ultimos_45", "vix_alto", "volumen", "recorrido", "tendencia", "cierre_ayer", "proteccion"]


def crudo(s):
    m = pd.read_parquet(RAIZ / f"data/m1nt8/{s}_M1_nonadj_utc.parquet", filters=[("datetime", ">=", pd.Timestamp("2016-06-01")), ("datetime", "<", pd.Timestamp("2026-09-30 22:00"))]); m = m[~m.index.duplicated(keep="last")].sort_index(); t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); n = (t + pd.Timedelta(hours=6)).normalize(); m = m.assign(t=t, d=n.year * 10000 + n.month * 100 + n.day, mi=t.hour * 60 + t.minute); m["mi"] = np.where(m.mi >= 1080, m.mi - 1440, m.mi); return m[(m.mi < 1020) & (n.dayofweek < 5)]


def main():
    M = S.cargar_con_pasado("NQ", ("DESC",))          # sólo para saber qué sesiones tienen cambio de contrato
    X = {s: crudo(s) for s in ("NQ", "ES", "RTY", "YM")}; G = {s: dict(tuple(x.groupby("d"))) for s, x in X.items()}; q = X["NQ"]; dias = np.array(sorted(G["NQ"])); c = {s: x[x.mi < 960].groupby("d").close.last() for s, x in X.items()}; r = q[(q.mi >= 570) & (q.mi < 960)].groupby("d"); an = q.groupby("d"); an = (an.high.max() - an.low.min()).rolling(20, min_periods=10).mean().shift(1); cuerpo = (c["NQ"] - r.open.first()).abs() / (r.high.max() - r.low.min()); med = cuerpo.rolling(250, min_periods=120).median()
    v = pd.read_parquet(RAIZ / "data/m1nt8/cboe_volatility_daily.parquet").vix_close.dropna(); v.index = pd.to_datetime(v.index).tz_localize(None); vp = v.rolling(250, min_periods=120).rank(pct=True); sg = pd.read_csv(D.parent / "cadenas_causales_20261227/SERIES.csv.gz", index_col=0, parse_dates=True).seguro.dropna().diff(); roll = set(pd.Series(M.ses[M.empalme]).tolist()); mov = c["NQ"].diff(); mov[mov.index.isin(roll)] = 0.0; tend = mov.rolling(20).sum().shift(1); F = []
    for o in T.itertuples():
        k = np.searchsorted(dias, o.fecha); ay = dias[k - 1]; h = G["NQ"][o.fecha]; a = h[h.mi < o.m]; L = o.lado; px = a.close.iloc[-1]; pc = c["NQ"][ay]; ab = h[h.mi >= 570].open.iloc[0]; J = []
        for s in ("ES", "RTY", "YM"):
            g = G[s].get(o.fecha)
            if g is None or not (g.mi < o.m).any() or not (g.mi >= 570).any(): continue
            J.append(L * (g[g.mi < o.m].close.iloc[-1] - g[g.mi >= 570].open.iloc[0]))
        va = [G["NQ"][z][lambda w: w.mi < o.m // 15 * 15].volume.sum() for z in dias[k - 20:k]]; vh = h[h.mi < o.m // 15 * 15].volume.sum(); f = pd.Timestamp(str(o.fecha)); ya = lambda w: w[w.index < f].iloc[-1]; ci = G["NQ"][ay]; ci = ci[ci.mi < 960]; e = [cuerpo[ay] < med[ay], L * (ab - pc) > 0, len(J) >= 2 and min(J) > 0, L * (px - a[a.mi < o.m - 45].close.iloc[-1]) > 0, ya(vp) > .5, vh > np.mean(va), (a.high.max() - a.low.min()) / an[o.fecha] < .8, L * tend[o.fecha] > 0, L * (ci.close.iloc[-1] - ci[ci.mi < 930].close.iloc[-1]) > 0, L * ya(sg) > 0]; F.append(e + [an[o.fecha]])
    F = pd.DataFrame(F, columns=CAUSAS + ["ancho"]); igual = {k: round(float((F[k].astype(float) == T[k].astype(float)).mean()), 3) for k in CAUSAS}; p = F[CAUSAS].astype(float).sum(axis=1); alto = p >= 7; n = T.neto; dif = lambda w: n[w].mean() - n[~w].mean(); y = (T.fecha // 10000).to_numpy(); g = np.random.default_rng(21); real = dif(T.alto); az = []
    for _ in range(5000): w = T.alto.to_numpy().copy(); [w.__setitem__(np.flatnonzero(y == j), g.permutation(w[y == j])) for j in np.unique(y)]; az.append(dif(pd.Series(w)))
    out = dict(operaciones=len(T), causa_igual=igual, mismo_grupo=round(float((alto == T.alto).mean()), 3), leido=dict(alto=LEIDO["neto"], diferencia=LEIDO["diferencia"]), rehecho=dict(ops=int(alto.sum()), alto=round(float(n[alto].mean()), 4), diferencia=round(float(dif(alto)), 4)), p_barajando_dentro_del_anio=round(float((np.array(az) >= real).mean()), 4), compras=round(float(n[T.alto & (T.lado > 0)].mean()), 4), ventas=round(float(n[T.alto & (T.lado < 0)].mean()), 4)); print(json.dumps(out, indent=1)); (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__": main()
