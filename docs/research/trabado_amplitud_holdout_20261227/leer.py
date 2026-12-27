"""Trabado con amplitud: lectura única de HOLDOUT con la regla ya leída en REP, sin cambios (`trabado_amplitud_rep_20261227/leer.py`).

Uso: python leer.py ensayo <matrices> <tmp> | leer <matrices> <tmp>. `ensayo` recorre lo mismo con REP, ya leído, en lugar de HOLDOUT.
K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente."""
from __future__ import annotations
import hashlib, importlib.util, json, sys
from pathlib import Path
import numpy as np, pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT)); REP = DIR.parent / "trabado_amplitud_rep_20261227"
S = importlib.util.spec_from_file_location("trabado_rep", REP / "leer.py"); T = importlib.util.module_from_spec(S); sys.modules["trabado_rep"] = T; S.loader.exec_module(T)
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

FAMILIA = "TRABADO_CON_AMPLITUD"; CID = f"{FAMILIA}::holdout_a5_20261227"


def verificar_sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def calcular(d, tmp, bloque) -> tuple[pd.DataFrame, dict]:
    b = ("DESC", bloque); T.activar(b, tmp); A = T.operaciones(d, b); P = pd.read_csv(REP / "OPS.csv.gz"); q = A[(A.bloque == "DESC") & (A.clase == "EVENTO") & A.dos].reset_index(drop=True); p = P[P.bloque == "DESC"].reset_index(drop=True)
    assert len(p) == len(q) == 2030 and (p[["fecha", "sym", "ent", "g"]] == q[["fecha", "sym", "ent", "g"]]).all().all() and np.abs(p.R - q.R).max() < 1e-5, "DESC no reproduce lo publicado"
    x = RF.medir(A[A.dos], "EVENTO", bloque); x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= .05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"
    e = A[A.clase == "EVENTO"].assign(n=np.nan); return A, {bloque: x, "DESC": RF.medir(A[A.dos], "EVENTO", "DESC"), "cortes": T.cortes(e)}


def main(modo, d, tmp):
    if modo == "ensayo":
        A, R = calcular(d, tmp, "REP"); print(json.dumps(R["REP"])); print(pd.DataFrame(R["cortes"]).T.to_string()); P = pd.read_csv(REP / "OPS.csv.gz"); s = P.groupby(P.fecha // 100).R.sum(); z = P[P.bloque == "REP"].groupby("fecha").R.sum(); print("por día REP", z.mean(), z.std(), len(z))
        n = sum(a5_bloque(a * 10000 + k * 100 + 15) == "HOLDOUT" for a in range(2009, 2027) for k in range(1, 13) if a * 100 + k <= 202609); g = np.random.default_rng(1)
        for nm, m in (("DESC", 1.607), ("REP", 1.106), ("mitad de REP", .553), ("nada", 0.)): v = s.to_numpy() - s.mean() + m; w = [g.choice(v, n) for _ in range(400)]; print(nm, "potencia", np.mean([RF.bootstrap_p_mensual(k, seed=i) <= .05 for i, k in enumerate(w)]), "total 10-50-90", np.percentile([k.sum() for k in w], [10, 50, 90]).round(0))
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    verificar_sellos()
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name)
    HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True)
    exigir_sin_holdout_no_abierto([20090115], FAMILIA); A, R = calcular(d, tmp, "HOLDOUT"); H = A[(A.bloque == "HOLDOUT") & (A.clase == "EVENTO")]; exigir_sin_holdout_no_abierto(H.fecha.unique(), FAMILIA)
    V = pd.concat([pd.read_csv(REP / "OPS.csv.gz"), H[H.dos]]); R["epoca_HOLDOUT"] = RF.por_epoca(H[H.dos]); y = V[V.bloque != "DESC"]; m = y.groupby(y.fecha // 100).R.sum(); R["REP_y_HOLDOUT"] = dict(ops=len(y), neto=round(float(y.R.mean()), 4), R_mes=round(float(m.mean()), 3), p=round(float(RF.bootstrap_p_mensual(m.to_numpy())), 4), por_anio={str(k): dict(ops=len(w), total=round(float(w.R.sum()), 1)) for k, w in y.groupby(y.fecha // 10000)})
    R["lord"] = L.resolver(FAMILIA, DIR.name, [("TRABADO_DOS_POR_DIA", R["HOLDOUT"]["p"])]); H.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in R.items() if k != "cortes"}, ensure_ascii=False, default=float)); print(pd.DataFrame(R["cortes"]).T.to_string())


if __name__ == "__main__": main(*sys.argv[1:])
