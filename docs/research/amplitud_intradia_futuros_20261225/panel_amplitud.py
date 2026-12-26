"""Amplitud interna de miles de acciones cada 5 minutos, por día DESC. Lee r_AAAAMM.npz (de `acciones_en_juego_intradia_20261225/extraer.py`).

Uso: python panel_amplitud.py <carpeta n1> <eleccion|reserva> <salida.npz>
La columna k vale a las 09:30 + 5k: usa el precio de la primera operación desde ese minuto, así que se conoce UN minuto después.
Todo lo que normaliza (ATR, volumen medio, cierre previo) es de días anteriores."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/user/EdgeLab")
sys.path.insert(0, "/home/user/EdgeLab/docs/research/acciones_en_juego_intradia_20261225")
from edgelab.holdout import a5_bloque  # noqa: E402
import extraer as X  # noqa: E402

ETF = ("SPY", "QQQ", "IWM")
COLS = ("n", "ap_ig", "ay_ig", "tw_ig", "ap_dv", "ay_dv", "tw_dv", "r_ig", "r_dv", "ra_ig", "ra_dv", "rn_ig", "med_ig", "disp", "disp_iq",
        "corr", "conc10", "top10", "resto", "u30_ig", "chicas", "grandes", "spy_ap", "spy_ay", "fuerte_mas", "fuerte_menos")
FIJAS = ("rv5", "rv15", "rv30", "rv60", "rvpre", "gap_mas", "gap_menos", "gap_ig", "gap_dv", "sobre_ay", "ret_ay_ig")


def dia(x, g, spy):
    """x: 16 columnas del resumen; g: 78 precios relativos a la apertura (cada 5 min). Devuelve matriz 26 x 78 y los fijos."""
    N = len(x); r = g.astype(float) * X.U; r[g == -32768] = np.nan
    gap, atr, dv = x[:, 2], x[:, 3], x[:, 4]
    w = dv / dv.sum(); ra = (1 + r) * (1 + gap)[:, None] - 1
    tw = np.cumsum(r, 1) / np.arange(1, 79)                                    # precio medio del día (media de las lecturas de 5 min)
    z = r / atr[:, None]; M = np.full((len(COLS), 78), np.nan)
    ordd = np.argsort(-dv); t10 = ordd[:10]; ch, gr = ordd[-(N // 3):], ordd[:N // 3]
    sg = lambda a: np.where(a > 0, 1.0, np.where(a < 0, 0.0, 0.5))             # empate = medio
    M[0] = N; M[1] = sg(r).mean(0); M[2] = sg(ra).mean(0); M[3] = sg(r - tw).mean(0)
    M[4] = w @ sg(r); M[5] = w @ sg(ra); M[6] = w @ sg(r - tw)
    M[7] = r.mean(0); M[8] = w @ r; M[9] = ra.mean(0); M[10] = w @ ra; M[11] = np.clip(z, -5, 5).mean(0); M[12] = np.median(z, 0)
    M[13] = np.clip(z, -5, 5).std(0); q = np.percentile(z, [25, 75], axis=0); M[14] = (q[1] - q[0]) / 1.349
    d = np.diff(r, axis=1) / atr[:, None]                                      # tramos de 5 min
    for k in range(6, 78):
        y = d[:, :k]; s = y.std(1); ok = s > 0; y = (y[ok] - y[ok].mean(1, keepdims=True)) / s[ok, None]
        n = len(y); M[15, k] = (y.mean(0).var() - 1 / n) / (1 - 1 / n)         # correlación media entre pares
    c = w[:, None] * r; a = np.abs(c); tot = a.sum(0)
    with np.errstate(all="ignore"): M[16] = a[t10].sum(0) / tot
    M[17] = (w[t10] @ r[t10]) / w[t10].sum(); res = np.setdiff1d(np.arange(N), t10); M[18] = r[res].mean(0)
    u = r.copy(); u[:, 6:] = (1 + r[:, 6:]) / (1 + r[:, :-6]) - 1; M[19] = sg(u).mean(0)
    M[20] = r[ch].mean(0); M[21] = r[gr].mean(0); M[24] = (z > 0.5).mean(0); M[25] = (z < -0.5).mean(0)
    if spy is not None: M[22] = spy[0]; M[23] = spy[1]
    F = [*np.nanmedian(x[:, 5:10], 0), (gap > atr).mean(), (gap < -atr).mean(), gap.mean(), w @ gap, sg(gap).mean(), x[:, 15].mean()]
    return M, F


def main():
    n1, cual, sal = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
    bl = {"eleccion": X.ELECCION, "reserva": X.RESERVA}[cual]; fe, MM, FF, BL = [], [], [], []
    for b, (ini, fin) in enumerate(bl):
        for a, m in X.meses(ini, fin):
            f = n1 / f"r_{a}{m:02d}.npz"
            if not f.exists(): print("falta", f.name); continue
            z = np.load(f); tk, D, x, g = z["tk"], z["dia"], z["x"], z["g"][:, :78]
            for d in np.unique(D):
                assert a5_bloque(int(d)) == "DESC"
                i = np.flatnonzero(D == d); e = np.isin(tk[i], ETF); s = i[tk[i] == "SPY"]
                spy = None
                if len(s): rr = g[s[0]] * X.U; spy = (rr, (1 + rr) * (1 + x[s[0], 2]) - 1)
                j = i[~e]; j = j[np.isfinite(x[j, :5]).all(1) & (g[j] != -32768).all(1) & (np.char.find(tk[j].astype(str), ".") < 0)]
                if len(j) < 200: print("pocas", d, len(j)); continue
                M, F = dia(x[j].astype(float), g[j], spy); fe.append(int(d)); MM.append(M); FF.append(F); BL.append(b)
    np.savez_compressed(sal, fe=np.array(fe), M=np.array(MM, np.float32), F=np.array(FF, np.float32), bloque=np.array(BL), cols=np.array(COLS), fijas=np.array(FIJAS))
    print(cual, len(fe), "días", np.array(MM).shape, "acciones mediana", np.median(np.array(MM)[:, 0, 0]))


if __name__ == "__main__":
    main()
