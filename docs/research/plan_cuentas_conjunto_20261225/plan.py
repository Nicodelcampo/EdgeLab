"""Suma las cajas de `flujos.py` según 15 planes por capital. No decide nada de reglas de cuenta: sólo qué se compra con lo cobrado.
Uso: INTA=<temporal> python plan.py"""
import os
from pathlib import Path

import numpy as np
import pandas as pd
from numba import njit

A = Path(__file__).resolve().parent; T0 = Path(os.environ["INTA"]); EUR = 1.17
P_HY = np.array([129., 299., 499., 749.]); K_HY = np.array([10., 25., 50., 100.]) * 1000; F1 = {10: 79 * EUR, 25: 199 * EUR, 50: 319 * EUR, 100: 499 * EUR}
CRECE = {"guardar": 0, "más Lucid": 1, "crecer": 2, "crecer, mitad a propio": 3}
# arranques: Lucid (cuentas, USD), Hyro (tamaño, USD), FTMO (tamaño, USD)
ARR = {500: {"L": ((1, 500), 0, 0), "H": (0, (0, 500), 0), "F": (0, 0, (10, 500)), "LH": ((1, 300), (0, 200), 0), "LHF": ((1, 200), (0, 150), (10, 150))},
       1000: {"L": ((2, 1000), 0, 0), "H": (0, (1, 1000), 0), "F": (0, 0, (25, 1000)), "LH": ((1, 500), (0, 500), 0), "LHF": ((1, 400), (0, 300), (10, 300))},
       2000: {"L": ((4, 2000), 0, 0), "H": (0, (2, 2000), 0), "F": (0, 0, (50, 2000)), "LH": ((2, 1000), (1, 1000), 0), "LHF": ((2, 1000), (0, 500), (10, 500))},
       5000: {"L": ((10, 5000), 0, 0), "H": (0, (3, 5000), 0), "F": (0, 0, (100, 5000)), "LH": ((5, 2500), (2, 2500), 0), "LHF": ((5, 2500), (2, 1500), (50, 1000))}}
NOM = {"L": "Lucid", "H": "Hyro", "F": "FTMO", "LH": "Lucid+Hyro", "LHF": "Lucid+Hyro+FTMO", "P": "todo propio"}
PLANES = [("L", "guardar"), ("H", "guardar"), ("F", "guardar"), ("P", "guardar"), ("LH", "guardar"), ("LHF", "guardar"), ("L", "más Lucid"), ("L", "crecer"), ("L", "crecer, mitad a propio"), ("H", "crecer"), ("H", "crecer, mitad a propio"),
          ("LH", "crecer"), ("LH", "crecer, mitad a propio"), ("LHF", "crecer"), ("LHF", "crecer, mitad a propio")]
# «crecer»: (0, n) tener n Lucid; (1, t) tener Hyro de tamaño t
ORDEN = np.array([[0, 1], [1, 0], [0, 2], [1, 1], [0, 3], [1, 2], [0, 4], [0, 5], [1, 3]])


