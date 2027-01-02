"""Canasta de todas las reglas armadas: lectura única de REP y HOLDOUT juntos. Decide la canasta de las patas SIN LEER; la que suma ORB, ruptura previa y PÁNICO (ya leídas) es
descriptiva. Uso: leer.py ensayo (calcula y muestra sólo DESC) | leer.py leer (una sola vez).

Cada pata pesa lo mismo en riesgo: se divide por el desvío de su resultado mensual en DESC, y el total se lleva a 10 % anual de desvío en DESC. Los pesos se fijan antes de leer
(PESOS.json). Dentro de una pata, el día es el promedio de sus mercados. K68: excluye — no opera el día con cambio de contrato, el siguiente ni el que sigue a un hueco.
Una operación de varios días cuenta sólo si entra y sale en el mismo bloque. Nada desde el 2026-10-01 (TERMINAL no se carga)."""
from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import fichas as F, regla_fija as RF, senales as S  # noqa: E402
from edgelab.sdk.stats import sharpe_ic90_bloques  # noqa: E402

FAMILIA, CID, NUEVOS, LEIDAS = "CANASTA_TOTAL", "CANASTA_TOTAL::rep_holdout_a5_20261226", ("REP", "HOLDOUT"), ("ORB_NQ", "RUPTURA_PREVIA", "PANICO")
FICHAS = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8")); PATAS = [f["id"] for f in FICHAS]; SIN_LEER = [k for k in PATAS if k not in LEIDAS]


def sellos() -> None:
    """Fichas, pesos, código y datos son los congelados: si cambió algo, no se lee."""
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def _mercado(a: tuple[str, tuple[str, ...]]) -> pd.DataFrame:
    """Todas las patas de un mercado, con la historia completa por detrás; devuelve sólo los bloques pedidos."""
    sym, bloques = a; M = S.cargar(sym, ("DESC", "REP", "HOLDOUT", "EMBARGO")); out = []
    for f in (F.completar({k: v for k, v in x.items() if k != "desde"}) | dict(desde=x.get("desde") or 0) for x in FICHAS if sym in x["mercados"]):
        desde = f.pop("desde"); o = F.operar(M, f, detalle=bool(f["salida_dias"])); o["fecha"] = o.fecha.astype(int); ok = o.bloque.isin(bloques) & (o.fecha >= desde) & (o.bloque == o.fecha.map(a5_bloque))
        if f["salida_dias"]: ok &= o.fecha_sal.astype(int).map(a5_bloque) == o.bloque
        c = ["fecha", "bloque", "mercado", "clase", "lado", "bruto", "costo", "R", "R_adv"]; out.append(o.loc[ok, c].assign(pata=f["id"]))
    return pd.concat(out)


def operaciones(bloques: tuple[str, ...]) -> pd.DataFrame:
    syms = list(dict.fromkeys(m for f in FICHAS for m in f["mercados"]))
    with ProcessPoolExecutor(4) as ex: return pd.concat(ex.map(_mercado, [(s, bloques) for s in syms]), ignore_index=True)


def por_dia(o: pd.DataFrame, clase: str = "EVENTO") -> pd.DataFrame:
    """Un renglón por pata y día: promedio de los mercados que operan. Los días NADA son los que no tienen ningún mercado con señal."""
    if clase == "NADA": e = set(map(tuple, o[o.clase == "EVENTO"][["pata", "fecha"]].to_numpy())); o = o[[(p, f) not in e for p, f in zip(o.pata, o.fecha)]]
    return o[o.clase == clase].groupby(["pata", "bloque", "fecha"], as_index=False)[["bruto", "costo", "R", "R_adv"]].mean()


def meses(bloques: tuple[str, ...], desde: int = 200602) -> list[int]:
    m = [p.year * 100 + p.month for p in pd.period_range("2006-02", "2026-09", freq="M")]; return [x for x in m if x >= desde and a5_bloque(x * 100 + 15) in bloques]


