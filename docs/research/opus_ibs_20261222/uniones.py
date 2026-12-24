"""Paso 3: vecinos (lote 2), uniones con IBS10 y solapamiento con CAIDA_FUERTE (ya refutada en REP). Uso: python uniones.py <carpeta_temporal>"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
import medir as Q
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado
D = Path(sys.argv[1]); O = Q.cargar(D)
_o = pd.concat([pd.read_parquet(D / f"OPS2_{s}.parquet").assign(mercado=s) for s in Q.IND], ignore_index=True)
ex = _o.mercado.map(Q.EXTRA_NOCHE) * _o.mercado.map(Q.TICK) / (_o.unidad * _o.mult); _o["Rn"] = _o.R - ex; _o["Ra"] = _o.R_adv - ex; O = pd.concat([O, _o], ignore_index=True)
dias = np.sort(O.fecha.unique()); meses = np.unique(dias // 100); ib = O[(O.id == "IBS10__S0") & O.act].fecha.unique(); esib = np.isin(dias, ib)
es = pd.read_parquet(D / "DIAS_ES.parquet"); r = es.c / es.c.shift(1) - 1; r[~es.contigua | es.empalme] = np.nan
q = r.abs().rolling(250, min_periods=120).apply(lambda v: (v[:-1] < v[-1]).sum() / max(np.isfinite(v[:-1]).sum(), 1), raw=True); cf = ((r < 0) & (q >= .67)).shift(1, fill_value=False) & es.contigua; CF = np.isin(dias, es.ses[cf])
G = {k: Q.paneles(o, dias) for k, o in O.groupby("id", sort=False) if k.endswith(("__S0", "__S15", "__G50"))}
res = {}; M = {}
def anota(n, R, E, B, A):
    z = Q.medir(R, E, B, A, meses)
    if isinstance(z, tuple): res[n], M[n] = z
    else: res[n] = z
for k in dict.fromkeys(O.id):
    if k in G and (k.startswith(("VWAP", "RSI2", "RACHA", "IBS15", "IBS20", "ULTH"))) and not k.endswith("G50"):
        R, E, B, A = G[k]; anota(k, R, E, B, A); anota(k + "|N", R, E & ~esib[:, None], B, A)
for k in ("VWAP40", "RSI2_5", "RSI2_10", "RACHA3"):
    for e in ("S0", "S15"):
        R, E, B, A = G[f"{k}__{e}"]; anota(f"{k}__{e}|N_enCF", R, E & (~esib & CF)[:, None], B, A); anota(f"{k}__{e}|N_sinCF", R, E & (~esib & ~CF)[:, None], B, A)
# uniones: los días con IBS10 en algún índice son de IBS (pierna b); el resto, de las otras señales (pierna e)
def union(L, b, e):
    X = {}; Rb, Eb, Bb, Ab = G[f"IBS10__{b}"]; act = np.logical_or.reduce([G[f"{k}__{e}"][1].to_numpy() for k in L]) if L else np.zeros(Eb.shape, bool); Re, _, Be, Ae = G[f"{L[0]}__{e}"] if L else G[f"IBS10__{b}"]
    for k in L[1:]: Re = Re.combine_first(G[f"{k}__{e}"][0]); Be = Be.combine_first(G[f"{k}__{e}"][2]); Ae = Ae.combine_first(G[f"{k}__{e}"][3])
    s = esib[:, None]; W = lambda x, y: pd.DataFrame(np.where(s, x, y), Rb.index, Rb.columns); return W(Rb, Re), W(Eb & True, act).astype(bool), W(Bb, Be), W(Ab, Ae)
for b, e in (("S0", "S0"), ("S15", "S15"), ("G50", "S15")):
    anota(f"SOLO_IBS10_{b}", *union([], b, e))
    for n, L in dict(VWAP40=["VWAP40"], RSI2_5=["RSI2_5"], RSI2_10=["RSI2_10"], RACHA3=["RACHA3"], VW_RSI5=["VWAP40", "RSI2_5"], VW_RSI10=["VWAP40", "RSI2_10"], VW_RACHA=["VWAP40", "RACHA3"], TRES=["VWAP40", "RSI2_10", "RACHA3"]).items(): anota(f"U_{n}_{b}+{e}", *union(L, b, e))
for k in M:
    if k.startswith("U_"): b = k.rsplit("_", 1)[1].split("+")[0]; res[k]["dif_mes"] = round(float((M[k] - M[f"SOLO_IBS10_{b}"]).mean()), 3); res[k]["p_dif"] = round(bootstrap_p_mensual(M[k] - M[f"SOLO_IBS10_{b}"]), 3)
    res[k]["corr_ibs"] = round(float(np.corrcoef(M[k], M["SOLO_IBS10_S0"])[0, 1]), 2)
Path(__file__).with_name("RESULTADOS_LOTE2.json").write_text(json.dumps(res, indent=0), encoding="utf-8")
T = pd.DataFrame(res).T; pd.set_option("display.width", 250); print(T[["ops", "dias_mes", "bruto", "neto", "adv", "sin_senal", "R_mes", "sharpe", "sh_no3", "sh22", "neto22", "mdd", "p", "p_pl", "corr_ibs", "dif_mes", "p_dif", "por"]].to_string())
