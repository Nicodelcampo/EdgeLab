"""Canasta T+R+Z (un micro de NQ cada una) en REP y HOLDOUT desde 2020: lectura única y conjunta. Uso: leer.py ensayo CARPETA_LOCAL (sólo DESC, con chances) | leer.py leer CARPETA_LOCAL (una vez).

Unidad: dólares por día de un micro por regla, al precio de hoy y netos. K68: excluye — la sesión de un empalme y la siguiente. Las operaciones de los módulos quedan sólo en la carpeta local: son de un producto con licencia. Nada desde el 2026-10-01."""
from __future__ import annotations

import hashlib
import json
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT), str(DIR), str(DIR.parent / "mejorar_todas_20261227"), str(DIR.parent / "combinaciones_intradia_20261227")]
import operaciones as OP  # noqa: E402
from patas_trz import DESDE, PATAS, caminos, de_fichas, de_modulos, junta  # noqa: E402
from medir import NUEVAS, causas, nuevas  # noqa: E402
from puntaje import INDICES, SEG, condiciones, panel, reloj  # noqa: E402

from edgelab import costos  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import en_cuenta as E, regla_fija as RF, senales as S  # noqa: E402

FAMILIA, CID, NUEVOS = "CANASTA_TRZ", "CANASTA_TRZ::rep_holdout_a5_20261228", ("REP", "HOLDOUT")
TRZ = ("T", "R", "Z"); OCHO = PATAS


def plan() -> dict[str, Any]: return json.loads((DIR / "PLAN.json").read_text(encoding="utf-8"))


def _motor(que: str) -> dict[str, pd.DataFrame]:
    """Corre un motor sobre toda la serie anterior al sellado. La limpieza va después, en `operaciones`: acá no se mira nada."""
    OP.limpiar = lambda o, sym: o; d = plan()["motor_desde"]
    return {"SOM": OP.som(d)} if que == "SOM" else {"FRANKLIN": OP.franklin("NQ", d)} if que == "FRANKLIN" else dict(OP.modulos([que], d))


def operaciones(M: S.Mercado) -> dict[str, pd.DataFrame]:
    """Las de los bloques pedidos en `M`; las demás se descartan sin mirarlas."""
    e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; bien = set(M.ses[M.pedidas() & ~e].tolist()); ses = lambda t: (t + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int); D = _motor("FRANKLIN")
    with ProcessPoolExecutor(2, max_tasks_per_child=1) as ex:
        for x in ex.map(_motor, ("T", "SOM", "V", "R", "Z")): D |= x
    for k, o in D.items(): o["fecha"], o["sale"] = ses(o.t_in), ses(o.t_out); D[k] = o[o.fecha.isin(bien) & o.sale.isin(bien)].reset_index(drop=True)
    return D


def cargar(bl: tuple[str, ...]) -> tuple[dict[str, Any], np.ndarray, np.ndarray, dict[str, pd.DataFrame]]:
    with ThreadPoolExecutor(2) as ex: MM = dict(zip(INDICES, ex.map(lambda s: S.cargar_con_pasado(s, bl), INDICES)))
    M = MM["NQ"]; assert M.ses.max() < 20261001; D = operaciones(M); P = {s: panel(m) for s, m in MM.items()}; x = causas(condiciones(reloj(D["T"], M), "NQ", MM, P), M, P["NQ"], nuevas(M, P["NQ"])); L = SEG + NUEVAS; z = x[L]; pt = z.mean(axis=1).where(z.notna().sum(axis=1) >= len(L) - 3) * len(L)
    e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; f = M.ses[M.pedidas() & ~e & (M.ses >= DESDE)]; b = np.array([a5_bloque(int(d)) for d in f]); assert set(b) <= set(bl); return caminos(M, {**de_modulos(D, set(x.fecha[pt >= plan()["corte"]])), **de_fichas(M)}, f), f, b, D