def tabla(d: pd.DataFrame, bloques: tuple[str, ...], col: str = "R") -> pd.DataFrame:
    """Resultado mensual por pata en R; vacío antes de que la pata exista."""
    ini = {k: v for k, v in json.loads((DIR / "INICIO.json").read_text(encoding="utf-8")).items()}; T = d.assign(m=d.fecha // 100).pivot_table(index="m", columns="pata", values=col, aggfunc="sum").reindex(index=meses(bloques), columns=PATAS).fillna(0.0)
    return T.apply(lambda s: s.where(s.index >= ini[s.name]))


def resumen(x: pd.Series) -> dict[str, Any]:
    """Una serie mensual en % de la cuenta."""
    v = x.to_numpy(float); q = v.cumsum(); sh, ic = sharpe_ic90_bloques(v, seed=20261226); r = lambda y, n=2: round(float(y), n); z = np.sort(v)[::-1]
    return dict(meses=len(v), por_anio=r(v.mean() * 12), total=r(v.sum()), sharpe=r(sh), ic90=[r(k) for k in ic], p=r(RF.bootstrap_p_mensual(v, seed=20261226), 4), meses_positivos=r((v > 0).mean()), peor_mes=r(v.min()), peor_caida=r((q - np.maximum(np.maximum.accumulate(q), 0)).min()), sin_3_mejores=r(z[3:].sum()))


def canasta(T: pd.DataFrame, patas: list[str], w: dict[str, float]) -> pd.Series: return sum(T[k].fillna(0) * w[k] for k in patas)


def pesos(T: pd.DataFrame, patas: list[str]) -> dict[str, float]:
    """Riesgo parejo con DESC, llevado a 10 % anual de desvío."""
    w = {k: 1 / T[k].std() for k in patas}; e = 10 / 12 ** .5 / canasta(T, patas, w).std(); return {k: round(float(v * e), 5) for k, v in w.items()}


def main(modo: str) -> None:
    if modo == "ensayo":
        o = operaciones(("DESC",)); d = por_dia(o); ini = {k: int(o[o.pata == k].fecha.min()) // 100 for k in PATAS}; (DIR / "INICIO.json").write_text(json.dumps(ini, indent=1) + "\n", encoding="utf-8"); T = tabla(d, ("DESC",))
        W = dict(sin_leer=pesos(T, SIN_LEER), todas=pesos(T, PATAS)); (DIR / "PESOS.json").write_text(json.dumps(W, indent=1) + "\n", encoding="utf-8")
        for k in PATAS: v = T[k].dropna(); e = d[d.pata == k]; print(f"{k:20s} desde {ini[k]} dias/mes {len(e) / len(v):.2f} bruto {e.bruto.mean():+.3f} neto {e.R.mean():+.3f} sharpe {v.mean() / v.std() * 12 ** .5:.2f} peso {W['sin_leer'].get(k, 0):.3f} {W['todas'][k]:.3f}")
        for n, p in (("sin_leer", SIN_LEER), ("todas", PATAS)): print(n, resumen(canasta(T, p, W[n])))
        x = canasta(T, SIN_LEER, W["sin_leer"]).to_numpy(); g = np.random.default_rng(1); k = len(meses(NUEVOS))
        for c in (1, .5, .33, 0): s = [g.choice(x - x.mean() * (1 - c), k) for _ in range(400)]; print("efecto", c, "potencia", np.mean([RF.bootstrap_p_mensual(v, seed=i) <= .05 for i, v in enumerate(s)]), "%/año", np.percentile([v.mean() * 12 for v in s], [10, 50, 90]).round(1))
        C = T.corr(min_periods=24); print(C.round(2).to_string()); a = C.loc[SIN_LEER, SIN_LEER].to_numpy(); print("media fuera de la diagonal", np.nanmean(a[~np.eye(len(a), dtype=bool)])); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    sellos()
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); W = json.loads((DIR / "PESOS.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name)
    HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); o = operaciones(("DESC", *NUEVOS)); d = por_dia(o); exigir_sin_holdout_no_abierto(d[d.bloque == "HOLDOUT"].fecha.unique(), FAMILIA)
    B = dict(NUEVOS=NUEVOS, DESC=("DESC",), REP=("REP",), HOLDOUT=("HOLDOUT",), TOTAL=("DESC", *NUEVOS)); T = {k: tabla(d, b) for k, b in B.items()}; A = {k: tabla(d, b, "R_adv") for k, b in B.items()}; R: dict[str, Any] = {}
    for n, p in (("sin_leer", SIN_LEER), ("todas", PATAS)):
        R[n] = {k: resumen(canasta(T[k], p, W[n])) | dict(por_anio_adverso=round(float(canasta(A[k], p, W[n]).mean() * 12), 2)) for k in B}; z = canasta(T["NUEVOS"], p, W[n]); y = canasta(T["TOTAL"], p, W[n])
        R[n] |= {f"NUEVOS_{a}_{b - 1}": resumen(z[(z.index // 100 >= a) & (z.index // 100 < b)]) for a, b in ((2006, 2013), (2013, 2020), (2020, 2027))}; R[n]["anual"] = {str(a): round(float(v), 2) for a, v in y.groupby(y.index // 100).sum().items()}
        R[n]["sin_una_pata"] = {k: resumen(z - T["NUEVOS"][k].fillna(0) * W[n][k])["sharpe"] for k in p}
    x = R["sin_leer"]["NUEVOS"]; x["lectura"] = "EN_CONTRA" if x["total"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["por_anio_adverso"] > 0 else "NO_CONCLUYE"
    N, g, E = por_dia(o[o.bloque.isin(NUEVOS)], "NADA"), np.random.default_rng(20261226), d[d.bloque.isin(NUEVOS)]; con = [k for k in SIN_LEER if (N.pata == k).sum() >= (E.pata == k).sum() > 0]; w = W["sin_leer"]
    real = sum(E[E.pata == k].R.sum() * w[k] for k in con); azar = np.array([sum(g.choice(N[N.pata == k].R.to_numpy(), int((E.pata == k).sum()), replace=False).sum() * w[k] for k in con) for _ in range(400)]); R["placebo"] = dict(patas=len(con), real=round(float(real), 2), otras_fechas=round(float(azar.mean()), 2), p=round(float((1 + (azar >= real).sum()) / 401), 4))
    R["patas"] = {k: {b: dict(dias=len(e := d[(d.pata == k) & d.bloque.isin(q)]), bruto=round(float(e.bruto.mean()), 4), neto=round(float(e.R.mean()), 4), sharpe=round(float(T[b][k].mean() / T[b][k].std() * 12 ** .5), 2), p=round(float(RF.bootstrap_p_mensual(T[b][k].dropna().to_numpy(), seed=20261226)), 4)) for b, q in B.items() if b in ("DESC", "NUEVOS", "REP", "HOLDOUT")} for k in PATAS}
    for n, t in (("correlacion_total", T["TOTAL"]), ("correlacion_nuevos", T["NUEVOS"])): C = t.corr(min_periods=24); R[n] = {k: {j: round(float(v), 2) for j, v in C[k].items()} for k in PATAS}; q = C.loc[SIN_LEER, SIN_LEER].to_numpy(); R[n + "_media"] = round(float(np.nanmean(q[~np.eye(len(q), dtype=bool)])), 3)
    R["lord"] = L.resolver(FAMILIA, DIR.name, [("CANASTA_SIN_LEER", x["p"])]); d[d.bloque.isin(NUEVOS)].round(6).to_csv(DIR / "DIAS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
