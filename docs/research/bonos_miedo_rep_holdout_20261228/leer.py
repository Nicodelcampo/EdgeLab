"""Con miedo, los bonos mandan sobre el índice: lectura única y conjunta de REP y HOLDOUT. Uso: leer.py ensayo (sólo DESC) | leer.py leer (una vez).

La unidad es la operación en rangos medios (ATR; con stop de 1 ATR, 1 ATR = 1 R) y el error se agrupa por día y por mes. K68: ajusta — precios sin el salto de contrato; la sesión del empalme y la siguiente no se operan (`base.operar`).
Ayer, VIX y rango medio salen de sesiones anteriores de cualquier bloque como dato pasado. Nada desde el 2026-10-01. Es la regla de `bonos_miedo.py`, opción por defecto, con costo adverso agregado."""
from __future__ import annotations

import hashlib
import json
import shutil
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR.parent / "momentum_con_motivo_20261226")]
import base as B  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import fichas as F, regla_fija as RF, senales as Q  # noqa: E402
from edgelab.sdk.filtros import corrimiento  # noqa: E402

FAMILIA, CID, NUEVOS, INDICES, BONO = "BONOS_MANDAN_CON_MIEDO", "BONOS_MANDAN_CON_MIEDO::rep_holdout_a5_20261228", ("REP", "HOLDOUT"), ("ES", "NQ", "YM", "RTY"), "ZN"


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def armar(a: tuple[str, Path, tuple[str, ...]]) -> None:
    """Las matrices de `base._armar`, pero operables en los bloques pedidos."""
    s, d, bl = a; M = Q.cargar_con_pasado(s, bl); assert M.ses.max() < 20261001; k = corrimiento(M)[:, None]; limpia = M.contigua & ~M.empalme & ~np.r_[False, M.empalme[:-1]]; u = M.S.atr.to_numpy(float)
    for n in "OHLC": np.save(d / f"{s}_{n}.npy", (getattr(M, n) - k).astype(np.float32))
    np.save(d / f"{s}_V.npy", np.zeros((1, 1), np.float32)); np.save(d / f"{s}_F.npy", pd.DataFrame(M.C - k).ffill(axis=1).to_numpy().astype(np.float32)); np.savez(d / f"{s}_s.npz", ses=M.ses, u=u, ok=limpia & M.pedidas() & np.isfinite(u), cont=M.contigua)


def vix(M: Any) -> np.ndarray:
    """Puesto del cierre de VIX de la víspera entre sus 250 últimos."""
    v = Q._cboe().vix_close.dropna(); r = v.rolling(250, min_periods=120).rank(pct=True); f = v.index.strftime("%Y%m%d").astype(int).to_numpy(); j = np.searchsorted(f, M.ses, side="left") - 1; return np.where(j >= 0, r.to_numpy()[np.maximum(j, 0)], np.nan)


def signo(x: np.ndarray, piso: float) -> np.ndarray: x = np.nan_to_num(x); return np.where(np.abs(x) > piso, np.sign(x), 0)


def cargar(bl: tuple[str, ...]) -> pd.DataFrame:
    """Todas las operaciones contra los bonos (10:01 a 15:55, stop 1 ATR). `regla`: con miedo y ayer para el mismo lado que los bonos."""
    d = Path(tempfile.mkdtemp(dir="/dev/shm")); L = []
    try:
        with Pool(3) as p: p.map(armar, [(s, d, bl) for s in (*INDICES, BONO)], chunksize=1)
        N = B.Mkt(BONO, d); zn = pd.Series((N.p(600) - N.ayer(N.p(960))) / N.u, N.ses)
        for s in INDICES:
            M = B.Mkt(s, d); c = M.p(960); b = signo(zn.reindex(M.ses).to_numpy(float), .2); a = signo(M.ayer((c - M.ayer(c)) / M.u), .25); i = np.flatnonzero(b != 0); T = B.operar(M, i, 601, 955, -b[i], 1.0); v = pd.DataFrame(dict(miedo=vix(M) > 2 / 3, juntos=a * b > 0), M.ses).reindex(T.fecha).reset_index(drop=True); T = T.reset_index(drop=True).join(v); k = Q.MICRO.get(s, s)
            T["adverso"] = np.broadcast_to(np.asarray(F.costo_puntos(k, "adverso", T.ent.to_numpy(), T.sal.to_numpy()), float), len(T)) / T.u; L.append(T)
    finally: shutil.rmtree(d)
    T = pd.concat(L, ignore_index=True); T["bloque"] = T.fecha.map(a5_bloque); assert set(T.bloque) <= set(bl) and not T.est.any(); T["neto"], T["neto_adverso"], T["regla"] = T.bruto - T.costo, T.bruto - T.adverso, T.miedo & T.juntos; return T


