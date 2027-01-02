"""Rehace señal, tope de dos y resultado de HOLDOUT con el código independiente de REP. Uso: verificar.py <matrices> <tmp de leer.py>."""
# K68: ajusta — matrices con el salto de contrato quitado; no se opera la sesión del empalme ni la siguiente.
import importlib.util as U, json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
DIR = Path(__file__).resolve().parent; sys.path.insert(0, str(DIR.parents[2]))
S = U.spec_from_file_location("verificar_rep", DIR.parent / "trabado_amplitud_rep_20261227/verificar.py"); W = U.module_from_spec(S); sys.modules["verificar_rep"] = W; S.loader.exec_module(W); VB = W.VB; real = W.a5_bloque
W.a5_bloque = lambda v: {"DESC": "DESC", "HOLDOUT": "REP"}.get(real(v), "OTRO")   # `uno` opera los bloques DESC y REP: HOLDOUT ocupa el lugar de REP

if __name__ == "__main__":
    d, tmp = sys.argv[1:3]
    if not (DIR / "RESULTADO.json").exists(): raise SystemExit("HOLDOUT todavía no se leyó")
    with Pool(4) as p:
        T = pd.concat(p.map(W.uno, [(s, d, tmp) for s in VB.D16], chunksize=1), ignore_index=True); assert {real(int(v)) for v in T.dia.unique()} == {"DESC", "HOLDOUT"}
        q = T.groupby(["dia", "h"]).mov; w = T.mov.notna(); n = q.transform("count") - w; T["am"] = np.where(n >= 5, (q.transform("sum") - T.mov.fillna(0)) / n, np.nan); T = T.sort_values(["sym", "h", "dia"]).reset_index(drop=True); T["amp"] = np.nan
        for _, x in T.groupby(["sym", "h"]): a, de = x.am.to_numpy(), (x.desc & x.am.notna()).to_numpy(); T.loc[x.index, "amp"] = [W.lug(a[j], a[:j][de[:j]]) for j in range(len(x))]
        Y = T[~T.sym.isin(VB.FUERA) & (T.tr <= .25) & (T.mov >= .5) & (T.amp >= .67)]; Y = Y[~Y.desc].copy(); Y["pr"] = Y.tr - Y.mov - Y.amp
        # sin precio en la primera hora, vale la siguiente
        Y = pd.concat(p.map(VB.precio, [(s, x, d) for s, x in Y.groupby("sym")])); sin = int(Y.b2.isna().sum()); Y = Y[Y.b2.notna()].sort_values(["sym", "dia", "h"]).drop_duplicates(["sym", "dia"]).sort_values(["dia", "h", "pr"]).groupby("dia").head(2)
    A = pd.read_csv(DIR / "OPS_LECTURA.csv.gz"); A = A[A.dos]; J = A.merge(Y, left_on=["sym", "fecha"], right_on=["sym", "dia"], how="outer", suffixes=("", "_2")); b = J.dropna(subset=["fecha", "dia"]); r = dict(motor=len(A), a_mano=len(Y), sin_precio_de_entrada=sin, en_comun=len(b), distinta_hora=int((b.ent != (b.h + 6) * 60).sum()), distinto_lado=int((b.g != b.g2).sum()), mayor_diferencia_R=round(float((b.bruto - b.b2 / .5).abs().max()), 6), bruto_motor=round(float(A.bruto.mean()), 4), bruto_a_mano=round(float(Y.b2.mean() / .5), 4)); print(r); (DIR / "VERIFICACION.json").write_text(json.dumps(r, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
