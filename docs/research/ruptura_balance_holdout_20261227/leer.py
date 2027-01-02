"""Ruptura de los primeros 5 minutos con balance recién presentado: lectura única de HOLDOUT con la regla que ya pasó REP.

Uso: leer.py ensayo <desc> | simulacro <desc> | leer <desc> <holdout>. `simulacro` recorre la lectura con meses DESC en lugar de los nuevos. Los precios HOLDOUT los bajó `salto_vela_rep_holdout_20261227/leer.py bajar`.
Una fila por día: promedio de sus operaciones, en % (1 R = 1 %). `R_adv` entra un minuto tarde. NADA: las otras rupturas de las 20 acciones, sin balance.
K68: no aplica — acciones al contado; los días de división se sacan en `bajar.py`."""
from __future__ import annotations
import hashlib, importlib.util, json, sys
from pathlib import Path
import numpy as np, pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; sys.path.insert(0, str(ROOT)); _s = importlib.util.spec_from_file_location("salto_leer", DIR.parent / "salto_vela_rep_holdout_20261227/leer.py"); S = importlib.util.module_from_spec(_s); _s.loader.exec_module(S)
import edgelab.holdout as HO  # noqa: E402
from edgelab.sdk import regla_fija as RF  # noqa: E402

M = S.M; FAMILIA = "ACCIONES_CON_BALANCE"; CID = "RUPTURA_CON_BALANCE::holdout_a5_20261227"; COL = S.COL; ALFA = .025; EXCEPCION = "docs/incidents/EXCEPCION_HOLDOUT_RUPTURA_BALANCE_2026-12-27.md"


def filas(G, fund, bloque=HO.a5_bloque) -> pd.DataFrame:
    """Una fila por operación entre las 20 de más volumen relativo."""
    x = G["x"]; T, _ = M.simular(G); T1, _ = M.simular(G, tarde=1); bal, _ = S.recien(x, fund); q = (x.pos <= 20).to_numpy() & np.isfinite(T.r).to_numpy() & (x.dia >= S.DESDE).to_numpy(); c = x.costo.to_numpy() / 100
    return pd.DataFrame(dict(fecha=x.dia, bloque=[bloque(int(s)) for s in x.dia], clase=np.where(bal == 1, "EVENTO", "NADA"), tk=x.tk, lado=T.lado, bruto=T.r / 100, costo=c, R=T.r / 100 - c, R_adv=(T1.r / 100 - c).fillna(0.), stop=(T.sale < 389).astype(float), exceso=(T.r - T.mk) / 100 - c))[q].reset_index(drop=True)


def desc(tmp) -> pd.DataFrame: return pd.concat([filas(S.Z.K.abrir(tmp, c), tmp) for c in ("eleccion", "reserva", "tercero")], ignore_index=True).sort_values(["fecha", "clase", "tk"]).reset_index(drop=True)


def resumen(d) -> dict:
    o = S.por_dia(d); x = RF.medir(o, "EVENTO", "HOLDOUT"); x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= ALFA and x["neto_adverso"] > 0 else "NO_CONCLUYE"; e = d[d.clase == "EVENTO"]; q = {}
    for n in ("HOLDOUT", "DESC"):
        z = e[e.bloque == n]; q |= {n: z, f"{n}_hasta201006": z[z.fecha < 20100701], f"{n}_de2010a2016": z[(z.fecha >= 20100701) & (z.fecha < 20170101)], f"{n}_desde2017": z[z.fecha >= 20170101], f"{n}_desde2020": z[z.fecha >= 20200101], f"{n}_comprar": z[z.lado > 0], f"{n}_vender": z[z.lado < 0]}
    return dict(HOLDOUT=x, DESC=RF.medir(o, "EVENTO", "DESC"), cortes={k: S.corta(z) for k, z in q.items() if z.fecha.nunique() > 20})


def main(modo, *r) -> None:
    if modo == "ensayo":
        d = desc(r[0]); d.round(6).to_csv(DIR / "OPS_DESC.csv.gz", index=False, compression={"method": "gzip", "mtime": 0}); o = S.por_dia(d); print(json.dumps(RF.medir(o, "EVENTO", "DESC"))); e = o[o.clase == "EVENTO"]; m = RF.mensual(e, np.unique(o.fecha // 100)); g = np.random.default_rng(1); n = len(S.meses("HOLDOUT")); print("meses", len(m), "nuevos", n, "días esperados", round(len(e) / len(m) * n), "neto", e.R.mean(), "sd", e.R.std(), "ops", int((d.clase == "EVENTO").sum()))
        for c in (1, .5, .25, 0): w = [g.choice(m - m.mean() * (1 - c), n) for _ in range(400)]; print("efecto", c, "potencia", np.mean([RF.bootstrap_p_mensual(z, seed=i) <= ALFA for i, z in enumerate(w)]), "total 10-50-90", np.percentile([z.sum() for z in w], [10, 50, 90]).round(1))
        return
    if modo == "simulacro":
        d = desc(r[0]); d["bloque"] = np.where(d.fecha // 100 % 3 == 0, "HOLDOUT", "DESC"); R = resumen(d); print(json.dumps(R["HOLDOUT"])); print(pd.DataFrame(R["cortes"]).T.to_string()); return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.research import holdout_ventanas as HV
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura es una sola")
    tmp, ho = map(Path, r); A = [f"{a}{m:02d}" for a, m in S.meses("HOLDOUT")]
    if {f.stem[2:] for f in ho.glob("p_*.npz")} != set(A): raise SystemExit("faltan meses de HOLDOUT")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name)
    HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], alfa=ALFA, fuente_efecto=P["fuente"]), informativa=True, excepcion=EXCEPCION)
    y = desc(tmp); q = pd.read_csv(DIR / "OPS_DESC.csv.gz"); assert len(q) == len(y) and (q[["fecha", "tk", "lado", "clase"]].to_numpy() == y[["fecha", "tk", "lado", "clase"]].to_numpy()).all() and np.abs(q.R - y.R).max() < 1e-5, "DESC no reproduce lo congelado"
    n = filas(M.cargar(ho, None, A), tmp).sort_values(["fecha", "clase", "tk"]); assert set(n.bloque) == {"HOLDOUT"}; HO.exigir_sin_holdout_no_abierto(n.fecha.unique(), FAMILIA)
    R = resumen(pd.concat([y, n], ignore_index=True)); R["lord"] = L.resolver(FAMILIA, DIR.name, [("RUPTURA_CON_BALANCE_HOLDOUT", R["HOLDOUT"]["p"])]); n.round(6).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in R.items() if k != "cortes"}, ensure_ascii=False, default=float)); print(pd.DataFrame(R["cortes"]).T.to_string())


if __name__ == "__main__": main(*sys.argv[1:])
