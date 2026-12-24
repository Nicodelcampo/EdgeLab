#!/usr/bin/env python3
"""Medicion de spread real a las 18:05 ET vs 18:30 ET vs RTH en MGC, ZB, 6E, 6B y 6J (0 alpha).

Solo lectura, 0 pruebas alfa. Respeta estrictamente manifest.jsonl (OK), libro valido
(bid > 0, ask >= bid) y holdout.a5_bloque(dia) in ("DESC", "REP", "EMBARGO"), < 2026-10-01.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402

DIR = Path(__file__).resolve().parent
FUENTES = {
    "MGC": [(Path(r"E:\DatosNT8\tick_history_MGC_20261002"), "MGC_")],
    "ZB": [
        (Path(r"E:\DatosNT8\tick_history"), "ZB_"),
        (Path(r"E:\DatosNT8\tick_history_completar_20261001"), "ZB_"),
    ],
    "6E": [(Path(r"E:\DatosNT8\tick_history"), "6E_")],
    "6B": [(Path(r"E:\DatosNT8\tick_history"), "6B_")],
    "6J": [(Path(r"E:\DatosNT8\tick_history"), "6J_")],
}
VENTANAS = [
    ("18:00-18:05", 1080, 1085),
    ("18:05-18:15", 1085, 1095),
    ("18:15-18:30", 1095, 1110),
    ("18:30-20:00", 1110, 1200),
    ("03:00-08:20", 180, 500),
    ("09:30-15:55", 570, 955),
    ("16:00-16:35", 960, 995),
]
MAX_BIN = 60


def _stats_hist(h: np.ndarray, tick_usd: float) -> dict[str, Any]:
    n = int(h.sum())
    if n == 0:
        return dict(n=0)
    ks = np.arange(len(h))
    cs = np.cumsum(h)
    q = lambda p: int(np.searchsorted(cs, p * n))
    med, p75, p90 = q(0.50), q(0.75), q(0.90)
    mean_t = float((h * ks).sum() / n)
    return dict(
        n=n,
        media_ticks=round(mean_t, 3),
        mediana_ticks=med,
        p75_ticks=p75,
        p90_ticks=p90,
        frac_le1=round(float(h[:2].sum() / n), 3),
        media_usd=round(mean_t * tick_usd, 2),
    )


def medir_inst(inst: str, pares: list[tuple[Path, str]]) -> dict[str, Any]:
    tick = costos.tick_size(inst)
    tick_usd = costos.tick_value_usd(inst)
    canon = costos.spread_ticks(inst)
    hist = {k: np.zeros(MAX_BIN + 1, np.int64) for k, *_ in VENTANAS}
    hist_dom = np.zeros(MAX_BIN + 1, np.int64)
    hist_sem = np.zeros(MAX_BIN + 1, np.int64)
    dias_validos: set[int] = set()
    ticks_leidos = 0
    ticks_inv = 0

    for root, pref in pares:
        if not root.exists():
            continue
        for d in sorted(root.iterdir()):
            if not (d.is_dir() and d.name.startswith(pref)):
                continue
            man_p = d / "manifest.jsonl"
            if not man_p.exists():
                continue
            man = {r["day_nt_local"]: r for r in map(json.loads, man_p.read_text(encoding="utf-8").splitlines()) if r}
            for f in sorted(d.glob("*.Last.utc.txt")):
                dia_s = f.name[:8]
                if man.get(dia_s, {}).get("status") != "OK" or int(dia_s) >= 20261001 or f.stat().st_size == 0:
                    continue
                for ch in pd.read_csv(f, sep=";", header=None, names=["t", "p", "b", "a", "v"], dtype={"t": str}, chunksize=1_000_000):
                    ticks_leidos += len(ch)
                    et = pd.to_datetime(ch.t.str[:15], format="%Y%m%d %H%M%S", utc=True).dt.tz_convert("America/New_York")
                    dd = (et.dt.year * 10000 + et.dt.month * 100 + et.dt.day).to_numpy()
                    m = (et.dt.hour * 60 + et.dt.minute).to_numpy()
                    dow = et.dt.dayofweek.to_numpy()
                    s = ((ch.a - ch.b) / tick).round().to_numpy(float)
                    val = (ch.b > 0).to_numpy() & (s >= 0) & np.isfinite(s)
                    ticks_inv += int((~val).sum())
                    ok_d = np.zeros(len(dd), bool)
                    for x in np.unique(dd):
                        if int(x) < 20261001 and holdout.a5_bloque(int(x)) in ("DESC", "REP", "EMBARGO"):
                            ok_d |= dd == x
                    q = val & ok_d
                    if not q.any():
                        continue
                    for x in np.unique(dd[q]):
                        dias_validos.add(int(x))
                    sb = np.clip(s[q], 0, MAX_BIN).astype(int)
                    mq, dq = m[q], dow[q]
                    for k, a0, b0 in VENTANAS:
                        sel = (mq >= a0) & (mq < b0)
                        if sel.any():
                            np.add.at(hist[k], sb[sel], 1)
                    sel_d = (dq == 6) & (mq >= 1085) & (mq < 1110)
                    if sel_d.any():
                        np.add.at(hist_dom, sb[sel_d], 1)
                    sel_s = (dq <= 3) & (mq >= 1085) & (mq < 1110)
                    if sel_s.any():
                        np.add.at(hist_sem, sb[sel_s], 1)

    out_v = {k: _stats_hist(h, tick_usd) for k, h in hist.items()}
    rth = out_v["09:30-15:55"].get("media_ticks")
    r1805 = out_v["18:05-18:15"].get("media_ticks")
    r1830 = out_v["18:30-20:00"].get("media_ticks")
    return dict(
        instrumento=inst,
        tick_size=tick,
        tick_value_usd=tick_usd,
        spread_canonico_ticks=canon,
        dias_validos=len(dias_validos),
        rango_dias=[min(dias_validos), max(dias_validos)] if dias_validos else [],
        ticks_leidos=ticks_leidos,
        ticks_invalidos=ticks_inv,
        ratio_1805_vs_rth=round(r1805 / rth, 2) if (rth and r1805 is not None) else None,
        ratio_1830_vs_rth=round(r1830 / rth, 2) if (rth and r1830 is not None) else None,
        ventanas=out_v,
        domingo_1805_1830=_stats_hist(hist_dom, tick_usd),
        lunes_jueves_1805_1830=_stats_hist(hist_sem, tick_usd),
    )


def main() -> int:
    res = {}
    for inst, pares in FUENTES.items():
        print(f"Midiendo {inst}...", flush=True)
        res[inst] = medir_inst(inst, pares)
    out = dict(
        estudio="costo_1805_multiactivo_20261221",
        criterio="ask - bid en ticks y USD, libro valido, America/New_York (ET), solo < 2026-10-01 en DESC/REP/EMBARGO",
        instrumentos=res,
    )
    (DIR / "RESUMEN.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    fmt = lambda s: f"{s['media_ticks']:.2f} ({s['mediana_ticks']}/{s['p90_ticks']})" if s.get("n") else "—"
    lines = [
        "# Spread real a las 18:05 ET vs 18:30 ET vs RTH en MGC, ZB, 6E, 6B y 6J (0 α)",
        "",
        "Estado: MEDIDO (0 pruebas alfa; solo `DESC`/`REP`/`EMBARGO`, ningún día `>= 2026-10-01`).",
        "",
        "| Inst | Días | Canónico (t) | 09:30–15:55 | 18:05–18:15 | 18:30–20:00 | 03:00–08:20 | Ratio 18:05/RTH | Dom 18:05–18:30 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for inst, d in res.items():
        v = d["ventanas"]
        lines.append(
            f"| {inst} | {d['dias_validos']} | {d['spread_canonico_ticks']:.2f} | {fmt(v['09:30-15:55'])} | "
            f"{fmt(v['18:05-18:15'])} | {fmt(v['18:30-20:00'])} | {fmt(v['03:00-08:20'])} | {d['ratio_1805_vs_rth']}× | "
            f"{fmt(d['domingo_1805_1830'])} |"
        )
    (DIR / "MEDICION.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
