"""Verifica las horas de entrada y salida de las operaciones exportadas por SQX contra lo que declara la regla (hora de Nueva York).

Los datos están en EST+07 (NY + 7 h): hora NY = hora de los datos − 7 h. Imprime, por estrategia, las horas NY de entrada y de salida más
frecuentes, el día de la semana de la entrada y la fracción de operaciones que caen en la hora esperada.

  python tools/sqx_verificar_horas.py <carpeta trades> <HH:MM entrada> <HH:MM salida o '-'> [día de la semana de entrada 0=lun]
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd


def main(carpeta, ent, sal, dow=None):
    filas = []
    for f in sorted(Path(carpeta).glob("*.csv")):
        d = pd.read_csv(f)
        if d.empty:
            filas.append((f.stem, 0, None, None, None)); continue
        a = pd.to_datetime(d.openTime) - pd.Timedelta(hours=7); c = pd.to_datetime(d.closeTime) - pd.Timedelta(hours=7)
        ok_e = (a.dt.strftime("%H:%M") == ent).mean()
        ok_s = (c.dt.strftime("%H:%M") == sal).mean() if sal != "-" else float("nan")
        ok_d = (a.dt.dayofweek == int(dow)).mean() if dow is not None else float("nan")
        filas.append((f.stem, len(d), round(ok_e, 3), round(ok_s, 3), round(ok_d, 3)))
        if ok_e < 1:
            print(f.stem, "entradas fuera de hora:", a[a.dt.strftime("%H:%M") != ent].dt.strftime("%Y-%m-%d %H:%M").head(5).tolist())
    print(pd.DataFrame(filas, columns=["estrategia", "ops", "entrada_ok", "salida_en_hora", "dia_ok"]).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(*sys.argv[1:]))
