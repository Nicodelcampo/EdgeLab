"""Avisos nocturnos en índices: lectura única y conjunta de REP y HOLDOUT. ¿Rinde más el contrato en noches con dos avisos o más que con uno? Uso: leer.py ensayo (sólo DESC) | leer.py leer (una vez).

Ocho reglas congeladas en FICHAS.json, cada una con su entrada, salida y stop. La unidad es la noche: neto promedio por contrato. Decide ES. K68: excluye — la sesión con cambio de
contrato y la siguiente a un hueco no operan (`fichas.operar`). Rangos y percentiles usan sesiones anteriores de cualquier bloque como dato pasado. Nada desde el 2026-10-01."""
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
from edgelab.sdk import fichas as F, regla_fija as RF, senales as S  # noqa: E402

FAMILIA, CID, NUEVOS = "AVISOS_NOCTURNOS_INDICES", "AVISOS_NOCTURNOS_INDICES::rep_holdout_a5_20261227", ("REP", "HOLDOUT"); CHICO = {"ES": "MES", "NQ": "MNQ", "YM": "MYM", "RTY": "M2K"}


def sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def mercado(x: tuple[str, tuple[str, ...]]) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Operaciones de las ocho reglas, y todas las sesiones compradas de 18:30 a 15:55 (descriptivo). En ATR netos; el costo de hoy, en proporción al precio."""
    s, bl = x; P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); fi = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8")); M = S.cargar_con_pasado(s, bl); assert M.ses.max() < 20261001
    at = np.asarray(S.ancho_sesion(M), float); u = pd.Series(at, index=M.ses); ch, hoy = CHICO[s], P["precio_hoy"][s]; pv = costos.tick_value_usd(ch) / costos.tick_size(ch); c, ca = (costos.friccion_rt_usd(ch, k) / pv / hoy for k in ("base", "adverso")); L = []
    for k, f in fi.items():
        o = F.operar(M, f, detalle=True); o = o[(o.clase == "EVENTO") & (o.fecha >= P["desde"])]; b, a = o.lado * (o.p_sal - o.p_ent), o.fecha.map(u).to_numpy(); L.append(pd.DataFrame(dict(mercado=s, regla=k, fecha=o.fecha.astype(int), bruto=b / a, neto=(b - c * o.p_ent) / a, adverso=(b - ca * o.p_ent) / a, m_ent=o.m_ent, m_sal=o.m_sal)))
    T = pd.concat(L, ignore_index=True); T["avisos"] = T.groupby("fecha").regla.transform("nunique"); T["bloque"] = T.fecha.map(a5_bloque); a, z = M.primera(M.O, -330, 9), M.primera(M.O, 955, 9); ok = M.pedidas() & ~M.empalme & M.contigua & np.isfinite(at + a + z) & (M.ses >= P["desde"])
    V = pd.DataFrame(dict(mercado=s, fecha=M.ses, neto=(z - a - c * a) / at))[ok]; V["avisos"] = V.fecha.map(T.groupby("fecha").avisos.first()).fillna(0).astype(int); V["bloque"] = V.fecha.map(a5_bloque); assert set(T.bloque) | set(V.bloque) <= set(bl); return T, V


def noches(T: pd.DataFrame) -> pd.DataFrame: return T.groupby("fecha", as_index=False).agg(neto=("neto", "mean"), adverso=("adverso", "mean"), avisos=("avisos", "first"), ops=("regla", "size"))


def comparar(N: pd.DataFrame, semilla: int = 11, veces: int = 5000) -> dict[str, Any]:
    """Diferencia por noche entre dos o más y uno. p e intervalos con meses enteros remuestreados; segundo p mezclando las etiquetas."""
    d = N.avisos.to_numpy() >= 2; x = N.neto.to_numpy(); ms, i = np.unique(N.fecha.to_numpy() // 100, return_inverse=True); A = np.stack([np.bincount(i, w, len(ms)) for w in (d * x, d * 1.0, ~d * x, ~d * 1.0)], 1); g = np.random.default_rng(semilla)
    B = A[g.integers(0, len(ms), (veces, len(ms)))].sum(1); m2, m1 = B[:, 0] / np.maximum(B[:, 1], 1), B[:, 2] / np.maximum(B[:, 3], 1); real = x[d].mean() - x[~d].mean(); q = np.array([(lambda e: x[e].mean() - x[~e].mean())(g.permutation(d)) for _ in range(veces)]); r = lambda v: round(float(v), 4)
    return dict(noches_dos=int(d.sum()), noches_una=int((~d).sum()), dos=r(x[d].mean()), una=r(x[~d].mean()), diferencia=r(real), dif_90=[r(v) for v in np.percentile(m2 - m1, [5, 95])], una_90=[r(v) for v in np.percentile(m1, [5, 95])], dos_90=[r(v) for v in np.percentile(m2, [5, 95])], p=r(((m2 - m1 <= 0).sum() + 1) / (veces + 1)), p_mezcla=r(((q >= real).sum() + 1) / (veces + 1)), p_una_gana=r(((m1 <= 0).sum() + 1) / (veces + 1)), dos_adverso=r(N.adverso[d].mean()), total_dos=r((x * N.ops)[d].sum()), total_una=r((x * N.ops)[~d].sum()))


def lectura(x: dict[str, Any]) -> str:
    if x["diferencia"] <= 0 or x["p_una_gana"] <= .05: return "EN_CONTRA"
    return "A_FAVOR" if x["p"] <= .05 and x["dos_adverso"] > 0 else "NO_CONCLUYE"


def dosis(V: pd.DataFrame) -> dict[str, Any]: return {k: dict(noches=len(v), neto=round(float(v.neto.mean()), 4), t=round(float(v.neto.mean() / v.neto.std() * len(v) ** .5), 2)) for k, v in V.groupby(V.avisos.clip(upper=3).map({0: "0", 1: "1", 2: "2", 3: "3 o más"}))}


def cargar(bl: tuple[str, ...]) -> tuple[pd.DataFrame, pd.DataFrame]:
    with Pool(4) as p: z = p.map(mercado, [(s, bl) for s in CHICO], chunksize=1)
    return pd.concat([a for a, _ in z], ignore_index=True), pd.concat([b for _, b in z], ignore_index=True)


def reproduce(T: pd.DataFrame) -> None:
    """DESC tiene que dar lo publicado en `avisos_tamano_20261227/PROPIAS.csv`."""
    P = pd.read_csv(DIR.parent / "avisos_tamano_20261227/PROPIAS.csv")
    for s in CHICO:
        for k, q in (("sólo con dos o más", T.avisos >= 2), ("sólo cuando avisa una", T.avisos == 1)):
            w = T[q & (T.mercado == s) & (T.bloque == "DESC")]; p = P[(P.mercado == s) & (P.forma == k)].iloc[0]; assert len(w) == p.ops and abs(w.neto.mean() - p.neto_op) < 6e-4, f"DESC no reproduce {s} {k}: {len(w)} {w.neto.mean()}"


def main(modo: str) -> None:
    if modo == "ensayo":
        T, V = cargar(("DESC",)); reproduce(T); N = noches(T[T.mercado == "ES"]); x = comparar(N); print(json.dumps(x), lectura(x)); print(dosis(V[V.mercado == "ES"])); ms = [v for _, v in N.groupby(N.fecha // 100)]; k = sum(a5_bloque(a * 10000 + m * 100 + 15) in NUEVOS for a in range(2011, 2027) for m in range(1, 13) if a * 100 + m <= 202609)
        g = np.random.default_rng(1); print("meses DESC", len(ms), "nuevos", k, "desvío de la noche", N.neto.std())
        for c in (1, .5, 0):
            r = [lectura(comparar(pd.concat([ms[j].assign(fecha=lambda y: 20000001 + i * 100, neto=lambda y: y.neto - (y.avisos >= 2) * x["diferencia"] * (1 - c), adverso=lambda y: y.adverso - (y.avisos >= 2) * x["diferencia"] * (1 - c)) for i, j in enumerate(g.integers(0, len(ms), k))]), i0, 400)) for i0 in range(300)]; print("efecto", c, pd.Series(r).value_counts(normalize=True).round(2).to_dict())
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    sellos()
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True); exigir_sin_holdout_no_abierto([20110315, *(a * 10000 + m * 100 + 15 for a in range(2011, 2027) for m in range(1, 13) if a * 100 + m <= 202609)], FAMILIA)
    T, V = cargar(("DESC", *NUEVOS)); reproduce(T); E = T[T.mercado == "ES"]; f = lambda W, b: comparar(noches(W[W.bloque.isin(b)])); x = f(E, NUEVOS); R: dict[str, Any] = dict(NUEVOS=x | dict(lectura=lectura(x)), REP=f(E, ("REP",)), HOLDOUT=f(E, ("HOLDOUT",)), DESC=f(E, ("DESC",)))
    R["otros"] = {s: f(T[T.mercado == s], NUEVOS) for s in ("NQ", "YM", "RTY")}; R["dosis"] = {b: dosis(V[(V.mercado == "ES") & V.bloque.isin(q)]) for b, q in dict(NUEVOS=NUEVOS, REP=("REP",), HOLDOUT=("HOLDOUT",), DESC=("DESC",)).items()}; y = E[E.bloque.isin(NUEVOS)]
    R["epocas"] = {f"{a}_{b - 1}": f(E[(E.fecha // 10000 >= a) & (E.fecha // 10000 < b)], NUEVOS) for a, b in ((2011, 2018), (2018, 2027))}; R["reglas"] = {k: {n: dict(ops=len(w), neto=round(float(w.neto.mean()), 4) if len(w) else None) for n, w in (("sola", v[v.avisos == 1]), ("acompanada", v[v.avisos > 1]))} for k, v in y.groupby("regla")}
    R["por_anio"] = {str(a): dict(dos=round(float(v.neto[v.avisos > 1].sum()), 2), una=round(float(v.neto[v.avisos == 1].sum()), 2)) for a, v in y.groupby(y.fecha // 10000)}; R["lord"] = L.resolver(FAMILIA, DIR.name, [("DOS_O_MAS_CONTRA_UNO", x["p"])])
    T[T.bloque != "DESC"].round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}); (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
