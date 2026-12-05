"""Placebo de la fábrica SQX armado desde el CSV M1 exportado por SQX (sin leer barras de a 1.000 por MCP) e importado como símbolo nuevo.

Síntesis: la de `tools/sqx_nulo.py::sintetizar` (rama claude/vibrant-clarke-s9z6e2), copiada sin cambios de lógica. Modos:
  semanas: bloques de 1–4 semanas reales re-encadenados (conserva hora del día y día de la semana: NO sirve de nulo para reglas de
           noche, sesión o calendario, que es lo que se quiere medir);
  barras : bloques de 24–120 barras sin alinear al reloj (destruye la estacionalidad: nulo para reglas de hora/calendario).

  python tools/sqx_placebo_local.py <M1.csv exportado> <símbolo origen> <instrumento SQX> <semilla> <modo> [hasta=2026.09.29]
"""
from __future__ import annotations

import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sqx_correr_familia import llamar, SQX_DIR  # noqa: E402

TOPE = "2026.09.29"
_CACHE_CSV: dict[tuple[str, str], tuple[pd.DataFrame, pd.Series, pd.Series]] = {}


def sintetizar(D: pd.DataFrame, semilla: int, modo: str = "semanas") -> pd.DataFrame:
    rng = np.random.default_rng(semilla); prev = D.close.shift(1).fillna(D.open.iloc[0]).to_numpy()
    rel = np.column_stack([D[k].to_numpy() / prev for k in ("open", "high", "low", "close")])
    if modo == "semanas":
        sem = D.t.dt.to_period("W").to_numpy(); ini = np.r_[0, np.flatnonzero(sem[1:] != sem[:-1]) + 1]; fin = np.r_[ini[1:], len(D)]
        bloques = list(zip(ini, fin)); orden = []
        while sum(f - i for i, f in orden) < len(D):
            j = rng.integers(len(bloques)); L = rng.integers(1, 5); orden += bloques[j:j + L]
        idx = np.concatenate([np.arange(i, f) for i, f in orden])[:len(D)]
    else:
        partes, n = [], 0
        while n < len(D):
            i = rng.integers(len(D) - 120); L = int(rng.integers(24, 121)); partes.append(np.arange(i, i + L)); n += L
        idx = np.concatenate(partes)[:len(D)]
    R = rel[idx]; c = D.open.iloc[0] * np.cumprod(R[:, 3])
    p0 = np.r_[D.open.iloc[0], c[:-1]]
    o, h, l = p0 * R[:, 0], p0 * R[:, 1], p0 * R[:, 2]
    high = np.maximum.reduce([o, h, l, c])
    low = np.minimum.reduce([o, h, l, c])
    return pd.DataFrame(dict(t=D.t, open=o, high=high, low=low, close=c, volume=D.volume.to_numpy()[idx]))


def _cargar_csv(csv: str, hasta: str) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    clave = (str(csv), str(hasta))
    if clave not in _CACHE_CSV:
        d = pd.read_csv(csv, dtype={"Date": str, "Time": str})
        d["t"] = pd.to_datetime(d.Date + " " + d.Time, format="%Y%m%d %H:%M:%S")
        d = d[d.t <= pd.Timestamp(hasta.replace(".", "-")) + pd.Timedelta(days=1)].reset_index(drop=True)
        d_str = d.Date.str.slice(0, 4) + "." + d.Date.str.slice(4, 6) + "." + d.Date.str.slice(6, 8)
        t_str = d.Time.str.slice(0, 5)
        d = d.rename(columns=str.lower)
        _CACHE_CSV[clave] = (d, d_str, t_str)
    return _CACHE_CSV[clave]


def main(csv, simbolo, instrumento, semilla, modo, hasta=TOPE):
    if hasta.replace(".", "") > TOPE.replace(".", ""): raise SystemExit("pasa el tope del holdout")
    d, d_str, t_str = _cargar_csv(csv, hasta)
    S = sintetizar(d, int(semilla), modo)
    nom = f"NULO_{simbolo}_M1_{modo[0]}{semilla}"
    ruta = SQX_DIR / "user/mcp-work/nulos" / f"{nom}.csv"; ruta.parent.mkdir(parents=True, exist_ok=True)
    dec = 5 if S.close.iloc[0] < 50 else 3
    pd.DataFrame({
        "d": d_str,
        "t": t_str,
        "o": S["open"],
        "h": S["high"],
        "l": S["low"],
        "c": S["close"],
        "v": S["volume"].astype("int64"),
    }).to_csv(ruta, index=False, header=False, float_format=f"%.{dec}f", lineterminator="\n")
    out = llamar("run_cli_command", {"command": f'-data action=import symbol={nom} filepath="user/mcp-work/nulos/{nom}.csv" '
                                                f'format="Generic bar format (comma delimited)" instrument={instrumento} timeframe=M1 bartype=startofbar'})
    print(nom, len(S), "barras;", str(out)[:400])
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
