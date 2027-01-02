"""Rehace señal, tope de dos y resultado de REP con otro código, desde las matrices. Uso: verificar.py <matrices> <tmp de leer.py>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
DIR = Path(__file__).resolve().parent; sys.path[:0] = [str(DIR.parents[2]), str(DIR.parent / "picos_mecanismo_20261227")]
import importlib.util as U  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402
S = U.spec_from_file_location("verificar_mecanismo", DIR.parent / "picos_mecanismo_20261227/verificar.py"); VB = U.module_from_spec(S); sys.modules["verificar_mecanismo"] = VB; S.loader.exec_module(VB)


def lug(v, h):
    """Puesto de v contra la historia h, sin ordenar nada."""
    return ((h < v).sum() + (h <= v).sum()) / 2 / len(h) if len(h) >= 120 and np.isfinite(v) else np.nan


def uno(a):
    s, d, tmp = a; hay = pd.read_parquet(f"{tmp}/pan_{s}.parquet", columns=["dia", "hora"]); hay["h"] = (hay.hora + 19) % 24; z = np.load(Path(d) / f"{s}_s.npz"); ses, u, ct = z["ses"], z["u"], z["cont"]; H, L, C = (np.load(Path(d) / f"{s}_{k}.npy").astype(float) for k in "HLC"); F = pd.DataFrame(C).ffill(axis=1).to_numpy(); hi, lo, c = np.nanmax(H, 1), np.nanmin(L, 1), F[:, -1]; g = np.cumsum(~ct); n = len(ses); X = np.full((n, 6), np.nan); bl = np.array([a5_bloque(int(v)) for v in ses]); op = np.isin(bl, ("DESC", "REP"))
    for i in range(n):
        for q, w in enumerate((10, 15, 20)):
            if i > w and g[i - w - 1] == g[i]: y = c[i - w - 1:i]; X[i, q] = (hi[i - w:i].max() - lo[i - w:i].min()) / u[i]; X[i, q + 3] = abs(y[-1] - y[0]) / np.abs(np.diff(y)).sum()
    e = np.flatnonzero(np.isfinite(X).all(1)); T = np.full(n, np.nan)
    for j, i in enumerate(e): T[i] = np.mean([lug(X[i, q], X[e[:j], q]) for q in range(6)])
    dv = np.flatnonzero(np.isin(ses, hay.dia) & np.isfinite(T)); tp = {ses[i]: lug(T[i], T[dv[(dv < i) & (bl[dv] == "DESC")]]) for i in dv if op[i]}; R = []
    for h in range(9):
        k = np.flatnonzero(np.isin(ses, hay.dia[hay.h == h])); nv = (F[k, (h + 6) * 60 - 1] - F[k, 1]) / u[k]; ok = nv != 0; k, nv = k[ok], nv[ok]; de = bl[k] == "DESC"; m = [lug(abs(nv[j]), np.abs(nv[:j][de[:j]])) for j in range(len(k))]; R.append(pd.DataFrame(dict(sym=s, dia=ses[k], h=h, g2=np.sign(nv), tr=[tp.get(x, np.nan) for x in ses[k]], mov=m, desc=de, fila=k)))
    return pd.concat(R)


if __name__ == "__main__":
    d, tmp = sys.argv[1:3]
    if not (DIR / "RESULTADO.json").exists(): raise SystemExit("REP todavía no se leyó")
    with Pool(4) as p:
        T = pd.concat(p.map(uno, [(s, d, tmp) for s in VB.D16], chunksize=1), ignore_index=True); q = T.groupby(["dia", "h"]).mov; w = T.mov.notna(); n = q.transform("count") - w; T["am"] = np.where(n >= 5, (q.transform("sum") - T.mov.fillna(0)) / n, np.nan); T = T.sort_values(["sym", "h", "dia"]).reset_index(drop=True); T["amp"] = np.nan
        for _, x in T.groupby(["sym", "h"]): a, de = x.am.to_numpy(), (x.desc & x.am.notna()).to_numpy(); T.loc[x.index, "amp"] = [lug(a[j], a[:j][de[:j]]) for j in range(len(x))]
        Y = T[~T.sym.isin(VB.FUERA) & (T.tr <= .25) & (T.mov >= .5) & (T.amp >= .67)].sort_values(["sym", "dia", "h"]).drop_duplicates(["sym", "dia"]); Y = Y[~Y.desc]; Y["pr"] = Y.tr - Y.mov - Y.amp; Y = Y.sort_values(["dia", "h", "pr"]).groupby("dia").head(2); Y = pd.concat(p.map(VB.precio, [(s, x, d) for s, x in Y.groupby("sym")])); sin = int(Y.b2.isna().sum()); Y = Y[Y.b2.notna()]
    A = pd.read_csv(DIR / "OPS.csv.gz"); A = A[(A.bloque == "REP") & (A.clase == "EVENTO")]; J = A.merge(Y, left_on=["sym", "fecha"], right_on=["sym", "dia"], how="outer", suffixes=("", "_2")); b = J.dropna(subset=["fecha", "dia"]); r = dict(motor=len(A), a_mano=len(Y), sin_precio_de_entrada=sin, en_comun=len(b), distinta_hora=int((b.ent != (b.h + 6) * 60).sum()), distinto_lado=int((b.g != b.g2).sum()), mayor_diferencia_R=round(float((b.bruto - b.b2 / .5).abs().max()), 6), bruto_motor=round(float(A.bruto.mean()), 4), bruto_a_mano=round(float(Y.b2.mean() / .5), 4)); print(r); (DIR / "VERIFICACION.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
