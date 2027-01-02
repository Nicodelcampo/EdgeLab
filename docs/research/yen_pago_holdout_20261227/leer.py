"""YEN_PAGO (comprar 6J a las 09:55 de Tokio el día 25 y el último hábil japonés, vender 02:00 de Nueva York): lectura única de HOLDOUT.
Uso: leer.py ensayo (sólo DESC y REP, ya leídos) | leer.py leer (una sola vez).

K68: excluye — la sesión con cambio de contrato, la siguiente y las que siguen a un hueco no operan. El rango medio usa sesiones anteriores de cualquier bloque como dato pasado."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

DIR = Path(__file__).resolve().parent; ROOT = DIR.parents[2]; REPD = DIR.parent / "yen_pago_rep_20261226"; sys.path.insert(0, str(ROOT))
from edgelab.sdk import calendario_japon as J, fichas as F, regla_fija as RF  # noqa: E402

FAMILIA, CID, YENES = "YEN_PAGO_JAPON", "YEN_PAGO_JAPON::holdout_a5_20261227", 12_500_000


def operaciones(bloques: tuple[str, ...]) -> pd.DataFrame:
    f = json.loads((REPD / "FICHAS.json").read_text(encoding="utf-8"))["fichas"][0]; o = F.operaciones([f], bloques)[f["id"]]; return o.assign(fecha=o.fecha.astype(int)).reset_index(drop=True)


def corta(e: pd.DataFrame) -> dict[str, Any]:
    r = e.R.to_numpy(); s = np.sort(r); return dict(ops=len(r), bruto=round(float(e.bruto.mean()), 3), neto=round(float(r.mean()), 3), t=round(float(r.mean() / r.std(ddof=1) * len(r) ** .5), 1), total=round(float(r.sum()), 1), sin_3_mejores=round(float(s[:-3].mean()), 3), usd=round(float((r * e.unidad * .5 * YENES).mean())))


def resumen(o: pd.DataFrame) -> dict[str, Any]:
    e = o[o.clase == "EVENTO"]; a = e.fecha // 10000; q = e.fecha.map(J.dias_de_pago(2006, 2026)); R: dict[str, Any] = {b: RF.medir(o, "EVENTO", b) for b in o.bloque.unique()}; C = {}
    for n, z in ([(b, e.bloque == b) for b in o.bloque.unique()] + [("TODO", e.R.notna()), ("FUERA_DE_DESC", e.bloque != "DESC")]):
        for c, w in dict(todo=a > 0, hasta2012=a <= 2012, de2013a2019=(a > 2012) & (a < 2020), desde2020=a >= 2020, dia25=q == "dia", ultimo=q == "ultimo").items():
            if (z & w).sum() > 5: C[f"{n}_{c}"] = corta(e[z & w])
    return R | dict(cortes=C)


def sellos() -> None:
    for p, h in json.loads((DIR / "SELLOS.json").read_text(encoding="utf-8")).items():
        if hashlib.sha256((ROOT / p).read_bytes()).hexdigest() != h: raise SystemExit(f"cambió {p}: no se lee")


def igual_a_lo_publicado(o: pd.DataFrame) -> int:
    p = pd.read_csv(REPD / "OPS.csv.gz"); p = p[p.clase == "EVENTO"].set_index("fecha").R; n = o[(o.clase == "EVENTO") & o.bloque.isin(["DESC", "REP"])].set_index("fecha").R
    assert set(p.index) == set(n.index) and float((p - n.reindex(p.index)).abs().max()) < 1e-5, "DESC o REP no reproducen lo publicado"; return len(p)


def main(modo: str) -> None:
    if modo == "ensayo":
        o = operaciones(("DESC", "REP")); print("iguales a lo publicado:", igual_a_lo_publicado(o)); R = resumen(o); print(json.dumps(R["DESC"], ensure_ascii=False)); d = o[o.bloque == "DESC"]; m = RF.mensual(d[d.clase == "EVENTO"], np.unique(d.fecha // 100)); g = np.random.default_rng(1)
        from edgelab.holdout import a5_bloque; n = sum(a5_bloque(a * 10000 + k * 100 + 15) == "HOLDOUT" for a in range(2007, 2027) for k in range(1, 13) if a * 100 + k <= 202609); print("meses DESC", len(m), "HOLDOUT", n, "sd por operación", round(float(d.R[d.clase == "EVENTO"].std()), 3))
        for c in (1, .7, .5, 0): w = [g.choice(m - m.mean() * (1 - c), n) for _ in range(400)]; print("efecto", c, "potencia", np.mean([RF.bootstrap_p_mensual(z, seed=i) <= .05 for i, z in enumerate(w)]), "total 10-50-90", np.percentile([z.sum() for z in w], [10, 50, 90]).round(1))
        return
    if modo != "leer": raise SystemExit(__doc__)
    from edgelab.funnel.libro_lord import LibroLord
    from edgelab.holdout import exigir_sin_holdout_no_abierto
    from edgelab.research import holdout_ventanas as HV
    sellos()
    if (DIR / "RESULTADO.json").exists(): raise SystemExit("ya se leyó: la lectura de HOLDOUT es una sola")
    if not RF._esta_en_registro_global(DIR / "PREREGISTRO.md", ROOT): raise SystemExit("K51: la campaña no está contada")
    P = json.loads((DIR / "PLAN.json").read_text(encoding="utf-8")); L = LibroLord(); L.reservar(FAMILIA, DIR.name)
    HV.registrar_apertura_a6(FAMILIA, CID, P["desde"], P["n"], plan=HV.plan_potencia("fijo", P["efecto"], P["sd"], n=P["n"], fuente_efecto=P["fuente"]), informativa=True)
    o = operaciones(("DESC", "REP", "HOLDOUT")); exigir_sin_holdout_no_abierto(o[o.bloque == "HOLDOUT"].fecha.unique(), FAMILIA); igual_a_lo_publicado(o); R = resumen(o); x = R["HOLDOUT"]
    x["lectura"] = "EN_CONTRA" if x["neto"] <= 0 else "A_FAVOR" if x["p"] <= 0.05 and x["neto_adverso"] > 0 else "NO_CONCLUYE"; R["lord"] = L.resolver(FAMILIA, DIR.name, [("YEN_PAGO", x["p"])])
    o[o.bloque == "HOLDOUT"].round(8).to_csv(DIR / "OPS_LECTURA.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n"); print(json.dumps({k: v for k, v in R.items() if k != "cortes"}, ensure_ascii=False, default=float)); print(pd.DataFrame(R["cortes"]).T.to_string())


if __name__ == "__main__": main(sys.argv[1] if len(sys.argv) > 1 else "")
