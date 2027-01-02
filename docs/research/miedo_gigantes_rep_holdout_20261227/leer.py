"""Miedo caro ayer y gigantes con mucha venta en corto: comprar los cuatro índices de 09:31 a 15:55. Lectura única y conjunta de REP y HOLDOUT desde febrero de 2019. Uso: leer.py ensayo (sólo DESC) | leer.py leer (una vez).

La unidad es el día: neto en dólares de hoy, un micro por índice. K68: excluye — la sesión con cambio de contrato y la siguiente a un hueco no operan (`fichas.operar`). Percentiles con sesiones anteriores de cualquier bloque
como dato pasado; las series diarias son de la víspera. Nada desde el 2026-10-01."""
from __future__ import annotations

import hashlib
import json
import sys
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import en_cuenta as E, fichas as F, regla_fija as RF, senales as S  # noqa: E402

FAMILIA, CID, NUEVOS, INDICES = "MIEDO_GIGANTES_EN_CORTO", "MIEDO_GIGANTES_EN_CORTO::rep_holdout_a5_20261227", ("REP", "HOLDOUT"), ("NQ", "ES", "RTY", "YM"); PADRE = DIR.parent / "cadenas_causales_20261227"


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def comprar(M: S.Mercado) -> dict[str, np.ndarray]: n = len(M.ses); return dict(activa=np.ones(n, bool), valida=np.ones(n, bool), lado=np.ones(n))


S.SENALES["_COMPRAR"] = S.Senal(comprar, INDICES, S.M0, "auxiliar de esta lectura")


def puesto(x: np.ndarray) -> np.ndarray: return pd.Series(x).rolling(250, min_periods=120).rank(pct=True).to_numpy()


def mercado(a: tuple[str, tuple[str, ...]]) -> pd.DataFrame:
    s, bl = a; P = plan(); X = pd.read_csv(PADRE / "SERIES.csv.gz", index_col=0, parse_dates=True); X.loc[X.index < "2018-08-01", "corto_gigantes"] = np.nan; X.loc[X.index < "2013-01-01", "seguro"] = np.nan; M = S.cargar_con_pasado(s, bl); assert M.ses.max() < 20261001 and X.index.max() < pd.Timestamp("2026-10-01")
    f = F.completar(P["ficha"] | dict(senal="_COMPRAR", mercados=[s])); o = E.en_dolares(M, f, F.operar(M, f)); o = o[(o.clase == "EVENTO") & (o.fecha >= P["desde"])]; hoy = pd.Series(M.ultimo(960), M.ses)[M.pedidas()]; hoy = float(hoy[hoy > 0].iloc[-1]); usd = o.usd * P["precio_hoy"][s] / hoy; c = E.contrato(s)
    q = pd.DataFrame({k: puesto(S._de_la_vispera(M, X[k].dropna())) for k in ("seguro", "corto_gigantes")}, M.ses).reindex(o.fecha); return pd.DataFrame(dict(mercado=s, fecha=o.fecha.astype(int).to_numpy(), bruto=(o.bruto * usd).to_numpy(), neto=(o.bruto * usd - costos.friccion_rt_usd(c, "base")).to_numpy(), adverso=(o.bruto * usd - costos.friccion_rt_usd(c, "adverso")).to_numpy(), seguro=q.seguro.to_numpy(), cortos=q.corto_gigantes.to_numpy())).assign(bloque=lambda t: t.fecha.map(a5_bloque))


def cargar(bl: tuple[str, ...]) -> pd.DataFrame:
    with Pool(4) as p: T = pd.concat(p.map(mercado, [(s, bl) for s in INDICES], chunksize=1), ignore_index=True)
    assert set(T.bloque) <= set(bl); T["miedo"] = T.seguro < 1 / 3; T["regla"] = T.miedo & (T.cortos > 2 / 3); return T


def medir(T: pd.DataFrame, veces: int = 5000) -> dict[str, Any]:
    """Suma del día con cada índice según su propia condición. p con meses enteros remuestreados; la diferencia es contra los demás días de miedo."""
    dia = lambda m, c="neto": T[m].groupby("fecha")[c].sum(); a, b = dia(T.regla), dia(T.miedo & ~T.regla); r = lambda v: round(float(v), 2); ms = np.unique(np.r_[a.index, b.index] // 100); i, j = (np.searchsorted(ms, x.index // 100) for x in (a, b)); A = np.stack([np.bincount(i, a, len(ms)), np.bincount(i, minlength=len(ms)), np.bincount(j, b, len(ms)), np.bincount(j, minlength=len(ms))], 1)
    B = A[np.random.default_rng(11).integers(0, len(ms), (veces, len(ms)))].sum(1); m1, m2 = B[:, 0] / np.maximum(B[:, 1], 1), B[:, 2] / np.maximum(B[:, 3], 1)
    return dict(dias=len(a), neto=r(a.mean()), adverso=r(dia(T.regla, "adverso").mean()), t=r(a.mean() / a.std() * len(a) ** .5), p=round(float(((m1 <= 0).sum() + 1) / (veces + 1)), 4), neto_90=[r(v) for v in np.percentile(m1, [5, 95])], mediana=r(a.median()), sin_5_mejores=r(a.sort_values()[:-5].mean()), otros_dias_de_miedo=len(b), otros_neto=r(b.mean()), diferencia=r(a.mean() - b.mean()), p_diferencia=round(float(((m1 - m2 <= 0).sum() + 1) / (veces + 1)), 4), todos_los_dias=r(T.groupby("fecha").neto.sum().mean()))


def lectura(x: dict[str, Any]) -> str:
    if x["neto"] <= 0 or x["diferencia"] <= 0: return "EN_CONTRA"
    return "A_FAVOR" if x["p"] <= .05 and x["t"] >= 1.645 and x["adverso"] > 0 else "NO_CONCLUYE"


def reproduce(T: pd.DataFrame) -> dict[str, Any]:
    x = medir(T[T.bloque == "DESC"]); P = plan()["desc"]; assert x["dias"] == P["dias"] and abs(x["neto"] - P["neto"]) < .02, x; return x


def main(modo: str) -> None:
    if modo == "ensayo": T = cargar(("DESC",)); x = medir(T); print(json.dumps(x), lectura(x), T[T.regla].groupby("mercado").neto.agg(["size", "mean"]).round(1).to_dict()); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = plan(); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2019, 2027) for m in range(1, 13) if 201902 <= a * 100 + m <= 202609], FAMILIA)
    T = cargar(("DESC", *NUEVOS)); f = lambda b: medir(T[T.bloque.isin(b)]); R: dict[str, Any] = dict(DESC=reproduce(T), NUEVOS=f(NUEVOS), REP=f(("REP",)), HOLDOUT=f(("HOLDOUT",))); R["NUEVOS"]["lectura"] = lectura(R["NUEVOS"]); n = T[T.bloque.isin(NUEVOS) & T.regla]
    R["por_indice"] = {s: dict(dias=len(v), neto=round(float(v.neto.mean()), 2), t=round(float(v.neto.mean() / v.neto.std() * len(v) ** .5), 2)) for s, v in n.groupby("mercado")}; R["por_anio"] = {str(a): dict(dias=int(v.fecha.nunique()), neto=round(float(v.neto.sum()), 0)) for a, v in n.groupby(n.fecha // 10000)}; R["lord"] = L.resolver(FAMILIA, DIR.name, [("NETO_POR_DIA", R["NUEVOS"]["p"])])
    T[T.bloque != "DESC"].round(5).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}); (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
