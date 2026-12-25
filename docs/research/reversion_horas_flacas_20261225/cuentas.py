"""N2 en dólares con 1 MES (y MES+MNQ), correlación con ORB y metales, y aporte en Lucid Flex 50K con la capa del canon. Uso: cuentas.py <canon.npz>."""
from base import *
VAL = dict(ES=5., NQ=2., YM=.5, RTY=5.); B = pd.read_pickle(TMP / "n2.pkl"); D = RAIZ / "docs/research"; L = []
for s, b in B.groupby("sym"):
    p = panel(s); fr = b.cpts * VAL[s]; esc = np.nanmedian(p.O[-1]) / b.ent * VAL[s]; peor = np.array([np.nanmin(np.r_[0, (l * (np.r_[p.L[i, a - M0:z - M0], p.H[i, a - M0:z - M0]] - e))]) for i, a, z, e, l in zip(b.i, b.me, b.ms, b.ent, b.lado)])
    L.append(pd.DataFrame(dict(sym=s, fecha=b.ses, lado=b.lado, real=b.pts * VAL[s] - fr, bruto=b.pts * esc, neto=b.pts * esc - fr, minimo=peor * esc - fr)))
U = pd.concat(L); R = U[U.fecha > 20190101]; mes = (np.array([a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC" for x in pd.bdate_range("2019-01-01", "2026-07-31")]).sum()) / 21; print("meses DESC desde 2019:", round(mes, 1), "| nominal del día, USD por micro")
for n, x in list(R.groupby("sym")) + [("compras ES", R[(R.sym == "ES") & (R.lado > 0)])]: c = x.sort_values("fecha").real.cumsum(); print(n, "ops/mes", round(len(x) / mes, 2), "media", round(x.real.mean(), 1), "desvío", round(x.real.std()), "peor caída", round((c - c.cummax()).min()), "peor recorrido", round(x.minimo.min()))
Y = {k: U[U.sym.isin(l)].groupby("fecha")[["bruto", "neto", "minimo"]].sum() for k, l in dict(E=["ES"], Q=["ES", "NQ"]).items()}; Y["E"].round(2).to_csv(AQUI / "SERIE_N2_MES.csv")
Z = dict(np.load(sys.argv[1])); cal = Z["cal"]; q = lambda x: x.reindex(cal).fillna(0); O = q(pd.read_csv(D / "canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto); M = q(pd.read_csv(D / "futuros_flujos_hora_fija_20261225/R2_SERIE_METALES_NOCHE.csv").set_index("fecha").neto); T3 = pd.Series(Z["T_p"] + Z["R_p"] + Z["Z_p"], cal)
print("calendario", cal[0], cal[-1], "| corr de 1 MES con ORB", round(q(Y["E"].neto).corr(O), 3), "metales", round(q(Y["E"].neto).corr(M), 3), "T+R+Z", round(q(Y["E"].neto).corr(T3), 3)); a = set(Y["E"].index) & set(M[M != 0].index); print("noches comunes con metales", len(a), "de", Y["E"].index.isin(cal).sum())
for n, y in Y.items(): d = y.reindex(cal); Z[n + "_p"] = np.nan_to_num(d.neto.to_numpy()); Z[n + "_lo"] = np.minimum(np.nan_to_num(d.minimo.to_numpy()), 0)
np.savez(TMP / "canon_n2.npz", **Z); C0 = D / "canon_props_intradia_20261225"; sys.path.insert(0, str(C0)); sys.argv = ["correr.py", str(TMP / "canon_n2.npz"), "nada"]
import correr as C
C.CES.update({"T+R+Z+MES": ["T", "R", "Z", "E"], "T+R+Z+MES+MNQ": ["T", "R", "Z", "Q"], "solo MES": ["E"], "solo MES+MNQ": ["Q"]}); C.NOM[:] = list(C.CES); C.SER.update({k: C.series(v, v) for k, v in C.NIV.items()}); F = []
for ces in ("T+R+Z", "T+R+Z+MES", "T+R+Z+MES+MNQ", "solo MES", "solo MES+MNQ"):
    for v in ("medida", "mitad"): r = C.resumen(C.corre(dict(ces=ces, k=1, bols=500, pordia=10), v)[1::2]); F.append(dict(canasta=ces, nivel=v, neto12=round(r["neto12"]), med12=round(r["med12"]), P_perder12=round(r["P_perder12"], 2)))
F = pd.DataFrame(F); F.to_csv(AQUI / "T8_LUCID.csv", index=False); print(F.to_string(index=False))
