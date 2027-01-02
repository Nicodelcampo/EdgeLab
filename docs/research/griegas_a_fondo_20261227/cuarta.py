"""K68: excluye — operaciones sin empalmes. ¿La gamma baja agrega algo a las reglas que siguen el movimiento? Por época, con controles y contra la gamma de otra fecha. Uso: cuarta.py CARPETA MEJORAR.pkl [proveedor]"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from reglas import AQUI, armar, cadenas, flujos, mercados, t_dia
from puntaje import pendiente
from segunda import puesto
from edgelab.sdk import senales as S


PROV = sys.argv[3:] == ["proveedor"]          # la gamma neta calculada por el proveedor, para ver si el signo cambia algo


def main():
    D = Path(sys.argv[1]); MM = mercados(); Z = cadenas(D); X = pd.read_pickle(sys.argv[2]); X = X[X.clase == "seguidora"]; K = []; cv = S._cboe().vix_close.dropna()
    for s, M in MM.items():
        a, C, u, pc, pos, ok = armar(s, M, Z[s]); f = flujos(Z[s], pos, {t: u(t) / pc - 1 for t in (630, 840, 900, 930)}); m20 = pd.Series(np.where(M.empalme, 0, np.nan_to_num(M.ultimo(960) - M.previo(M.ultimo(960))))).rolling(20).sum().shift(1).to_numpy() / a
        K.append(pd.DataFrame(dict(mercado=s, fecha=M.ses, gamma=puesto(np.where(ok, f["otros"][:, 6] if PROV else f["gamma", "previo"], np.nan)), t20=puesto(m20), vixp=S._de_la_vispera(M, cv.rolling(250, min_periods=120).rank(pct=True)))))
    K = pd.concat(K); X = X.merge(K, on=["mercado", "fecha"], how="left").dropna(subset=["gamma", "t20", "vixp"]); X["neto"] = X.R - X.costoR; F = []
    def con(z, L):
        q = z[["R"] + L].sub(z.groupby("regla")[["R"] + L].transform("mean")); y = q[L].to_numpy(); b = np.linalg.lstsq(y, q.R.to_numpy(), rcond=None)[0]; V = np.linalg.inv(y.T @ y); G = pd.DataFrame(y * (q.R.to_numpy() - y @ b)[:, None]).groupby(z.fecha.to_numpy()).sum().to_numpy(); return b, b / np.sqrt(np.diag(V @ (G.T @ G) @ V))
    for e, q in (("todo", X.fecha > 0), ("antes de 2018", X.fecha < 20180101), ("2018-2021", X.fecha.between(20180101, 20211231)), ("2022+", X.fecha >= 20220101), ("sin R ni FRANKLIN_ES", ~X.regla.isin(["R", "FRANKLIN_ES"]))):
        z = X[q]; b, t = con(z, ["gamma"]); c, w = con(z, ["gamma", "t20", "vixp"]); y = z[z.puntaje.notna()]; d, v = con(y, ["gamma", "puntaje"]); alta = z.gamma > 2 / 3; r = z.assign(alta=alta).groupby(["regla", "alta"]).neto.mean().unstack().dropna(); F.append(dict(etapa=e, ops=len(z), gamma=b[0], t=t[0], con_vix_y_tendencia=c[0], t_c=w[0], t_tendencia=w[1], t_vix=w[2], t_con_puntaje=v[0], neto_gamma_alta=z.neto[alta].mean(), t_alta=t_dia(z.neto[alta], z.fecha[alta]), neto_resto=z.neto[~alta].mean(), t_resto=t_dia(z.neto[~alta], z.fecha[~alta]), reglas_mejores=f"{int((r[False] > r[True]).sum())}/{len(r)}"))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / f"GAMMA_EN_SEGUIDORAS{'_PROVEEDOR' * PROV}.csv", index=False); pd.set_option("display.width", 260, "display.max_columns", 30); print(F.round(3).to_string())
    g = np.random.default_rng(5); real = X.neto[X.gamma > 2 / 3].mean() - X.neto[X.gamma <= 2 / 3].mean(); az = []; por = {s: k.dropna(subset=["gamma"]).set_index("fecha").gamma for s, k in K.groupby("mercado")}; fe = np.unique(K.fecha)
    for _ in range(300):
        c = int(g.integers(60, len(fe) - 60)); mp = dict(zip(fe, np.roll(fe, c))); o = X.fecha.map(mp); v = np.concatenate([por[s].reindex(o[X.mercado == s]).to_numpy() for s in por]); i = np.concatenate([X.index[X.mercado == s] for s in por]); v = pd.Series(v, index=i).reindex(X.index); az.append(X.neto[v > 2 / 3].mean() - X.neto[v <= 2 / 3].mean())
    print("alta menos resto", round(real, 4), "p contra gamma corrida", np.mean(np.array(az) <= real)); H = []
    for n, z in X.groupby("regla"): q = z.fecha >= 20180101; z = z[q]; w = z.gamma <= 2 / 3; sh = lambda y: (lambda d: d.mean() / d.std() * len(d) ** .5)(y.groupby(z.fecha).sum()); H.append(dict(regla=n, ops=len(z), neto=z.neto.mean(), t_todas=sh(z.neto), sin_gamma_alta=z.neto[w].mean(), ops_sin=int(w.sum()), t_sin=t_dia(z.neto[w], z.fecha[w]), sacadas=z.neto[~w].mean()))
    H = pd.DataFrame(H); H.round(4).to_csv(AQUI / f"GAMMA_POR_REGLA{'_PROVEEDOR' * PROV}.csv", index=False); print(H.round(3).to_string())


if __name__ == "__main__": main()
