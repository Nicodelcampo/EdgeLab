"""Tablas de la comparación viejo / corregido y series diarias. Uso: python resumen.py <carpeta temporal>
1 R por día repartido entre los mercados de la regla (suma / cantidad de mercados), como edgelab.sdk.fichas.medir_canasta."""
import glob, sys
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; sys.path.insert(0, str(A.parents[2]))
from edgelab import costos, holdout  # noqa: E402
from edgelab.sdk.senales import MICRO  # noqa: E402

TMP = Path(sys.argv[1]); COL = ["ficha", "version", "fecha", "mercado", "clase", "bruto", "costo", "R", "precio"]
# ticks de spread de más a la hora de entrar (costo_1805_*_20261221: 18:05-18:15 y 18:30-20:00, menos el canónico; RTY supuesto 1,8 como la auditoría original)
EXTRA = {"18:05": dict(ES=.241, NQ=5.42, YM=4.713, RTY=1.8), "18:30": dict(ES=.092, NQ=3.665, YM=1.579, RTY=1.8, GC=1.249)}
HORA = {**dict.fromkeys(("PRIMA_QQQ", "PRIMA_QQQ_S15", "PRIMA_VXN", "IBS30_CON_MIEDO", "IBS30_SIN_MIEDO", "IBS30_RANGO_AMPLIO", "IBS30_RANGO_CHICO"), "18:05"), **dict.fromkeys(("SKEW25", "PCR30", "TESTIMONIO", "PRE_FOMC", "NOCHE_FOMC", "POSCIERRE"), "18:30")}
ID = "ID08_s1.0_l1"


def t(x): x = np.asarray(x, float); x = x[np.isfinite(x)]; return x.mean() / x.std(ddof=1) * len(x) ** .5 if len(x) > 5 else np.nan


