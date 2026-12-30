"""Oro de las 03:01, versión LAS TRES JUNTAS. Lectura única y conjunta de REP y HOLDOUT. Uso: leer.py ensayo|leer CARPETA_LOCAL (ensayo: sólo DESC; leer: una vez).

Unidad: rangos medios diarios netos por operación, con el tamaño según la fuerza del aviso. La regla es la de `oro_0301_aprende_20261230/estable.py`, sin cambios. El modelo aprende sólo de días DESC de años anteriores, y qué es mucho o poco se mide contra los días DESC previos: así DESC sale idéntico y ningún resultado de REP ni HOLDOUT enseña nada. K68: ajusta — matrices de base.py, sin escalones de contrato. Nada desde el 2026-10-01."""
from __future__ import annotations

import hashlib
import json
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT))
_s = spec_from_file_location("estable", DIR.parent / "oro_0301_aprende_20261230" / "estable.py"); E = module_from_spec(_s); sys.modules["estable"] = E; _s.loader.exec_module(E)
from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import barrido as R, contexto_minuto as CM, regla_fija as RF, senales as S  # noqa: E402

Z = E.Z; FAMILIA, CID, NUEVOS = "ORO_REFUGIO_0301", "ORO_REFUGIO_0301::las_tres_juntas_rep_holdout_a5_20261230", ("REP", "HOLDOUT"); HORAS = ("00:31", "01:31", "02:01", "02:31", "03:01")


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def previos(x: Any, d: np.ndarray, f: Any) -> np.ndarray:
    """Estadístico móvil `f` calculado sólo con los días DESC (`d`) anteriores a cada día."""
    v = f(pd.Series(np.asarray(x, float)[d])).to_numpy(float); i = np.cumsum(d) - d; return np.where(i > 0, v[np.maximum(i, 1) - 1], np.nan)


def factores(X: dict[str, Any], G: Any, limpia: np.ndarray, h: str) -> tuple[np.ndarray, np.ndarray, np.ndarray, pd.DataFrame]:
    """(sesiones, es DESC, resultado sólo de DESC, factores) de todas las ruedas limpias desde 2009, a la hora `h`."""
    a, b = Z.m(h), Z.m("15:55"); y = (G.p(b) - G.p(a)) / G.u; k = np.flatnonzero(limpia & np.isfinite(y) & (G.ses >= 20090101)); d = np.array([a5_bloque(s) == "DESC" for s in G.ses[k]]); y = np.where(d, y[k], np.nan); vieja = R.causal
    def causal(x: Any, n: int = 250, signo: bool = False) -> np.ndarray:
        g = lambda q: q.rolling(n, min_periods=n // 3); m = 0. if signo else previos(x, d, lambda q: g(q).mean()); s = previos(x, d, lambda q: g(q).std()); z = (np.asarray(x, float) - m) / np.where(s == 0, np.nan, s); return np.nan_to_num(np.clip(z, -3, 3), posinf=0., neginf=0.)
    try: R.causal = causal; s, e = CM.contexto(X, pd.DataFrame(dict(mercado="GC", ses=G.ses[k], minuto=a, lado=1.)), 250)
    finally: R.causal = vieja
    c = pd.DataFrame({f"motivo {q}": Z.D.previo(G, z)[k] for q, z in Z.D.motivos(X, G.ses)[1].items()}); return G.ses[k], d, y, pd.concat([s, e, c], axis=1)


def pronostico(W: pd.DataFrame, y: np.ndarray, d: np.ndarray, an: np.ndarray) -> np.ndarray:
    """Cada año, regresión con freno sobre los días DESC de los años anteriores (la cuenta de `barrido.adelante`, juntos)."""
    x = W.to_numpy(np.float32); p = np.full(len(x), np.nan)
    for a in np.unique(an):
        e = d & (an < a); q = an == a
        if e.sum() < 800: continue
        w = (x[e]).astype(float); v = y[e] - y[e].mean(); n = x.shape[1]; l = 10. * n; p[q] = x[q].astype(float) @ (w.T @ np.linalg.solve(w @ w.T + l * np.eye(len(w)), v) if len(w) < n else np.linalg.solve(w.T @ w + l * np.eye(n), w.T @ v))
    return p


def avisos(X: dict[str, Any], G: Any, limpia: np.ndarray, local: Path | None = None) -> pd.DataFrame:
    """Una fila por rueda limpia: lado (0 no opera) y tamaño."""
    P = {}
    for h in HORAS:
        ses, d, y, W = factores(X, G, limpia, h); p = pronostico(W, y, d, ses // 10000); P[h] = pd.Series(p / previos(p, d, lambda q: (q ** 2).expanding(60).mean()) ** .5, ses)
        if local is not None: np.savez(local / f"factores_{h[:2]}{h[3:]}.npz", ses=ses, d=d, y=y, W=W.to_numpy(np.float32), p=p)
    acu = pd.concat([P[h] for h in HORAS], axis=1).reindex(ses).mean(axis=1, skipna=False).to_numpy(); med = previos(np.abs(acu), d, lambda q: q.rolling(250, min_periods=60).quantile(.5))
    return pd.DataFrame(dict(fecha=ses, desc=d, fuerza=acu, lado=np.where(np.abs(acu) >= med, np.sign(acu), 0.), w=np.nan_to_num(np.clip(np.abs(acu) / med, .5, 2.), nan=1.)))


def operaciones(bl: tuple[str, ...], local: Path) -> pd.DataFrame:
    """Operaciones de los bloques pedidos; `al_reves` es lo que daba el otro lado ese mismo día, para el placebo."""
    if not (local / "GC_s.npz").exists(): [Z.B._armar((s, local)) for s in Z.B.TODOS if s != "EMD"]
    X = {s: Z.B.Mkt(s, local) for s in Z.B.TODOS if s != "EMD"}; G = X["GC"]; assert G.ses.max() < 20261001; M = S.cargar_con_pasado("GC", bl); assert (M.ses == G.ses).all(); limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]] & np.isfinite(G.u); viejo = G.ok
    A = avisos(X, G, limpia, local); G.ok = limpia & M.pedidas(); assert set(bl) != {"DESC"} or (G.ok == viejo).all(); k = np.searchsorted(G.ses, A.fecha); x = Z.opera(G, k, A.lado.to_numpy(), "03:01", "15:55", .75); r = Z.opera(G, k, -A.lado.to_numpy(), "03:01", "15:55", .75).set_index("fecha").bruto
    x = x.merge(A[["fecha", "w", "fuerza"]], on="fecha"); x["al_reves"] = r.reindex(x.fecha).to_numpy(); x["adverso"] = x.neto - (costos.friccion_rt_puntos("MGC", "adverso") - costos.friccion_rt_puntos("MGC", "base")) / x.u; x["usd"] = x.neto * x.u * 10; x["bloque"] = x.fecha.map(a5_bloque); x["y"] = x.fecha // 10000; assert set(x.bloque) <= set(bl); return x


