"""Perfil de volumen verdadero (ticks) contra el repartido por velas, y la entrada A rehecha tick por tick. Sólo sesiones DESC de 2025-26. Uso: ticks.py SYM archivo.

K68: excluye — ver motor.velas; además se descarta la ventana si el precio de los ticks no es el de las velas."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor as M  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402


def leer(arch):
    """Ticks de las sesiones DESC, sin abrir los bloques que no tienen ninguna."""
    P = pq.ParquetFile(arch); i = P.schema_arrow.get_field_index("trade_date"); out = []
    for g in range(P.num_row_groups):
        s = P.metadata.row_group(g).column(i).statistics; d = pd.date_range(str(s.min), str(s.max)).strftime("%Y%m%d").astype(int)
        if not any(x < 20261001 and a5_bloque(int(x)) == "DESC" for x in d): continue
        t = P.read_row_group(g, columns=["ts_utc_ns", "price_ticks", "volume", "trade_date", "outside_regular"]).to_pandas(); t = t[~t.outside_regular]; b = {x: x < 20261001 and a5_bloque(int(x)) == "DESC" for x in t.trade_date.unique()}; t = t[t.trade_date.map(b).astype(bool)]; out.append(t[["ts_utc_ns", "price_ticks", "volume"]])
    t = pd.concat(out); o = np.argsort(t.ts_utc_ns.to_numpy(), kind="stable"); return [t[c].to_numpy()[o] for c in t]


if __name__ == "__main__":
    sym, arch = sys.argv[1:3]; tick, fr = M.costos.tick_size(sym), M.costos.friccion_rt_puntos(sym); B = M.velas(sym); ts, pt, vo = leer(arch); mt = ts // 60_000_000_000; mv = B["t"] // 60_000_000_000; R = []
    for (alto, N, r), (F, G, K) in M.correr(sym, B, defs=[(0., 60, .1), (0., 240, .1), (.5, 60, .1), (.5, 240, .1)]).items():
        F = F.reset_index(drop=True)
        for w in np.flatnonzero((F.atras.to_numpy() > 0) & (mv[F.j.to_numpy()] >= mt[0])):
            f = F.iloc[w]; j = int(f.j); i0 = j - int(f.atras); s = f.lado; a, b = np.searchsorted(mt, [mv[i0], mv[j] + 1])
            if b - a < 200 or (B["fecha"][i0:j + 1] != B["fecha"][j]).any() and not B["desc"][i0:j + 1].all(): continue
            p = s * pt[a:b] * tick; H, L = (B["h"], B["l"]) if s > 0 else (-B["l"], -B["h"])
            if abs(p.max() - H[i0:j + 1].max()) > 2 * tick or abs(p.min() - L[i0:j + 1].min()) > 2 * tick: R.append(dict(malo=True)); continue
            lo, hi = f.P - alto * f.D, f.Q + alto * f.D; KK = int(min(100, max(20, round((hi - lo) / tick)))); q = (p >= lo) & (p <= hi); h = np.bincount(np.minimum(((p[q] - lo) / (hi - lo) * KK).astype(int), KK - 1), vo[a:b][q].astype(float), KK); n = M._campanas(M._suave(h), lo, hi - lo)
            x = dict(malo=False, alto=alto, N=N, dos_velas=np.isfinite(f.pf), dos_ticks=np.isfinite(n[0]), fecha=int(f.fecha))
            if x["dos_velas"] and x["dos_ticks"]: x["dif"] = abs(n[3] - f.valle) / (hi - lo)
            for nom, v in (("velas", f.valle), ("ticks", n[3])):         # compra límite en el valle; stop 1 D; objetivo la zona; a las 15:55 afuera
                if not np.isfinite(v): continue
                v = np.ceil(v / tick) * tick; c = s * B["c"][j]
                if v >= c: continue
                e = b; ses = np.flatnonzero((B["ses"][j:j + 1500] == B["ses"][j]) & (B["min"][j:j + 1500] < 360 + 955))[-1] + j; z = np.searchsorted(mt, mv[ses] + 1); z30 = np.searchsorted(mt, min(mv[min(j + M.ESPERA, ses)], mv[ses] - 25) + 1); y = s * pt[e:z] * tick
                if len(y) < 10: continue
                y1 = y[:max(z30 - e, 0)]; ll = np.flatnonzero(y1 < v - tick / 2); ca = np.flatnonzero((y1 >= f.piso - tick / 2) | (y1 > f.Q + tick / 2))
                if not len(ll) or (len(ca) and ca[0] < ll[0]): continue
                y2 = y[ll[0]:]; rk = max(f.D, M.STOP_MIN * fr); st = np.flatnonzero(y2 <= v - rk + tick / 4); ob = np.flatnonzero(y2 > f.piso + tick / 2); i, k = (st[0] if len(st) else 1 << 40), (ob[0] if len(ob) else 1 << 40); x[f"R_{nom}"] = ((y2[i] if i < k else f.piso if k < i else y2[-1]) - v) / rk; x[f"costo_{nom}"] = fr / rk
            if f.kA >= 0: x["R_motor"] = G[w, 0, 4, 0] / K[w, 0, 4]
            R.append(x)
    R = pd.DataFrame(R); bien = R[~R.malo.astype(bool)]; am = bien.dropna(subset=["R_velas", "R_motor"]) if "R_motor" in bien else bien.iloc[:0]
    out = dict(sym=sym, ventanas=len(R), precio_distinto=int(R.malo.sum()), acuerdo_dos_campanas=round(float((bien.dos_velas == bien.dos_ticks).mean()), 3), valle_a_menos_del_5=round(float((bien.dif.dropna() < .05).mean()), 3), dif_mediana=round(float(bien.dif.median()), 4), motor_contra_ticks=dict(n=len(am), corr=round(float(am.R_velas.corr(am.R_motor)), 3), motor=round(float(am.R_motor.mean()), 4), ticks=round(float(am.R_velas.mean()), 4)))
    for nom in ("velas", "ticks"): v = bien[f"R_{nom}"].dropna(); out[f"valle_{nom}"] = dict(n=len(v), bruto_R=round(float(v.mean()), 4), t=round(float(v.mean() / v.std() * len(v) ** .5), 2), costo_R=round(float(bien[f"costo_{nom}"].mean()), 4))
    print(json.dumps(out, ensure_ascii=False), flush=True)
