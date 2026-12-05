"""TESOROS_FIN_DE_MES: la regla FXF3 (tools/fx_macro_fix_20261127.py) congelada, en la pre-muestra no usada 2002-07-30 → 2004-12-31.

Pre-registro: docs/research/tesoros_fin_de_mes_20261130/PREREGISTRO.md (1 prueba). Baja de Yahoo sólo hasta 2004-12-31 y guarda los
precios con sha256 en data/tesoros_premuestra/ (gitignorado) y la procedencia en la carpeta del resultado. Reutiliza el modelo de costos
de `macro_risk_premia_20261127._eval_weights`.

Uso: python tools/tesoros_fin_de_mes_20261130.py
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for p in (ROOT, ROOT / "tools"):
    sys.path.insert(0, str(p))

import macro_risk_premia_20261127 as MRP  # noqa: E402

OUT = ROOT / "docs/research/tesoros_fin_de_mes_20261130"
DATA = ROOT / "data/tesoros_premuestra"
P1 = 1027468800   # 2002-07-24
P2 = 1104537600   # 2005-01-01 (excluido)
FIN = pd.Timestamp("2004-12-31")


def bajar(sym: str) -> tuple[pd.Series, str]:
    """Precio ajustado de Yahoo entre P1 y P2 (nunca después de 2004-12-31)."""
    enc = urllib.parse.quote(sym, safe="")
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{enc}?period1={P1}&period2={P2}&interval=1d&events=div%2Csplits"
    raw = b""
    for _ in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
                raw = r.read()
            break
        except Exception:
            time.sleep(1.0)
    if not raw:
        raise SystemExit(f"no se pudo bajar {sym}")
    j = json.loads(raw.decode("utf-8"))["chart"]["result"][0]
    idx = pd.to_datetime(j["timestamp"], unit="s").tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).normalize()
    adj = j["indicators"].get("adjclose", [{}])[0].get("adjclose") or j["indicators"]["quote"][0]["close"]
    s = pd.Series(adj, index=idx, dtype=float).dropna()
    s = s[~s.index.duplicated(keep="last")]
    assert s.index.max() <= FIN, f"{sym}: dato posterior a 2004 ({s.index.max()})"
    DATA.mkdir(parents=True, exist_ok=True)
    s.to_frame("val").to_parquet(DATA / f"{sym.replace('^', 'IDX_')}.parquet")
    return s, hashlib.sha256(raw).hexdigest()


def pesos_fxf3(PX: pd.DataFrame, R: pd.DataFrame) -> pd.DataFrame:
    """Misma construcción que FXF3: +1 los últimos 3 días hábiles del mes, −1 los primeros 3, 1/vol 21 d, exposición bruta 1."""
    idx = PX.index
    ym = idx.to_period("M")
    ini = pd.Series(0, index=idx)
    fin = pd.Series(0, index=idx)
    for m in ym.unique():
        ix = np.flatnonzero(ym == m)
        ini.iloc[ix] = np.arange(1, len(ix) + 1)
        fin.iloc[ix] = np.arange(len(ix), 0, -1)
    sig = pd.Series(0.0, index=idx)
    sig[fin <= 3] = 1.0
    sig[ini <= 3] = -1.0
    cols = ["TLT", "IEF"]
    vol = (R[cols].rolling(21, min_periods=15).std() * np.sqrt(252)).clip(lower=0.03)
    w = (0.5 * sig).to_numpy()[:, None] / vol
    return w.div(w.abs().sum(axis=1).replace(0.0, np.nan).fillna(1.0), axis=0).where(sig != 0, 0.0)


def stats(m: pd.Series) -> dict:
    n, mu, sd = len(m), float(m.mean()), float(m.std(ddof=1))
    t = mu / (sd / math.sqrt(n)) if sd > 0 else 0.0
    sh = math.sqrt(12) * mu / sd if sd > 0 else 0.0
    se = math.sqrt(12 / n)
    return dict(meses=n, sh=round(sh, 3), t=round(t, 2), p_1c=round(1 - 0.5 * (1 + math.erf(t / math.sqrt(2))), 4),
                ic95_sh=[round(sh - 1.96 * se, 3), round(sh + 1.96 * se, 3)], mde_sh_p80=round(2.487 * se, 3),
                meses_pos=round(float((m > 0).mean()), 3))


def main():
    from registro_global import exigir_contada
    exigir_contada(OUT / "PREREGISTRO.md")
    series, shas = {}, {}
    for s in ("TLT", "IEF", "SHY", "^IRX"):
        series[s], shas[s] = bajar(s)
    PX = pd.DataFrame({k: v for k, v in series.items() if not k.startswith("^")}).dropna()
    R = PX.pct_change()
    W = pesos_fxf3(PX, R)
    net, net2, turn = MRP._eval_weights(R[["TLT", "IEF"]], W, tx_bps=5.0, eq_borrow_bps=100.0, noneq_borrow_bps=50.0)
    rf = (series["^IRX"].reindex(PX.index).ffill().shift(1) / 100.0 / 252.0).fillna(0.0)
    expo = W.shift(1).fillna(0.0).sum(axis=1)                     # exposición neta ejecutada (la misma que usa _eval_weights)
    exc = (net - expo * rf).iloc[22:]                             # sin el arranque de la vol de 21 días
    exc2 = (net2 - expo * rf).iloc[22:]
    m = exc.groupby(exc.index.to_period("M")).sum()
    st = stats(m)
    ver = "EN_CONTRA" if m.mean() <= 0 else ("A_FAVOR" if st["t"] >= 1.645 else "NO_CONCLUYENTE")
    desc = {}
    for c in ("TLT", "IEF", "SHY"):
        r = R[c].dropna()
        g = r.groupby(r.index.to_period("M"))
        fin = (g.cumcount(ascending=False) < 2)
        a, b = r[fin], r[~fin]
        t = (a.mean() - b.mean()) / math.sqrt(a.var() / len(a) + b.var() / len(b))
        desc[c] = dict(pb_ultimos2=round(a.mean() * 1e4, 2), pb_resto=round(b.mean() * 1e4, 2), t=round(float(t), 2))
    res = dict(periodo=[str(exc.index.min().date()), str(exc.index.max().date())], primario=dict(st, veredicto=ver),
               costo_x2=stats(exc2.groupby(exc2.index.to_period("M")).sum()), rotacion_anual=turn,
               descriptivo_ultimos_dos_dias=desc, meses={str(k): round(float(v), 5) for k, v in m.items()})
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT / "PROCEDENCIA.json").write_text(json.dumps(dict(fuente="Yahoo chart v8, adjclose", period1=P1, period2=P2, sha256=shas),
                                                     indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "meses"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