def _p(p: np.ndarray, f: np.ndarray, g: np.random.Generator, veces: int) -> float:
    m = np.unique(f // 100, return_inverse=True)[1]; A = np.stack([np.bincount(m, p), np.bincount(m)], 1); B = A[g.integers(0, len(A), (veces, len(A)))].sum(1); return float(((B[:, 0] <= 0).sum() + 1) / (veces + 1))


def _sharpe(p: np.ndarray) -> float: return float(p.mean() / p.std() * 252 ** .5) if p.std() > 0 else 0.0


def medir(G: dict[str, Any], f: np.ndarray, k: np.ndarray) -> dict[str, Any]:
    """`k`: qué días entran. La cuenta va con la mitad de la ventaja de esos mismos días."""
    i = np.flatnonzero(k); r = lambda v, n=3: round(float(v), n); adv = costos.friccion_rt_usd("MNQ", "adverso") / costos.friccion_rt_usd("MNQ", "base") - 1; R: dict[str, Any] = {}
    for n, ks in (("TRZ", TRZ), ("TRZ_CAUSAS", (*TRZ, "TX")), ("OCHO", OCHO), ("T_CAUSAS", ("T", "TX")), *((q, (q,)) for q in PATAS)):
        p, _ = junta(G, ks, 1.0, i); c = E.cuenta(*junta(G, ks, .5, i)); d = E.cuenta(*junta(G, ks, 1.0, i)); s = np.r_[0, p.cumsum()]; t = pd.Series(p).groupby((f[i] // 10000) * 4 + (f[i] // 100 % 100 - 1) // 3).sum()
        R[n] = dict(dias=int((p != 0).sum()), usd_dia=r(p.mean(), 2), usd_mes=r(p.mean() * 21, 0), t=r(p.mean() / p.std() * len(p) ** .5, 2), sharpe=r(_sharpe(p), 2), p=r(_p(p, f[i], np.random.default_rng(11), 5000), 4), adverso_mes=r((p.mean() - adv * sum(G[q]["costo"][i].mean() for q in ks)) * 21, 0), caida=r((np.maximum.accumulate(s) - s).max(), 0), peor_dia=r(p.min(), 0), trimestres_ganados=r((t > 0).mean(), 2), sin_5_mejores_mes=r(np.sort(p)[:-5].mean() * 21, 0), cuenta_mitad=r(c["neto"], 0), pierde_mitad=r(c["pierde"], 3), cuenta_entera=r(d["neto"], 0), pierde_entera=r(d["pierde"], 3))
    a, b = R["TRZ"], R["TRZ_CAUSAS"]; R["lectura"] = "EN_CONTRA" if a["usd_dia"] <= 0 else "A_FAVOR" if a["p"] <= .05 and a["adverso_mes"] > 0 and a["sharpe"] > R["T"]["sharpe"] else "NO_CONCLUYE"
    R["t_en_la_canasta"] = "CON_CAUSAS" if b["sharpe"] > a["sharpe"] and b["cuenta_mitad"] > a["cuenta_mitad"] and b["pierde_mitad"] <= a["pierde_mitad"] + .05 else "ORIGINAL"; return R


def chances(G: dict[str, Any], f: np.ndarray, meses: int) -> dict[str, Any]:
    p, _ = junta(G, TRZ, 1.0); t, _ = junta(G, ("T",), 1.0); u, m = np.unique(f // 100, return_inverse=True); g = np.random.default_rng(5); Y = {}; dias = [np.flatnonzero(m == j) for j in range(len(u))]
    for n, e in (("medido", 1.0), ("mitad", .5), ("nada", 0.0)):
        v = []
        for _ in range(600): h = [dias[j] for j in g.integers(0, len(u), meses)]; i = np.concatenate(h); w = np.repeat(np.arange(meses), [len(x) for x in h]) + 1; q = p[i] - (1 - e) * p.mean(); a = t[i] - (1 - e) * t.mean(); v.append("EN_CONTRA" if q.mean() <= 0 else "A_FAVOR" if _p(q, w * 100, g, 300) <= .05 and _sharpe(q) > _sharpe(a) else "NO_CONCLUYE")
        Y[n] = {k: round(v.count(k) / len(v), 2) for k in ("A_FAVOR", "NO_CONCLUYE", "EN_CONTRA")}
    return Y


def main(modo: str, local: Path) -> None:
    if modo == "ensayo":
        G, f, b, D = cargar(("DESC",)); R = medir(G, f, b == "DESC"); print(json.dumps(R, indent=0)); v = {k: pd.read_pickle(local / f"{k}_NQ.pkl") for k in D}; print("igual a la exploración:", {k: len(v[k]) == len(o) and bool(np.allclose(v[k].bruto, o.bruto)) for k, o in D.items()}); n = plan()["meses"]; p, _ = junta(G, TRZ, 1.0); print("media y desvío por día", p.mean(), p.std(), "meses DESC", len(np.unique(f // 100))); print(json.dumps(chances(G, f, n))); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = plan(); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, DESDE, P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([a * 10000 + m * 100 + 15 for a in range(2020, 2027) for m in range(1, 13) if a * 100 + m <= 202609], FAMILIA)
    G, f, b, D = cargar(("DESC", *NUEVOS)); d = medir(G, f, b == "DESC"); assert all(abs(d[k]["usd_dia"] - v) < .02 for k, v in P["desc"].items()), {k: d[k]["usd_dia"] for k in P["desc"]}
    n = np.isin(b, NUEVOS); R: dict[str, Any] = dict(DESC=d, NUEVOS=medir(G, f, n), REP=medir(G, f, b == "REP"), HOLDOUT=medir(G, f, b == "HOLDOUT")); y = f // 10000; R["por_anio"] = {str(a): {k: round(float(junta(G, ks, 1.0, np.flatnonzero(n & (y == a)))[0].sum())) for k, ks in (("TRZ", TRZ), ("TRZ_CAUSAS", (*TRZ, "TX")), ("OCHO", OCHO))} for a in np.unique(y[n])}
    R["lord"] = L.resolver(FAMILIA, DIR.name, [("NETO_POR_DIA", R["NUEVOS"]["TRZ"]["p"])]); pd.to_pickle((G, f, b, D), local / "CANASTA_LECTURA.pkl")
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 2 else "", Path(sys.argv[-1]))
