"""Rehace PANICO desde las velas de un minuto, sin usar el motor de fichas ni las funciones de motivos. Del repo sólo toma qué sesiones tienen cambio de contrato o vienen
después de un hueco. Uso: verificar.py ensayo (DESC) | verificar.py (REP y HOLDOUT, después de leer).

K68: excluye — no opera la sesión con cambio de contrato, la siguiente ni la que sigue a un hueco; los motivos se reinician en esos cortes."""
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

import leer
from edgelab.costos import friccion_rt_puntos
from edgelab.sdk.datos import sesiones_y_velas_nt8

DIR, BASE = Path(__file__).resolve().parent, leer.ROOT / "data/m1nt8"; MICRO = dict(ES="MES", NQ="MNQ", YM="MYM", RTY="M2K")


def miedo() -> pd.Series:
    v = pd.read_parquet(BASE / "cboe_volatility_daily.parquet", columns=["vix_high", "vix_low", "vix_close"]).dropna(); v = v[v.index < "2026-10-01"]; w = pd.read_csv(leer.ROOT / "docs/research/cripto_panico_y_canastas_20261224/VOL.csv", index_col=0, parse_dates=True).reindex(v.index)
    q, n = w.VVIX, []
    alto = {t: (np.isfinite(x) and np.isfinite(y := q.iloc[max(0, i - 251):i + 1].to_numpy(float)).sum() >= 120 and ((y < x).sum() + ((y == x).sum() + 1) / 2) / np.isfinite(y).sum() > .9) for i, (t, x) in enumerate(q.items())}
    for i, (t, r) in enumerate(v.iterrows()):
        c = r.vix_close; n.append(int(c > w.VIX3M[t]) + int(i >= 9 and c / v.vix_close.iloc[i - 9:i + 1].mean() > 1.1) + int(alto.get(t, False)) + int(r.vix_high > r.vix_low and (c - r.vix_low) / (r.vix_high - r.vix_low) > .9))
    return pd.Series(n, v.index.strftime("%Y%m%d").astype(int))


def caidas(h, l, c, atr, lunes) -> list[int]:
    """Motivos de caída de un tramo sin cortes, sesión por sesión."""
    r = [np.nan] + [(c[i] - c[i - 1]) / atr[i] for i in range(1, len(c))]; d, s, out, up, dn = [], 0.0, [], None, None
    for i, x in enumerate(r):
        s += 0.0 if x != x else x; d.append(s)
        if x == x: up, dn = (max(x, 0), max(-x, 0)) if up is None else ((up + max(x, 0)) / 2, (dn + max(-x, 0)) / 2)
        u3, u7, u10, u200 = r[max(0, i - 2):i + 1], d[max(0, i - 6):i + 1], d[max(0, i - 9):i + 1], [y for y in r[max(0, i - 199):i + 1] if y == y]; minimo = len(u7) == 7 and s <= min(u7); an = h[i] - l[i]
        out.append(sum(map(bool, (an > 0 and (c[i] - l[i]) / an < .15, x < -.7, len(u3) == 3 and sum(u3) < -1.2, up is not None and up + dn > 0 and 100 * up / (up + dn) < 15, minimo, minimo and len(u200) >= 60 and sum(u200) > 0,
                                  len(u10) == 10 and s - np.mean(u10) < -1.5, an / atr[i] > 1.5 and x < 0, lunes[i] and x < -.2, len(u3) == 3 and all(y < 0 for y in u3)))))
    return out


def mercado(s: str) -> pd.DataFrame:
    k = sesiones_y_velas_nt8(s, ("DESC", "REP", "HOLDOUT", "EMBARGO"))[0][["contigua", "empalme", "blq"]]; m = pd.read_parquet(BASE / f"{s}_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close"]); m = m[m.index < "2026-09-30 21:00"]
    t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6); f = t.strftime("%Y%m%d").astype(int).to_numpy(); mi = np.asarray(t.hour * 60 + t.minute); m = m.assign(f=f, mi=mi); m = m[m.f.isin(k.index) & (m.mi < 1380)]; F = np.array(sorted(m.f.unique()))
    g = lambda q: m[q].groupby("f"); a = g(m.mi < 1320); H, L, C = (x.reindex(F).to_numpy(float) for x in (a.high.max(), a.low.min(), g(m.mi < 1316).close.last())); b = m.groupby("f"); hh, ll, cc = (x.reindex(F).to_numpy(float) for x in (b.high.max(), b.low.min(), b.close.last()))
    ent = g((m.mi >= 5) & (m.mi <= 20)).open.first().reindex(F).to_numpy(float); sal = g((m.mi >= 1315) & (m.mi <= 1330)).open.first().reindex(F).to_numpy(float); k = k.reindex(F); sigue, corte = k.contigua.to_numpy(bool), k.empalme.to_numpy(bool)
    oo = b.open.first().reindex(F).to_numpy(float); pc = np.where(corte, oo, np.r_[np.nan, cc[:-1]]); tr = np.array([max(hh[i], pc[i]) - min(ll[i], pc[i]) if i and sigue[i] else hh[i] - ll[i] for i in range(len(F))]); atr, ini = np.full(len(F), np.nan), 0
    for i in range(len(F)):
        if not sigue[i]: ini = i
        w = tr[max(ini, i - 20):i]; atr[i] = w.mean() if len(w) >= 15 else np.nan
    lunes = pd.to_datetime(F.astype(str)).dayofweek == 0; tramo = np.cumsum(~(sigue & ~corte)); ca = np.concatenate([caidas(H[q], L[q], C[q], atr[q], lunes[q]) for q in (np.flatnonzero(tramo == z) for z in np.unique(tramo))]); mie = miedo().reindex(F).to_numpy(float)
    si = np.r_[False, (ca[:-1] >= 3) & (mie[:-1] >= 2)] & sigue & ~corte & ~np.r_[False, corte[:-1]]; x = (sal - ent) / atr; return pd.DataFrame(dict(fecha=F, bloque=k.blq.to_numpy(str), mercado=s, bruto=x, R=x - friccion_rt_puntos(MICRO[s], "base") / atr))[si & np.isfinite(x)]


if __name__ == "__main__":
    ensayo = sys.argv[1:] == ["ensayo"]; B = ("DESC",) if ensayo else ("REP", "HOLDOUT"); out = {}
    with Pool(4) as p: mia = pd.concat(p.map(mercado, MICRO))
    pub = leer.por_mercado(); pub = pub[pub.clase == "EVENTO"]
    for b in B:
        x, y = (z[z.bloque == b].set_index(["fecha", "mercado"])[["R"]] for z in (mia, pub)); J = x.join(y, how="outer", lsuffix="_mia", rsuffix="_pub"); T = J.dropna(); e = (T.R_mia - T.R_pub).abs()
        out[b] = dict(mias=len(x), publicadas=len(y), comunes=len(T), iguales_a_un_centesimo=int((e <= .01).sum()), neto_mio=round(float(x.R.mean()), 4), neto_publicado=round(float(y.R.mean()), 4)); print(b, out[b]); print(J[J.isna().any(axis=1)].head(12).to_string()); print(T[e > .01].head(8).to_string())
    if not ensayo: (DIR / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
