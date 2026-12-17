#!/usr/bin/env python3
"""GOTOBI_USDJPY_20261217: compra de USDJPY hacia el fixing de Tokio (09:55 JST) en días de pago, con bid/ask real.

  python tools/gotobi_usdjpy_20261217.py             # DESC, y REP sólo de las reglas nominadas
  python tools/gotobi_usdjpy_20261217.py --revision  # posterior y descriptivo: concentración, Fed y épocas -> REVISION.json

K68: no aplica (spot). Reglas, costos y decisión: docs/research/gotobi_usdjpy_20261217/PREREGISTRO.md."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path: sys.path.insert(0, _p)

import registro_global as RG  # noqa: E402
from edgelab import holdout  # noqa: E402
from edgelab.propfirm import cuenta as CU  # noqa: E402
from edgelab.research.diagnostico_grilla import episodios  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402

DIR = ROOT / "docs/research/gotobi_usdjpy_20261217"
FUENTES = [Path("E:/dukascopy_parquet_dev") / d / "USDJPY_m1.parquet" for d in ("USDJPY", "USDJPY_kaggle")]
COLS = ["time_utc_ns", "bid_open", "bid_high", "bid_low", "bid_close", "ask_open", "bid_vol"]
BASE, ADVERSO = 0.012, 0.0195                                     # comisión + deslizamiento ida y vuelta, en yenes
REGLAS = ("G1_CONGELADA", "G2_INTRADIA", "G3_FECHAS_NUEVAS"); SEMILLA = 20261217; MIN = 60 * 10**9


def entero(d: pd.DatetimeIndex) -> np.ndarray: return (d.year * 10000 + d.month * 100 + d.day).to_numpy()


def bloque_de(dias: np.ndarray) -> np.ndarray:
    u, inv = np.unique(dias, return_inverse=True); return np.array([holdout.a5_bloque(int(x)) for x in u], object)[inv]


def leer() -> pd.DataFrame:
    """Velas M1 sólo de días (NY) DESC o REP; se filtra por grupo de filas antes de juntar."""
    import pyarrow.parquet as pq
    L = []
    for f in FUENTES:
        P = pq.ParquetFile(f)
        for i in range(P.num_row_groups):
            d = P.read_row_group(i, columns=COLS).to_pandas(); d = d[(d.time_utc_ns < holdout.HOLDOUT_APERTURA_UTC_NS) & (d.bid_vol > 0)]
            if len(d): L.append(d[np.isin(bloque_de(entero(pd.to_datetime(d.time_utc_ns, utc=True).dt.tz_convert("America/New_York").pipe(pd.DatetimeIndex))), ("DESC", "REP"))])
    return pd.concat(L).drop_duplicates("time_utc_ns").sort_values("time_utc_ns").reset_index(drop=True)


def rangos(d: pd.DataFrame) -> pd.DataFrame:
    """Rango por sesión 17:00→17:00 NY y ATR20 de las sesiones ya terminadas, con el instante de cierre de la última."""
    ny = pd.DatetimeIndex(pd.to_datetime(d.time_utc_ns, utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)) + pd.Timedelta(hours=7)
    g = d.groupby(entero(ny)); s = pd.DataFrame(dict(r=g.bid_high.max() - g.bid_low.min(), n=g.size(), fin=g.time_utc_ns.max() + MIN)); s = s[s.n >= 600]
    s["atr"] = s.r.rolling(20).mean(); return s.dropna()


def calendario() -> pd.DataFrame:
    """Días hábiles (lunes a viernes) de Tokio con su clase: PAGO, NUEVA o NADA."""
    t = pd.date_range("2016-01-04", "2026-09-30", freq="B"); pago = np.isin(t.day, (5, 10, 15, 20, 25))
    sab, dom = t + pd.Timedelta(days=1), t + pd.Timedelta(days=2)
    nueva = ((t.weekday == 4) & (np.isin(sab.day, (5, 10, 15, 20, 25)) | np.isin(dom.day, (5, 10, 15, 20, 25)))) | ((t + pd.offsets.BDay(1)).month != t.month)
    return pd.DataFrame(dict(tokio=t, clase=np.where(pago, "PAGO", np.where(nueva, "NUEVA", "NADA"))))


def operaciones(d: pd.DataFrame, s: pd.DataFrame, cal: pd.DataFrame, intradia: bool) -> pd.DataFrame:
    """Todas las operaciones posibles (días de pago y sin pago) de un horario; la clase del día decide después cuál cuenta."""
    ts = d.time_utc_ns.to_numpy(); ao, bo, bl = (d[c].to_numpy(float) for c in ("ask_open", "bid_open", "bid_low")); out = []
    ns = lambda x: x.tz_convert("UTC").as_unit("ns").asi8
    sal = ns((pd.DatetimeIndex(cal.tokio) + pd.Timedelta(hours=9, minutes=55)).tz_localize("Asia/Tokyo"))
    ent = (pd.DatetimeIndex(cal.tokio) - pd.Timedelta(hours=5, minutes=55)).tz_localize("America/New_York") if intradia else (pd.DatetimeIndex(cal.tokio) + pd.Timedelta(hours=3)).tz_localize("Asia/Tokyo")
    dny = entero(ent.tz_convert("America/New_York")); dtk = entero(pd.DatetimeIndex(cal.tokio)); b1, b2 = bloque_de(dny), bloque_de(dtk); ent = ns(ent); fin = s.fin.to_numpy(); atr = s.atr.to_numpy()
    for k in range(len(cal)):
        if b1[k] != b2[k] or b1[k] not in ("DESC", "REP"): continue
        i, j, q = np.searchsorted(ts, ent[k]), np.searchsorted(ts, sal[k]), np.searchsorted(fin, ent[k], "right") - 1
        if q < 0 or j >= len(ts) or ts[i] > ent[k] + 10 * MIN or ts[j] > sal[k] + 10 * MIN: continue
        e = ao[i]; D = 0.5 * atr[q]; st = e - D; h = np.flatnonzero(bl[i:j] <= st); x = min(st, bo[i + h[0]]) if len(h) and h[0] > 0 else (st if len(h) else bo[j])
        out.append(dict(fecha=int(dtk[k]), clase=cal.clase[k], bloque=b1[k], R_bid_ask=(x - e) / D, spread=(ao[i] - bo[i]) / D, D=D, precio=e, stop=bool(len(h)), minimo=max((bl[i:j].min() - e) / D, -1.0) if not len(h) else (x - e) / D))
    O = pd.DataFrame(out); O["costo"] = O.spread + BASE / O.D; O["bruto"] = O.R_bid_ask + O.spread; O["R"] = O.R_bid_ask - BASE / O.D; O["R_adv"] = O.R_bid_ask - ADVERSO / O.D; O["minimo"] -= BASE / O.D
    return O


def mensual(x: pd.DataFrame, meses: np.ndarray, col: str = "R") -> np.ndarray: return x.groupby(x.fecha // 100)[col].sum().reindex(meses).fillna(0.0).to_numpy(float)


def medir(O: pd.DataFrame, clase: str, bloque: str) -> dict:
    B = O[O.bloque == bloque]; x, z = B[B.clase == clase], B[B.clase == "NADA"]; meses = np.unique(B.fecha // 100); m = mensual(x, meses); sh, ic = sharpe_ic90_bloques(m, seed=SEMILLA)
    rng = np.random.default_rng(SEMILLA); pl = np.array([z.R.to_numpy()[rng.choice(len(z), len(x), replace=len(x) > len(z))].mean() for _ in range(400)])
    return dict(ops=len(x), meses=len(meses), ops_mes=round(len(x) / len(meses), 2), bruto=round(float(x.bruto.mean()), 4), costo=round(float(x.costo.mean()), 4), spread_pips=round(float((x.spread * x.D).median() * 100), 2),
                neto=round(float(x.R.mean()), 4), neto_adverso=round(float(x.R_adv.mean()), 4), neto_pips=round(float((x.R * x.D).mean() * 100), 2), R_mes=round(float(m.mean()), 4), t_ops=round(float(x.R.mean() / x.R.std(ddof=1) * np.sqrt(len(x))), 2),
                t_mes=round(float(m.mean() / m.std(ddof=1) * np.sqrt(len(m))), 2), p=round(bootstrap_p_mensual(m, seed=SEMILLA), 4), sharpe=round(sh, 2), ic90=[round(float(v), 2) for v in ic], aciertos=round(float((x.R > 0).mean()), 3), stops=round(float(x.stop.mean()), 3),
                placebo_neto=round(float(z.R.mean()), 4), p_placebo=round(float((1 + (pl >= x.R.mean()).sum()) / 401), 4), por_anio={str(k): round(float(v), 3) for k, v in x.groupby(x.fecha // 10000).R.sum().items()})


def revision():
    """Lectura posterior (no cuenta pruebas, no cambia el veredicto): cuánto depende G1 de una operación, de la Fed y de la época."""
    O = pd.read_csv(DIR / "OPS.csv.gz"); O = O[O.regla == "G1_CONGELADA"]; E = pd.read_csv(ROOT / "docs/research/pre_fomc_limpio_20261127/EVENTOS_DESC_REP.csv.gz")
    anuncio = {int(x.replace("-", "")) for x in E.d_exit}; vispera = entero(pd.DatetimeIndex(pd.to_datetime(O.fecha.astype(str))) - pd.Timedelta(days=1)); fed = np.isin(vispera, list(anuncio)); A = O.fecha // 10000
    f = lambda x: dict(ops=len(x), neto=round(float(x.R.mean()), 4), bruto=round(float(x.bruto.mean()), 4), t=round(float(x.R.mean() / x.R.std(ddof=1) * np.sqrt(len(x))), 2))
    r = O[O.bloque == "REP"]; top = r.loc[r.R.idxmax()]; V = dict(mejor_rep=dict(fecha=int(top.fecha), R=round(float(top.R), 2), dia_de_fed=bool(fed[O.index.get_loc(top.name)])), rep_sin_la_mejor=f(r.drop(top.name)),
        con_fed=f(O[fed]), sin_fed=f(O[~fed]), sin_fed_REP=f(O[~fed & (O.bloque == "REP")]), epoca_2016_2021=f(O[A <= 2021]), epoca_2022_2026=f(O[A >= 2022]), epoca_2022_2026_DESC=f(O[(A >= 2022) & (O.bloque == "DESC")]), epoca_2022_2026_REP=f(O[(A >= 2022) & (O.bloque == "REP")]))
    V["episodios"] = episodios(O.assign(mes=O.fecha // 100))["linea"].removeprefix("Episodios: ")
    (DIR / "REVISION.json").write_text(json.dumps(V, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(V, indent=1))


def main():
    RG.exigir_contada(DIR / "PREREGISTRO.md"); d = leer(); s = rangos(d); cal = calendario(); L, I = operaciones(d, s, cal, False), operaciones(d, s, cal, True)
    fuente = dict(zip(REGLAS, ((L, "PAGO"), (I, "PAGO"), (L, "NUEVA")))); R: dict = dict(velas=len(d), DESC={k: medir(O, c, "DESC") for k, (O, c) in fuente.items()})
    pasa, q = bh_fdr([R["DESC"][k]["p"] for k in REGLAS], 0.10); nom = []
    for k, a, b in zip(REGLAS, pasa, q):
        x = R["DESC"][k]; x["q_bh"] = round(float(b), 4); x["nominada"] = bool(a and x["R_mes"] > 0 and x["bruto"] >= 2 * x["costo"] and x["neto_adverso"] > 0 and x["p_placebo"] <= 0.10); nom += [k] * x["nominada"]
    R["nominadas"] = nom; R["REP"] = {k: medir(*fuente[k], "REP") for k in nom}
    for x in R["REP"].values(): x["lectura"] = "NO_REPLICA" if x["neto"] <= 0 else ("REPLICA" if x["p"] <= 0.10 else "SIN_POTENCIA")
    guardar = [O[(O.clase == c) & ((O.bloque == "DESC") | (k in nom))].assign(regla=k) for k, (O, c) in fuente.items()]; pd.concat(guardar).round(6).to_csv(DIR / "OPS.csv.gz", index=False)
    if nom:
        S = pd.read_csv(ROOT / "docs/research/ftmo_swing_sin_swap_20261216/SERIES_DESC_REP.csv.gz", index_col=0); S = S[S.index >= 20160101]; R["cartera"] = {}
        for k in nom:
            O, c = fuente[k]; x = O[O.clase == c].set_index("fecha"); ix = S.index.union(x.index); g, gm = (x[v].reindex(ix).fillna(0.0) for v in ("R", "minimo")); ib, im = (S[v].reindex(ix).fillna(0.0) for v in ("ibs", "ibs_min"))
            ds = bloque_de(ix.to_numpy()) == "DESC"; f = float(ib[ds].std() / g[ds].std()); mez, mm = (ib + f * g) / 2, (im + f * gm.clip(upper=0.0)) / 2; mes = lambda v: v.groupby(v.index // 100).sum()
            an = lambda v: round(float(mes(v).mean() / mes(v).std(ddof=1) * 12**0.5), 2)
            R["cartera"][k] = dict(corr_diaria=round(float(ib.corr(g)), 3), corr_mensual=round(float(mes(ib).corr(mes(g))), 3), sharpe_ibs=an(ib), sharpe_gotobi=an(g), sharpe_mezcla=an(mez),
                                   cuenta={n: CU.evaluar(a, b, ["FTMO_DOS_PASOS"]) for n, a, b in (("ibs", ib, im), ("mezcla", mez, mm))})
    lec = {x["lectura"] for x in R["REP"].values()}; R["veredicto"] = "NO_PASA_DESC" if not nom else ("REPLICA" if "REPLICA" in lec else "SIN_POTENCIA" if "SIN_POTENCIA" in lec else "NO_REPLICA")
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in R.items() if k != "cartera"}, indent=1, ensure_ascii=False)); print(json.dumps({k: {a: b for a, b in v.items() if a != "cuenta"} for k, v in R.get("cartera", {}).items()}, indent=1))


if __name__ == "__main__":
    revision() if "--revision" in sys.argv else main()
