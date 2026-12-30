"""Datos chinos y tasas reales, públicos y diarios, para estudiar metales: futuros de Shanghái (oro, plata, cobre), precio de referencia de la bolsa de oro de Shanghái, yuan, tasa real de EE. UU. e índice diario de riesgo geopolítico (Caldara e Iacoviello, noticias desde 1985).

`python -m edgelab.sdk.china` los baja a data/china_publico (fuera del repo). TERMINAL se corta antes de guardar.
Cada lector dice desde cuándo se conoce el dato: usarlo antes es mirar el futuro. `vispera` da lo último de días anteriores; sólo `referencia()["am"]` puede usarse el mismo día, desde las 02:30 UTC."""
# K68: marca — las series AU0, AG0 y CU0 encadenan vencimientos sin ajustar: no usar cambios de un día a otro sin mirar el interés abierto.
from __future__ import annotations

import io
import json
import re
import urllib.request
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PUBLICO = ROOT / "data" / "china_publico"
FIN = 20261001                                   # TERMINAL no se guarda
FUTUROS = {"AU0": "oro", "AG0": "plata", "CU0": "cobre"}
SINA = "https://stock2.finance.sina.com.cn/futures/api/jsonp.php/var%20_x=/InnerFuturesNewService.getDailyKLine?symbol={}"
SGE = "https://en.sge.com.cn/graph/DayilyJzj"
YUAN = "https://www.federalreserve.gov/releases/h10/hist/dat00_ch.htm"
REAL = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates/daily-treasury-rates.csv/{0}/all?type=daily_treasury_real_yield_curve&field_tdr_date_value={0}&page&_format=csv"
GEOPOLITICA = "https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.dta"
ONZA = 31.1034768                                # gramos


def _crudo(u: str, cuerpo: bytes | None = None) -> bytes:
    q = urllib.request.Request(u, data=cuerpo, headers={"User-Agent": "Mozilla/5.0 research-client", "Referer": "https://finance.sina.com.cn"})
    with urllib.request.urlopen(q, timeout=90) as r: return bytes(r.read())


def _pedir(u: str, cuerpo: bytes | None = None) -> str: return _crudo(u, cuerpo).decode("utf-8")


def leer_futuro(texto: str) -> pd.DataFrame:
    """Lo que devuelve Sina: día, apertura (la de la noche anterior desde 2013), máximo, mínimo, cierre de las 15:00 de Pekín, volumen, interés abierto y precio de liquidación."""
    d = pd.DataFrame(json.loads(re.search(r"\((\[.*\])\)", texto, re.S)[1])); x = d[["o", "h", "l", "c", "v", "p", "s"]].astype(float); x.columns = ["abre", "alto", "bajo", "cierra", "volumen", "interes", "liquida"]
    x.insert(0, "fecha", d.d.str.replace("-", "").astype(int)); return x[x.fecha < FIN]


def leer_referencia(texto: str) -> pd.DataFrame:
    """Yuanes por gramo de la mañana (`am`, 10:15 de Pekín) y de la tarde (`pm`, 14:15). El sitio llama zp a la mañana y wp a la tarde, y fecha con la medianoche de Pekín: leída en UTC da el día anterior, y eso adelanta el dato un día."""
    j = json.loads(texto); s = {n: pd.Series({int(pd.Timestamp(a, unit="ms", tz="UTC").tz_convert("Asia/Shanghai").strftime("%Y%m%d")): float(b) for a, b in j[k] if b}) for k, n in (("zp", "am"), ("wp", "pm"))}
    x = pd.DataFrame(s).rename_axis("fecha").reset_index(); return x[x.fecha < FIN]


def leer_yuan(html: str) -> pd.DataFrame:
    F = [[re.sub("<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd].*?</t[hd]>", f, re.S)] for f in re.findall(r"<tr.*?</tr>", html, re.S)]; F = [f for f in F if len(f) == 2 and re.match(r"\d+-[A-Za-z]+-\d+$", f[0])]
    x = pd.DataFrame(F, columns=["fecha", "yuan"]); x["yuan"] = pd.to_numeric(x.yuan, errors="coerce"); x["fecha"] = pd.to_datetime(x.fecha.str.title(), format="%d-%b-%y").dt.strftime("%Y%m%d").astype(int); return x[x.fecha < FIN].dropna()