def fila(O, col="R"):
    e = O[O.clase == "EVENTO"]; n = O.mercado.nunique(); d = e.groupby("fecha")[col].sum() / n; me = np.unique(O.fecha // 100); m = d.groupby(d.index // 100).sum().reindex(me, fill_value=0.); a = d.index // 10000; an = e.fecha // 10000
    top = d.nlargest(10).index; x = e[~e.fecha.isin(top)]; por = e.groupby("mercado")[col].mean()
    return dict(ops=len(e), dias=len(d), bruto=e.bruto.mean(), costo=e.costo.mean(), neto=e[col].mean(), t=t(d), sharpe=m.mean() / m.std(ddof=1) * 12 ** .5, pares=e[col][an % 2 == 0].mean(), impares=e[col][an % 2 == 1].mean(), t_pares=t(d[a % 2 == 0]), t_impares=t(d[a % 2 == 1]),
                desde_2019=e[col][an >= 2019].mean(), t_2019=t(d[a >= 2019]), sin_10=x[col].mean(), t_sin_10=t(d.drop(top)), mercados_pos=f"{(por > 0).sum()}/{n}")


def placebo(O, reps=400):
    """Corre el calendario de la señal sobre las mismas sesiones válidas (lado de cada sesión como estaba)."""
    if not (O.clase == "NADA").any(): return np.nan
    P = O.pivot_table(index="fecha", columns="mercado", values="R"); E = O.assign(e=O.clase == "EVENTO").pivot_table(index="fecha", columns="mercado", values="e").reindex_like(P).fillna(0).to_numpy() > 0; V = P.fillna(0).to_numpy(); h = P.notna().to_numpy(); rg = np.random.default_rng(7)
    ob = V[E].mean(); z = [V[np.roll(E, int(k), 0) & h].mean() for k in rg.integers(10, len(E) - 10, reps)]; return (1 + np.sum(np.array(z) >= ob)) / (reps + 1)


def main():
    D = pd.concat([pd.read_pickle(f)[COL] for f in sorted(glob.glob(str(TMP / "ops_*.pkl")))], ignore_index=True); assert D.fecha.max() < 20261001 and all(holdout.a5_bloque(int(f)) == "DESC" for f in D.fecha.unique())
    D = D[(D.ficha != "TEMP_RTY") & (~D.ficha.str.startswith("ID08") | (D.ficha == ID))]; F, S = [], []
    ult = D.sort_values("fecha").groupby("mercado").precio.last()                 # precio de hoy = última sesión DESC
    tick = {m: (costos.tick_size(MICRO.get(m, m)), costos.friccion_rt_puntos(MICRO.get(m, m), "base")) for m in ("ES", "NQ", "YM", "RTY", "GC")}
    D["escala"] = D.precio / D.mercado.map(ult); D["R_hoy"] = D.bruto - D.costo * D.escala.where(~D.mercado.isin(["DEU", "FRA"]), 1.0)
    ex = [EXTRA.get(HORA.get(f, ""), {}).get(m, 0.) * (tick[m][0] / tick[m][1] if m in tick else 0.) for f, m in zip(D.ficha, D.mercado)]; D["R_spread"] = D.R - D.costo * np.array(ex); D["R_hoy_spread"] = D.R_hoy - D.costo * D.escala * np.array(ex)
    for f, G in D.groupby("ficha", sort=False):
        N = G[G.version == "nuevo"]; k = pd.MultiIndex.from_frame(N[N.clase == "EVENTO"][["fecha", "mercado"]])
        for v, O in G.groupby("version", sort=False):
            r = dict(regla=f, version=v, **fila(O), p_placebo=placebo(O)); e = O[O.clase == "EVENTO"]; s25 = e.fecha < 20250101
            r |= dict(mitad=r["neto"] / 2, con_spread=e.R_spread.mean(), hoy=e.R_hoy_spread.mean(), hoy_sin_2025_26=e.R_hoy_spread[s25].mean(), t_hoy_sin_2025_26=t(e[s25].groupby("fecha").R_hoy_spread.mean())); F.append(r)
            if v == "viejo": c = e[pd.MultiIndex.from_frame(e[["fecha", "mercado"]]).isin(k)]; F.append(dict(regla=f, version="viejo, sólo las operaciones que quedan", ops=len(c), bruto=c.bruto.mean(), neto=c.R.mean()))
        e = N[N.clase == "EVENTO"]; n = N.mercado.nunique(); g = e.groupby("fecha"); S.append(pd.DataFrame(dict(regla=f, bruto=g.bruto.sum() / n, neto=g.R.sum() / n, neto_spread_hora=g.R_spread.sum() / n, neto_hoy=g.R_hoy_spread.sum() / n, mercados=g.size(), mercados_regla=n)).reset_index())
    T = pd.DataFrame(F); num = T.select_dtypes(float).columns; T[num] = T[num].round(4); T.to_csv(A / "TABLA.csv", index=False)
    j = pd.read_csv(A.parent / "ath_faltantes_20261221/OPS_IBS_JP.csv.gz"); j["f"] = j.fecha.str.replace("-", "").astype(int); assert all(holdout.a5_bloque(int(x)) == "DESC" for x in j.f)
    S.append(pd.DataFrame(dict(fecha=j.f, regla="IBS_JAPON", bruto=j.bruto, neto=j.R_swap, neto_spread_hora=j.R_swap, neto_hoy=np.nan, mercados=1, mercados_regla=1)))
    z = pd.concat([w[w.bloque == "DESC"] for w in pd.read_csv(A.parent / "s2i_caida_previa_rep_20261220/SERIES_DESC_REP.csv.gz", chunksize=500)]); z["f"] = z.date.str.replace("-", "").astype(int); assert all(holdout.a5_bloque(int(x)) == "DESC" for x in z.f)
    from edgelab.calendario_fomc import sesiones_pre_fomc
    fo = z.fomc_cme_1x.where(z.f.isin(set(sesiones_pre_fomc(835))), 0.)
    for n, w in (("S2I_FIJA", z.ibs_fijo_1x + fo), ("S2I_LIMITE", z.ibs_lim025_1x + fo)): s = pd.DataFrame(dict(fecha=z.f, regla=n, bruto=np.nan, neto=w, neto_spread_hora=np.nan, neto_hoy=np.nan, mercados=np.nan, mercados_regla=4)); S.append(s[s.neto != 0])
    S = pd.concat(S, ignore_index=True).round(4); S[~S.regla.isin(["IBS30_SIN_MIEDO", "IBS30_RANGO_CHICO"])][["regla", "fecha", "bruto", "neto", "neto_spread_hora", "neto_hoy", "mercados"]].to_csv(A / "SERIES_DIARIAS.csv", index=False)
    for n in ("IBS_JAPON", "S2I_FIJA", "S2I_LIMITE"):
        x = S[S.regla == n].set_index("fecha").neto; y = x.index // 10000; q = lambda k: f"{x[k].mean():+.3f} (t {t(x[k]):.1f})"  # noqa: E731
        ms = np.unique((z.f if n[0] == "S" else j.f) // 100); m = x.groupby(x.index // 100).sum(); b = m.reindex(ms, fill_value=0.); print(n, len(x), "neto", q(x == x), "suma", round(x.sum(), 2), "pares", q(y % 2 == 0), "impares", q(y % 2 == 1), "2019+", q(y >= 2019), "sin 10", q(~x.index.isin(x.nlargest(10).index)), "Sh meses", round(b.mean() / b.std() * 12 ** .5, 2))
    pd.set_option("display.width", 330, "display.max_columns", 50, "display.max_rows", 200); print(T.drop(columns=["costo", "t_pares", "t_impares", "t_2019"]).round(3).to_string(index=False))


if __name__ == "__main__": main()
