#!/usr/bin/env python3
"""Spread MEDIDO de futuros desde los ticks que exporta el AddOn EdgeLabSpreadNoEquity de NT8 (local, sin P&L).

  python tools/medir_spread_ticks_nt8.py E:/DatosNT8/spread_no_equity docs/research/spread_no_equity_20261217/RESULTADO.json

Criterio de costos_canonicos: media de ask − bid en ticks, libro válido, 08:30–15:00 CT. Formato de línea:
`yyyyMMdd HHmmss fffffff;último;bid;ask;volumen` en UTC. Saltea días de HOLDOUT y TERMINAL y los ticks de un día con manifiesto que no sea OK.
CL y MCL se cortan el 2026-08-14: después el vencimiento de septiembre (20-08) ya no es el contrato líquido."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from edgelab import costos, holdout  # noqa: E402

CORTE = {"CL": 20260814, "MCL": 20260814}   # MCL vence con CL


def medir(carpeta: Path) -> dict:
    inst = carpeta.name.split("_")[0]; tick = costos.tick_size(inst); man = {r["day_nt_local"]: r for r in map(json.loads, (carpeta / "manifest.jsonl").read_text(encoding="utf-8").splitlines()) if r}
    cta = np.zeros((24, 41)); ses, saltados, malos, total = {}, [], 0, 0
    for f in sorted(carpeta.glob("*.Last.utc.txt")):
        dia = f.name[:8]
        if man.get(dia, {}).get("status") != "OK": saltados.append(dia); continue
        for d in pd.read_csv(f, sep=";", header=None, names=["t", "p", "b", "a", "v"], dtype={"t": str}, chunksize=1_000_000):
            ct = pd.to_datetime(d.t.str[:15], format="%Y%m%d %H%M%S", utc=True).dt.tz_convert("America/Chicago"); dd = (ct.dt.year * 10000 + ct.dt.month * 100 + ct.dt.day).to_numpy(); m = (ct.dt.hour * 60 + ct.dt.minute).to_numpy()
            s = ((d.a - d.b) / tick).round().to_numpy(float); val = (d.b > 0).to_numpy() & (s >= 0); total += len(d); malos += int((~val).sum())
            for x in np.unique(dd):
                if holdout.a5_bloque(int(x)) not in ("DESC", "REP", "EMBARGO") or x > CORTE.get(inst, 99999999): continue
                q = val & (dd == x); np.add.at(cta, (m[q] // 60, np.clip(s[q], 0, 40).astype(int)), 1); r = q & (m >= 510) & (m < 900)
                if r.any(): a = ses.setdefault(int(x), [0.0, 0]); a[0] += s[r].sum(); a[1] += int(r.sum())
    ses = {k: v for k, v in ses.items() if v[1] >= 500}; n = sum(v[1] for v in ses.values()); ks = np.arange(41)
    return dict(contrato=carpeta.name, spread_ticks_media=round(sum(v[0] for v in ses.values()) / n, 3), n_ticks=n, sesiones=len(ses), por_sesion={str(k): round(v[0] / v[1], 3) for k, v in ses.items()},
                por_hora_ct={str(h): dict(media=round(float(c @ ks / c.sum()), 2), frac_hasta_1=round(float(c[:2].sum() / c.sum()), 3), n=int(c.sum())) for h, c in enumerate(cta) if c.sum() >= 200}, ticks_leidos=total, libro_invalido=malos, dias_saltados=saltados)


def main():
    R = {d.name.split("_")[0]: medir(d) for d in sorted(Path(sys.argv[1]).iterdir()) if (d / "manifest.jsonl").exists()}
    out = Path(sys.argv[2]); out.parent.mkdir(parents=True, exist_ok=True); out.write_text(json.dumps(dict(criterio="media ask-bid en ticks, libro válido, 08:30-15:00 CT", fuente="NT8 EdgeLabSpreadNoEquity", instrumentos=R), indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for k, v in R.items(): print(k, v["spread_ticks_media"], v["n_ticks"], v["por_sesion"], "inválidos", v["libro_invalido"], "/", v["ticks_leidos"], v["dias_saltados"], {h: x["media"] for h, x in v["por_hora_ct"].items()})


if __name__ == "__main__":
    main()
