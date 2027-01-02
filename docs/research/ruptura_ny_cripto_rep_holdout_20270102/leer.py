"""Ruptura de Nueva York en BTC y ETH. Lectura única y conjunta de REP y HOLDOUT. Uso: leer.py ensayo|leer CARPETA_LOCAL (ensayo: baja y opera sólo DESC; leer: una vez).

La regla es el candidato de `opus_nuevo_cripto_20261222/ruptura.py` (k=2, stop=1, ancla 09:30, salida 17:00), sin cambios. Los días anteriores de cualquier bloque entran sólo como pasado de la zona de ruido. K68: no aplica, perpetuos sin cambio de contrato. Nada desde el 2026-10-01."""
from __future__ import annotations

import concurrent.futures as cf
import hashlib
import io
import json
import sys
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402

FAMILIA, CID, NUEVOS = "RUPTURA_NY_CRIPTO", "RUPTURA_NY_CRIPTO::btc_eth_rep_holdout_a5_20270102", ("REP", "HOLDOUT"); MONEDAS = ("BTCUSDT", "ETHUSDT"); SERIE = DIR.parent / "opus_nuevo_cripto_20261222" / "SERIE_RUPTURA_NY_DESC.csv"
G = pd.date_range("2020-01-01", "2026-09-30 23:45", freq="15min"); _ny = G.tz_localize("UTC").tz_convert("America/New_York"); MN = (_ny.hour * 60 + _ny.minute).to_numpy(); BL = np.array([a5_bloque(int(x.strftime("%Y%m%d"))) for x in G.normalize().unique()]).repeat(96)
ANCLA, SALE, K, N, LOOK, COSTO, ADVERSO, FUNDING = 570, 1020, 2., 30, 14, 12e-4, 20e-4, 1e-4


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def bajar(local: Path, bloques: tuple[str, ...], marco: str = "15m") -> dict[str, pd.DataFrame]:
    """Velas de Binance de los meses que tienen días de esos bloques. Cada mes se baja una vez."""
    meses = sorted({f"{t:%Y-%m}" for t, b in zip(G[::96], BL[::96]) if b in bloques})

    def uno(a: tuple[str, str]) -> pd.DataFrame:
        s, m = a; f = local / f"{s}-{marco}-{m}.zip"
        if not f.exists(): f.write_bytes(urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/{marco}/{f.name}", timeout=60).read())
        z = zipfile.ZipFile(io.BytesIO(f.read_bytes())); x = pd.read_csv(z.open(z.namelist()[0]), header=None, usecols=[0, 1, 2, 3, 4], low_memory=False); x = x[pd.to_numeric(x[0], errors="coerce").notna()].astype(float)
        return pd.DataFrame(x[[1, 2, 3, 4]].to_numpy(), index=pd.to_datetime(x[0].astype("int64"), unit="ms"), columns=list("OHLC")).assign(s=s)
    with cf.ThreadPoolExecutor(12) as ex: x = pd.concat(ex.map(uno, [(s, m) for s in MONEDAS for m in meses]))
    return {s: v.drop(columns="s").sort_index() for s, v in x.groupby("s")}


def operaciones(X: dict[str, pd.DataFrame], ver: np.ndarray, opera: np.ndarray) -> pd.DataFrame:
    """`ver`: velas que existen para la regla (el pasado); `opera`: velas de los días que se operan."""
    R = []
    for s in MONEDAS:
        x = X[s].reindex(G); O, C = np.where(ver, x.O, np.nan), np.where(ver, x.C, np.nan); a = np.flatnonzero(MN == ANCLA); a = a[a + N + 8 < len(G)]; ii = a[:, None] + np.arange(N)
        M = C[ii] / O[a][:, None] - 1; V = pd.DataFrame(np.abs(M)).rolling(LOOK, min_periods=LOOK).mean().shift(1).to_numpy(); q = (np.arange(N) + 1) * 15; z = M > K * V; z[:, (q < 60) | (q % 30 != 0) | (q > N * 15 - 60)] = False; z[~opera[a]] = False
        for r in np.flatnonzero(z.any(1)):
            e = a[r] + int(z[r].argmax()) + 1; j = a[r] + N; w = np.flatnonzero(C[e:j] < O[a[r]]); j = e + w[0] + 1 if len(w) else j; g = O[j] / O[e] - 1; cortes = int(G[j].value // 10**9 // 28800 - G[e].value // 10**9 // 28800)
            R.append((s, G[e], G[j], BL[a[r]], e - a[r], j - a[r], g, g - COSTO - cortes * FUNDING, g - ADVERSO - cortes * FUNDING))
    return pd.DataFrame(R, columns=["s", "t", "sal", "bloque", "de", "ds", "bruto", "neto", "adverso"]).dropna(subset=["bruto"])


def probar(x: pd.DataFrame, veces: int, g: np.random.Generator) -> float:
    """p de que el neto no sea positivo, remuestreando meses enteros."""
    i = np.unique(x.t.dt.strftime("%Y%m"), return_inverse=True)[1]; m = np.bincount(i, x.neto); return float((1 + (m[g.integers(0, len(m), (veces, len(m)))].sum(1) <= 0).sum()) / (veces + 1))


def placebo(x: pd.DataFrame, X: dict[str, pd.DataFrame], bloques: tuple[str, ...], veces: int, g: np.random.Generator) -> tuple[float, float]:
    """(exceso del bruto, p) contra comprar a la misma hora y salir a la misma hora en días al azar del mismo año y los mismos bloques; las dos monedas de un día van juntas."""
    a = np.flatnonzero((MN == ANCLA) & np.isin(BL, bloques)); a = a[a + N < len(G)]; ya = G[a].year.to_numpy(); O = {s: X[s].O.reindex(G).to_numpy() for s in MONEDAS}; dia = x.t.dt.normalize(); T = np.zeros(veces)
    for _, h in x.groupby(dia):
        c = a[ya == h.t.iloc[0].year]; r = np.nansum([O[o.s][c + o.ds] / O[o.s][c + o.de] - 1 for o in h.itertuples()], axis=0); T += g.choice(r, veces)
    T /= len(x); return float(x.bruto.mean() - T.mean()), float((1 + (T >= x.bruto.mean()).sum()) / (veces + 1))


def dictamen(neto: float, exceso: float, p: float, pp: float, adverso: float) -> str:
    if neto <= 0 or exceso <= 0: return "EN_CONTRA"
    return "A_FAVOR" if p <= plan()["p_neto"] and pp <= plan()["p_placebo"] and adverso > 0 else "NO_CONCLUYE"


def medir(x: pd.DataFrame, X: dict[str, pd.DataFrame], bloques: tuple[str, ...]) -> dict[str, Any]:
    """En puntos básicos del nominal por operación."""
    r = lambda v, n=1: round(float(v) * 1e4, n)
    if len(x) < 10: return dict(ops=len(x), neto=r(x.neto.mean()) if len(x) else None)
    p = probar(x, 10000, np.random.default_rng(11)); ex, pp = placebo(x, X, bloques, 4000, np.random.default_rng(12)); D = x.groupby(x.t.dt.normalize()).neto.sum() / 2; dias = pd.DatetimeIndex(G[::96][np.isin(BL[::96], bloques)]); dias = dias[(dias >= x.t.min().normalize()) & (dias <= x.t.max())]; z = D.reindex(dias, fill_value=0.); c = z.cumsum(); m = D.groupby(D.index.to_period("M")).sum()
    return dict(ops=len(x), meses=len(m), bruto=r(x.bruto.mean()), neto=r(x.neto.mean()), adverso=r(x.adverso.mean()), p=round(p, 4), sobre_azar=r(ex), p_azar=round(pp, 4), sharpe=round(float(z.mean() / z.std() * 365 ** .5), 2), gana=round(float((x.neto > 0).mean()), 3), sin_10_mejores=r(np.sort(x.neto)[:-10].mean()), peor=r(x.neto.min()), peor_caida=r((c - c.cummax()).min()), meses_a_favor=round(float((m > 0).mean()), 3), lectura=dictamen(x.neto.mean(), ex, p, pp, x.adverso.mean()))


def chances(x: pd.DataFrame, meses: int) -> dict[str, float]:
    """Probabilidad de que el neto pase (p y costo adverso) con `meses` meses de DESC remuestreados, si deja lo medido, la mitad, un cuarto o nada."""
    g = np.random.default_rng(5); i = np.unique(x.t.dt.strftime("%Y%m"), return_inverse=True)[1]; n = np.bincount(i); m = np.bincount(i, x.neto); med = x.neto.mean(); out = {}
    for nom, e in (("lo medido", 1.), ("la mitad", .5), ("un cuarto", .25), ("nada", 0.)):
        ok = 0
        for _ in range(1000): k = g.integers(0, len(m), meses); v = m[k] - n[k] * med * (1 - e); ok += (v[g.integers(0, meses, (400, meses))].sum(1) <= 0).mean() <= .05 and v.sum() / n[k].sum() > ADVERSO - COSTO
        out[nom] = ok / 1000
    return out


def main(modo: str, local: Path) -> None:
    local.mkdir(parents=True, exist_ok=True); des = BL == "DESC"
    def desc(X: dict[str, pd.DataFrame]) -> pd.DataFrame:
        x = operaciones(X, des, des); v = (x.groupby(x.sal.dt.normalize()).neto.sum() / 2); pub = pd.read_csv(SERIE, index_col=0, parse_dates=True).neto; dif = (v.reindex(pub.index, fill_value=0.) - pub).abs().max(); assert len(x) == plan()["desc"]["ops"] and dif < 1e-6 and np.isclose(pub.sum(), v.sum()), (len(x), dif); return x
    if modo == "ensayo": X = bajar(local, ("DESC",)); x = desc(X); x.to_pickle(local / "DESC.pkl"); print("DESC idéntico a lo publicado, día por día"); print(json.dumps(medir(x, {s: v[v.index.isin(G[des])] for s, v in X.items()}, ("DESC",)))); print("desvío pb", round(x.neto.std() * 1e4), chances(x, plan()["meses"])); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    from edgelab.sdk import regla_fija as RF
    P = plan()
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, 20200101, P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([int(t.strftime("%Y%m%d")) for t in G[::96]], FAMILIA)
    X = bajar(local, ("DESC", "EMBARGO", *NUEVOS)); falta = {s: int((~np.isin(G, v.index)).sum()) for s, v in X.items()}; d = desc(X); x = operaciones(X, np.ones(len(G), bool), np.isin(BL, ("DESC", *NUEVOS))); x.to_pickle(local / "LECTURA.pkl"); v = x[x.bloque.isin(NUEVOS)]; M = lambda y, b=NUEVOS: medir(y, X, b)
    RES: dict[str, Any] = dict(velas_que_faltan=falta, DESC=M(d, ("DESC",)), NUEVOS=M(v), REP=M(v[v.bloque == "REP"], ("REP",)), HOLDOUT=M(v[v.bloque == "HOLDOUT"], ("HOLDOUT",)), BTC=M(v[v.s == "BTCUSDT"]), ETH=M(v[v.s == "ETHUSDT"]), hasta_2022=M(v[v.t < "2023"]), desde_2023=M(v[v.t >= "2023"]), DESC_con_todo_el_pasado=M(x[x.bloque == "DESC"], ("DESC",)))
    RES["por_anio"] = {str(a): dict(ops=len(z), neto=round(float(z.neto.mean() * 1e4), 1)) for a, z in v.groupby(v.t.dt.year)}; q = RES["NUEVOS"]; RES["lord"] = L.resolver(FAMILIA, DIR.name, [("NETO_Y_PLACEBO", max(q["p"], q["p_azar"]))])
    (DIR / "RESULTADO.json").write_text(json.dumps(RES, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(RES, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 2 else "", Path(sys.argv[-1]))
