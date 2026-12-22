"""Paso 5: ¿el IBS sólo paga tras un día amplio? Filtro por amplitud del día (rango 09:30-15:55 sobre su media de 20) y distancia al VWAP en ATR, por sesión y en swing.
Los disparos con giro existen para todos los días (fila NADA), así que toda señal diaria se mide sin recargar velas. Uso: python amplitud.py <carpeta_temporal>"""
import sys, json, contextlib, io
from pathlib import Path
import numpy as np, pandas as pd
import medir as Q
with contextlib.redirect_stdout(io.StringIO()): import swing as W
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado
D = Path(sys.argv[1]); O = Q.cargar(D); dias = np.sort(O.fecha.unique()); meses = np.unique(dias // 100)
O2 = pd.concat([pd.read_parquet(D / f"OPS2_{s}.parquet").assign(mercado=s) for s in Q.IND], ignore_index=True); act = lambda n: next(o for o in (O, O2) if (o.id == n).any()).pipe(lambda o: o[o.id == n]).pivot(index="fecha", columns="mercado", values="act").reindex(index=dias, columns=Q.IND).fillna(False).astype(bool)
G = {e: Q.paneles(O[O.id == f"IBS10__{e}"], dias) for e in ("S0", "S15", "G50")}
def vispera(col): return pd.DataFrame({s: pd.Series(np.r_[np.nan, W.X[s][col].to_numpy(float)[:-1]], W.X[s].ses).where(W.X[s].contigua.to_numpy()) for s in Q.IND}).reindex(index=dias, columns=Q.IND)
ibs, amp = vispera("ibs"), vispera("amp"); es = W.X["ES"]; r = es.c / es.c.shift(1) - 1; r[~es.contigua | es.empalme] = np.nan
q = r.abs().rolling(250, min_periods=120).apply(lambda v: (v[:-1] < v[-1]).sum() / max(np.isfinite(v[:-1]).sum(), 1), raw=True); CF = np.isin(dias, es.ses[((r < 0) & (q >= .67)).shift(1, fill_value=False) & es.contigua])[:, None]
SE = {"IBS10": ibs < .1, "IBS20": ibs < .2, **{f"IBS{t}_AMP{int(a*100)}": (ibs < t / 100) & (amp > a) for t in (10, 20, 30) for a in (.8, 1.0, 1.2)}, "IBS10_ANGOSTO": (ibs < .1) & (amp <= 1), "IBS20_ANGOSTO": (ibs < .2) & (amp <= 1), "SOLO_AMP100": amp > 1.0, "AMP100_IBSALTO": (amp > 1) & (ibs > .5), **{f"VWAP{k}": act(f"VWAP{k}__S0") for k in (40, 45, 50)}}
SE |= {f"{k}_{n}": SE[k] & m for k in ("IBS10", "IBS20_AMP100", "VWAP45") for n, m in (("enCF", CF), ("sinCF", ~CF))}
out, M = {}, {}
for e, (R, E0, B, A) in G.items():
    for k, x in SE.items():
        z = Q.medir(R, x.astype(bool), B, A, meses)
        if isinstance(z, tuple): out[f"{k}__{e}"], M[f"{k}__{e}"] = z
        else: out[f"{k}__{e}"] = z
K = [k for k in M if not k.startswith(("IBS10__", "IBS20__"))]
for k, v in zip(K, bh_fdr([out[k]["p"] for k in K])[1]): out[k]["q"] = round(v, 3)
for k in M: b = M["IBS10__" + k.split("__")[1]]; out[k]["corr_ibs"] = round(float(np.corrcoef(M[k], b)[0, 1]), 2); out[k]["p_dif"] = round(bootstrap_p_mensual(M[k] / M[k].std() * b.std() - b), 3)
pd.set_option("display.width", 250); T = pd.DataFrame(out).T; print(T[["ops", "dias_mes", "bruto", "neto", "sin_senal", "R_mes", "sharpe", "sh_no3", "sh22", "neto22", "mdd", "p", "q", "p_pl", "corr_ibs", "p_dif"]].to_string())
# swing: mismas señales, salida original / GANA / MAXPREV; placebo = entradas corridas en el calendario con la misma salida
for s in Q.IND:
    d = W.X[s]
    for k in (40, 45, 50): a = act(f"VWAP{k}__S0")[s].reindex(d.ses).fillna(False).to_numpy(bool); d[f"vw{k}"] = np.r_[a[1:], False]
ent = {"IBS10": lambda d: d.ibs < .1, "IBS20": lambda d: d.ibs < .2, "IBS10_AMP100": lambda d: (d.ibs < .1) & (d.amp > 1), "IBS20_AMP80": lambda d: (d.ibs < .2) & (d.amp > .8), "IBS20_AMP100": lambda d: (d.ibs < .2) & (d.amp > 1), "IBS20_AMP120": lambda d: (d.ibs < .2) & (d.amp > 1.2), "IBS30_AMP100": lambda d: (d.ibs < .3) & (d.amp > 1), **{f"VWAP{k}": (lambda d, k=k: d[f"vw{k}"]) for k in (40, 45, 50)}}
gana = lambda x: (lambda d, i, j: W.C[W.k(d)][0][j] > W.C[W.k(d)][0][i] + x * d.u.to_numpy()[i]); sal = {"ORIG": W.SAL["ORIG"], "GANA": W.SAL["GANA"], "GANA25": gana(.25), "GANA50": gana(.5)}
S, MS = {}, {}
nm = np.array([4 if a >= 201707 else 3 for a in meses]); mens = lambda T: T.assign(me=T.fs // 100).groupby("me").neto.sum().reindex(meses, fill_value=0).to_numpy() / nm; f3 = lambda x: round(float(x), 3)
def fila(T, m): return dict(ops=len(T), ops_mes=f3(len(T) / len(meses)), dias=f3(T.dias.mean()), bruto=f3(T.bruto.mean()), neto=f3(T.neto.mean()), por_dia=f3(T.neto.sum() / T.dias.sum()), R_mes=f3(m.mean()), sharpe=f3(W.sh(m)), sh_no3=f3(W.sh(np.sort(m)[:-3])), sh22=f3(W.sh(m[meses >= 202201])), mdd=f3(mdd_acumulado(m)), peor=f3(m.min()), p=round(bootstrap_p_mensual(m), 4))
rng = np.random.default_rng(3)
for n, e in ent.items():
    for o, sa in sal.items():
        T = W.correr(e, sa); m = MS[f"{n}_{o}"] = mens(T); x = S[f"{n}_{o}"] = fila(T, m); b = MS["IBS10_ORIG"]; x["p_dif"] = round(bootstrap_p_mensual(m / m.std() * b.std() - b), 3)
        if (n, o) in (("IBS10", "ORIG"), ("IBS10", "GANA"), ("IBS20", "GANA"), ("IBS20_AMP100", "ORIG"), ("IBS20_AMP100", "GANA"), ("VWAP45", "GANA")):
            pl = []
            for kk in rng.integers(10, 1300, 60): pl.append(W.correr(lambda d: pd.Series(np.roll(e(d).to_numpy(bool), int(kk)), d.index), sa).neto.mean())
            x["placebo"] = f3(np.mean(pl)); x["p_pl"] = f3((1 + (np.array(pl) >= x["neto"]).sum()) / 61)
print(pd.DataFrame(S).T.to_string()); a = pd.DataFrame(MS, index=meses).groupby(meses // 100).sum(); print(a[["IBS10_ORIG", "IBS20_ORIG", "IBS20_GANA", "IBS20_AMP100_ORIG", "IBS20_AMP100_GANA"]].round(2).to_string())
Path(__file__).with_name("RESULTADOS_AMPLITUD.json").write_text(json.dumps(dict(sesion=out, swing=S), indent=0), encoding="utf-8")
