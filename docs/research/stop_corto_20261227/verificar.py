"""Rehace desde las velas crudas, sin el motor: las señales de «calma rota» en ES y la compra nocturna de NQ con stop 0,25. Uso: verificar.py OPERACIONES.parquet → VERIFICACION.json. Sólo DESC.

K68: excluye — sólo diferencias dentro de una sesión; el ancho de 20 sesiones es una media de rangos diarios."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; RAIZ = DIR.parents[2]; sys.path.insert(0, str(RAIZ))
from edgelab.holdout import a5_bloque  # noqa: E402


def crudas(s):
    d = pd.read_parquet(RAIZ / f"data/m1nt8/{s}_M1_nonadj_utc.parquet"); d.columns = [c.lower() for c in d.columns]; d = d[d.index < "2026-10-01"]; k = d.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); m = np.asarray(k.hour * 60 + k.minute); tarde = m >= 1080; dia = pd.DatetimeIndex(np.where(tarde, k.normalize() + pd.Timedelta(days=1), k.normalize())); d = d.assign(ses=dia.strftime("%Y%m%d").astype(int), min=np.where(tarde, m - 1440, m)); return d[(d["min"] >= -360) & (d["min"] < 1020)]


def main(ops):
    T = pd.read_parquet(ops); T = T[(T.sym == "ES") & (T.entrada == "calma rota") & (T.franja == "08:30-11:30") & (T.salida == "16:30")]; d = crudas("ES"); g = np.random.default_rng(1); dd = {k: v.set_index("min") for k, v in d.groupby("ses")}; ses = np.array(sorted(k for k, v in dd.items() if len(v) > 600)); elegidas = T[T.fecha > 20120101].sample(150, random_state=1); ig = ig_l = 0; dif = []
    rng = {}
    def rango(s):
        if s not in rng: v = dd[s].reindex(range(-360, 1020)); n = v.high.notna().rolling(60).sum() >= 30; rng[s] = ((v.high.rolling(60, min_periods=1).max() - v.low.rolling(60, min_periods=1).min()).where(n), v)
        return rng[s]
    for r in elegidas.itertuples():
        i = np.searchsorted(ses, r.fecha); R, v = rango(r.fecha); hab = pd.concat([rango(s)[0] for s in ses[i - 20:i]], axis=1).mean(axis=1); hi, lo = v.high.rolling(60, min_periods=1).max().shift(1), v.low.rolling(60, min_periods=1).min().shift(1); q = R.shift(1) < .5 * hab.shift(1); up, dn = q & (v.close > hi), q & (v.close < lo); s = (up | dn).loc[510:689]; s = s[s]
        if len(s): ig += int(s.index[0] + 1 == r.min); ig_l += int((1 if up[s.index[0]] else -1) == r.lado); dif.append(int(s.index[0] + 1 - r.min))
    n = crudas("NQ"); w = n.groupby("ses").agg(h=("high", "max"), l=("low", "min")); at = (w.h - w.l).rolling(20).mean().shift(1); K = pd.read_csv(DIR / "OPS_NQ_025.csv"); assert all(a5_bloque(int(x)) == "DESC" for x in K.fecha); G = {k: v for k, v in n[n.ses.isin(K.fecha)].groupby("ses")}; x = []
    for r in K.itertuples():
        v = G[r.fecha]; e = v[v["min"] >= -330].iloc[0]; z = v[v["min"] >= 955].iloc[0]; st = e.open - .25 * at[r.fecha]; c = v[(v["min"] >= e["min"]) & (v["min"] < z["min"])]; b = c[c.low <= st]; y = z.open if b.empty else min(st, b.iloc[0].open); x.append((y / e.open - 1, not b.empty))
    x = np.array(x, float); K["otro"] = x[:, 0]; J = dict(calma_rota=dict(muestra=len(elegidas), mismo_minuto=ig, mismo_lado=ig_l, diferencias=sorted(set(dif))[:12]), noche_nq=dict(noches=len(K), iguales_a_1pb=int((abs(K.otro - K.g) < 1e-4).sum()), mismo_stop=int((x[:, 1] == K.saltado).sum()), media_motor=float(K.g.mean()), media_otra=float(K.otro.mean()))); (DIR / "VERIFICACION.json").write_text(json.dumps(J, indent=1) + "\n"); print(J); print(K[abs(K.otro - K.g) >= 1e-4].assign(at=lambda q: q.fecha.map(at)).head(14).to_string())


if __name__ == "__main__": main(sys.argv[1])
