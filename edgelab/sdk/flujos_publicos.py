"""Flujos obligados que se publican gratis: caja que saca o devuelve el Tesoro en cada liquidación, cupones que paga, subastas, recompras, salidas a bolsa y oro que entra o sale del ETF GLD.

`python -m edgelab.sdk.flujos_publicos` los baja a data/flujos_publicos (fuera del repo: State Street no permite redistribuir el archivo de GLD).
Todo se corta en TERMINAL al leer."""
# K68: no aplica — no lee precios de futuros.
from __future__ import annotations

import csv
import io
import json
import re
import urllib.request
import zipfile
from functools import lru_cache
from pathlib import Path
from xml.etree import ElementTree

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PUBLICO = ROOT / "data" / "flujos_publicos"
FIN = 20261001                                   # TERMINAL no se lee
CAMPOS = "security_type,auction_date,issue_date,maturity_date,closing_time_comp,total_accepted,soma_accepted,int_rate"
TESORO = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/auctions_query?fields=" + CAMPOS + "&filter=auction_date:gte:1990-01-01,auction_date:lte:2026-09-30&page%5Bsize%5D=10000&page%5Bnumber%5D={}"
GLD = "https://api.spdrgoldshares.com/api/v1/historical-archive?product=gld&exchange=NYSE&lang=en"
RECOMPRAS = "https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v1/accounting/od/buybacks_operations?fields=operation_date,operation_close_time_est,total_par_amt_accepted&filter=operation_date:gte:2024-01-01&page%5Bsize%5D=5000"
BOLSA = "https://stockanalysis.com/ipos/{}/"            # listas completas desde 2019
FLORIDA = "https://site.warrington.ufl.edu/ritter/files/IPO-age.xlsx"       # todas las salidas desde 1975, sin precio
TASAS = {"AUS": "AUD", "NZL": "NZD", "CAN": "CAD", "CHE": "CHF", "GBR": "GBP", "JPN": "JPY", "USA": "USD", "EA20": "EUR"}      # interbancaria a tres meses
OCDE = "https://sdmx.oecd.org/public/rest/data/OECD.SDD.STES,DSD_STES@DF_FINMARK,4.0/" + "+".join(TASAS) + ".M.IR3TIB.PA.....?startPeriod=2004-01&endPeriod=2026-09&format=csvfile"
PUT = "https://cdn-api.cboe.com/api/global/us_indices/daily_prices/PUT_History.csv"      # vender cada mes una opción de venta del S&P con garantía en letras
HOJA = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"


