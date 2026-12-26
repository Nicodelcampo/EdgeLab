"""ORB_NQ y RUPTURA_PREVIA con el filtro INDICE_DEBIL: lectura única y conjunta de REP y HOLDOUT, con las fichas congeladas. Uso: leer.py ensayo (muestra sólo DESC) | leer.py leer (una sola vez).

Las operaciones sin filtro de esos bloques ya se leyeron; acá sólo se separan en días que el filtro deja y días que saca. La unidad es el día de cada regla.
K68: excluye — la sesión con cambio de contrato no opera (motor de fichas); el filtro usa precios sin esos saltos y sólo la víspera. TERMINAL no se carga."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path[:0] = [str(ROOT)]
from edgelab.sdk import fichas as F, filtro_estado as FE, regla_fija as RF, senales as Q  # noqa: E402

FAMILIA, CID, NUEVOS, CORTE = "RUPTURAS_INDICE_DEBIL", "RUPTURAS_INDICE_DEBIL::rep_holdout_a5_20261226", ("REP", "HOLDOUT"), 2 / 3
DESDE = dict(ORB_NQ=20180101, RUPTURA_PREVIA=20200101)


def sellos() -> None:
    """Las fichas, el código y los datos son los congelados: si cambió algo, no se lee."""
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def datos() -> tuple[pd.DataFrame, np.ndarray, np.ndarray]:
    """(un renglón por regla y día operado, sesiones, puesto del índice). La historia completa va por detrás; EMBARGO no se informa."""
    M = Q.cargar_con_pasado("NQ", ("DESC", *NUEVOS)); f = json.loads((DIR / "FICHAS.json").read_text(encoding="utf-8")); out = []
    for x in f:
        d = F.operar(M, F.completar(x)); d = d[(d.clase == "EVENTO") & (d.fecha >= DESDE[x["id"]])]; g = d.groupby(["fecha", "bloque"], as_index=False)[["bruto", "costo", "R", "R_adv"]].sum(); out.append(g.assign(regla=x["id"]))
    return pd.concat(out, ignore_index=True), M.ses, Q.puesto_indice(M)


def diferencia(o: pd.DataFrame, ses: np.ndarray, X: np.ndarray, corte: float = CORTE) -> dict[str, Any]:
    """Neto por día en los días que deja menos en los que saca, contra el mismo filtro corrido entre 126 sesiones y el final."""
    i = np.searchsorted(ses, o.fecha.to_numpy()); r = o.R.to_numpy(float); ini = int(np.searchsorted(ses, 20180101)); Z = X[ini:]; k = i - ini; n = len(Z)

    def d(z): w = np.isfinite(z); a, b = r[w & (z <= corte)], r[w & (z > corte)]; return a.mean() - b.mean() if len(a) > 9 and len(b) > 9 else np.nan
    z = Z[k]; v = np.array([d(np.roll(Z, g)[k]) for g in range(126, n - 126)]); v = v[np.isfinite(v)]; a, b = r[z <= corte], r[z > corte]
    return dict(dias_deja=len(a), dias_saca=len(b), deja=round(float(a.mean()), 4), saca=round(float(b.mean()), 4), diferencia=round(float(d(z)), 4), azar_p95=round(float(np.percentile(v, 95)), 4), p=round(float((1 + (v >= d(z)).sum()) / (1 + len(v))), 4))


def cuenta(o: pd.DataFrame, ses: np.ndarray, X: np.ndarray, corte: float = CORTE) -> dict[str, Any]:
    """Las dos reglas juntas: total, por mes, caída y p mensual, sin y con el filtro. Los días de otros bloques no están: la caída es sobre los días leídos, en orden."""
    q = X[np.searchsorted(ses, o.fecha.to_numpy())] <= corte; meses = np.unique(o.fecha // 100); out: dict[str, Any] = {}
    for n, e in (("sin", o), ("con", o[q])):
        s = e.groupby("fecha").R.sum().sort_index(); m = e.groupby(e.fecha // 100).R.sum().reindex(meses).fillna(0.).to_numpy(); r = e.R.to_numpy(float); g = np.random.default_rng(1); c = FE.caida(s.to_numpy())
        out |= {f"{n}_{k}": v for k, v in dict(dias=len(e), neto=round(float(r.mean()), 4), neto_adverso=round(float(e.R_adv.mean()), 4), bruto=round(float(e.bruto.mean()), 4), total=round(float(r.sum()), 2), R_mes=round(float(m.mean()), 3), caida=round(c, 2), total_sobre_caida=round(float(r.sum()) / c, 2), p_mensual=round(float(RF.bootstrap_p_mensual(m, seed=1)), 4), ic90=np.percentile(r[g.integers(0, len(r), (5000, len(r)))].mean(1), [5, 95]).round(3).tolist(), sin_3_mejores=round(float(np.sort(r)[:-3].sum()), 2)).items()}
    return out


def main(modo: str) -> None:
    if modo != "sellar": sellos()
    o, ses, X = datos(); D = o[o.bloque == "DESC"]
    if modo in ("ensayo", "sellar"):
        print(json.dumps(diferencia(D, ses, X))); print(json.dumps(cuenta(D, ses, X)))
        w = X[np.searchsorted(ses, D.fecha)] <= CORTE; a, b = D.R[w].to_numpy(), D.R[~w].to_numpy(); g = np.random.default_rng(1); na, nb = int(804 * w.mean()), int(804 * (1 - w.mean())); print("sd", D.R.std(), "deja/saca esperados", na, nb)
        for c in (1, .5, 0):
            t = a.mean() - b.mean(); u = b + t * (1 - c); s = [(x.mean() - y.mean()) / (x.var() / na + y.var() / nb) ** .5 for x, y in ((g.choice(a, na), g.choice(u, nb)) for _ in range(4000))]; print("efecto", c, "potencia", round(float(np.mean(np.array(s) > 1.645)), 3))
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name); HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True)
    exigir_sin_holdout_no_abierto(o[o.bloque == "HOLDOUT"].fecha.unique(), FAMILIA); N = o[o.bloque.isin(NUEVOS)]; cortes = dict(NUEVOS=N, DESC=D, REP=o[o.bloque == "REP"], HOLDOUT=o[o.bloque == "HOLDOUT"], NUEVOS_2020_2024=N[(N.fecha >= 20200101) & (N.fecha < 20250101)], NUEVOS_2025_2026=N[N.fecha >= 20250101])
    cortes |= {f"NUEVOS_{k}": N[N.regla == k] for k in DESDE} | dict(NUEVOS_PAR_2020=N[N.fecha >= 20200101], TODO=o[o.bloque.isin(("DESC", *NUEVOS))])
    R: dict[str, Any] = {k: diferencia(v, ses, X) | cuenta(v, ses, X) for k, v in cortes.items()}; x = R["NUEVOS"]
    x["lectura"] = "EN_CONTRA" if x["diferencia"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["con_neto_adverso"] > 0 else "NO_CONCLUYE"
    i = np.searchsorted(ses, N.fecha); N = N.assign(puesto=X[i], opera=X[i] <= CORTE); R["por_anio"] = {str(k): dict(deja=round(float(v[v.opera].R.sum()), 2), saca=round(float(v[~v.opera].R.sum()), 2), dias_deja=int(v.opera.sum()), dias_saca=int((~v.opera).sum())) for k, v in N.groupby(N.fecha // 10000)}
    R["lord"] = L.resolver(FAMILIA, DIR.name, [("INDICE_DEBIL", x["p"])]); N.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps(R, ensure_ascii=False, default=float))


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
