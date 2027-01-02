"""Seguir al Nasdaq de 15:02 a 15:55 con VIX alto. Lectura única y conjunta de REP y HOLDOUT. Uso: leer.py ensayo|leer CARPETA_LOCAL (ensayo: sólo DESC; leer: una vez).

Unidad: USD netos de un micro por operación. La regla es la de `cierre_nq_con_tension_20261229/medir.py`, sin cambios. K68: excluye — la sesión de un empalme y la siguiente. Nada desde el 2026-10-01."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "cierre_nq_con_tension_20261229")]
import medir as R  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import regla_fija as RF, senales as S  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402

FAMILIA, CID, NUEVOS = "CIERRE_NQ_CON_TENSION", "CIERRE_NQ_CON_TENSION::rep_holdout_a5_20261229", ("REP", "HOLDOUT")


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def operaciones(bl: tuple[str, ...]) -> pd.DataFrame:
    """Todas las ruedas con dato de VIX en los bloques pedidos: `te` dice si había tensión (opera) o no (comparación)."""
    P = plan(); M = S.cargar_con_pasado("NQ", bl); assert M.ses.max() < 20261001; k = corrimiento(M)[:, None]; u = M.S.atr.to_numpy(float); limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]
    m = SimpleNamespace(sym="NQ", ses=M.ses, u=u, ok=limpia & M.pedidas() & np.isfinite(u), **{n: (getattr(M, n) - k).astype(np.float32) for n in "OHLC"}); x = R.regla(m, P["vix"], P["entrada"]); ad = costos.friccion_rt_usd("MNQ", "adverso") - costos.friccion_rt_usd("MNQ", "base")
    x = x[x.fecha >= P["antes_desde"]].reset_index(drop=True); x = x.assign(adverso=x.neto - ad, bloque=x.fecha.map(a5_bloque)); assert set(x.bloque) <= set(bl); return x


def probar(x: pd.DataFrame, veces: int, g: np.random.Generator) -> tuple[float, float, float, float]:
    """(neto con tensión, diferencia contra sin tensión, p de cada una) remuestreando meses enteros."""
    m, i = np.unique(x.fecha // 100, return_inverse=True); h, n = x.te.to_numpy(float), x.neto.to_numpy(float); A = np.stack([np.bincount(i, w, len(m)) for w in (n * h, h, n * (1 - h), 1 - h)], 1)
    f = lambda s: (s[..., 0] / np.maximum(s[..., 1], 1), s[..., 0] / np.maximum(s[..., 1], 1) - s[..., 2] / np.maximum(s[..., 3], 1)); a, d = f(A.sum(0)); B, D = f(A[g.integers(0, len(A), (veces, len(A)))].sum(1)); p = lambda v: float(((v <= 0).sum() + 1) / (veces + 1)); return float(a), float(d), p(B), p(D)


def dictamen(neto: float, dif: float, p: float, p_dif: float) -> str:
    P = plan()
    if neto <= 0 or dif <= 0: return "EN_CONTRA"
    return "A_FAVOR" if p <= P["p_neto"] and p_dif <= P["p_diferencia"] else "NO_CONCLUYE"


def medir(x: pd.DataFrame) -> dict[str, Any]:
    a, b = x[x.te], x[~x.te]; r = lambda v: round(float(v), 2)
    if len(a) < 10 or len(b) < 10: return dict(ops=len(a), neto=r(a.neto.mean()) if len(a) else None)
    neto, dif, p, q = probar(x, 5000, np.random.default_rng(11)); s = a.neto.sort_values().to_numpy(); c = a.sort_values("fecha").neto.cumsum().to_numpy(); d = dictamen(neto, dif, p, q)
    y = dict(ops=len(a), bruto=r(a.bruto.mean()), neto=r(neto), t=r(R.t(a.neto)), p=round(p, 4), adverso=r(a.adverso.mean()), total=r(a.neto.sum()), sin_5_mejores=r(s[:-5].mean()), gana=round(float((a.neto > 0).mean()), 3), peor_caida=r((np.maximum.accumulate(np.r_[0, c]) - np.r_[0, c]).max()), sin_tension_ops=len(b), sin_tension=r(b.neto.mean()), diferencia=r(dif), p_diferencia=round(q, 4)); y["lectura"] = "NO_CONCLUYE" if d == "A_FAVOR" and y["adverso"] <= 0 else d; return y


def chances(x: pd.DataFrame, n: int) -> dict[str, Any]:
    """Meses de DESC remuestreados al largo de la lectura: cada desenlace si la tensión deja lo medido, la mitad, 30 % o nada (los días sin tensión no cambian)."""
    g = np.random.default_rng(5); T: dict[str, Any] = {}; me = x.te.to_numpy(); L = [v for _, v in x.groupby(x.fecha // 100)]
    for nom, e in (("medida", 1.), ("mitad", .5), ("30 %", .3), ("nada", 0.)):
        quita = (1 - e) * x.neto[me].mean(); V = [v.assign(neto=v.neto - quita * v.te) for v in L]; r = []
        for _ in range(600): z = pd.concat([v.assign(fecha=100 * j + 1) for j, v in enumerate([V[i] for i in g.integers(0, len(V), n)])]); r.append(dictamen(*probar(z, 300, g)))
        T[nom] = {k: round(r.count(k) / len(r), 2) for k in ("A_FAVOR", "NO_CONCLUYE", "EN_CONTRA")}
    return T


def main(modo: str, local: Path) -> None:
    P = plan()
    if modo == "ensayo":
        x = operaciones(("DESC",)); x.to_pickle(local / "CIERRE_DESC.pkl"); z = x[x.fecha >= P["desde"]]; print(json.dumps(medir(z), indent=1), z.neto[z.te].std(), z.fecha.floordiv(100).nunique()); print(chances(z, P["meses"])); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["antes_desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2012, 2027) for m in range(1, 13) if a * 100 + m <= 202609], FAMILIA)
    x = operaciones(("DESC", *NUEVOS)); x.to_pickle(local / "CIERRE_LECTURA.pkl"); d = medir(x[(x.bloque == "DESC") & (x.fecha >= P["desde"])]); assert d["ops"] == P["desc"]["ops"] and abs(d["neto"] - P["desc"]["neto"]) < .02, d
    n = x[x.bloque.isin(NUEVOS)]; v = n[n.fecha >= P["desde"]]; RES: dict[str, Any] = dict(DESC=d, NUEVOS=medir(v), REP=medir(v[v.bloque == "REP"]), HOLDOUT=medir(v[v.bloque == "HOLDOUT"]), de_2020_a_2022=medir(v[v.y <= 2022]), desde_2023=medir(v[v.y >= 2023]), antes_2020=medir(n[n.fecha < P["desde"]]), compras=medir(v[(v.lado > 0)]), ventas=medir(v[(v.lado < 0)]))
    RES["por_anio"] = {str(a): dict(ops=len(z), neto=round(float(z.neto.mean()), 2) if len(z) else None) for a, z in v[v.te].groupby("y")}; q = RES["NUEVOS"]; RES["lord"] = L.resolver(FAMILIA, DIR.name, [("NETO_Y_DIFERENCIA", max(q["p"], q["p_diferencia"]))])
    (DIR / "RESULTADO.json").write_text(json.dumps(RES, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(RES, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 2 else "", Path(sys.argv[-1]))
