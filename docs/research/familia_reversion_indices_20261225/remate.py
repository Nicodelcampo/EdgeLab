"""Regla elegida (sesión propia-C) y la de día (propia-B): períodos, costos, instrumento, parte ya leída en REP, días disponibles en REP y serie diaria.
INTA=<paneles> python remate.py <T.pkl>"""
import json
import sys

import numpy as np
import pandas as pd

import regla as G
from compuesta import AQUI, SY, VOTOS, Datos, fila, sharpe
from edgelab import costos
from edgelab.holdout import a5_bloque

pd.set_option("display.width", 250, "display.max_columns", 40); D = Datos(pd.read_pickle(sys.argv[1])); T = D.T; A = D.anio; todo = np.ones(len(D.f), bool); W = {"ses": D.pesos("propia", "C"), "dia": D.pesos("propia", "B")}; F = []
for h, w in W.items():
    P = {"todo": todo, "2006-2012": A <= 2012, "2013-2017": (A > 2012) & (A < 2018), "2018-2021": (A > 2017) & (A < 2022), "2022-2026": A > 2021, "sin 2025-26": A < 2025, "2025-26": A > 2024}
    for k, y in P.items(): F.append(dict(horario=h, corte=k, **fila(D, w, h, y)))
    F.append(dict(horario=h, corte="costo de hoy", **fila(D, w, h, todo, "ch"))); F.append(dict(horario=h, corte="costo de hoy, sin 2025-26", **fila(D, w, h, A < 2025, "ch"))); F.append(dict(horario=h, corte="costo de hoy, 2025-26", **fila(D, w, h, A > 2024, "ch")))
    c0 = D.c[(h, "ch")]; D.c[(h, "ch")] = 2 * c0; F.append(dict(horario=h, corte="costo de hoy x2", **fila(D, w, h, todo, "ch"))); D.c[(h, "ch")] = c0
    x = pd.Series(D.serie(w, h)).groupby(A).sum(); print(h, "años a favor", int((x > 0).sum()), "de", len(x), x.round(2).to_dict())
R = pd.DataFrame(F); print(R.to_string()); R.to_csv(AQUI / "CORTES.csv", index=False)

# instrumento: cada contrato con sus propios votos; dólares de hoy por operación con 1 contrato por voto (tope 3)
F = []
for h, w in W.items():
    for s in ("NQ", "ES"):
        o = T[T.sym == s].set_index("f"); j = SY.index(s); wi = pd.Series(w[:, j], D.f).reindex(o.index); ult = o.iloc[-20:]; atr_hoy, px = ult.atr.median(), ult.precio.median(); atrp = atr_hoy / px
        for e, inst in (("micro", G.MICRO[s]), ("mini", s)):
            b = o[f"b_{h}"]; q = wi > 0; m = o.index // 100
            for cn, c in (("fijo", o[f"c_{h}_{e}"]), ("hoy", o[f"ch_{h}_{e}"])):
                x = wi * (b - c); usd = costos.tick_value_usd(inst) / costos.tick_size(inst) * atr_hoy; F.append(dict(horario=h, inst=inst, costo=cn, ops=int(q.sum()), ops_mes=round(q.sum() / len(D.meses), 2), bruto=round((wi * b).sum() / wi.sum(), 3), costo_atr=round((wi * c).sum() / wi.sum(), 4), neto=round(x.sum() / wi.sum(), 3), t=round(x[q].mean() / x[q].std() * q.sum() ** .5, 2), sharpe=round(sharpe(x.to_numpy(), m.to_numpy(), D.meses), 2), usd_contrato=round(x.sum() / wi.sum() * usd, 1), usd_costo=round((wi * c).sum() / wi.sum() * usd, 1), sd_usd=round((b - c)[q].std() * usd, 0), peor_usd=round((b - c)[q].min() * usd, 0), contratos_op=round(3 * wi[q].mean(), 2)))
