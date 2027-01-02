"""Champions 2025-26: orden apoyada en la cuota viva de Pinnacle, minuto a minuto. Uso: python vivo.py <carpeta de la muestra> <carpeta de trabajo> <salida.json>. K68: sin futuros."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

import bajar
from bajar_operaciones import una as bajar_ops
from cruzar import unir
from edgelab.holdout import a5_bloque
from esperar import res, seg

M, W = Path(sys.argv[1]), Path(sys.argv[2])


def partidos():
    m = pd.read_parquet(M / "matches.parquet"); m["inicio"] = pd.to_datetime(m.kickoff_utc, utc=True); m = m[m.inicio.map(lambda t: a5_bloque(int(t.strftime("%Y%m%d"))) == "DESC")]; o = pd.read_parquet(M / "odds_1x2.parquet"); o = o[(o.bookmaker.str.lower() == "pinnacle") & o.match_id.isin(m.match_id)].copy(); o["seg"] = seg(pd.to_datetime(o.quote_time_utc, utc=True)); q = 1 / o[["home_odds", "draw_odds", "away_odds"]].astype(float); ok = q.notna().all(axis=1) & q.sum(axis=1).between(1, 1.2)
    for i, k in enumerate("HDA"): o["c" + k] = q.iloc[:, i] / q.sum(axis=1)
    o = o[ok].merge(m[["match_id", "inicio"]], on="match_id"); o = o[o.seg < seg(o.inicio)].sort_values(["match_id", "seg", "sequence"]); c = o.groupby("match_id")[["cH", "cD", "cA"]].last(); m = m.join(c, on="match_id").dropna(subset=["cH"]); m = m.assign(liga="UCL", fecha=m.inicio.dt.tz_localize(None).dt.normalize(), HomeTeam=m.home_team, AwayTeam=m.away_team, FTR=np.select([m.home_ft > m.away_ft, m.home_ft == m.away_ft], ["H", "D"], "A"), cieH=m.cH, cieD=m.cD, cieA=m.cA); return m[["match_id", "liga", "fecha", "inicio", "HomeTeam", "AwayTeam", "FTR", "cieH", "cieD", "cieA"]], o


def operar(u, t, o, m):
    """C: una por contrato, lado y hora, precio de la cuota conocida el minuto anterior. D: cruza en la operación siguiente a la que avisa."""
    t = t.merge(u, on="ticker"); t = t[t.seg < seg(t.inicio)].sort_values("seg", kind="stable"); z = o[["match_id", "seg", "cH", "cD", "cA"]].sort_values("seg").assign(sabe=lambda d: d.seg + 60).drop(columns="seg"); t = pd.merge_asof(t, z, left_on="seg", right_on="sabe", by="match_id").dropna(subset=["cH"]); viva, cie = (np.select([t.k == "H", t.k == "D"], [t[a + "H"], t[a + "D"]], t[a + "A"]).astype(float) * 100 for a in ("c", "cie")); s = t.compra.to_numpy()
    t["paga"] = np.where(s, t.p, 100 - t.p); v = np.where(s, viva, 100 - viva); f = np.where(s, cie, 100 - cie); gana = np.where(s, t.si, ~t.si.astype(bool)); t["lado"] = np.where(s, "SI", "NO")
    q = np.ceil(v + m - 1e-9); c = t[(t.paga > q) & (q >= 3) & (q <= 97)].copy(); i = c.index; c["q"] = q[i]; com = .0175 * c.q * (100 - c.q) / 100; c["g"] = c.q - 100. * gana[i] - com; c["v"] = c.q - f[i] - com; c["hora"] = c.seg // 3600; c["pasa"] = c.groupby(["ticker", "lado", "hora"]).n.transform("sum"); c = c.groupby(["ticker", "lado", "hora"], as_index=False).first()
    t["barato"] = t.paga + 7 * t.paga * (100 - t.paga) / 1e4 < v - (m - 1); t["av"] = t.groupby(["ticker", "lado"]).barato.shift(1, fill_value=False); d = t[t.av & t.paga.between(3, 97)].copy(); i = d.index; d["hora"] = d.seg // 3600; com = 7 * d.paga * (100 - d.paga) / 1e4; d["g"] = 100. * gana[i] - d.paga - com; d["v"] = f[i] - d.paga - com; d["q"] = 100 - d.paga; d["pasa"] = d.n; d = d.groupby(["ticker", "lado", "hora"], as_index=False).first(); return c, d


if __name__ == "__main__":
    f = W / "ucl.parquet"
    if not f.exists(): bajar.LIGAS["KXUCLGAME"] = "UCL"; pd.DataFrame(bajar.una("KXUCLGAME"), columns=["serie", "liga", "ticker", "ev", "lado", "a", "b", "regla", "si", "cierre", "previsto", "vol"]).to_parquet(f)
    k = pd.read_parquet(f); x, o = partidos(); u = unir(k, x); u = u[u.groupby("ev").k.transform("nunique") == 3]; print("Kalshi", k.ev.nunique(), "muestra", len(x), "unidos", u.ev.nunique(), "coinciden", round((u.si == (u.k == u.FTR)).mean(), 3)); h = (pd.to_datetime(u.cierre_k, utc=True, format="ISO8601") - u.inicio).dt.total_seconds() / 3600; u = u[h.between(1.6, 4)]; g = W / "ucl_ops.parquet"
    if not g.exists():
        with ThreadPoolExecutor(5) as ex: r = [y for z in ex.map(bajar_ops, [(a, int(b.timestamp())) for a, b in zip(u.ticker, u.inicio)]) for y in z]
        pd.DataFrame(r, columns=["ticker", "seg", "p", "n", "compra"]).to_parquet(g)
    t = pd.read_parquet(g); S = {"partidos": u.ev.nunique(), "operaciones": len(t)}
    for m in (2, 1, 3, 4):
        c, d = operar(u, t, o, m); S[f"C espera a {m}"] = res(c); S[f"D cruza con {m - 1} de sobra"] = res(d)
        if m == 2:
            for me, y in c.groupby(c.fecha.dt.strftime("%Y-%m")): S[f"   C mes {me}"] = res(y)
            for l, y in c.groupby("lado"): S[f"   C vendo {l}"] = res(y)
            j = (seg(c.inicio) - c.seg) / 3600; S["   C última hora"] = res(c[j <= 1]); S["   C antes"] = res(c[j > 1])
    print("\n".join(f"{a}: {list(b.values()) if isinstance(b, dict) else b}" for a, b in S.items())); Path(sys.argv[3]).write_text(json.dumps(S, indent=1, ensure_ascii=False, default=float))
