"""Control de la canasta, aparte del lector. (1) Vuelve a buscar en las velas de un minuto el precio de entrada y de salida de cada operación sin stop y rehace el bruto.
(2) Rehace la canasta mensual desde DIAS_LECTURA.csv.gz con otra cuenta y compara con lo publicado. Uso: verificar.py ensayo (precios en DESC) | verificar.py (después de leer).

K68: excluye — hereda las sesiones del motor; acá sólo se controlan precios, sentido y sumas. Metales y las rupturas quedan fuera de (1): su entrada depende de un disparador."""
import json
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import leer
from edgelab.sdk import fichas as F, senales as S


def precios(a) -> list[tuple]:
    sym, bloques = a; M = S.cargar(sym, ("DESC", "REP", "HOLDOUT", "EMBARGO")); v = pd.read_parquet(leer.ROOT / f"data/m1nt8/{sym}_M1_nonadj_utc.parquet", columns=["open"]).open; v = v[v.index < "2026-09-30 21:00"]
    t = v.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None).to_numpy(); p = v.to_numpy(float); o = np.argsort(t, kind="stable"); t, p = t[o], p[o]; out = []
    for x in leer.FICHAS:
        if sym not in x["mercados"] or x["entrada"]: continue
        d = F.operar(M, F.completar({k: q for k, q in x.items() if k != "desde"}), detalle=True); d = d[(d.clase == "EVENTO") & d.bloque.isin(bloques) & ~d.stop.astype(bool)]; fs = d.fecha_sal if "fecha_sal" in d else d.fecha
        def busca(f, m): i = np.searchsorted(t, (pd.to_datetime(f.astype(int).astype(str)) + pd.to_timedelta(m.astype(int), unit="m")).to_numpy()); return p[np.minimum(i, len(p) - 1)]
        g = d.lado * (busca(fs, d.m_sal) - busca(d.fecha, d.m_ent)) / d.riesgo_pts; out.append((x["id"], sym, len(d), int((np.abs(g - d.bruto) > .001).sum())))
    return out


if __name__ == "__main__":
    ensayo = sys.argv[1:] == ["ensayo"]; B = ("DESC",) if ensayo else leer.NUEVOS
    with ProcessPoolExecutor(4) as ex: P = [r for x in ex.map(precios, [(s, B) for s in dict.fromkeys(m for f in leer.FICHAS for m in f["mercados"])]) for r in x]
    T = pd.DataFrame(P, columns=["pata", "mercado", "ops", "distintas"]).groupby("pata")[["ops", "distintas"]].sum(); print(T.to_string()); R = dict(precios={k: [int(q) for q in v] for k, v in T.iterrows()}, ops=int(T.ops.sum()), distintas=int(T.distintas.sum()))
    if not ensayo:
        d = pd.read_csv(leer.DIR / "DIAS_LECTURA.csv.gz"); W = json.loads((leer.DIR / "PESOS.json").read_text()); pub = json.loads((leer.DIR / "RESULTADO.json").read_text()); I = json.loads((leer.DIR / "INICIO.json").read_text()); d = d[(d.fecha // 100 >= 200602) & (d.fecha // 100 >= d.pata.map(I))]
        for n, w in W.items(): s = sum(float(r.R) * w.get(r.pata, 0.0) for r in d.itertuples()); R[n] = [round(s, 2), pub[n]["NUEVOS"]["total"]]
        (leer.DIR / "VERIFICACION.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")
    print({k: v for k, v in R.items() if k != "precios"})