def probar(x: pd.DataFrame, veces: int, g: np.random.Generator) -> tuple[float, float]:
    """(neto por unidad de tamaño, p) remuestreando meses enteros."""
    m, i = np.unique(x.fecha // 100, return_inverse=True); A = np.stack([np.bincount(i, v, len(m)) for v in (x.neto * x.w, x.w)], 1); s = A.sum(0); B = A[g.integers(0, len(A), (veces, len(A)))].sum(1); return float(s[0] / s[1]), float((1 + (B[:, 0] <= 0).sum()) / (veces + 1))


def placebo(x: pd.DataFrame, veces: int, g: np.random.Generator) -> tuple[float, float]:
    """(exceso del bruto, p) contra los mismos días y tamaños con los lados barajados dentro de cada año: misma proporción de compras y ventas."""
    l, w = x.lado.to_numpy(), x.w.to_numpy(); sube, baja = np.where(l > 0, x.bruto, x.al_reves), np.where(l > 0, x.al_reves, x.bruto); y = x.y.to_numpy(); o = np.argsort(y, kind="stable"); val = lambda q: float((np.where(q > 0, sube, baja)[o] * w[o]).sum() / w.sum()); real = float((x.bruto * w).sum() / w.sum()); N = np.empty(veces)
    for i in range(veces): q = np.empty(len(l)); q[o] = l[np.lexsort((g.random(len(l)), y))]; N[i] = val(q)
    return real - float(N.mean()), float((1 + (N >= real).sum()) / (veces + 1))


def dictamen(neto: float, exceso: float, p: float, p_placebo: float, adverso: float) -> str:
    P = plan()
    if neto <= 0 or exceso <= 0: return "EN_CONTRA"
    return "A_FAVOR" if p <= P["p_neto"] and p_placebo <= P["p_placebo"] and adverso > 0 else "NO_CONCLUYE"


def medir(x: pd.DataFrame) -> dict[str, Any]:
    r = lambda v, n=4: round(float(v), n)
    if len(x) < 10: return dict(ops=len(x), neto=r((x.neto * x.w).sum() / x.w.sum()) if len(x) else None)
    x = x.sort_values("fecha"); neto, p = probar(x, 5000, np.random.default_rng(11)); ex, q = placebo(x, 2000, np.random.default_rng(12)); g = x.neto * x.w / x.w.mean(); c = np.r_[0, g.cumsum()]; ad = (x.adverso * x.w).sum() / x.w.sum(); m = g.groupby(x.fecha // 100).sum()
    return dict(ops=len(x), meses=len(m), bruto=r((x.bruto * x.w).sum() / x.w.sum()), neto=r(neto), t=r(Z.K.t(g), 2), p=r(p), adverso=r(ad), sobre_placebo=r(ex), p_placebo=r(q), usd_por_micro=r((x.usd * x.w).sum() / x.w.sum(), 1), por_riesgo=r(neto / .75), sin_10_mejores=r(np.sort(g)[:-10].mean()), gana=r((x.neto > 0).mean(), 3), peor_caida=r((c - np.maximum.accumulate(c)).min(), 2), meses_a_favor=r((m > 0).mean(), 3), lectura=dictamen(neto, ex, p, q, ad))


def chances(x: pd.DataFrame, n: int) -> dict[str, Any]:
    """Operaciones de DESC remuestreadas al largo de la lectura: cada desenlace si deja lo medido, la mitad, 30 % o nada. A cada lado se le quita lo mismo."""
    g = np.random.default_rng(5); T: dict[str, Any] = {}; med = (x.neto * x.w).sum() / x.w.sum()
    for nom, e in (("medida", 1.), ("mitad", .5), ("30 %", .3), ("nada", 0.)):
        r = []; q = (1 - e) * med
        for _ in range(400): z = x.iloc[g.integers(0, len(x), n)].reset_index(drop=True); z = z.assign(fecha=np.repeat(np.arange(n // 11 + 1), 11)[:n] * 100 + 1, y=np.arange(n) * 7 // n, neto=z.neto - q, bruto=z.bruto - q, al_reves=z.al_reves + q, adverso=z.adverso - q); a, p = probar(z, 300, g); b, pp = placebo(z, 200, g); r.append(dictamen(a, b, p, pp, (z.adverso * z.w).sum()))
        T[nom] = {k: round(r.count(k) / len(r), 2) for k in ("A_FAVOR", "NO_CONCLUYE", "EN_CONTRA")}
    return T


def main(modo: str, local: Path) -> None:
    P = plan(); local.mkdir(exist_ok=True)
    if modo == "ensayo": x = operaciones(("DESC",), local); x.to_pickle(local / "ORO_DESC.pkl"); z = x[x.fecha >= P["desde"]]; print(json.dumps(medir(z)), "desvío", round(float((z.neto * z.w / z.w.mean()).std()), 3), "por mes", round(len(z) / z.fecha.floordiv(100).nunique(), 1)); print(chances(z, P["n"])); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["antes_desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2012, 2027) for m in range(1, 13) if a * 100 + m <= 202609], FAMILIA)
    x = operaciones(("DESC", *NUEVOS), local); x.to_pickle(local / "ORO_LECTURA.pkl"); d = medir(x[(x.bloque == "DESC") & (x.fecha >= P["desde"])]); assert d["ops"] == P["desc"]["ops"] and abs(d["neto"] - P["desc"]["neto"]) < 1e-3, d
    n = x[x.bloque.isin(NUEVOS)]; v = n[n.fecha >= P["desde"]]; RES: dict[str, Any] = dict(DESC=d, NUEVOS=medir(v), REP=medir(v[v.bloque == "REP"]), HOLDOUT=medir(v[v.bloque == "HOLDOUT"]), de_2020_a_2022=medir(v[v.y <= 2022]), desde_2023=medir(v[v.y >= 2023]), antes_2020=medir(n[n.fecha < P["desde"]]), compras=medir(v[v.lado > 0]), ventas=medir(v[v.lado < 0]))
    RES["por_anio"] = {str(a): dict(ops=len(z), neto=round(float((z.neto * z.w).sum() / z.w.sum()), 4)) for a, z in v.groupby("y")}; q = RES["NUEVOS"]; RES["lord"] = L.resolver(FAMILIA, DIR.name, [("NETO_Y_PLACEBO", max(q["p"], q["p_placebo"]))])
    (DIR / "RESULTADO.json").write_text(json.dumps(RES, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(RES, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 2 else "", Path(sys.argv[-1]))
