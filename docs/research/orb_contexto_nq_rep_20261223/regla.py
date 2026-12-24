"""ORB_CONTEXTO_NQ_REP_20261223: ruptura del rango de los primeros 15 y 60 minutos de NQ, sólo con 2 de 3 contextos, salida por VWAP.

Escrita desde los minutos, sin importar el código exploratorio. K68: excluye nada — cada operación abre y cierra en la misma sesión; el ATR y los
contextos usan rangos y movimientos dentro de cada sesión, así que un empalme de contrato no entra.
Los contextos usan sesiones anteriores de cualquier bloque como dato pasado; sólo se calculan resultados de los días de `bloques`."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(DIR.parents[2]))
from edgelab.costos import friccion_rt_puntos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

DATOS = "E:/EdgeLab-turnos/flujo_20261222/datos/m1nt8_v2/NQ_M1_nonadj_utc.parquet"
VIX = "E:/EdgeLab-rev1206/data/m1nt8/cboe_volatility_daily.parquet"
AP, FIN, STOP = 930, 1315, 0.4                       # minutos desde las 18:00 NY: 9:30 y 15:55; stop en ATR


def sesiones(datos: str = DATOS):
    """[sesión, minuto desde 18:00 NY, OHLCV] y la fecha de cada sesión. La marca de NT8 es el final del minuto."""
    m = pd.read_parquet(datos, columns=["open", "high", "low", "close", "volume"], filters=[("datetime", ">=", pd.Timestamp("2016-01-01")), ("datetime", "<", pd.Timestamp("2026-09-30 21:00"))])
    q = (m.index.tz_localize("UTC") - pd.Timedelta(minutes=1)).tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6)
    dia, mi = q.normalize(), (q.hour * 60 + q.minute).to_numpy(); ok = mi < 1380; u, i = np.unique(dia[ok].to_numpy(), return_inverse=True); q = np.bincount(i) >= 400; n = np.cumsum(q) - 1; z = q[i]
    A = np.full((int(q.sum()), 1380, 5), np.nan); A[n[i[z]], mi[ok][z]] = m.to_numpy(float)[ok][z]; return A, pd.DatetimeIndex(u[q])


def contexto(A, dias, vix: str = VIX):
    """ATR previo, ayer de ida y vuelta, VIX sin salto y noche (con signo), todo conocido a las 9:30."""
    H, L, C = np.nanmax(A[:, :, 1], 1), np.nanmin(A[:, :, 2], 1), pd.DataFrame(A[:, :, 3]).ffill(axis=1).to_numpy(); pct = lambda x: pd.Series(x).rolling(250, min_periods=60).rank(pct=True).to_numpy()
    atr = pd.Series(H - L).shift(1).rolling(20).mean().to_numpy(); ini = pd.DataFrame(A[:, :60, 0]).bfill(axis=1).to_numpy()[:, 0]
    c15 = pd.DataFrame(C[:, 14::15]); e = c15.T.ewm(span=20, adjust=False).mean().T.to_numpy(); B = A.reshape(len(A), 92, 15, 5); w = slice(62, 88)
    toca = (np.nanmax(B[:, w, :, 1], 2) >= e[:, w]) & (np.nanmin(B[:, w, :, 2], 2) <= e[:, w]); ayer = pct(pd.Series(toca.sum(1).astype(float)).shift(1)) > .5
    v = pd.read_parquet(vix, columns=["vix_close"]).vix_close; v = v[v.index < "2026-09-30"]; j = np.searchsorted(v.index.to_numpy(), dias.to_numpy(), side="left") - 1; calma = pct(v.pct_change().to_numpy()[j]) < .6
    return atr, ayer, calma, (C[:, AP - 1] - ini) / atr


def operaciones(bloques: tuple[str, ...], datos: str = DATOS) -> pd.DataFrame:
    """Una fila por operación. `EVENTO`: al menos 2 contextos. `NADA`: la misma ruptura con 0 o 1, el placebo."""
    A, dias = sesiones(datos); atr, ayer, calma, noche = contexto(A, dias); fe = dias.strftime("%Y%m%d").astype(int).to_numpy(); bl = np.array([a5_bloque(int(f)) for f in fe]); out = []
    usa = np.flatnonzero(np.isin(bl, bloques) & (fe >= 20180101) & (fe <= 20260929) & np.isfinite(atr) & np.isfinite(A[:, 1300:FIN, 3]).any(1))
    c1, c2 = friccion_rt_puntos("NQ", "base"), max(friccion_rt_puntos("NQ", "adverso"), friccion_rt_puntos("MNQ", "adverso"))
    for d in usa:
        x = A[d]; b = x[AP:AP + 390].reshape(78, 5, 5); c = pd.Series(np.r_[pd.Series(x[:AP, 3]).ffill().iloc[-1], x[AP:AP + 390, 3]]).ffill().to_numpy()[5::5]
        h, l, vol = np.fmax(np.nanmax(b[:, :, 1], 1), c), np.fmin(np.nanmin(b[:, :, 2], 1), c), np.nansum(b[:, :, 4], 1); vw = np.cumsum((h + l + c) / 3 * vol) / np.maximum(np.cumsum(vol), 1); lado_vw = np.sign(c - vw); se = []
        for n in (3, 12):                                   # primer cierre fuera del rango; si no sirve, ese rango no opera más
            f = np.flatnonzero((c[n:] > h[:n].max()) | (c[n:] < l[:n].min()))
            if len(f) and f[0] + n < 66: se.append((f[0] + n, 1 if c[f[0] + n] > h[:n].max() else -1))
        libre = dict(EVENTO=-1, NADA=-1)
        for k, s in sorted(se, key=lambda q: q[0]):
            m = AP + 5 * (k + 1); clase = "EVENTO" if int(ayer[d]) + int(calma[d]) + int(s * noche[d] > .1) >= 2 else "NADA"
            if m < libre[clase] or not np.isfinite(x[m, 3]): continue
            p = x[m, 0]; st = STOP * atr[d]; nivel = p - s * st; g, u, r = None, p, m
            for r in range(m, FIN):
                o, hi, lo, ci = x[r, :4]
                if ci != ci: continue
                j = (r - AP) // 5 - 1
                if r > m and (r - AP) % 5 == 0 and lado_vw[j] == -s and lado_vw[j - 1] == -s: g = s * (o - p); break
                if (lo <= nivel) if s > 0 else (hi >= nivel): g = s * ((nivel if r == m or s * (o - nivel) > 0 else o) - p); r += 1; stop = True; break
                u = ci
            else: r = FIN
            stop = g is not None and r > m and abs(g) >= st * .999 and g < 0; g = s * (u - p) if g is None else g; libre[clase] = r
            out.append((int(fe[d]), bl[d], clase, s, int(m), st, g / st, c1 / st, (g - c1) / st, (g - c2) / st, bool(stop)))
    return pd.DataFrame(out, columns=["fecha", "bloque", "clase", "lado", "minuto", "riesgo_pts", "bruto", "costo", "R", "R_adv", "stop"])


def main():
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.sdk import regla_fija as RF
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura de REP es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", RF.ROOT): raise SystemExit("K51: la campaña no está contada")
    L, fam = LibroLord(), "ORB_CONTEXTO"; L.reservar(fam, DIR.name); R = RF.correr(DIR, lambda: {"ORB_CTX": operaciones(("DESC", "REP"))}, extra=dict(primarias=["ORB_CTX"]))
    R["lord"] = L.resolver(fam, DIR.name, [("ORB_CTX", R["REP"]["ORB_CTX"]["p"] if R["REP"] else 1.0)])
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__": main()
