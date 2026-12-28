"""Curva acumulada de las operaciones ya leídas (no lee precios). K68: ajusta — hereda las operaciones de leer.py. Uso: curva.py salida.html"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent; T = pd.read_csv(D / "OPS_LECTURA.csv.gz"); q = T.groupby(["fecha", "bloque"]).neto.sum().reset_index().sort_values("fecha"); q["t"] = pd.to_datetime(q.fecha.astype(str)); q["c"] = q.neto.cumsum(); q["nuevo"] = q.bloque != "DESC"
W, x0, x1 = 1000, 60, 850; t0, t1 = pd.Timestamp("2006-01-01"), pd.Timestamp("2026-10-01"); X = lambda t: x0 + (x1 - x0) * ((t - t0) / (t1 - t0)); f = lambda v: f"{v:+.1f}".replace(".", ",").replace("-", "−")
def panel(y0, y1, lo, hi, paso, series, fondo):
    Y = lambda v: y1 - (y1 - y0) * (v - lo) / (hi - lo); s = []
    if fondo:
        for a in pd.period_range(t0, t1 - pd.Timedelta(days=1), freq="M"):
            from edgelab.holdout import a5_bloque
            if a5_bloque(a.year * 10000 + a.month * 100 + 15) in ("REP", "HOLDOUT"): u, v = X(a.start_time), X((a + 1).start_time); s.append(f'<rect x="{u:.1f}" y="{y0}" width="{v - u + .3:.1f}" height="{y1 - y0}" fill="#fbe3d6"/>')
    for v in range(int(np.ceil(lo / paso) * paso), int(hi) + 1, paso): s.append(f'<line x1="{x0}" x2="{x1}" y1="{Y(v):.1f}" y2="{Y(v):.1f}" stroke="{"#8a8984" if v == 0 else "#e4e3df"}"/><text x="{x0 - 8}" y="{Y(v) + 4:.1f}" text-anchor="end">{str(v).replace("-", "−")}</text>')
    for a in range(2006, 2027, 2): s.append(f'<text x="{X(pd.Timestamp(a, 1, 1)):.1f}" y="{y1 + 18}" text-anchor="middle">{a}</text>')
    for z, col, nom in series:
        p = f"M{x0},{Y(0):.1f}"
        for t, c in zip(z.t, z.neto.cumsum()): p += f"H{X(t):.1f}V{Y(c):.1f}"
        c = z.neto.sum(); s.append(f'<path d="{p}H{x1}" fill="none" stroke="{col}" stroke-width="2"/><text x="{x1 + 8}" y="{Y(c) - 2:.1f}" class="n">{nom}</text><text x="{x1 + 8}" y="{Y(c) + 15:.1f}">{f(c)} ATR</text>')
    return "".join(s)
des, nue = q[~q.nuevo], q[q.nuevo]; a, b = q.neto.cumsum(), pd.concat([des.neto.cumsum(), nue.neto.cumsum()]); r = lambda z: (np.floor(min(0, z.min()) / 10) * 10, np.ceil(z.max() / 10) * 10)
h = f'''<!doctype html><html lang="es"><meta charset="utf-8"><title>Bonos con miedo, curva entera</title><style>body{{margin:0;background:#fcfcfb;font:13px system-ui,sans-serif;color:#0b0b0b;width:{W}px}}svg text{{fill:#52514e;font-size:13px}}svg .n{{fill:#0b0b0b;font-weight:600}}svg .h{{fill:#0b0b0b;font-size:16px;font-weight:600}}h1{{font-size:21px;margin:22px 22px 4px}}p{{margin:0 22px 6px;color:#52514e;font-size:14px}}</style>
<h1>Bonos con miedo: ganaba donde se eligió y pierde en los meses nuevos</h1><p>Ganancia neta acumulada en ATR (1 ATR = 1 R), sumando ES, NQ, YM y RTY. 2006 a septiembre de 2026.</p>
<svg width="{W}" height="760" role="img" aria-label="Curva acumulada"><text x="22" y="28" class="h">Todo en orden de fecha</text><rect x="238" y="16" width="14" height="14" fill="#fbe3d6"/><text x="258" y="28">meses de REP y HOLDOUT, leídos ahora</text>{panel(45, 370, *r(a), 20, [(q, "#2a78d6", "Todo junto")], True)}
<text x="22" y="430" class="h">Los mismos días, separados</text>{panel(447, 725, *r(b), 20, [(des, "#2a78d6", "DESC"), (nue, "#eb6834", "REP y HOLDOUT")], False)}</svg></html>'''
Path(sys.argv[1]).write_text(h, encoding="utf-8"); print(q.groupby("nuevo").neto.agg(["size", "sum"]), q.neto.sum())