I = pd.DataFrame(F); print(I.to_string()); I.to_csv(AQUI / "INSTRUMENTO.csv", index=False)

# parte ya leída en REP: IBS (<0,10 y <0,20) y caída fuerte del ES (16 a 16, sobre el 67 % de 250 sesiones)
p = G.B.P("ES"); c = p.sig("16:00"); r = np.where(p.contig, np.r_[np.nan, np.diff(c)], np.nan) / c; s = pd.Series(np.abs(r)).dropna(); u = s.rolling(250, min_periods=125).quantile(.67).shift(1).reindex(range(p.n)).to_numpy(); fuerte = pd.Series(p.prev((r < 0) & (np.abs(r) > u)) == 1, p.fe).astype(float).reindex(D.f).fillna(0).to_numpy() == 1
i10, i20 = D.V["IBS"], D.V["IBS20"]; L = {"índice con IBS<0,10": i10, "índice con IBS<0,20 (REP de sesión ya leída)": i20, "IBS<0,20 o caída fuerte del ES (todo lo ya leído)": i20 | fuerte[:, None]}; L["día sin ningún IBS<0,10"] = np.repeat(~i10.any(1)[:, None], 4, 1); L["nada leído: día sin IBS<0,20 ni caída fuerte"] = np.repeat(~(i20.any(1) | fuerte)[:, None], 4, 1); F = []
for h, w in W.items():
    tot = D.serie(w, h).sum()
    for k, m in L.items(): x = w * m; f = fila(D, x, h); F.append(dict(horario=h, parte=k, pct_ops=round(100 * (x > 0).sum() / (w > 0).sum()), pct_riesgo=round(100 * x.sum() / w.sum()), pct_ganancia=round(100 * D.serie(x, h).sum() / tot), **f))
    n = D.propia - i10.astype(int); x = (np.minimum(n, 3) / 3 if h == "ses" else (n >= 2) * 1.0) * D.H; F.append(dict(horario=h, parte="regla rearmada sin el voto IBS", **fila(D, x, h)))
L = pd.DataFrame(F); print(L.to_string()); L.to_csv(AQUI / "PARTE_REPETIDA.csv", index=False)

# correlación con las piezas y días disponibles en REP: sólo calendario
from edgelab.research import lectura_dos_preguntas as Q
d = pd.bdate_range("2008-01-01", "2026-09-30").strftime("%Y%m%d").astype(int); b = np.array([a5_bloque(int(x)) for x in d]); nr, mr = int((b == "REP").sum()), Q.meses_por_bloque("2008-01", "2026-09"); hab = int((b == "DESC").sum()); print("días hábiles REP", nr, "DESC", hab, mr)
for h, w in W.items(): e = w.sum(1) > 0; k = D.f > 20080000; print(h, "por cada 100 sesiones usables: días", round(100 * e[k].mean(), 1), "ops", round(100 * (w[k] > 0).sum() / k.sum(), 1), "=> REP días", round(nr * .97 * e[k].mean()), "ops", round(nr * .97 * (w[k] > 0).sum() / k.sum()))
S = pd.DataFrame(dict(fecha=D.f, votos_max=D.propia.max(1), riesgo_sesion=(W["ses"].sum(1) / D.nh).round(3), bruto_sesion=D.serie(W["ses"], "ses", None).round(4), neto_sesion=D.serie(W["ses"], "ses").round(4), neto_sesion_costo_hoy=D.serie(W["ses"], "ses", "ch").round(4), riesgo_dia=(W["dia"].sum(1) / D.nh).round(3), bruto_dia=D.serie(W["dia"], "dia", None).round(4), neto_dia=D.serie(W["dia"], "dia").round(4), neto_dia_costo_hoy=D.serie(W["dia"], "dia", "ch").round(4))); S.to_csv(AQUI / "SERIE_DIARIA.csv", index=False); print("serie", S.shape, S.fecha.min(), S.fecha.max())
