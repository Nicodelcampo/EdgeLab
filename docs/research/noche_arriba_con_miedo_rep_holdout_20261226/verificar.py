"""Rehace NOCHE_ARRIBA_CON_MIEDO desde las velas de un minuto, sin usar el motor de fichas ni las señales. Del repo sólo toma qué sesiones tienen cambio de contrato o
vienen después de un hueco, y su bloque. Uso: verificar.py ensayo (DESC) | verificar.py (REP y HOLDOUT, después de leer).

K68: excluye — no opera si entre la señal y las cinco sesiones siguientes hay un cambio de contrato o un hueco."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

import leer
from edgelab.costos import friccion_rt_puntos
from edgelab.sdk.datos import sesiones_y_velas_nt8

DIR, BASE = Path(__file__).resolve().parent, leer.ROOT / "data/m1nt8"; MICRO = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K"); TOPE = 5


def con_miedo() -> dict[int, bool]:
    """Fecha → el VIX cerró en su media de 10 cierres o más arriba."""
    v = pd.read_parquet(BASE / "cboe_volatility_daily.parquet", columns=["vix_close"]).vix_close.dropna().sort_index(); v = v[v.index < "2026-10-01"]; c = v.tolist(); f = [int(t.strftime("%Y%m%d")) for t in v.index]
    return {f[i]: c[i] >= sum(c[max(0, i - 9):i + 1]) / len(c[max(0, i - 9):i + 1]) for i in range(5, len(c))}


def mercado(s: str) -> pd.DataFrame:
    k = sesiones_y_velas_nt8(s, ("DESC", "REP", "HOLDOUT", "EMBARGO"))[0][["contigua", "empalme", "blq"]]; m = pd.read_parquet(BASE / f"{s}_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close"]); m = m[m.index < "2026-09-30 21:00"]
    t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6); m = m.assign(f=t.strftime("%Y%m%d").astype(int).to_numpy(), mi=np.asarray(t.hour * 60 + t.minute)); m = m[m.f.isin(k.index) & (m.mi < 1380)]; F = np.array(sorted(m.f.unique())); k = k.reindex(F)
    en = lambda a, b: m[(m.mi >= a) & (m.mi < b)].groupby("f"); col = lambda x: x.reindex(F).to_numpy(float)          # minuto 0 = 18:00; 930 = 09:30; 1315 = 15:55
    noche0, ap, ult = col(en(5, 11).open.first()), col(en(930, 936).open.first()), col(en(930, 1315).close.last()); hi, lo = col(en(930, 1315).high.max()), col(en(930, 1315).low.min()); vivo = np.isfinite(col(en(1300, 1315).close.last()))
    ent, sal = col(en(5, 9).open.first()), col(en(1315, 1319).open.first()); b = m.groupby("f"); hh, ll, cc, oo = col(b.high.max()), col(b.low.min()), col(b.close.last()), col(b.open.first()); sigue, corte = k.contigua.to_numpy(bool), k.empalme.to_numpy(bool); blq = k.blq.to_numpy(str)
    pc = np.where(corte, oo, np.r_[np.nan, cc[:-1]]); tr = np.array([max(hh[i], pc[i]) - min(ll[i], pc[i]) if i and sigue[i] else hh[i] - ll[i] for i in range(len(F))]); v = con_miedo(); out, ini, libre = [], 0, 0; costo = friccion_rt_puntos(MICRO[s], "base")
    for i in range(len(F) - TOPE):
        if not sigue[i]: ini = i
        w = tr[max(ini, i - 20):i]; u = w.mean() if len(w) >= 15 else np.nan
        if not (np.isfinite(u) and (ap[i] - noche0[i]) / u > .3 and (ult[i] - ap[i]) / u < -.3 and v.get(int(F[i]), False)) or i < libre or corte[i] or any(corte[j] or not sigue[j] for j in range(i + 1, i + 1 + TOPE)) or not np.isfinite(ent[i + 1]): continue
        for j in range(i + 1, len(F)):
            if corte[j] or not sigue[j]: break
            arriba = vivo[j] and hi[j] > lo[j] and (ult[j] - lo[j]) / (hi[j] - lo[j]) > .7
            if np.isfinite(sal[j]) and (arriba or j >= i + TOPE):
                libre = j + 1; g = (sal[j] - ent[i + 1]) / u
                if len(set(blq[i:i + TOPE + 1])) == 1 and blq[j] == blq[i]: out.append((F[i + 1], blq[i], s, g, g - costo / u))
                break
    return pd.DataFrame(out, columns=["fecha", "bloque", "mercado", "bruto", "R"])


if __name__ == "__main__":
    ensayo = sys.argv[1:] == ["ensayo"]; B = ("DESC",) if ensayo else ("REP", "HOLDOUT"); out = {}
    with Pool(2) as p: mia = pd.concat(p.map(mercado, MICRO))
    pub = leer.por_mercado()[0]; pub = pub[pub.clase == "EVENTO"]
    for b in B:
        x, y = (z[z.bloque == b].set_index(["fecha", "mercado"])[["R"]] for z in (mia, pub)); J = x.join(y, how="outer", lsuffix="_mia", rsuffix="_pub"); T = J.dropna(); e = (T.R_mia - T.R_pub).abs()
        out[b] = dict(mias=len(x), publicadas=len(y), comunes=len(T), iguales_a_un_centesimo=int((e <= .01).sum()), neto_mio=round(float(x.R.mean()), 4), neto_publicado=round(float(y.R.mean()), 4)); print(b, out[b]); print(J[J.isna().any(axis=1)].head(12).to_string()); print(T[e > .01].head(8).to_string())
    if not ensayo: (DIR / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
