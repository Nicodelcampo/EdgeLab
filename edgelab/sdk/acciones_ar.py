"""Acciones argentinas en pesos, por día (data912, público). `python -m edgelab.sdk.acciones_ar` las baja todas. Los precios vienen crudos: sin ajustar por división y con días rotos; `limpiar` los deja comparables."""
from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT


def bajar(ruta: str) -> pd.DataFrame:
    """`stocks/GGAL` (Buenos Aires, pesos), `cedears/AAPL` o `usa_stocks/GGAL` (Nueva York, dólares). Corta antes de guardar: nada sellado llega a la memoria del que llama."""
    for i in range(3):
        try: d = json.load(urllib.request.urlopen(urllib.request.Request(f"https://data912.com/historical/{ruta}", headers={"User-Agent": "research-client"}), timeout=25)); break
        except OSError:
            if i == 2: raise
            time.sleep(2 * (i + 1))
    x = pd.DataFrame({"date": d["dates"], "c": d["prices"]}) if isinstance(d, dict) else pd.DataFrame(d)
    return x[x.date.str.replace("-", "").astype(int) < HOLDOUT_PRIMERA_SESION_INT].reset_index(drop=True)


def limpiar(C: pd.DataFrame, caida: float = -.33, pico: float = .30) -> pd.DataFrame:
    """Rendimiento diario por acción (filas: ruedas, columnas: acciones), sin los tres errores de la fuente.

    1. Un día en que se va más de `pico` y a la rueda siguiente vuelve (a menos de 12 % de donde estaba): el precio de ese día se borra (2023-08-03 en casi todas).
    2. Una caída mayor que `caida` en un día en que el mercado no cayó 15 %: división o dividendo en acciones; ese día rinde lo que la acción mediana. Con la caída real de agosto de 2019 no se mete.
    3. Una suba de más de 100 % en una rueda: no puede pasar en la plaza; se trata igual.
    El punto 1 mira la rueda siguiente: sirve para medir hacia atrás, no para decidir en vivo ese mismo día."""
    X = C.where(C > 0).astype(float).copy()
    for s in X:
        v = X[s].dropna(); ida, vuelta = v / v.shift() - 1, v.shift(-1) / v.shift() - 1; X.loc[v.index[(ida.abs() > pico) & (vuelta.abs() < .12)], s] = np.nan
    R = X.ffill().pct_change(fill_method=None); med = R.where(R != 0).median(axis=1).fillna(0.); malo = (R.lt(caida) & med.gt(-.15).to_numpy()[:, None]) | R.gt(1.)
    return R.mask(malo, med, axis=0)


def de_kaggle(carpeta: str | Path) -> tuple[dict[str, pd.DataFrame], dict[str, pd.DataFrame]]:
    """Lee la copia privada `edgelab-cierres-diarios-ar-eeuu-20270102` ya descargada. Primero, las series de data912 con las mismas claves de `bajar` (`stocks/GGAL`, `cedears/AAPL`, `bonds/GD35`, `usa_stocks/PBR`); segundo, acciones y fondos de EE. UU. de 1962 a 2017-11 por símbolo."""
    c = Path(carpeta); D = {f"{k}/{s}": x.drop(columns="s").dropna(axis=1, how="all").reset_index(drop=True) for k, n in (("stocks", "acciones_ar"), ("cedears", "cedears"), ("bonds", "bonos_ar"), ("usa_stocks", "acciones_fondos_eeuu_2016_2026")) for s, x in pd.read_parquet(c / f"{n}.parquet").groupby("s")}
    return D, {str(s): x.drop(columns="s").rename(columns={"date": "Date", "c": "Close", "v": "Volume"}).reset_index(drop=True) for s, x in pd.read_parquet(c / "acciones_fondos_eeuu_1962_2017.parquet").groupby("s")}


def main() -> int:
    """Baja las que cotizan hoy, de a una. Las retiradas de la bolsa no están en la fuente: lo que se mida queda algo inflado."""
    vivas = sorted(x["symbol"] for x in json.load(urllib.request.urlopen(urllib.request.Request("https://data912.com/live/arg_stocks", headers={"User-Agent": "research-client"}), timeout=25))); q = []
    for s in vivas:
        try: x = bajar(f"stocks/{s}")
        except (OSError, KeyError, ValueError): continue
        if len(x) > 1 and "c" in x: q.append(x.assign(s=s))
    p = Path(__file__).resolve().parents[2] / "data/acciones_ar/bolsa.parquet"; p.parent.mkdir(parents=True, exist_ok=True); D = pd.concat(q); D.to_parquet(p); print(f"{D.s.nunique()} acciones, {D.date.min()} a {D.date.max()}: {p}"); return 0


if __name__ == "__main__":
    raise SystemExit(main())
