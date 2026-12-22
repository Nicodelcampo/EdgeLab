"""Paso 2: mide cada variante completa y sólo en días NUEVOS (ningún índice con IBS10), con costo por hora. Uso: python medir.py <carpeta_temporal>"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import holdout
from edgelab.sdk.stats import bh_fdr, bootstrap_p_mensual, mdd_acumulado
IND = ["ES", "NQ", "YM", "RTY"]; TICK = dict(ES=.25, NQ=.25, YM=1.0, RTY=.1)
EXTRA_NOCHE = dict(ES=.115, NQ=3.08, YM=1.2, RTY=1.35)      # ticks: medio spread de más a las 18:30 y a las 16:35 (costo_1805_indices_20261221)
EXTRA_DIA = dict(ES=0.0, NQ=.53, YM=0.04, RTY=0.0)
sh = lambda m: float(m.mean() / m.std(ddof=1) * 12 ** .5) if len(m) > 2 and m.std(ddof=1) > 0 else 0.0
def cargar(D):
    O = pd.concat([pd.read_parquet(D / f"OPS_{s}.parquet").assign(mercado=s) for s in IND], ignore_index=True)
    noche = O.id.str.contains("__S0|__S15|__G50"); ex = np.where(noche, O.mercado.map(EXTRA_NOCHE), O.mercado.map(EXTRA_DIA)) * O.mercado.map(TICK) / (O.unidad * O.mult)
    O["Rn"] = O.R - ex; O["Ra"] = O.R_adv - ex; O["cost"] = O.costo + ex; return O
def paneles(o, dias):
    P = lambda k: o.pivot(index="fecha", columns="mercado", values=k).reindex(index=dias, columns=IND)
    return P("Rn"), P("act").fillna(False).astype(bool), P("bruto"), P("Ra")
def medir(R, E, B, A, meses, reps=1000, semilla=1):
    """1 R por día repartido en partes iguales entre los índices que existen ese día (RTY desde 2017). Placebo: calendario corrido, misma cantidad de días."""
    hay = R.notna().to_numpy(); V = R.fillna(0).to_numpy(); n = np.maximum(hay.sum(1), 1); e = E.to_numpy() & hay; d = (V * e).sum(1) / n; me = R.index.to_numpy() // 100
    m = pd.Series(d).groupby(me).sum().reindex(meses, fill_value=0.0).to_numpy(); 
    if e.sum() < 30: return dict(ops=int(e.sum()))
    rng = np.random.default_rng(semilla); pl = [(V * (w := np.roll(e, int(k), 0) & hay)).sum() / max(w.sum(), 1) for k in rng.integers(10, len(e) - 10, reps)]; obs = V[e].mean(); r = lambda x: round(float(x), 3)
    s22 = meses >= 202201; q = np.sort(m)[:-3]
    return dict(ops=int(e.sum()), dias_mes=r(e.any(1).sum() / len(meses)), bruto=r(np.nanmean(B.to_numpy()[e])), neto=r(obs), adv=r(np.nanmean(A.to_numpy()[e])), sin_senal=r(V[hay & ~e].mean()), R_mes=r(m.mean()), sharpe=r(sh(m)), sh_no3=r(sh(q)), sh22=r(sh(m[s22])), neto22=r(V[e & (R.index.to_numpy() >= 20220101)[:, None]].mean()) if (e & (R.index.to_numpy() >= 20220101)[:, None]).any() else None,
                mdd=r(mdd_acumulado(m)), p=round(bootstrap_p_mensual(m), 4), p_pl=r((1 + (np.array(pl) >= obs).sum()) / (reps + 1)), por={s: r(V[:, i][e[:, i]].mean()) for i, s in enumerate(IND) if e[:, i].any()}), m
if __name__ == "__main__":
    D = Path(sys.argv[1]); O = cargar(D); dias = np.sort(O.fecha.unique()); assert all(holdout.a5_bloque(int(x)) == "DESC" for x in dias); meses = np.unique(dias // 100)
    ib = O[(O.id == "IBS10__S0") & O.act].fecha.unique(); out, M = {}, {}
    for k, o in O.groupby("id", sort=False):
        R, E, B, A = paneles(o, dias)
        for t, X in (("", E), ("|NUEVOS", E & ~np.isin(dias, ib)[:, None])):
            z = medir(R, X, B, A, meses)
            if isinstance(z, tuple): out[k + t], M[k + t] = z
            else: out[k + t] = z
    base = M["IBS10__G50"]; b0 = M["IBS10__S0"]
    for k, m in M.items(): out[k]["corr_ibs"] = round(float(np.corrcoef(m, b0)[0, 1]), 2)
    for t in (False, True):
        K = [k for k in M if k.endswith("|NUEVOS") == t and not k.startswith("IBS10")]
        for k, q in zip(K, bh_fdr([out[k]["p"] for k in K])[1]): out[k]["q"] = round(float(q), 3)
    Path(__file__).with_name("RESULTADOS_LOTE1.json").write_text(json.dumps(out, indent=0), encoding="utf-8"); pd.DataFrame(M, index=meses).to_parquet(D / "MESES.parquet")
    c = ["ops", "dias_mes", "bruto", "neto", "sin_senal", "R_mes", "sharpe", "sh_no3", "sh22", "mdd", "p", "q", "p_pl", "corr_ibs"]
    T = pd.DataFrame(out).T; print(len(meses), len(dias), len(ib)); print(T[~T.index.str.endswith("NUEVOS")][c].to_string()); print(T[T.index.str.endswith("NUEVOS")][c].to_string())
