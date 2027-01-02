"""Operaciones de cada pata propia, en puntos y con hora de entrada y salida, sólo DESC. Reglas ya escritas en sus carpetas; acá no se elige nada.
Uso: INTA=<panel de intradia_nuevas_indices_20261224> python patas.py <salida.pkl>"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(R.parents[1]), str(R / "intradia_nuevas_indices_20261224")]
import base as B  # noqa: E402
from edgelab.costos import friccion_rt_puntos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.live_swing.devuelve_cierre import CIERRE_FIN, CIERRE_INI, INDICES, UMBRAL  # noqa: E402

VP = {"NQ": 2.0, "ES": 5.0, "YM": 0.5, "RTY": 5.0}; A0, FIN = B.col("09:30"), B.col("15:55"); h = lambda m: f"{m // 60:02d}:{m % 60:02d}"
CAL = pd.read_parquet(B.ROOT / "data/m1nt8/us_market_events_calendar_2006_2026.parquet", columns=["is_monthly_opex"]); CAL.index = pd.DatetimeIndex(CAL.index).strftime("%Y%m%d").astype(int)


def reversion_de_dia(p):
    s = importlib.util.spec_from_file_location("s2i", R / "s2i_reversion_20261224/medir.py"); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); S, E, _ = m.estados(p)
    return (S["IBS10"] | S["PANICO_AMPLIO"]) & E["cierre cayo"]


def fijas(p, pata, lado, t0, t1, fuerza=None):
    o = B.ops(p, lado, t0, t1); i = np.searchsorted(p.fe, o.f); a, b = p.px(t0)[i], p.px(t1)[i]
    return pd.DataFrame(dict(pata=pata, sym=p.sym, f=o.f.to_numpy(), lado=o.lado.to_numpy(), ini=B.col(t0) - A0, fin=B.col(t1) - A0, ent=a, sal=b, atr=p.atr[i], neto_atr=o.neto.to_numpy(), fuerza=np.abs(fuerza[i]) if fuerza is not None else 0.0))


def orb(p, reloj):
    """Entradas publicadas en OPS.csv.gz (sólo filas DESC); el minuto de salida se rehace con los minutos del mismo día y la regla de `regla.py`.
    OJO: `regla.py` resta un minuto creyendo que la vela marca su final, pero marca su inicio (el volumen salta en 09:30). Lo publicado corre entonces con el reloj un minuto después: velas de 5 min desde las 09:31 y salida 15:56. Con `reloj`=1 calzan las 815."""
    o = pd.read_csv(R / "orb_contexto_nq_rep_20261223/OPS.csv.gz"); o = o[o.bloque == "DESC"]; assert all(a5_bloque(int(x)) == "DESC" for x in o.fecha.unique()); L = []; ix = {int(f): i for i, f in enumerate(p.fe)}; mal = 0
    for r in o.itertuples():
        d = ix.get(int(r.fecha))
        if d is None: mal += 1; continue
        O, H, Lo, C, V = (np.roll(getattr(p, k)[d].astype(float), -reloj) for k in "OHLCV"); b = lambda x: x[A0:A0 + 390].reshape(78, 5); c = pd.Series(np.r_[p.Cf[d, A0 - 1 + reloj], C[A0:A0 + 390]]).ffill().to_numpy()[5::5]
        hh, ll, vol = np.fmax(np.nanmax(b(H), 1), c), np.fmin(np.nanmin(b(Lo), 1), c), np.nansum(b(V), 1); lv = np.sign(c - np.cumsum((hh + ll + c) / 3 * vol) / np.maximum(np.cumsum(vol), 1)); m, s = int(r.minuto), int(r.lado); e = O[m]; niv = e - s * r.riesgo_pts; g, u, q = None, e, m
        for q in range(m, FIN):
            if C[q] != C[q]: continue
            j = (q - A0) // 5 - 1
            if q > m and (q - A0) % 5 == 0 and lv[j] == -s and lv[j - 1] == -s: g = s * (O[q] - e); break
            if (Lo[q] <= niv) if s > 0 else (H[q] >= niv): g = s * ((niv if q == m or s * (O[q] - niv) > 0 else O[q]) - e); q += 1; break
            u = C[q]
        else: q = FIN
        g = s * (u - e) if g is None else g; ok = abs(g - r.bruto * r.riesgo_pts) < .5; mal += not ok
        L.append(dict(pata="ORB" if r.clase == "EVENTO" else "ORB_SIN", sym="NQ", f=int(r.fecha), lado=s, ini=m - A0 + reloj, fin=q - A0 + reloj, ent=e, sal=e + s * r.bruto * r.riesgo_pts, atr=r.riesgo_pts / .4, neto_atr=r.R * .4, fuerza=0.0, igual=ok, nivel=niv, dif=g - r.bruto * r.riesgo_pts))
    o = pd.DataFrame(L); print("ORB: operaciones", len(o), "| salida rehecha distinta de la publicada o sin día", mal); return o


def main(sal):
    T, PX = [], {}
    for s in INDICES:
        p = B.P(s); assert all(a5_bloque(int(x)) == "DESC" for x in p.fe)
        v = p.prev(np.where(p.entera, (np.mean([p.sig(h(t)) for t in CIERRE_FIN], 0) - np.mean([p.sig(h(t)) for t in CIERRE_INI], 0)) / p.atr, np.nan)); l = -np.sign(v) * (np.abs(v) > UMBRAL)
        T.append(fijas(p, "DEVUELVE", l, "09:31", "15:55", v)); T.append(fijas(p, "REVERSION", reversion_de_dia(p) * 1.0, "09:31", "15:55", v))
        for k in np.random.default_rng(3).choice(np.arange(30, 1200), 40, replace=False): T.append(fijas(p, f"CORRIDA{k}", np.roll(np.nan_to_num(l), k), "09:31", "15:55"))
        if s == "NQ": T.append(orb(p, 1)); T.append(fijas(p, "VIERNES3", -1.0 * CAL.is_monthly_opex.reindex(p.fe).eq(True).to_numpy(), "09:31", "11:00"))
        PX[s] = dict(fe=p.fe, **{k: getattr(p, k)[:, A0:FIN + 3].copy() for k in "OHL"}, Cf=p.Cf[:, A0:FIN + 3].astype(np.float32), ref=float(p.sig("15:55")[-1])); del p
    T = pd.concat(T, ignore_index=True); pd.to_pickle(dict(T=T, PX=PX), sal); x = T[~T.pata.str.startswith("CORRIDA")]
    print("Control contra lo publicado (ATR netos con costo de mini; ORB en 0,4 ATR = 1 R):")
    for (a, s), g in x.groupby(["pata", "sym"]): d = g.groupby("f").neto_atr.sum(); print(f"{a:10s}{s:4s} n {len(g):5d}  neto {g.neto_atr.mean():+.4f} ATR  R {g.neto_atr.mean() / .4:+.4f}  t día {d.mean() / d.std() * len(d) ** .5:.2f}  2018+ {g[g.f > 20180000].neto_atr.mean():+.4f}")
    for a in ("DEVUELVE", "REVERSION"): g = x[x.pata == a]; d = g.groupby("f").neto_atr.sum(); print(a, "junta n", len(g), "neto", round(g.neto_atr.mean(), 4), "t suma diaria", round(d.mean() / d.std() * len(d) ** .5, 2))
    print({s: (PX[s]["ref"], round(friccion_rt_puntos(INDICES[s]) * VP[s], 2)) for s in PX})


if __name__ == "__main__": main(sys.argv[1])