def medir(T: pd.DataFrame, veces: int = 5000) -> dict[str, Any]:
    """Neto por operación; p con meses enteros remuestreados. `otros`: con miedo, contra los bonos, cuando ayer no fue para el mismo lado."""
    r = lambda v: round(float(v), 4); a, b = T[T.regla], T[T.miedo & ~T.juntos]; ms = np.unique(np.r_[a.fecha, b.fecha] // 100); S = lambda t: np.stack([np.bincount(np.searchsorted(ms, t.fecha // 100), t.neto, len(ms)), np.bincount(np.searchsorted(ms, t.fecha // 100), minlength=len(ms))], 1)
    X = np.c_[S(a), S(b)][np.random.default_rng(11).integers(0, len(ms), (veces, len(ms)))].sum(1); m1, m2 = X[:, 0] / np.maximum(X[:, 1], 1), X[:, 2] / np.maximum(X[:, 3], 1); q = a.groupby("fecha").neto.sum().sort_index(); cu = np.r_[0, q.cumsum()]
    return dict(ops=len(a), dias=len(q), bruto=r(a.bruto.mean()), costo=r(a.costo.mean()), neto=r(a.neto.mean()), adverso=r(a.neto_adverso.mean()), t=r(B.t_dia(a.neto, a.fecha)), p=r(((m1 <= 0).sum() + 1) / (veces + 1)), neto_90=[r(v) for v in np.percentile(m1, [5, 95])], sin_5_mejores=r(q.sort_values()[:-5].sum() / len(a)), total=r(q.sum()), caida=r((np.maximum.accumulate(cu) - cu).max()), dias_ganadores=r((q > 0).mean()),
                compra=r(a.neto[a.lado > 0].mean()), vende=r(a.neto[a.lado < 0].mean()), otros_ops=len(b), otros=r(b.neto.mean()), diferencia=r(a.neto.mean() - b.neto.mean()), p_diferencia=r(((m1 - m2 <= 0).sum() + 1) / (veces + 1)), sin_miedo=r(T.neto[~T.miedo & T.juntos].mean()))


def lectura(x: dict[str, Any]) -> str:
    if x["neto"] <= 0: return "EN_CONTRA"
    return "A_FAVOR" if x["p"] <= .05 and x["t"] >= 1.645 and x["adverso"] > 0 and x["diferencia"] > 0 else "NO_CONCLUYE"


def reproduce(T: pd.DataFrame) -> dict[str, Any]:
    x = medir(T[T.bloque == "DESC"]); P = plan()["desc"]; assert x["ops"] == P["ops"] and x["dias"] == P["dias"] and abs(x["neto"] - P["neto"]) < .0005, x; return x


def main(modo: str) -> None:
    if modo == "ensayo": T = cargar(("DESC",)); x = medir(T); q = T[T.regla].groupby("fecha").neto.sum(); print(json.dumps(x), lectura(x), "desvío por día", round(float(q.std()), 4)); T[T.regla].to_pickle(sys.argv[2]) if len(sys.argv) > 2 else None; return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = plan(); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2006, 2027) for m in range(1, 13) if a * 100 + m <= 202609], FAMILIA)
    T = cargar(("DESC", *NUEVOS)); f = lambda b: medir(T[T.bloque.isin(b)]); R: dict[str, Any] = dict(DESC=reproduce(T), NUEVOS=f(NUEVOS), REP=f(("REP",)), HOLDOUT=f(("HOLDOUT",)), TODO=f(("DESC", *NUEVOS))); R["NUEVOS"]["lectura"] = lectura(R["NUEVOS"]); n = T[T.bloque.isin(NUEVOS) & T.regla]; g = lambda v: dict(ops=len(v), neto=round(float(v.neto.mean()), 4), total=round(float(v.neto.sum()), 2))
    R["por_indice"] = {s: g(v) for s, v in n.groupby("sym")}; R["por_tramo"] = {k: g(v) for k, v in (("hasta_2019", n[n.fecha < 20200101]), ("desde_2020", n[n.fecha >= 20200101]))}; R["por_anio"] = {str(a): g(v) for a, v in n.groupby(n.fecha // 10000)}; R["lord"] = L.resolver(FAMILIA, DIR.name, [("NETO_POR_OPERACION", R["NUEVOS"]["p"])])
    T[T.regla].drop(columns=["clase", "est", "regla", "miedo", "juntos"]).round(5).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}); (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