def _pedir(u: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 research-client"}), timeout=90) as r: return r.read()


def bajar() -> list[str]:
    """Lo que ya está no se repite: para actualizar, borrar el archivo."""
    PUBLICO.mkdir(parents=True, exist_ok=True); hechos = []; f = PUBLICO / "subastas.csv"
    if not f.exists():
        filas, n = [], 1
        while True:
            d = json.loads(_pedir(TESORO.format(n))); filas += d["data"]
            if n >= d["meta"]["total-pages"]: break
            n += 1
        pd.DataFrame(filas).to_csv(f, index=False, quoting=csv.QUOTE_MINIMAL); hechos.append(f.name)
    f = PUBLICO / "recompras.csv"
    if not f.exists(): pd.DataFrame(json.loads(_pedir(RECOMPRAS))["data"]).to_csv(f, index=False); hechos.append(f.name)
    f = PUBLICO / "salidas_a_bolsa.csv"
    if not f.exists(): pd.concat([leer_bolsa(_pedir(BOLSA.format(a)).decode("utf-8")) for a in range(2019, FIN // 10000 + 1)]).to_csv(f, index=False); hechos.append(f.name)
    f = PUBLICO / "salidas_florida.xlsx"
    if not f.exists(): b = _pedir(FLORIDA); zipfile.ZipFile(io.BytesIO(b)).testzip(); f.write_bytes(b); hechos.append(f.name)
    f = PUBLICO / "gld.xlsx"
    if not f.exists(): b = _pedir(GLD); zipfile.ZipFile(io.BytesIO(b)).testzip(); f.write_bytes(b); hechos.append(f.name)
    f = PUBLICO / "tasas_cortas.csv"
    if not f.exists():
        d = pd.read_csv(io.BytesIO(_pedir(OCDE))); T = d.pivot(index="TIME_PERIOD", columns="REF_AREA", values="OBS_VALUE").rename(columns=TASAS)
        if set(T) != set(TASAS.values()): raise ValueError(f"faltan países en la tabla de tasas: {sorted(set(TASAS.values()) - set(T))}")
        T.rename_axis("mes").to_csv(f); hechos.append(f.name)
    f = PUBLICO / "indice_put.csv"
    if not f.exists():                           # el archivo trae días de TERMINAL: se cortan antes de guardar
        d = pd.read_csv(io.BytesIO(_pedir(PUT))); q = pd.to_datetime(d.DATE, format="%m/%d/%Y"); d[(q < pd.Timestamp(str(FIN))).to_numpy()].to_csv(f, index=False); hechos.append(f.name)
    return hechos


def leer_bolsa(html: str) -> pd.DataFrame:
    """Fecha, símbolo y precio de colocación. El precio de hoy y el rendimiento que trae la página se descartan: son futuro."""
    F = [[re.sub("<[^>]+>", "", c).strip() for c in re.findall(r"<td.*?</td>", f, re.S)] for f in re.findall(r"<tr.*?</tr>", html, re.S)]; F = [f[:4] for f in F if len(f) >= 4]
    if not F: raise ValueError("cambió el formato de la lista de salidas a bolsa")
    T = pd.DataFrame(F, columns=["fecha", "simbolo", "nombre", "precio"]).drop(columns="nombre"); T["fecha"] = pd.to_datetime(T.fecha, format="%b %d, %Y").dt.strftime("%Y%m%d").astype(int); T["precio"] = pd.to_numeric(T.precio.str.replace("[$,]", "", regex=True), errors="coerce"); return T


def _archivo(n: str) -> Path:
    f = PUBLICO / n
    if not f.exists(): raise FileNotFoundError(f"{n}: no está en esta máquina. Es público: python -m edgelab.sdk.flujos_publicos lo baja a data/flujos_publicos")
    return f


def caja(T: pd.DataFrame) -> pd.Series:
    """Miles de millones que el Tesoro saca (+) o devuelve (−) al público por fecha AAAAMMDD de liquidación, sin lo que renueva la Fed.
    Se conoce antes: sólo entran subastas hechas antes del día en que se pagan."""
    n = lambda c: pd.to_numeric(T[c], errors="coerce").fillna(0.); q = T.auction_date < T.issue_date; m = ((n("total_accepted") - n("soma_accepted")) / 1e9)[q]; f = lambda c: T.loc[q, c].str.replace("-", "").astype(int)
    r = pd.concat([pd.Series(m.to_numpy(), f("issue_date")), pd.Series(-m.to_numpy(), f("maturity_date"))]).groupby(level=0).sum(); return r[r.index < FIN]


def subastas_largas(T: pd.DataFrame) -> np.ndarray:
    """Fechas con subasta de notas o bonos que cierra a las 13:00 NY."""
    q = T.security_type.isin(("Note", "Bond")) & (T.closing_time_comp == "01:00 PM"); f = np.unique(T.auction_date[q].str.replace("-", "").astype(int)); return f[f < FIN]


def cupones(T: pd.DataFrame) -> pd.Series:
    """Miles de millones de intereses que el Tesoro paga al público por fecha AAAAMMDD de pago (fecha teórica: si cae en día no hábil se cobra el siguiente). Cada seis meses contados desde el vencimiento, por subastas ya hechas. Sin bonos ajustados por inflación."""
    n = lambda c: pd.to_numeric(T[c], errors="coerce").fillna(0.); m = (n("total_accepted") - n("soma_accepted")) / 1e9 * n("int_rate") / 200; q = T.security_type.isin(("Note", "Bond")) & (m > 0); R: dict[int, float] = {}
    for a, b, x in zip(T.issue_date[q], T.maturity_date[q], m[q], strict=True):
        ini, v, k = pd.Timestamp(a), pd.Timestamp(b), 0; fin_de_mes = v.is_month_end
        while (d := v - pd.DateOffset(months=6 * k)) > ini: d = d + pd.offsets.MonthEnd(0) if fin_de_mes else d; f = int(d.strftime("%Y%m%d")); R[f] = R.get(f, 0.) + float(x); k += 1
    r = pd.Series(R, dtype=float).sort_index(); return r[r.index < FIN]


def salidas_a_bolsa(minimo: float = 12.) -> np.ndarray:
    """Primer día de cotización de cada empresa nueva desde 2019, una entrada por empresa. `minimo` saca las cáscaras que salen a 10 dólares y las muy chicas. El precio se fija la noche anterior."""
    T = pd.read_csv(_archivo("salidas_a_bolsa.csv")); return np.sort(T.fecha[(T.precio >= minimo) & (T.fecha < FIN)].to_numpy(int))


@lru_cache(maxsize=1)
def salidas_florida() -> pd.DataFrame:
    """Lista de la Universidad de Florida desde 1975: `fecha`, `simbolo` y `tipo` (1 empresa, 2 extranjera; el resto son fondos y otros)."""
    z = zipfile.ZipFile(_archivo("salidas_florida.xlsx")); s = ["".join(t.text or "" for t in x.iter(HOJA + "t")) for x in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]; F = []
    for r in ElementTree.fromstring(z.read("xl/worksheets/sheet1.xml")).iter(HOJA + "row"): F.append({re.sub(r"\d", "", c.get("r", "")): s[int(v)] if c.get("t") == "s" else v for c in r.iter(HOJA + "c") if (v := c.findtext(HOJA + "v")) is not None})
    if (F[0].get("A"), F[0].get("C"), F[0].get("E")) != ("offer date", "Ticker", "ADR (2=ADR)"): raise ValueError(f"cambió el formato de la lista de Florida: {F[0]}")
    T = pd.DataFrame([(f.get("A"), f.get("C", ""), f.get("E", "")) for f in F[1:]], columns=["fecha", "simbolo", "tipo"]); T["fecha"] = pd.to_numeric(T.fecha, errors="coerce"); T["tipo"] = pd.to_numeric(T.tipo, errors="coerce"); T = T.dropna().astype(dict(fecha=int, tipo=int)); return T[T.fecha < FIN].reset_index(drop=True)


def recompras() -> np.ndarray:
    """Días desde 2024 en que el Tesoro recompra deuda y paga (se anuncian antes; cierran 14:00 NY)."""
    T = pd.read_csv(_archivo("recompras.csv"), dtype=str); f = T.operation_date.str.replace("-", "").astype(int); return np.unique(f[(f < FIN) & (T.operation_close_time_est == "02:00 PM") & (pd.to_numeric(T.total_par_amt_accepted, errors="coerce") > 0)])


@lru_cache(maxsize=1)
def tesoro() -> pd.DataFrame: return pd.read_csv(_archivo("subastas.csv"), dtype=str, keep_default_na=False)


@lru_cache(maxsize=1)
def gld() -> pd.DataFrame:
    """Por fecha: `toneladas` en el fondo (se conocen esa noche) y `prima` en % del ETF sobre su oro a las 16:15 NY."""
    z = zipfile.ZipFile(_archivo("gld.xlsx")); s = ["".join(t.text or "" for t in x.iter(HOJA + "t")) for x in ElementTree.fromstring(z.read("xl/sharedStrings.xml"))]; F = []
    for r in ElementTree.fromstring(z.read("xl/worksheets/sheet2.xml")).iter(HOJA + "row"): c = [(x.get("t"), x.findtext(HOJA + "v")) for x in r.iter(HOJA + "c")]; F.append([s[int(v)] if t == "s" and v else v for t, v in c])
    if F[0][6][:16] != "Premium/Discount" or F[0][9] != "Tonnes of Gold": raise ValueError(f"cambió el formato del archivo de GLD: {F[0]}")
    T = pd.DataFrame([(x[0], x[9], x[6]) for x in F[1:] if len(x) >= 10], columns=["fecha", "toneladas", "prima"]); T["fecha"] = pd.to_datetime(T.fecha, format="%d-%b-%Y").dt.strftime("%Y%m%d").astype(int)
    T[["toneladas", "prima"]] = T[["toneladas", "prima"]].apply(pd.to_numeric, errors="coerce"); return T[T.fecha < FIN].dropna().set_index("fecha").sort_index()


def tasas_cortas() -> pd.DataFrame:
    """Tasa a tres meses (% anual) de ocho monedas, fechada el día en que ya se puede usar: el promedio de marzo, desde el 1 de mayo. Lo que un país dejó de informar se arrastra hasta un año."""
    T = pd.read_csv(_archivo("tasas_cortas.csv"), index_col=0, parse_dates=True).astype(float).ffill(limit=12); T.index = T.index + pd.DateOffset(months=2); return T[T.index < pd.Timestamp(str(FIN))]


def indice_put() -> pd.Series:
    """Índice PUT de CBOE por día, desde 2007 (antes el archivo salta fechas)."""
    d = pd.read_csv(_archivo("indice_put.csv")); s = pd.Series(d.PUT.to_numpy(float), pd.to_datetime(d.DATE, format="%m/%d/%Y")).sort_index(); return s[(s.index >= "2007-01-03") & (s.index < pd.Timestamp(str(FIN)))]


if __name__ == "__main__": print("bajado:", bajar() or "ya estaba"); print("liquidaciones", len(caja(tesoro())), "| subastas largas", len(subastas_largas(tesoro())), "| GLD", len(gld()), gld().index[0], gld().index[-1])
