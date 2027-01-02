"""K68: sin futuros. Las ocho tesis, versión por versión: cuánto dejan contra las demás acciones del mismo día, después de 20 pb de costo (como si se cubriera con el índice). Uso: tesis.py 1|3"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
AQUI = Path(__file__).parent
def medir(x, sem, a):
    w = pd.DataFrame(dict(x=x, s=sem)).groupby("s").x.agg(["sum", "size"]); m = x.mean(); t = m * len(x) / np.sqrt(((w["sum"] - m * w["size"]) ** 2).sum()); return dict(dias=len(x), neto=m, t=t, par=x[a % 2 == 0].mean(), impar=x[a % 2 == 1].mean(), sin5=np.sort(x)[:-5].mean(), a2003=x[a < 2010].mean(), a2010=x[(a >= 2010) & (a < 2018)].mean(), a2018=x[a >= 2018].mean(), dias_mes_2018=(a >= 2018).sum())
def main():
    pl = sys.argv[1]; z = np.load(f"/dev/shm/bnf/VIDA{pl}.npz"); F = pd.read_csv(f"/dev/shm/bnf/VIDA{pl}.csv"); D, N, dias, sem = z["D"].astype(float), z["N"], z["dias"], z["semana"]; meses = pd.Series(dias[(dias >= 20180101) & z["desc"]] // 100).nunique(); R = []
    for i in range(len(F)):
        q = np.isfinite(D[i])
        if q.sum() < 40: continue
        x = D[i][q] * 1e4 - 20; m = medir(x, sem[q], dias[q] // 10000); m["dias_mes_2018"] /= meses; madre = np.flatnonzero((F.tesis == F.tesis[i]) & (F.factores == 1))[0]; R.append(dict(tesis=F.tesis[i], tipo=F.tipo[i], factores=F.factores[i], condiciones=F.condiciones[i] if isinstance(F.condiciones[i], str) else "sólo el hecho", ops=int(N[i].sum()), **m, agrega=np.nanmean((D[i] - D[madre])[q]) * 1e4))
    R = pd.DataFrame(R); R.to_csv(AQUI / f"TESIS_{pl}.csv", index=False, float_format="%.2f"); pd.set_option("display.width", 260); pd.set_option("display.max_colwidth", 95); c = R[R.tipo == "con razón"]; print(c.drop(columns="tipo").round(1).to_string())
    print(R.groupby(["tipo", "factores"]).agg(reglas=("neto", "size"), neto=("neto", "median"), gana=("neto", lambda x: (x > 0).mean()), agrega=("agrega", "median"), t2=("t", lambda x: (x > 2).mean())).round(2))
if __name__ == "__main__": main()