@njit(cache=False)
def caja(LU, HY, FX, OW, capital, l0, h0, fsal, fpre, fcom, modo, pl, rl, fin_l, fin_h, largo, rep, orden, ph, kh):
    """LU, HY [arranque, fin, camino, (cobrado, compras, cortes, devueltas)]; FX [fin, camino, ...]. l0 = (cuentas, pruebas por cuenta, gasto sobrante).
    Lugares: 0 a 11 Lucid, 12 Hyro. rl: reserva por cada Lucid nueva. fin_*: paso en que la firma cierra. largo: pasos. rep: lo que se guarda antes de mandar a propio."""
    N = LU.shape[2]; out = np.zeros((N, 11)); Q = 13
    for n in range(N):
        viva = np.zeros(Q, np.bool_); s0 = np.zeros(Q, np.int64); k = np.zeros(Q); a = np.zeros(Q); cv = np.zeros(Q); gv = np.zeros(Q); co = np.zeros(Q); tam = 0
        pozo = 0.0; propio = 0.0; cob = 0.0; gas = 0.0; mn = 0.0; prim = -1.0; fc = 0.0; fg = 0.0; mxl = 0.0; mxh = 0.0; resv = 0.0
        if l0[0] > 0: viva[0] = True; k[0] = l0[0]; a[0] = l0[1]; resv += k[0] * a[0] * pl
        if h0[1] > 0: viva[12] = True; k[12] = 1; tam = int(h0[0]); a[12] = h0[1]; resv += a[12] * ph[tam]
        quieto = capital - resv - fcom * fpre
        if l0[0] == 0 and h0[1] == 0 and fcom == 0: propio = capital; quieto = 0.0
        ini_propio = propio
        for e in range(1, largo + 1):
            propio *= OW[e, n] / OW[e - 1, n]; entra = 0.0; corte = -1
            for q in range(Q):
                if not viva[q]: continue
                x = LU[s0[q], e, n] if q < 12 else HY[s0[q], e, n]; pre = pl if q < 12 else ph[tam]; c = (x[0] * (1.0 if q < 12 else kh[tam]) + x[3] * pre) * k[q]; g = min(float(x[1]), a[q]) * pre * k[q]
                entra += c - cv[q]; gas += g - gv[q]; cv[q] = c; gv[q] = g
                if q < 12 and x[2] > co[q]: co[q] = x[2]; corte = q
                if x[1] > a[q]: viva[q] = False
            if fcom > 0: x = FX[e, n]; c = x[0] * fsal + x[3] * fpre; entra += c - fc; fc = c; gas += x[1] * fpre - fg; fg = x[1] * fpre
            if corte >= 0 and modo > 0:                                                 # pase a real: se cierran las otras Lucid; su reserva vuelve
                for q in range(12):
                    if viva[q] and q != corte: viva[q] = False; pozo += k[q] * a[q] * pl - gv[q]
            if e == fin_l:
                for q in range(12):
                    if viva[q]: viva[q] = False; pozo += k[q] * a[q] * pl - gv[q]
            if e == fin_h and viva[12]: viva[12] = False; pozo += a[12] * ph[tam] - gv[12]
            cob += entra
            if entra > 0 and prim < 0: prim = e
            if modo == 3: propio += entra / 2; pozo += entra / 2
            else: pozo += entra
            if modo > 0 and e < largo:
                lk = 0.0
                for q in range(12): lk += k[q] if viva[q] else 0.0
                i = 0
                while True:
                    if modo == 1:
                        que = 0; falta = lk < 5 and (fin_l < 0 or e < fin_l)
                        if not falta: break
                    else:
                        while i < len(orden):
                            if orden[i, 0] == 0 and lk < orden[i, 1] and (fin_l < 0 or e < fin_l): break
                            if orden[i, 0] == 1 and (not viva[12] or tam < orden[i, 1]) and (fin_h < 0 or e < fin_h): break
                            i += 1
                        if i == len(orden):
                            if pozo > rep: propio += pozo - rep; pozo = rep
                            break
                        que = orden[i, 0]
                    if que == 0:
                        lib = -1
                        for q in range(12):
                            if not viva[q]: lib = q; break
                        if pozo < rl or lib < 0: break
                        a[lib] = np.floor(rl / pl); pozo -= a[lib] * pl; viva[lib] = True; k[lib] = 1; s0[lib] = e; cv[lib] = 0; gv[lib] = 0; co[lib] = 0; lk += 1
                    else:
                        t = orden[i, 1]; dev = a[12] * ph[tam] - gv[12] if viva[12] else 0.0
                        if pozo + dev < 3 * ph[t]: break
                        pozo += dev - 3 * ph[t]; viva[12] = True; k[12] = 1; tam = t; a[12] = 3; s0[12] = e; cv[12] = 0; gv[12] = 0
            v = 0.0; lk = 0.0
            for q in range(Q):
                if viva[q]: v += a[q] * (pl if q < 12 else ph[tam]) * k[q] - gv[q]; lk += k[q] if q < 12 else 0
            mxl = max(mxl, lk); mxh = max(mxh, kh[tam] if viva[12] else 0.0)
            mn = min(mn, cob - gas - ini_propio); tot = pozo + v + propio + quieto
            if fcom > 0: tot += fcom * fpre - fg
            if e == min(13, largo): out[n, 0] = tot - capital; out[n, 9] = cob
            if e == largo: out[n, 1] = tot - capital
        out[n, 2] = -mn; out[n, 3] = prim; out[n, 4] = cob; out[n, 5] = gas; out[n, 6] = propio; out[n, 7] = mxl; out[n, 8] = mxh
    return out


