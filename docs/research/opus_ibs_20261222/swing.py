"""Paso 4: IBS swing original contra otras salidas, tamaños y volatilidad (compra 15:55, sale 15:55). Uso: python swing.py <carpeta_temporal>"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk.senales import MICRO
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado
D = Path(sys.argv[1]); IND = ["ES", "NQ", "YM", "RTY"]; sh = lambda m: m.mean() / m.std(ddof=1) * 12 ** .5; TOPE = 5
X = {}
for s in IND:
    d = pd.read_parquet(D / f"DIAS_{s}.parquet"); d["ibs"] = (d.c - d.l55) / (d.h55 - d.l55).where(d.h55 > d.l55); d["u"] = (d.h - d.l).rolling(20, min_periods=10).mean().shift(1)
    malo = ~d.contigua | d.empalme; d["ok"] = ~pd.concat([malo.shift(-i, fill_value=True) for i in range(1, TOPE + 1)], axis=1).any(axis=1)      # ventana entera sin hueco ni empalme (calendario)
    lim = lambda k: malo.rolling(k, min_periods=k).max() == 0
    d["sma5"] = d.c.rolling(5).mean().where(lim(4)); d["sma20"] = d.c.rolling(20).mean().where(lim(19)); d["hp"] = d.h55.shift(1); d["dc"] = ((d.c - d.c.shift(1)) / d.u).where(~malo); d["amp"] = (d.h55 - d.l55) / d.u
    X[s] = d.reset_index(drop=True)
def correr(ent, sal, tope=TOPE, peso=None, stop=None, suma=0.0, meses=None):
    """ent(d) → booleano; sal(d, i, j) → sale en el cierre j. `stop`: orden a `stop` unidades (mínimo de la sesión; con hueco, aproximado al nivel). `suma`: agrega esa fracción si al día siguiente cierra más abajo."""
    T = []
    for s in IND:
        d = X[s]; e = (ent(d) & d.ok & d.u.notna()).to_numpy(); c = d.c.to_numpy(); u = d.u.to_numpy(); ls = np.fmin(d.ls.to_numpy(), d.l.to_numpy()); w = peso(d).fillna(0).to_numpy() if peso else np.ones(len(d)); f = costos.friccion_rt_puntos(MICRO[s], "base"); i = 0; lib = -1
        for i in np.flatnonzero(e):
            if i < lib or not w[i] > 0: continue
            px = None; extra = 0.0
            for j in range(i + 1, i + tope + 1):
                if stop and ls[j] <= c[i] - stop * u[i]: px = min(c[i] - stop * u[i], d.o1830.to_numpy()[j] if np.isfinite(d.o1830.to_numpy()[j]) else np.inf); break
                if not np.isfinite(c[j]): continue
                if suma and j == i + 1 and c[j] < c[i] and not sal(d, i, j): extra = suma; ce = c[j]
                if j == i + tope or sal(d, i, j): px = c[j]; break
            if px is None: continue
            g = (px - c[i]) / u[i]; g2 = extra * (px - ce) / u[i] if extra else 0.0; T.append((s, d.ses[i], d.ses[j], j - i, w[i] * (g + g2), w[i] * (g + g2 - (1 + extra) * f / u[i]), w[i])); lib = j
    return pd.DataFrame(T, columns=["m", "f", "fs", "dias", "bruto", "neto", "w"])
C = {s: (X[s].c.to_numpy(), X[s].ibs.to_numpy(), X[s].hp.to_numpy(), X[s].sma5.to_numpy()) for s in IND}
def k(d): return next(s for s in IND if X[s] is d)
ibs_s = lambda q: (lambda d, i, j: C[k(d)][1][j] > q)
SAL = dict(ORIG=ibs_s(.5), IBS70=ibs_s(.7), IBS80=ibs_s(.8), MAXPREV=lambda d, i, j: C[k(d)][0][j] > C[k(d)][2][j], GANA=lambda d, i, j: C[k(d)][0][j] > C[k(d)][0][i], SMA5=lambda d, i, j: C[k(d)][0][j] > C[k(d)][3][j], FIJA1=lambda d, i, j: True, FIJA2=lambda d, i, j: j - i >= 2, FIJA3=lambda d, i, j: j - i >= 3, FIJA5=lambda d, i, j: False)
V = {}
for t in (10, 20):
    e = lambda d, t=t: d.ibs < t / 100
    for n, s in SAL.items(): V[f"IBS{t}_{n}"] = (e, s, {})
    V[f"IBS{t}_ORIG_STOP15"] = (e, SAL["ORIG"], dict(stop=1.5)); V[f"IBS{t}_ORIG_STOP25"] = (e, SAL["ORIG"], dict(stop=2.5))
    V[f"IBS{t}_ORIG_SUMA1"] = (e, SAL["ORIG"], dict(suma=1.0)); V[f"IBS{t}_MAXPREV_SUMA1"] = (e, SAL["MAXPREV"], dict(suma=1.0))
    for n, p in dict(CAIDA=lambda d: (-d.dc).clip(0, 2), AMPL=lambda d: d.amp.clip(.25, 2), AMPL_ALTA=lambda d: (d.amp > 1).astype(float), AMPL_BAJA=lambda d: (d.amp <= 1).astype(float), SOBRE20=lambda d: (d.c > d.sma20).astype(float), BAJO20=lambda d: (d.c < d.sma20).astype(float), PROF=lambda d, t=t: (1.5 - d.ibs / (t / 100)).clip(0, 1.5)).items(): V[f"IBS{t}_ORIG_{n}"] = (e, SAL["ORIG"], dict(peso=p))
R = {n: correr(*v[:2], **v[2]) for n, v in V.items()}; dias = np.unique(np.concatenate([X[s].ses for s in IND])); meses = np.unique(dias // 100); nm = np.array([len(IND) if a >= 201707 else 3 for a in meses]); MM = {}; out = {}
for n, T in R.items():
    m = T.assign(me=T.fs // 100).groupby("me").neto.sum().reindex(meses, fill_value=0).to_numpy() / nm; MM[n] = m; r = lambda x: round(float(x), 3)
    out[n] = dict(ops=len(T), ops_mes=r(len(T) / len(meses)), dias=r(T.dias.mean()), bruto=r(T.bruto.mean()), neto=r(T.neto.mean()), por_dia=r(T.neto.sum() / (T.dias * T.w).sum()), R_mes=r(m.mean()), sharpe=r(sh(m)), sh_no3=r(sh(np.sort(m)[:-3])), sh22=r(sh(m[meses >= 202201])), mdd=r(mdd_acumulado(m)), ret_mdd=r(m.mean() * 12 / mdd_acumulado(m)), peor=r(m.min()), p=round(bootstrap_p_mensual(m), 4))
for n in out:
    b = MM[n[:5] + "_ORIG"]; x = MM[n] / MM[n].std() * b.std(); out[n]["dif_vol"] = round(float((x - b).mean()), 3)      # misma volatilidad que la original
    if n[5:] != "_ORIG": out[n]["p_dif"] = round(bootstrap_p_mensual(x - b), 3)
K = [n for n in out if "p_dif" in out[n]]
for n, q in zip(K, bh_fdr([out[n]["p_dif"] for n in K])[1]): out[n]["q_dif"] = round(q, 3)
Path(__file__).with_name("RESULTADOS_SWING.json").write_text(json.dumps(out, indent=0), encoding="utf-8"); pd.set_option("display.width", 250); print(pd.DataFrame(out).T.to_string())
