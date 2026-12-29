"""K68: excluye — sólo repasa operaciones ya leídas. Rehace desde las velas crudas, sin el motor, las operaciones de las diez celdas que no llevan stop, y el margen de error de lo que se conserva. RECORRIDO: no compara máximos ni mínimos. Uso: verificar.py CARPETA"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
D = Path(__file__).resolve().parent; RAIZ = D.parents[2]


def velas(s):
    m = pd.read_parquet(RAIZ / f"data/m1nt8/{s}_M1_nonadj_utc.parquet", filters=[("datetime", "<", pd.Timestamp("2026-09-30 22:00"))]) if s else None
    m = m if isinstance(m.index, pd.DatetimeIndex) else m.set_index("datetime"); t = m.index.tz_localize("UTC") if m.index.tz is None else m.index; t = t.tz_convert("America/New_York").tz_localize(None)
    d = (t + pd.Timedelta(hours=6)).normalize(); mi = t.hour * 60 + t.minute; return m.assign(d=d.year * 10000 + d.month * 100 + d.day, mi=np.where(mi >= 1080, mi - 1440, mi))


def a_min(h): a, b = map(int, h.split(":")); x = a * 60 + b; return x - 1440 if x >= 1080 else x


def main():
    o = pd.read_pickle(Path(sys.argv[1]) / "DIEZ.pkl"); E = json.loads((D / "PLAN.json").read_text(encoding="utf-8"))["elegidas"]; x = o[(o.clase == "EVENTO") & o.bloque.isin(["REP", "HOLDOUT"])]; out = dict(ultima_fecha=int(x.fecha.max()), neto_es_bruto_menos_costo=bool(np.allclose(x.R, x.bruto - x.costo, atol=1e-6)), celdas={})
    for n, e in enumerate(E, 1):
        f = e["ficha"]
        if f.get("stop_atr") or f.get("entrada"): continue
        v = velas(e["sym"]); a, b = map(a_min, f["ventana"]); y = x[x.celda == n].set_index("fecha")
        p = v[(v.mi >= a) & (v.mi <= a + 15)].groupby("d").open.first(); q = v[(v.mi >= b) & (v.mi <= b + 15)].groupby("d").open.first(); u = v[v.mi < b].groupby("d").close.last(); q = q.reindex(y.index).fillna(u.reindex(y.index)) if f.get("salida", "apertura") == "apertura" else u.reindex(y.index)
        r = (q - p.reindex(y.index)) * y.lado; atr = r / y.bruto; g = y.bruto.abs() > .02; C = v.groupby("d").agg(h=("high", "max"), l=("low", "min")); rango = (C.h - C.l).rolling(20).mean().shift(1).reindex(y.index)
        out["celdas"][n] = dict(ops=len(y), mismo_signo=round(float((np.sign(r) == np.sign(y.bruto))[g].mean()), 4), correlacion=round(float(np.corrcoef((r / rango).fillna(0), y.bruto)[0, 1]), 4), unidad_sobre_rango=round(float((atr / rango)[g].median()), 3))
    m = x.assign(z=x.R / x.sd).groupby(x.fecha // 100).z.agg(["sum", "size"]).to_numpy(float); base = json.loads((D / "RESULTADO.json").read_text())["DESC"]["neto"]; g = np.random.default_rng(3); i = g.integers(0, len(m), (4000, len(m))); r = m[i].sum(1); c = r[:, 0] / r[:, 1] / base
    out["conserva_ic90"] = [round(float(z), 2) for z in np.quantile(c, [.05, .95])]; s = x.assign(z=x.R / x.sd); out["sin_sus_5_mejores_dias"] = round(float(s[~s.fecha.isin(s.groupby("fecha").z.sum().nlargest(5).index)].z.mean()), 4)
    (D / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
