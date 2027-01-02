"""Controles finales: rango medio viejo tras un corte de bloque, y la regla base de metales con SIL y MHG medidos por hora."""
from base import *
from prueba import extra
B = pd.read_pickle(TMP / "n2.pkl"); fr = {}
for s in FUT: q = pd.Series(pd.to_datetime(panel(s).ses.astype(str))); fr[s] = dict(zip(panel(s).ses, (q - q.shift(20)).dt.days <= 32))
F = []; k = np.array([fr[a][b] for a, b in zip(B.sym, B.ses)]); F += [fila(B[k], corte="N2 con las 20 sesiones previas seguidas") | extra(B[k]), fila(B[~k], corte="N2 resto") | extra(B[~k])]
A = pd.read_pickle(TMP / "ops.pkl")["N1"]; k = np.array([fr[a][b] for a, b in zip(A.sym, A.ses)]); x = A[k & (A.clase != "metales") & (A.ses // 10000 % 2 == 0)]; F.append(fila(x, corte="N1 sin metales, pares, sesiones seguidas") | extra(x))
for K in (.2, .3, .5):
    d = pd.concat([golpe(panel(s), -355, 115, K, 120) for s in CLASE["metales"]]); F += [fila(d, corte=f"base metales K {K}") | extra(d), fila(d[d.ses > 20190101], corte=f"base metales K {K} 2019+") | extra(d[d.ses > 20190101])]
    if K == .2: F += [fila(x[x.ses > 20190101], corte=f"base {s} 2019+") | extra(x[x.ses > 20190101]) for s, x in d.groupby("sym")]
T = pd.DataFrame(F); T.to_csv(AQUI / "T9_CONTROLES.csv", index=False); pd.set_option("display.width", 220); print(T.to_string(index=False))