def corre(D, cap, arr, modo, pl=97.6, rl=500., fin_l=-1, fin_h=-1, l10=True, rep=2000.):
    l, h, f = ARR[cap].get(arr, (0, 0, 0)); LU = D["lucid"]; l0 = np.zeros(2); h0 = np.zeros(2); FX = D["ftmo1"]; fs = fp = fc = 0.0
    if l: l0[:] = l[0], np.floor(l[1] / l[0] / pl)
    if h: h0[:] = h[0], np.floor(h[1] / P_HY[h[0]])
    if f: fp = F1[f[0]]; fc = float(min(8, np.floor(f[1] / fp))); fs = f[0] * 1000.; FX = D[f"ftmo{int(fc)}"]
    if l and l[0] == 10:                                                                # diez cuentas: corrida propia (tope de 5 fondeadas); se pasa como una sola
        LU = LU.copy(); LU[0] = D["l10"]; LU[0, :, :, 2] = 0; l0[:] = 1, np.floor(cap / pl)
        # cuenta como 5 para el orden de compras: no se compra otra Lucid mientras viva
    o = ORDEN if not (l and l[0] == 10) else np.array([[0, 1], [1, 0], [1, 1], [1, 2], [1, 3]]); m = CRECE[modo]
    if m == 1 and l and l[0] == 10: m = 0
    return caja(LU, D["hyro"], FX, D["propio"], float(cap), l0, h0, fs, fp, fc, m, pl, rl, fin_l, fin_h, 26, rep, o, P_HY, K_HY)


def res(x, pre=""):
    a, b = x[:, 0], x[:, 1]; c = x[:, 3] > 0; p5 = lambda y: np.sort(y)[:max(1, len(y) // 20)].mean()
    return {pre + "neto12": a.mean(), pre + "med12": np.median(a), pre + "pierde12": (a < -1).mean(), pre + "peor5_12": p5(a), pre + "neto24": b.mean(), pre + "med24": np.median(b), pre + "pierde24": (b < -1).mean(), pre + "peor5_24": p5(b), pre + "mes_1er_cobro": np.median(x[c, 3]) * 28 / 30.4 if c.any() else np.nan,
            pre + "cobra24": c.mean(), pre + "puesta_media": x[:, 2].mean(), pre + "puesta_max": x[:, 2].max(), pre + "cobrado12": x[:, 9].mean(), pre + "cobrado24": x[:, 4].mean(), pre + "en_propio": x[:, 6].mean()}


def abre(uni, f, neg=""): z = np.load(T0 / f"F_{uni}_{f}{neg}.npz"); return {k: z[k].astype(np.float64) for k in z.files}


if __name__ == "__main__":
    NIV = {"entera": 1.0, "mitad": .5, "cuarto": .25, "cero": 0.0}; D = {k: abre("todo", v) for k, v in NIV.items()}; TA, TB = abre("tramos_a", .5), abre("tramos_b", .5); F = []
    for cap in ARR:
        for i, (arr, m) in enumerate(PLANES):
            r = dict(capital=cap, n=i + 1, arranque=NOM[arr], cobros=m)
            for k, d in D.items():
                x = corre(d, cap, arr, m)
                if k == "mitad": r["elige24"] = x[::2, 1].mean(); r["otra24"] = x[1::2, 1].mean()
                r |= res(x, k + "|")
            r["tramos_a24"], r["tramos_b24"] = corre(TA, cap, arr, m)[:, 1].mean(), corre(TB, cap, arr, m)[:, 1].mean(); F.append(r)
    T = pd.DataFrame(F).round(3); T.to_csv(A / "T1_PLANES.csv", index=False); pd.set_option("display.width", 260)
    print(T[["capital", "n", "arranque", "cobros", "elige24"] + ["mitad|" + c for c in ("neto12", "med12", "pierde12", "neto24", "med24", "pierde24", "peor5_24", "mes_1er_cobro", "puesta_media")] + ["cuarto|neto24", "cero|neto24", "cero|pierde24", "entera|neto24", "tramos_a24", "tramos_b24"]].round(2).to_string(index=False))
    for cap, g in T.groupby("capital"):
        for nom, q in (("todos", g), ("sin FTMO", g[~g.arranque.str.contains("FTMO")])):
            a, b = q.loc[q.tramos_a24.idxmax()], q.loc[q.tramos_b24.idxmax()]; print(cap, nom, "| recorte cruzado por tramos: dentro", round((a.tramos_a24 + b.tramos_b24) / 2), "fuera", round((a.tramos_b24 + b.tramos_a24) / 2), "| caminos: elegido", int(q.loc[q.elige24.idxmax()].n), "elige", round(q.elige24.max()), "informa", round(q.loc[q.elige24.idxmax()].otra24), "elegido con la otra", int(q.loc[q.otra24.idxmax()].n))
