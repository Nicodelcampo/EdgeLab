"""Rehace señal, doble pico, corte y resultado de los días nuevos con pandas, sin el motor. Uso: verificar.py <matrices> <tmp>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import importlib.util as U, json, sys
from datetime import datetime, timedelta
from multiprocessing import Pool
from pathlib import Path
from zoneinfo import ZoneInfo
import numpy as np, pandas as pd
import leer as K
S = U.spec_from_file_location("picos_a_mano", K.DIR.parent / "oro_picos_versiones_20261227/verificar.py"); A = U.module_from_spec(S); sys.modules["picos_a_mano"] = A; S.loader.exec_module(A)
NY, SH = ZoneInfo("America/New_York"), ZoneInfo("Asia/Shanghai")


def pata(a):
    s, nm, d = a; P = K.V.panel(s, d); H = pd.Series(dtype=float); R = []; F = pd.DataFrame(P.C).ffill(axis=1).to_numpy()
    for i in np.flatnonzero(P.ok):
        ds = str(int(P.ses[i])); z = datetime(int(ds[:4]), int(ds[4:6]), int(ds[6:])); q = (z.replace(hour=15, tzinfo=SH).astimezone(NY).replace(tzinfo=None) - (z - timedelta(hours=6))).total_seconds() / 60
        j = int(q) if nm == "Asia" else 540; ini = 60 if nm == "Asia" else 1; mv = (F[i, j - 1] - F[i, ini]) / P.u[i]; e = j + 5 if nm == "Asia" else j
        if not abs(mv) > .3 or i < 15 or not P.cont[i - 14:i + 1].all(): continue
        g = int(np.sign(mv)); t = next((x for x in range(e, min(e + 5, 1350)) if np.isfinite(P.O[i, x])), None)
        if t is None: continue
        pe = P.O[i, t]; R.append((s, nm, int(ds), g, t, A.puntaje(P, i, t, pe, g, 8, 5, 0), A.puntaje(P, i, t, pe, g, 4, 15, 6), A.operar(P, i, t, g, 1350)))
    x = pd.DataFrame(R, columns=["sym", "mom", "dia", "g", "ent", "re", "vi", "b"]); x["bl"] = [K.HO.a5_bloque(v) for v in x.dia]
    for c in ("re", "vi"): m = x[c].where(x.bl == "DESC").expanding(60).median().shift(1); x["d" + c] = np.where(m.isna(), np.nan, x[c] > m)
    return x[x.dre.notna() & x.dvi.notna() & (x.dre == 1) & (x.dvi == 1)]


if __name__ == "__main__":
    import warnings; warnings.filterwarnings("ignore"); d, tmp = sys.argv[1:3]
    if not (K.DIR / "RESULTADO.json").exists(): raise SystemExit("todavía no se leyó")
    K.T.activar(("DESC", *K.NUEVOS), tmp)
    with Pool(3) as p: x = pd.concat(p.map(pata, [(s, n, d) for s, n in K.PATAS])).drop_duplicates(["sym", "dia"])
    o = pd.concat([pd.read_csv(K.DIR / f) for f in ("OPS_DESC.csv.gz", "OPS_LECTURA.csv.gz")]); o = o[o.clase == "EVENTO"]; J = o.merge(x, left_on=["sym", "fecha"], right_on=["sym", "dia"], how="outer", suffixes=("", "_2")); out = {}
    for n, k in (("nuevos", J.bloque.fillna(J.bl) != "DESC"), ("DESC", J.bloque.fillna(J.bl) == "DESC")): z = J[k]; b = z.dropna(subset=["fecha", "dia"]); out[n] = dict(motor=int(z.fecha.notna().sum()), a_mano=int(z.dia.notna().sum()), en_comun=len(b), distinto_lado=int((b.g != b.g_2).sum()), distinta_entrada=int((b.ent != b.ent_2).sum()), mayor_diferencia_R=round(float((b.bruto - b.b / .75).abs().max()), 4), bruto_motor=round(float(z.bruto.mean()), 4), bruto_a_mano=round(float(z.b.mean() / .75), 4))
    print(json.dumps(out, ensure_ascii=False)); print(J[J.fecha.isna() | J.dia.isna()][["sym", "fecha", "mom", "ent", "bruto", "dia", "mom_2", "ent_2", "b"]].to_string()); (K.DIR / "VERIFICACION.json").write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
