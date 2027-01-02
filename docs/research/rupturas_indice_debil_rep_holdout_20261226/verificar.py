"""Rehace el filtro desde las velas de un minuto, sin usar `senales`, y coteja las operaciones con las ya publicadas de cada regla. Del repo sólo toma los cambios de contrato y sus saltos.
Uso: verificar.py ensayo (DESC) | verificar.py (REP y HOLDOUT, después de leer). K68: ajusta — se le resta al cierre el salto acumulado de cada cambio de contrato."""
import json
import sys

import numpy as np
import pandas as pd

import leer
from edgelab.sdk.datos import sesiones_y_velas_nt8


def filtro() -> pd.DataFrame:
    """fecha → puesto del cierre de las 15:55 de la víspera contra su media de 20, en su último año."""
    k = sesiones_y_velas_nt8("NQ", ("DESC", "REP", "HOLDOUT", "EMBARGO"))[0]; m = pd.read_parquet(leer.ROOT / "data/m1nt8/NQ_M1_nonadj_utc.parquet", columns=["open", "high", "low", "close"]); m = m[m.index < "2026-09-30 21:00"]
    t = m.index.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=6); m = m.assign(f=t.strftime("%Y%m%d").astype(int).to_numpy(), mi=np.asarray(t.hour * 60 + t.minute)); m = m[m.f.isin(k.index) & (m.mi < 1380)]
    F = k.index.to_numpy(); b = m.groupby("f"); hh, ll, cc, oo = (b[c].agg(a).reindex(F).to_numpy(float) for c, a in (("high", "max"), ("low", "min"), ("close", "last"), ("open", "first"))); sigue, corte = k.contigua.to_numpy(bool), k.empalme.to_numpy(bool)
    pc = np.where(corte, oo, np.r_[np.nan, cc[:-1]]); tr = [max(hh[i], pc[i]) - min(ll[i], pc[i]) if i and sigue[i] else hh[i] - ll[i] for i in range(len(F))]; u, ini = np.full(len(F), np.nan), 0
    for i in range(len(F)):
        if not sigue[i]: ini = i
        w = tr[max(ini, i - 20):i]
        if len(w) >= 15: u[i] = sum(w) / len(w)
    y = m[m.mi < 1315].groupby("f").close.last().reindex(F).to_numpy(float) - (k.c_crudo - k.c).to_numpy(float); y = pd.Series(y).ffill().to_numpy(); x = np.array([(y[i] - y[i - 19:i + 1].mean()) / u[i] if i >= 19 else np.nan for i in range(len(F))]); p = np.full(len(F), np.nan)
    for i in range(1, len(F)):
        if not sigue[i]: continue
        w = x[max(0, i - 252):i]; v = w[np.isfinite(w)]
        if np.isfinite(w[-1]) and len(v) >= 126: p[i] = ((v < w[-1]).sum() + ((v == w[-1]).sum() + 1) / 2) / len(v)
    return pd.DataFrame(dict(mio=p), index=F)


if __name__ == "__main__":
    ensayo = sys.argv[1:] == ["ensayo"]; o, ses, X = leer.datos(); B = ("DESC",) if ensayo else leer.NUEVOS; o = o[o.bloque.isin(B)]; J = o.assign(motor=X[np.searchsorted(ses, o.fecha)]).join(filtro(), on="fecha"); c = leer.CORTE
    out = dict(dias=len(J), sin_puesto_motor=int(J.motor.isna().sum()), sin_puesto_mio=int(J.mio.isna().sum()), misma_decision=int(((J.motor <= c) == (J.mio <= c)).sum()), diferencia_max=round(float((J.motor - J.mio).abs().max()), 6)); print(J[(J.motor <= c) != (J.mio <= c)].head().to_string())
    if not ensayo:
        R = leer.DIR.parent; pub = {"ORB_NQ": [R / "orb_contexto_nq_holdout_20261226/OPS_LECTURA.csv.gz"], "RUPTURA_PREVIA": [R / "ruptura_previa_nq_rep_20261226/OPS_LECTURA.csv.gz", R / "ruptura_previa_nq_holdout_20261226/OPS_LECTURA.csv.gz"]}
        for r, ps in pub.items():
            a = pd.concat(map(pd.read_csv, ps)).groupby("fecha").bruto.sum(); b = J[J.regla == r].set_index("fecha").bruto; z = pd.concat([a, b], axis=1, keys=["pub", "aca"]); out[r] = dict(publicados=len(a), aca=len(b), iguales=int(((z.pub - z.aca).abs() < 1e-4).sum()))
        y = J[J.mio.notna()]; out |= dict(deja=round(float(y[y.mio <= c].R.mean()), 4), saca=round(float(y[y.mio > c].R.mean()), 4)); (leer.DIR / "VERIFICACION.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out))
