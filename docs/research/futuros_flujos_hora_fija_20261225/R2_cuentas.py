"""Aporte del límite nocturno en metales (M) a la canasta T+R+Z en Lucid Flex 50K, con la capa del canon. USD por micro (MGC, SIL, MHG) al precio actual; costo adverso COMPLETO, aunque la entrada es con límite.
Uso: R2_cuentas.py <series.npz del canon> [GC,HG [stop en ATR]]."""
import warnings; warnings.filterwarnings("ignore")
from R2_remate_e import *

CAN = "/home/user/EdgeLab/docs/research/canon_props_intradia_20261225"; pd.set_option("display.width", 230); VAL = {"GC": 10., "SI": 1000., "HG": 2500.}


CUAL, TOPE = (sys.argv[2].split(",") if len(sys.argv) > 2 else list(VAL)), (float(sys.argv[3]) if len(sys.argv) > 3 else 9.)   # mercados y stop en ATR (9 = sin stop)


def usd(s):
    p = panel(s); d = lim2(s); f0 = np.nanmedian(p.P[-1]); i = np.searchsorted(p.ses, d.ses.to_numpy()); e0 = p.px(-355)[i]; ent = e0 - d.lado.to_numpy() * .2 * p.u[i]; esc = f0 / ent * VAL[s]; fr = costos.friccion_rt_puntos(MICRO[s], "adverso") * VAL[s]
    peor = np.array([np.nanmin(np.r_[0, l * (p.P[a, m - M0:120 - M0] - e)]) for a, m, e, l in zip(i, d["min"], ent, d.lado)])
    u = p.u[i]; toca = peor <= -TOPE * u; pt = np.where(toca, -(TOPE + .02) * u, d.pts.to_numpy()); peor = np.where(toca, -(TOPE + .02) * u, peor); a = pd.Series(pt / u - d.full.to_numpy()); print(s, "stop", TOPE, "salta", round(toca.mean(), 2), "neto ATR a costo completo", round(a.mean(), 3), "t", round(a.mean() / a.std() * len(a) ** .5, 2)); d = d.assign(pts=pt)
    return pd.DataFrame(dict(fecha=d.ses.to_numpy(), sym=s, bruto=d.pts.to_numpy() * esc, neto=d.pts.to_numpy() * esc - fr, minimo=peor * esc - fr))


M3 = pd.concat([usd(s) for s in CUAL]); print(M3.groupby("sym")[["bruto", "neto", "minimo"]].agg(["mean", "std", "min"]).round(1).to_string()); print("costo adverso USD:", {s: round(costos.friccion_rt_puntos(MICRO[s], "adverso") * v, 1) for s, v in VAL.items()})
Y = M3.groupby("fecha")[["bruto", "neto", "minimo"]].sum(); len(sys.argv) > 2 or Y.round(2).to_csv(AQUI / "R2_SERIE_METALES_NOCHE.csv")
O = pd.read_csv("/home/user/EdgeLab/docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto; Z = dict(np.load(sys.argv[1])); cal = Z["cal"]; T3 = pd.Series(Z["T_p"] + Z["R_p"] + Z["Z_p"], cal)
x = Y.neto.reindex(cal).fillna(0); y = pd.read_csv(AQUI / "SERIE_YEN_25_Y_ULTIMO.csv").groupby("fecha").neto.sum().reindex(cal).fillna(0)
print("2019+: noches", (Y.index >= 20190101).sum(), "neto medio", round(Y.neto[Y.index >= 20190101].mean(), 1), "| corr ORB", round(x.corr(O.reindex(cal).fillna(0)), 3), "T+R+Z", round(x.corr(T3), 3), "yen", round(x.corr(y), 3))
for n, m in (("M", 1), ("N", 2)): d = Y.reindex(cal); Z[n + "_p"] = np.nan_to_num(d.neto.to_numpy()) * m; Z[n + "_lo"] = np.minimum(np.nan_to_num(d.minimo.to_numpy()), 0) * m
np.savez(N3 / "canon_mas2.npz", **Z); sys.path.insert(0, CAN); sys.argv = ["correr.py", str(N3 / "canon_mas2.npz"), "nada"]
import correr as C
C.CES.update({"T+R+Z+M": "TRZM", "T+R+Z+2M": "TRZN", "M": "M", "2M": "N"}); C.NOM[:] = list(C.CES); C.SER.update({k: C.series(v, v) for k, v in C.NIV.items()}); R = []
for ces in ("T+R+Z", "T+R+Z+M", "T+R+Z+2M", "M", "2M"):
    for k, b in ((1, 500), (5, 2500)):
        for v in ("medida", "mitad"): r = C.resumen(C.corre(dict(ces=ces, k=k, bols=b, pordia=10), v)[1::2]); R.append(dict(canasta=ces, cuentas=k, nivel=v, neto12=round(r["neto12"]), med12=round(r["med12"]), P_perder12=round(r["P_perder12"], 2), neto24=round(r["neto24"])))
T = pd.DataFrame(R); T.to_csv(AQUI / f"R2_CUENTAS_{'_'.join(CUAL)}_{TOPE:g}.csv", index=False); print(T.to_string(index=False))