def leer_geopolitica(crudo: bytes) -> pd.DataFrame:
    """Índice total (`riesgo`), de hechos y de amenazas. El sitio lo actualiza una vez por semana: leerlo con `vispera(..., dias=8)`, no con el del día anterior."""
    d = pd.read_stata(io.BytesIO(crudo)); x = pd.DataFrame({"fecha": pd.to_datetime(d.date).dt.strftime("%Y%m%d").astype(int), "riesgo": d.GPRD.astype(float), "hechos": d.GPRD_ACT.astype(float), "amenazas": d.GPRD_THREAT.astype(float)}); return x[x.fecha < FIN]


def bajar() -> list[str]:
    """Lo que ya está no se repite: para actualizar, borrar el archivo."""
    PUBLICO.mkdir(parents=True, exist_ok=True); hechos = []
    pedidos: dict[str, Any] = {f"{s}.csv": (lambda s=s: leer_futuro(_pedir(SINA.format(s)))) for s in FUTUROS}
    pedidos["referencia.csv"] = lambda: leer_referencia(_pedir(SGE, b"")); pedidos["yuan.csv"] = lambda: leer_yuan(_pedir(YUAN))
    pedidos["geopolitica.csv"] = lambda: leer_geopolitica(_crudo(GEOPOLITICA))
    def real() -> pd.DataFrame:
        x = pd.concat([pd.read_csv(io.StringIO(_pedir(REAL.format(a)))) for a in range(2007, FIN // 10000 + 1)]); f = pd.to_datetime(x.Date, format="%m/%d/%Y").dt.strftime("%Y%m%d").astype(int)
        y = pd.DataFrame({"fecha": f, **{c: x[f"{c[4:]} YR"] for c in ("real5", "real10")}}); return y[y.fecha < FIN].sort_values("fecha")
    pedidos["real.csv"] = real
    for n, f in pedidos.items():
        if (PUBLICO / n).exists(): continue
        x = f()
        if len(x) < 500: raise ValueError(f"{n}: llegaron {len(x)} filas; cambió la fuente")
        x.to_csv(PUBLICO / n, index=False); hechos.append(n)
    return hechos


def leer(n: str) -> pd.DataFrame:
    """Una tabla por `fecha` (AAAAMMDD): AU0, AG0, CU0, referencia, yuan, real o geopolitica."""
    f = PUBLICO / f"{n}.csv"
    if not f.exists(): raise FileNotFoundError(f"{n}: no está en esta máquina. Es público: python -m edgelab.sdk.china lo baja")
    x = pd.read_csv(f); return x[x.fecha < FIN].drop_duplicates("fecha", keep="last").set_index("fecha").sort_index()


def vispera(x: pd.Series, sesiones: Any, dias: int = 1) -> np.ndarray:
    """Para cada sesión, el último dato de una fecha al menos `dias` días de calendario anterior. Vacío si tiene más de diez días. Con `dias=0` incluye el de hoy: sólo para lo que ya se publicó a esa hora."""
    x = x.dropna(); s = pd.to_datetime(np.asarray(sesiones).astype(str)); f = pd.to_datetime(x.index.astype(str)); i = np.searchsorted(f, s - pd.Timedelta(days=dias), side="right") - 1
    ok = (i >= 0) & ((s - f[np.maximum(i, 0)]).days.to_numpy() <= 10); return np.where(ok, x.to_numpy(float)[np.maximum(i, 0)], np.nan)


def abre_china(sesiones: Any) -> np.ndarray:
    """1 si Shanghái operó ese día, 0 si fue feriado o fin de semana allá. El calendario se publica con meses de anticipación, así que se conoce antes."""
    return np.isin(np.asarray(sesiones), leer("AU0").index).astype(float)


if __name__ == "__main__": print(bajar())
