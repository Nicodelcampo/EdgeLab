"""¿Las posiciones de los operadores (COT de la CFTC) le enseñan algo nuevo al cerebro? Uso: cot.py <carpeta con tff.csv y dis.csv>. Sólo DESC.
K68: excluye — no usa precios nuevos; las operaciones y las sesiones salen de `edgelab.sinapsis`."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sinapsis import memoria as ME, neuronas as NE, red as RE

RAIZ = Path(__file__).resolve().parents[3]
CLASE = {"INDICES": ("tff", ("13874A", "209742", "124603")), "BONOS": ("tff", ("043602", "020601")), "DIVISAS": ("tff", ("099741", "096742", "097741")), "METALES": ("dis", ("088691", "084691", "085692")), "ENERGIA": ("dis", ("067651", "023651"))}
GRUPO = {"tff": {"especuladores": ("lev_money_positions_long", "lev_money_positions_short"), "gestores": ("asset_mgr_positions_long", "asset_mgr_positions_short")},
         "dis": {"especuladores": ("m_money_positions_long_all", "m_money_positions_short_all"), "comerciales": ("prod_merc_positions_long", "prod_merc_positions_short")}}
# Informes que salieron tarde (cierres del gobierno de 2013, 2018-19 y 2025; ataque a ION en 2023): no se usan
TARDE = (("2013-10-01", "2013-10-29"), ("2018-12-18", "2019-03-05"), ("2023-01-31", "2023-03-14"), ("2025-09-30", "2025-12-30"))


def series(d: Path) -> pd.DataFrame:
    """Posición neta sobre interés abierto y su cambio semanal, en puestos de dos años, fechadas el día en que ya se pueden usar: siete días después del martes del informe."""
    T = {k: pd.read_csv(d / f"{k}.csv", dtype={"cftc_contract_market_code": str}) for k in ("tff", "dis")}; X = {}
    for c, (k, cods) in CLASE.items():
        t = T[k]; t = t.assign(f=pd.to_datetime(t.report_date_as_yyyy_mm_dd))
        for g, (a, b) in GRUPO[k].items():
            n = ((t[a] - t[b]) / t.open_interest_all).where(t.open_interest_all > 0); w = t.assign(n=n)[t.cftc_contract_market_code.isin(cods)].pivot_table(index="f", columns="cftc_contract_market_code", values="n").sort_index()
            for q, z in (("nivel", w), ("cambio", w.diff())): X[f"{c}.{g}.{q}"] = z.apply(lambda s: s.rolling(104, min_periods=40).rank(pct=True) * 2 - 1).mean(axis=1)
    X = pd.DataFrame(X)
    for a, b in TARDE: X.loc[a:b] = np.nan
    X.index = X.index + pd.Timedelta(days=7); return X


def neuronas(X: pd.DataFrame, ses: np.ndarray) -> pd.DataFrame:
    t = pd.to_datetime(ses.astype(str)).to_numpy(); k = np.searchsorted(X.index.to_numpy(), t, side="right") - 1; viejo = (t - X.index.to_numpy()[np.maximum(k, 0)]) / np.timedelta64(1, "D") > 8
    V = pd.DataFrame(X.to_numpy()[np.maximum(k, 0)], index=ses, columns=X.columns); V[(k < 0) | viejo] = np.nan
    return pd.concat([(V > .5).astype(float).add_suffix("+"), (V < -.5).astype(float).add_suffix("-")], axis=1)


if __name__ == "__main__":
    M, _, _ = ME.cargar(RAIZ); Z, fam = NE.cargar(RAIZ); i = np.isin(M.ses, Z.index); M = ME.Memoria(M.Y[:, i], M.ses[i], M.campana, M.regla, M.mercado, M.clase); Z = Z.loc[M.ses]
    N = neuronas(series(Path(sys.argv[1])), M.ses); print("estados COT", N.shape[1], "disparan", N.mean().round(2).describe()[["min", "50%", "max"]].to_dict()); F = {n: "COT_" + n.split(".")[1] for n in N}; R = {}
    for q, E in (("solo COT", N), ("actual más COT", pd.concat([Z, N], axis=1))):
        x = RE.examen(M, E.to_numpy(float), 24, 4, familias=[{**fam, **F}[k] for k in E]); R[q] = {k: x[k] for k in ("resumida", "ajena", "familias")}; print(q, json.dumps(R[q]["resumida"])); print({k: (v["correlacion"], v["gemelos_95"], v["por_corte"]) for k, v in x["familias"].items() if "COT" in k})
    s, u = RE.sugerir(M, N.to_numpy(float), list(N), 24, 4); R["filtro COT por estrategia"] = u; print("filtros", u); print(s.head(12).to_string())
    e = RE.ejes(M, N.to_numpy(float), list(N), F); print(e.head(12).to_string()); (Path(__file__).parent / "COT.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
