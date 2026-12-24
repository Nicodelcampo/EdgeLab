#!/usr/bin/env python3
"""Medicion de spread real a las 18:05 ET vs diurno (09:30-15:55 ET) en ES, NQ y YM (MYM).

Solo lectura, 0 pruebas alfa. Respeta estrictamente manifest.jsonl (OK), libro valido
(bid > 0, ask >= bid) y holdout.a5_bloque(dia) in ("DESC", "REP", "EMBARGO"): nunca lee
dias HOLDOUT ni TERMINAL (>= 2026-10-01).

Uso:
  python docs/research/costo_1805_indices_20261221/medir.py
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
TICK_ROOT = Path(r"E:\DatosNT8\tick_history")
# Mapeo carpeta prefijo -> instrumento canonico
GRUPOS = {"ES": ("ES_",), "NQ": ("NQ_",), "MYM": ("MYM_",)}

# Ventanas horarias en America/New_York (minutos desde 00:00)
VENTANAS = [
    ("18:00-18:05", 1080, 1085),
    ("18:05-18:15", 1085, 1095),
    ("18:15-18:30", 1095, 1110),
    ("18:30-20:00", 1110, 1200),
    ("03:00-08:20", 180, 500),
    ("09:30-15:55", 570, 955),
    ("16:00-16:35", 960, 995),
]
MAX_BIN = 60  # histograma 0..60 ticks (clip)


def _stats_hist(h: np.ndarray, tick_usd: float) -> dict[str, Any]:
    n = int(h.sum())
    if n == 0:
        return dict(n=0)
    ks = np.arange(len(h))
    cs = np.cumsum(h)
    q = lambda p: int(np.searchsorted(cs, p * n))
    med = q(0.50)
    p75 = q(0.75)
    p90 = q(0.90)
    mean_t = float((h * ks).sum() / n)
    return dict(
        n=n,
        media_ticks=round(mean_t, 3),
        mediana_ticks=med,
        p75_ticks=p75,
        p90_ticks=p90,
        frac_le1=round(float(h[:2].sum() / n), 3),
        media_usd=round(mean_t * tick_usd, 2),
        mediana_usd=round(med * tick_usd, 2),
        p90_usd=round(p90 * tick_usd, 2),
    )


def medir_instrumento(inst: str, prefijos: tuple[str, ...]) -> dict[str, Any]:
    tick = costos.tick_size(inst)
    tick_usd = costos.tick_value_usd(inst)
    canon_spread = costos.spread_ticks(inst)
    hist = {k: np.zeros(MAX_BIN + 1, np.int64) for k, *_ in VENTANAS}
    hist_dom = np.zeros(MAX_BIN + 1, np.int64)     # domingo 18:05-18:30 ET
    hist_sem = np.zeros(MAX_BIN + 1, np.int64)     # lun-jue 18:05-18:30 ET
    por_contrato: dict[str, dict[str, Any]] = {}
    dias_validos: set[int] = set()
    dias_saltados_man = 0
    dias_saltados_blq = 0
    ticks_leidos = 0
    ticks_inv = 0

    for d in sorted(TICK_ROOT.iterdir()):
        if not (d.is_dir() and any(d.name.startswith(p) for p in prefijos)):
            continue
        man_p = d / "manifest.jsonl"
        if not man_p.exists():
            continue
        man = {r["day_nt_local"]: r for r in map(json.loads, man_p.read_text(encoding="utf-8").splitlines()) if r}
        c_hist_rth = np.zeros(MAX_BIN + 1, np.int64)
        c_hist_1805 = np.zeros(MAX_BIN + 1, np.int64)
        c_dias = 0
        for f in sorted(d.glob("*.Last.utc.txt")):
            dia_s = f.name[:8]
            if man.get(dia_s, {}).get("status") != "OK":
                dias_saltados_man += 1
                continue
            # Chequeo conservador previo por fecha del archivo UTC (evita leer archivos >= 2026-10-01)
            if int(dia_s) >= 20261001:
                dias_saltados_blq += 1
                continue
            if f.stat().st_size == 0:
                continue
            vio_dia = False
            for ch in pd.read_csv(f, sep=";", header=None, names=["t", "p", "b", "a", "v"], dtype={"t": str}, chunksize=1_000_000):
                ticks_leidos += len(ch)
                et = pd.to_datetime(ch.t.str[:15], format="%Y%m%d %H%M%S", utc=True).dt.tz_convert("America/New_York")
                dd = (et.dt.year * 10000 + et.dt.month * 100 + et.dt.day).to_numpy()
                m = (et.dt.hour * 60 + et.dt.minute).to_numpy()
                dow = et.dt.dayofweek.to_numpy()
                s = ((ch.a - ch.b) / tick).round().to_numpy(float)
                val = (ch.b > 0).to_numpy() & (s >= 0) & np.isfinite(s)
                ticks_inv += int((~val).sum())
                # Filtro estricto por dia ET < 2026-10-01 y bloque permitido (sin HOLDOUT ni TERMINAL)
                ok_d = np.zeros(len(dd), bool)
                for x in np.unique(dd):
                    if int(x) < 20261001 and holdout.a5_bloque(int(x)) in ("DESC", "REP", "EMBARGO"):
                        ok_d |= dd == x
                    else:
                        dias_saltados_blq += 1
                q = val & ok_d
                if not q.any():
                    continue
                if not vio_dia:
                    vio_dia = True
                    c_dias += 1
                for x in np.unique(dd[q]):
                    dias_validos.add(int(x))
                sb = np.clip(s[q], 0, MAX_BIN).astype(int)
                mq = m[q]
                dq = dow[q]
                for k, a0, b0 in VENTANAS:
                    sel = (mq >= a0) & (mq < b0)
                    if sel.any():
                        np.add.at(hist[k], sb[sel], 1)
                        if k == "09:30-15:55":
                            np.add.at(c_hist_rth, sb[sel], 1)
                        elif k == "18:05-18:15":
                            np.add.at(c_hist_1805, sb[sel], 1)
                sel_d = (dq == 6) & (mq >= 1085) & (mq < 1110)
                if sel_d.any():
                    np.add.at(hist_dom, sb[sel_d], 1)
                sel_s = (dq <= 3) & (mq >= 1085) & (mq < 1110)
                if sel_s.any():
                    np.add.at(hist_sem, sb[sel_s], 1)
        if c_dias:
            por_contrato[d.name] = dict(
                dias=c_dias,
                rth=_stats_hist(c_hist_rth, tick_usd),
                reap_1805=_stats_hist(c_hist_1805, tick_usd),
            )

    out_v = {k: _stats_hist(h, tick_usd) for k, h in hist.items()}
    rth_m = out_v["09:30-15:55"].get("media_ticks")
    reap_m = out_v["18:05-18:15"].get("media_ticks")
    return dict(
        instrumento=inst,
        tick_size=tick,
        tick_value_usd=tick_usd,
        spread_canonico_ticks=canon_spread,
        dias_validos=len(dias_validos),
        rango_dias=[min(dias_validos), max(dias_validos)] if dias_validos else [],
        ticks_leidos=ticks_leidos,
        ticks_invalidos=ticks_inv,
        dias_saltados_manifiesto=dias_saltados_man,
        dias_saltados_bloque=dias_saltados_blq,
        ratio_1805_vs_rth=round(reap_m / rth_m, 2) if (rth_m and reap_m is not None) else None,
        dif_1805_menos_rth_ticks=round(reap_m - rth_m, 3) if (rth_m and reap_m is not None) else None,
        dif_1805_menos_rth_usd=round((reap_m - rth_m) * tick_usd, 2) if (rth_m and reap_m is not None) else None,
        ventanas=out_v,
        domingo_1805_1830=_stats_hist(hist_dom, tick_usd),
        lunes_jueves_1805_1830=_stats_hist(hist_sem, tick_usd),
        por_contrato=por_contrato,
    )


def main() -> int:
    res = {}
    for inst, prefs in GRUPOS.items():
        print(f"Midiendo {inst}...", flush=True)
        res[inst] = medir_instrumento(inst, prefs)
    payload = dict(
        estudio="costo_1805_indices_20261221",
        criterio="ask - bid en ticks y USD, libro valido (bid > 0, ask >= bid), America/New_York (ET), solo dias < 2026-10-01 en DESC/REP/EMBARGO",
        fuente="E:\\DatosNT8\\tick_history (NT8)",
        referencia_m2k="M2K (medido antes): 3.6 ticks a las 18:05 vs 1.8 ticks de dia (2.0x)",
        instrumentos=res,
    )
    (DIR / "RESUMEN.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Spread real a las 18:05 ET vs horario regular en ES, NQ y MYM (0 α)",
        "",
        "Estado: MEDIDO (0 pruebas alfa; solo `DESC`/`REP`/`EMBARGO`, ningún día `>= 2026-10-01`).",
        "Fuente: `E:\\DatosNT8\\tick_history` (con filtro `manifest.jsonl == OK` y libro válido).",
        "",
        "| Inst | Días | Canónico (t) | 09:30–15:55 media (med / p90) | 18:00–18:05 media (med / p90) | 18:05–18:15 media (med / p90) | Ratio 18:05/RTH | Extra USD | Dom 18:05–18:30 | Lun–Jue 18:05–18:30 |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    fmt = lambda s: f"{s['media_ticks']:.2f} ({s['mediana_ticks']}/{s['p90_ticks']})" if s.get("n") else "—"
    for inst, d in res.items():
        v = d["ventanas"]
        lines.append(
            f"| {inst} | {d['dias_validos']} | {d['spread_canonico_ticks']:.2f} | {fmt(v['09:30-15:55'])} | "
            f"{fmt(v['18:00-18:05'])} | {fmt(v['18:05-18:15'])} | {d['ratio_1805_vs_rth']}× | "
            f"${d['dif_1805_menos_rth_usd']} | {fmt(d['domingo_1805_1830'])} | {fmt(d['lunes_jueves_1805_1830'])} |"
        )
    lines += [
        "",
        "## Todas las ventanas (media ticks, % ≤ 1 tick, n)",
        "",
        "| Inst | Ventana ET | Media (t) | Mediana | p75 | p90 | ≤ 1 tick | USD medio | n ticks |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for inst, d in res.items():
        for vk, s in d["ventanas"].items():
            if not s.get("n"):
                continue
            lines.append(
                f"| {inst} | {vk} | {s['media_ticks']:.3f} | {s['mediana_ticks']} | {s['p75_ticks']} | {s['p90_ticks']} | "
                f"{100*s['frac_le1']:.1f}% | ${s['media_usd']:.2f} | {s['n']:,} |"
            )
    lines += [
        "",
        "Nota: `YM` se midió con su micro `MYM` (único contrato disponible en `tick_history`). Para `ES` y `NQ`, los contratos `_12-26` sólo aportaron días `< 2026-10-01`.",
    ]
    (DIR / "MEDICION.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
