"""E4: ¿la temporada cambia la reversión? IBS bajo de la víspera (09:30-16:00 NY) -> largo 18:30-16:00, dentro y fuera de temporada. Y extremo del día previo por mercado local."""
import json, numpy as np, pandas as pd
from comun import *
out = {}
for s in ("ES", "NQ", "YM", "RTY", "DEUIDXEUR", "FRAIDXEUR", "JPNIDXJPY"):
    loc = s in ("DEUIDXEUR", "FRAIDXEUR"); M = Mk(s, 1 if loc else None); a, b = (480, 1320) if loc else (570, 960); col = [k for k in M.P["o"].columns if a <= k < b]; h, l, c = np.nanmax(M.P["h"][col].to_numpy(), 1), np.nanmin(M.P["l"][col].to_numpy(), 1), M.P["c"][b - 30].to_numpy(); ib = (c - l) / (h - l); pv = np.r_[np.nan, ib[:-1]]; pv[(M.gap > 4) | M.emp] = np.nan
    g, co = M.ret(480, 1320, 1.5) if loc else M.ret(-330, 960, 1.5); n = g - co
    for u in (0.1, 0.2):
        for ep, y in (("todo", M.ses > 0), ("22", M.ses > 20220000)):
            f = lambda w: (int(np.isfinite(n[w]).sum()), round(float(np.nanmean(n[w])), 4), round(float(t_(n[w])), 2)); out[f"{s[:3]}_{u}_{ep}"] = dict(ibs_temp=f((pv < u) & M.temp & y), ibs_fuera=f((pv < u) & ~M.temp & y), sin_ibs_temp=f((pv >= u) & M.temp & y), sin_ibs_fuera=f((pv >= u) & ~M.temp & y))
json.dump(out, open(D.parent / "E4.json", "w"), indent=1); [print(k, v) for k, v in out.items()]
