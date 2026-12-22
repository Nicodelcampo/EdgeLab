#!/usr/bin/env python3
"""Front E: Hipotesis #4 de Astra (Subasta interrumpida por costo) en ticks L1 reales (SOLO A5 DESC).

Protocolo causal (0 leakage):
- Lee ticks L1 reales (bid, ask, last, volume) exclusivamente de dias con `holdout.a5_bloque(dia) == "DESC"`
  y `< 2026-10-01` (nunca REP, HOLDOUT ni TERMINAL).
- Activos con cobertura DESC real: MGC (~243 dias-contrato en tick_history_MGC_20261002) + 6E, 6B, 6J, MYM.
- Reconstruye barras causales de 10 segundos dentro de horario liquido (08:20-15:30 ET).
- Evento (target-free):
  1) Desplazamiento en 60s (6 barras): |mid[t] - mid[t-6]| >= 2.0 * rms_prev (rms de ultimos 30 min = 180 barras).
  2) Ensanchamiento transitorio de spread durante el desplazamiento: max_spread[t-5..t] >= max(med_spread_prev * 2.0, med_spread_prev + 1 tick).
  3) Normalizacion del spread dentro de los siguientes 10..60s (spread[u] <= med_spread_prev) SIN recuperacion
     de precio (el precio retiene >= 60% del desplazamiento original en la direccion del impulso).
- Control emparejado: mismo desplazamiento >= 2.0 * rms_prev SIN choque de spread (max_spread <= med_spread_prev).
- Evalua continuacion (y fade = -continuacion) entrando al ask/bid real en el instante `u` de normalizacion,
  saliendo al bid/ask real a +5m, +15m y +30m, descontando comision canonica + 1 tick slippage (escenario base).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from edgelab import costos, holdout  # noqa: E402
from edgelab.sdk.stats import bootstrap_p_mensual  # noqa: E402

DIR = Path(__file__).resolve().parent
FUENTES = {
    "MGC": (Path(r"E:\DatosNT8\tick_history_MGC_20261002"), "MGC_"),
    "MYM": (Path(r"E:\DatosNT8\tick_history"), "MYM_"),
    "6E": (Path(r"E:\DatosNT8\tick_history"), "6E_"),
    "6B": (Path(r"E:\DatosNT8\tick_history"), "6B_"),
    "6J": (Path(r"E:\DatosNT8\tick_history"), "6J_"),
}
HORIZONTES_BARS = (30, 90, 180)  # 5m, 15m, 30m en barras de 10s


def _procesar_dia(f: Path, tick: float, com_ticks: float) -> list[dict[str, Any]]:
    try:
        d = pd.read_csv(f, sep=";", header=None, names=["t", "p", "b", "a", "v"], dtype={"t": str})
    except Exception:
        return []
    if len(d) < 300:
        return []
    et = pd.to_datetime(d.t.str[:15], format="%Y%m%d %H%M%S", utc=True).dt.tz_convert("America/New_York")
    dd = (et.dt.year * 10000 + et.dt.month * 100 + et.dt.day).to_numpy()
    sec = (et.dt.hour * 3600 + et.dt.minute * 60 + et.dt.second).to_numpy()
    b = d.b.to_numpy(float)
    a = d.a.to_numpy(float)
    ok = (b > 0) & (a >= b) & np.isfinite(b) & np.isfinite(a)
    if ok.sum() < 300:
        return []

    out: list[dict[str, Any]] = []
    # Procesa por dia ET estrictamente en DESC
    for dia in np.unique(dd[ok]):
        dia_i = int(dia)
        if dia_i >= 20261001 or holdout.a5_bloque(dia_i) != "DESC":
            continue
        # 08:20 (30000s) .. 15:30 (55800s) -> 2580 barras de 10s
        m = ok & (dd == dia_i) & (sec >= 30000) & (sec < 55800)
        if m.sum() < 300:
            continue
        slot = (sec[m] - 30000) // 10
        nb = 2580
        bid_l = np.full(nb, np.nan)
        ask_l = np.full(nb, np.nan)
        spr_max = np.full(nb, np.nan)
        # ultimo bid/ask por slot de 10s y spread maximo en ese slot
        bs, as_ = b[m], a[m]
        sp = np.round((as_ - bs) / tick)
        # vectorizado por slot
        df_s = pd.DataFrame(dict(slot=slot, b=bs, a=as_, sp=sp))
        g = df_s.groupby("slot", sort=False)
        idx = g.b.last().index.to_numpy(int)
        bid_l[idx] = g.b.last().to_numpy(float)
        ask_l[idx] = g.a.last().to_numpy(float)
        spr_max[idx] = g.sp.max().to_numpy(float)

        # Forward-fill corto (max 3 slots = 30s) para mid/bid/ask; donde no hay ticks recientes queda NaN
        s_b = pd.Series(bid_l).ffill(limit=3).to_numpy(float)
        s_a = pd.Series(ask_l).ffill(limit=3).to_numpy(float)
        mid = 0.5 * (s_b + s_a)
        spr_c = np.round((s_a - s_b) / tick)
        spr_m = np.where(np.isfinite(spr_max), spr_max, spr_c)

        # Estadisticas causales sobre ventana previa de 30m (180 barras)
        dm6 = pd.Series(mid).diff(6)
        rms = (dm6.rolling(180, min_periods=60).std().shift(1)).to_numpy(float)
        med_sp = pd.Series(spr_c).rolling(180, min_periods=60).median().shift(1).to_numpy(float)
        dm6_v = dm6.to_numpy(float)

        ultimo_ev = -999
        ultimo_ct = -999
        for t in range(186, nb - 190):
            if not (np.isfinite(dm6_v[t]) and np.isfinite(rms[t]) and rms[t] > 0 and np.isfinite(med_sp[t])):
                continue
            z = dm6_v[t] / rms[t]
            if abs(z) < 2.0:
                continue
            lado = 1 if z > 0 else -1
            sp_w = np.nanmax(spr_m[t - 5:t + 1])
            umbral_sp = max(med_sp[t] * 2.0, med_sp[t] + 1.0)

            # Caso 1: EVENTO (choque de spread + normalizacion en 1..6 barras sin revertir >40%)
            if sp_w >= umbral_sp and (t - ultimo_ev) >= 30:
                norm_u = -1
                for u in range(t + 1, t + 7):
                    if np.isfinite(spr_c[u]) and spr_c[u] <= med_sp[t]:
                        # Retencion >= 60% del desplazamiento original
                        if np.isfinite(mid[u]) and lado * (mid[u] - mid[t - 6]) >= 0.6 * abs(dm6_v[t]):
                            norm_u = u
                        break
                if norm_u > 0 and np.isfinite(s_a[norm_u]) and np.isfinite(s_b[norm_u]):
                    pe = s_a[norm_u] if lado > 0 else s_b[norm_u]
                    row: dict[str, Any] = dict(dia=dia_i, tipo="EVENTO", lado=lado, z=round(float(z), 2), sp_pico=float(sp_w), med_sp=float(med_sp[t]))
                    ok_h = True
                    for h in HORIZONTES_BARS:
                        px = s_b[norm_u + h] if lado > 0 else s_a[norm_u + h]
                        if not np.isfinite(px):
                            ok_h = False
                            break
                        pnl_t = lado * (px - pe) / tick
                        # Ya cruzamos bid/ask real; restamos comision RT + 1 tick slippage (escenario conservador)
                        row[f"bruto_t_{h}"] = round(float(pnl_t), 3)
                        row[f"neto_t_{h}"] = round(float(pnl_t - com_ticks - 1.0), 3)
                    if ok_h:
                        out.append(row)
                        ultimo_ev = norm_u

            # Caso 2: CONTROL emparejado (mismo impulso >= 2 sigma SIN choque de spread)
            elif sp_w <= med_sp[t] and (t - ultimo_ct) >= 30:
                u = t + 2  # latencia comparable (~20s)
                if np.isfinite(s_a[u]) and np.isfinite(s_b[u]) and np.isfinite(mid[u]) and lado * (mid[u] - mid[t - 6]) >= 0.6 * abs(dm6_v[t]):
                    pe = s_a[u] if lado > 0 else s_b[u]
                    row = dict(dia=dia_i, tipo="CONTROL", lado=lado, z=round(float(z), 2), sp_pico=float(sp_w), med_sp=float(med_sp[t]))
                    ok_h = True
                    for h in HORIZONTES_BARS:
                        px = s_b[u + h] if lado > 0 else s_a[u + h]
                        if not np.isfinite(px):
                            ok_h = False
                            break
                        pnl_t = lado * (px - pe) / tick
                        row[f"bruto_t_{h}"] = round(float(pnl_t), 3)
                        row[f"neto_t_{h}"] = round(float(pnl_t - com_ticks - 1.0), 3)
                    if ok_h:
                        out.append(row)
                        ultimo_ct = u
    return out


def _resumen_grupo(df: pd.DataFrame, h: int) -> dict[str, Any]:
    if len(df) < 10:
        return dict(n=int(len(df)))
    b = df[f"bruto_t_{h}"].to_numpy(float)
    n_t = df[f"neto_t_{h}"].to_numpy(float)
    # Agrupado por dia para t-stat honesto
    gd = df.groupby("dia")[f"neto_t_{h}"].mean().to_numpy(float)
    sd = float(gd.std(ddof=1))
    t_d = float(gd.mean() / (sd / math.sqrt(len(gd)))) if (len(gd) > 2 and sd > 0) else 0.0
    gb = df.groupby("dia")[f"bruto_t_{h}"].mean().to_numpy(float)
    sdb = float(gb.std(ddof=1))
    tb = float(gb.mean() / (sdb / math.sqrt(len(gb)))) if (len(gb) > 2 and sdb > 0) else 0.0
    return dict(
        n=int(len(df)),
        dias=int(len(gd)),
        bruto_ticks=round(float(b.mean()), 3),
        t_bruto_dia=round(tb, 2),
        neto_ticks=round(float(n_t.mean()), 3),
        t_neto_dia=round(t_d, 2),
    )


def main() -> int:
    res: dict[str, Any] = {}
    for inst, (root, pref) in FUENTES.items():
        if not root.exists():
            continue
        tick = costos.tick_size(inst)
        com_t = costos.comision_rt_usd(inst, "max") / costos.tick_value_usd(inst)
        filas: list[dict[str, Any]] = []
        n_files = 0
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
                # Filtro rapido previo por fecha UTC (margen ±1 dia): solo procesar meses DESC
                if holdout.a5_bloque(int(dia_s)) != "DESC":
                    continue
                n_files += 1
                filas.extend(_procesar_dia(f, tick, com_t))
        df = pd.DataFrame(filas)
        ev = df[df.tipo == "EVENTO"] if len(df) else pd.DataFrame()
        ct = df[df.tipo == "CONTROL"] if len(df) else pd.DataFrame()
        res[inst] = dict(
            archivos_desc=n_files,
            comision_rt_ticks=round(com_t, 3),
            evento={f"{h*10//60}m": _resumen_grupo(ev, h) for h in HORIZONTES_BARS},
            control={f"{h*10//60}m": _resumen_grupo(ct, h) for h in HORIZONTES_BARS},
        )
        print(f"{inst}: files_desc={n_files}, ev={len(ev)}, ctrl={len(ct)}", flush=True)

    out = dict(lote="subasta_interrumpida_20261221", bloque="DESC", instrumentos=res)
    (DIR / "MEDIDAS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")

    lines = [
        "# Front E: Subasta interrumpida por costo (Astra Hipótesis #4, ticks L1 reales, sólo DESC)",
        "",
        "Estado: EXPLORACION (sólo A5 `DESC`, `< 2026-10-01`; entrada al bid/ask real al normalizarse el spread, costo = cruce real + comisión máx + 1 tick slippage).",
        "",
        "| Inst | Archivos DESC | Horiz | n Ev (días) | Ev bruto (t) | t_bruto | Ev neto (t) | n Ctrl | Ctrl bruto (t) | Dif bruto (Ev−Ctrl) |",
        "|---|---:|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for inst, d in res.items():
        for hk in ("5m", "15m", "30m"):
            e = d["evento"][hk]
            c = d["control"][hk]
            if e.get("n", 0) < 10:
                lines.append(f"| {inst} | {d['archivos_desc']} | {hk} | {e.get('n', 0)} | — | — | — | {c.get('n', 0)} | — | — |")
                continue
            cb = c.get("bruto_ticks")
            dif = f"{e['bruto_ticks'] - cb:+.3f}" if cb is not None else "—"
            lines.append(
                f"| {inst} | {d['archivos_desc']} | {hk} | {e['n']} ({e['dias']}) | {e['bruto_ticks']:+.3f} | {e['t_bruto_dia']:+.2f} | "
                f"{e['neto_ticks']:+.3f} | {c.get('n', 0)} | {'—' if cb is None else format(cb, '+.3f')} | {dif} |"
            )
    (DIR / "EXPLORACION.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
