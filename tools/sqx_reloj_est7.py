"""Clona un símbolo de SQX con hora UTC a la hora de los demás (EST+07: Nueva York + 7 h, sigue el horario de verano de NY).

Los símbolos dados de alta el 2026-11-30 (RTY = USSC2000IDXUSD, CL, ZB, NG, SI, HG) vienen en UTC y los viejos (NQ, ES, YM, GC, FX) en
EST+07. Las plantillas fijan la hora de la regla con un desfase constante sobre NY, así que un símbolo en UTC corre la regla 4–5 h fuera
de lugar y además se corre 1 h dos veces por año. Esta herramienta exporta el M1 de SQX, convierte cada marca UTC a hora de NY + 7 h y lo
importa como símbolo nuevo `<SIMBOLO>_EST7`. El origen no se toca. Corta en el tope del holdout (2026-09-29, inclusive).

  python tools/sqx_reloj_est7.py USSC2000IDXUSD [instrumento SQX]
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import llamar, SQX_DIR  # noqa: E402

TOPE = pd.Timestamp("2026-09-30")          # exclusivo, en hora de los datos convertidos (NY+7): la sesión del 30-sep no entra
INSTRUMENTO_FINO = "USATECH.IDX_dukascopy"   # tick 0,001 y valor de punto 1: los precios no se redondean (P&L en puntos lo hace EdgeLab)


def convertir(d: pd.DataFrame) -> pd.DataFrame:
    t = pd.to_datetime(d.Date.astype(str) + " " + d.Time, format="%Y%m%d %H:%M:%S").dt.tz_localize("UTC")
    d = d.assign(t=t.dt.tz_convert("America/New_York").dt.tz_localize(None) + pd.Timedelta(hours=7))
    # el cambio de hora de otoño repite una hora de NY: se conserva el orden UTC y se descarta la marca duplicada (60 barras al año)
    d = d.drop_duplicates("t", keep="first")
    return d[d.t < TOPE].reset_index(drop=True)


def main(simbolo, instrumento=INSTRUMENTO_FINO):
    r = llamar("export_data_csv", {"symbols": simbolo, "timeframe": "M1", "waitSeconds": 300})
    csv = SQX_DIR / "user/mcp-work/csv" / f"{simbolo}-M1-.csv"
    if not csv.exists(): raise SystemExit(f"no se exportó: {str(r)[:300]}")
    d = convertir(pd.read_csv(csv, dtype={"Date": str}))
    nom = f"{simbolo}_EST7"
    ruta = SQX_DIR / "user/mcp-work/reloj" / f"{nom}.csv"; ruta.parent.mkdir(parents=True, exist_ok=True)
    dec = 5 if d.Close.iloc[0] < 50 else 3
    with open(ruta, "w", newline="\n") as f:
        for t, o, h, l, c, v in zip(d.t, d.Open, d.High, d.Low, d.Close, d.Volume):
            f.write(f"{t:%Y.%m.%d},{t:%H:%M},{o:.{dec}f},{h:.{dec}f},{l:.{dec}f},{c:.{dec}f},{int(v)}\n")
    out = llamar("run_cli_command", {"command": f'-data action=import symbol={nom} filepath="user/mcp-work/reloj/{nom}.csv" '
                                                f'format="Generic bar format (comma delimited)" instrument={instrumento} timeframe=M1 bartype=startofbar'})
    print(nom, len(d), "barras", d.t.iloc[0], "->", d.t.iloc[-1], ";", str(out)[:300])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
