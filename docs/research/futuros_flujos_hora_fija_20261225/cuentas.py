"""Aporte de fin de mes en divisas (F) y del gas tras la liquidación (G) a la canasta T+R+Z en Lucid Flex 50K, con la capa de canon_props_intradia (rotacion.py, correr.py).
Uso: cuentas.py <series.npz del canon>. USD por micro al precio actual. Costo adverso del contrato grande dividido 10 (el micro no está medido)."""
import sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
from flujos import *
from tanda3 import finmes
CAN = "/home/user/EdgeLab/docs/research/canon_props_intradia_20261225"; pd.set_option("display.width", 230)
VAL = {"6E": 125000., "6B": 62500., "NG": 10000.}


def tramo(p, ent, sal, lado):
    """USD por micro (contrato / 10), neto y peor momento, a precio actual."""
    ref = np.nanmedian(p.P[-1]); e = p.px(ent); x = p.px(sal); k = (lado != 0) & np.isfinite(e) & np.isfinite(x) & ~p.mala & np.isfinite(p.u); f = ref / e * VAL[p.sym] / 10; fr = costos.friccion_rt_puntos(p.sym, "adverso") * VAL[p.sym] / 10
    W = p.P[:, ent - M0: sal - M0] - e[:, None]; W = np.where(lado[:, None] > 0, W, -W); peor = np.nanmin(np.where(np.isfinite(W), W, 0), 1)
    return pd.DataFrame(dict(fecha=p.ses, bruto=lado * (x - e) * f, neto=lado * (x - e) * f - fr, minimo=peor * f - fr, atr=lado * (x - e) / p.u))[k].set_index("fecha")


def gas(p, u=.8):
    m = (p.px(1012, 3) - p.px(870)) / p.u; m = np.where(np.isfinite(m), m, (p.px(1005) - p.px(870)) / p.u); sd = pd.Series(m).shift(1).rolling(60, min_periods=30).std().to_numpy(); z = m / sd
    sig = pd.Series(np.where(np.abs(z) > u, np.sign(z), 0)).shift(1).fillna(0).to_numpy(); ayer = np.r_[False, p.ses[:-1] == [int((x - pd.offsets.BDay(1)).strftime("%Y%m%d")) for x in p.q[1:]]]
    return np.where(ayer & ~np.r_[True, p.mala[:-1]], sig, 0)


a = pd.Series(acciones_mes()); FX = []
for s in ("6E", "6B"):
    p = panel(s); v = a.reindex(p.ses).to_numpy(); FX.append(tramo(p, -355, 660, np.where((habil_desde_fin(p) == 1) & (np.abs(v) > 1), np.sign(np.nan_to_num(v)), 0)))
F = pd.concat(FX).groupby(level=0).sum(); p = panel("NG"); G = tramo(p, -330, 865, gas(p))
t = lambda x: round(x.mean() / x.std() * len(x) ** .5, 2)
for n, d in (("F (1 M6E + 1 M6B)", F), ("G (1 MNG)", G)):
    for q, x in (("todo", d), ("2019+", d[d.index >= 20190101]), ("impares", d[d.index // 10000 % 2 == 1]), ("pares", d[d.index // 10000 % 2 == 0])):
        print(n, q, "ops", len(x), "USD bruto", round(x.bruto.mean(), 1), "neto", round(x.neto.mean(), 1), "t", t(x.neto), "ATR bruto", round((x.atr / (2 if n[0] == "F" else 1)).mean(), 3), "desvío USD", round(x.neto.std(), 0), "peor mínimo", round(x.minimo.min(), 0))
Y = pd.read_csv(AQUI / "SERIE_YEN_25_Y_ULTIMO.csv").groupby("fecha")[["bruto", "neto", "minimo"]].sum()                      # 1 contrato entero de 6J
F.round(2).to_csv(AQUI / "SERIE_FINMES_FX.csv"); G.round(2).to_csv(AQUI / "SERIE_GAS.csv")
O = pd.read_csv("/home/user/EdgeLab/docs/research/canasta_propia_intradia_20261225/SERIE_DIARIA_ORB.csv").set_index("fecha").neto; Z = dict(np.load(sys.argv[1])); cal = Z["cal"]; T3 = pd.Series(Z["T_p"] + Z["R_p"] + Z["Z_p"], cal)
for n, d in (("F", F), ("G", G), ("Y", Y)):
    x = d.neto.reindex(cal).fillna(0); print("corr", n, "con ORB", round(x.corr(O.reindex(cal).fillna(0)), 3), "con T+R+Z", round(x.corr(T3), 3), "| sólo días en común con ORB", len(d.index.intersection(O.index)))
MULT = {"F": 5, "G": 2, "Y": 1, "V": 2}                                                # micros: 5 M6E + 5 M6B; 2 MNG
for n, d in (("F", F), ("G", G), ("Y", Y), ("V", Y)):
    x = d.reindex(cal); Z[n + "_p"] = np.nan_to_num(x.neto.to_numpy()) * MULT[n]; Z[n + "_lo"] = np.minimum(np.nan_to_num(x.minimo.to_numpy()), 0) * MULT[n]
np.savez(N3 / "canon_mas.npz", **Z); sys.path.insert(0, CAN); sys.argv = ["correr.py", str(N3 / "canon_mas.npz"), "nada"]
import correr as C
C.CES.update({"T+R+Z+F": "TRZF", "T+R+Z+G": "TRZG", "T+R+Z+F+G": "TRZFG", "F+G": "FG", "T+R+Z+Y": "TRZY", "T+R+Z+2Y": "TRZV", "T+R+Z+2Y+F": "TRZVF", "Y": "Y", "2Y": "V"}); C.NOM[:] = list(C.CES); C.SER.update({k: C.series(v, v) for k, v in C.NIV.items()})
R = []
for ces in ("T+R+Z", "T+R+Z+F", "T+R+Z+G", "T+R+Z+F+G", "F+G", "T+R+Z+Y", "T+R+Z+2Y", "T+R+Z+2Y+F", "2Y"):
    for k, b in ((1, 500), (5, 2500)):
        for v in ("medida", "mitad"): r = C.resumen(C.corre(dict(ces=ces, k=k, bols=b, pordia=10), v)[1::2]); R.append(dict(canasta=ces, cuentas=k, nivel=v, neto12=round(r["neto12"]), med12=round(r["med12"]), P_perder12=round(r["P_perder12"], 2), neto24=round(r["neto24"])))
T = pd.DataFrame(R); T.to_csv(AQUI / "T7_CUENTAS.csv", index=False); print(T.to_string(index=False))
