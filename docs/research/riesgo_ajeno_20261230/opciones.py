"""Vender opciones de una sesión sobre SPY, QQQ e IWM con el riesgo topado, a precios de compra y venta de la cadena. DESC.

Uso: opciones.py armar SPY carpeta | juntar carpeta. K68: no aplica — opciones de ETF, sin cambio de contrato. RECORRIDO: no aplica — se paga por el cierre del vencimiento."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from edgelab import noticias
from edgelab.holdout import mascara_a5_desc
from edgelab.sdk.causa import por_operacion
from edgelab.sdk.tanda import exigir_subido

ACA = Path(__file__).resolve().parent
COMISION = 0.0065                    # dólares por acción y por pata (0,65 por contrato); al vencer no se paga cierre
FORMAS = dict(PUT=[("p", .25, -1), ("p", .10, 1)], CALL=[("c", .25, -1), ("c", .10, 1)], CONDOR=[("p", .25, -1), ("p", .10, 1), ("c", .25, -1), ("c", .10, 1)], CENTRO=[("p", .50, -1), ("p", .10, 1), ("c", .50, -1), ("c", .10, 1)])


def armar(sym, carpeta):
    f = pq.ParquetFile(Path(carpeta) / f"{sym}.parquet"); X = []
    for g in range(f.metadata.num_row_groups):
        t = f.read_row_group(g, columns=["date", "expiration", "type", "strike", "bid", "ask", "delta", "implied_volatility"]).to_pandas(); t["date"] = pd.to_datetime(t.date); t["expiration"] = pd.to_datetime(t.expiration); X.append(t[(t.expiration - t.date).dt.days.between(0, 12)])
    t = pd.concat(X); dias = np.sort(t.date.unique()); e = np.searchsorted(dias, t.expiration.to_numpy(), side="right") - 1; t["i"] = np.searchsorted(dias, t.date.to_numpy()); t["j"] = e; t["tipo"] = t.type.str.lower().str[0]
    num = pd.DatetimeIndex(dias).strftime("%Y%m%d").astype(int).to_numpy(); desc = mascara_a5_desc(num)
    # precio del ETF a la hora de la foto: paridad entre compra y venta en los strikes más cercanos
    m = t.assign(mid=(t.bid + t.ask) / 2)[(t.ask > 0)]; m = m[m.expiration == m.groupby("i").expiration.transform("min")]; w = m.pivot_table(index=["i", "strike"], columns="tipo", values="mid").dropna().reset_index(); w["d"] = (w.c - w.p).abs(); w["s"] = w.strike + w.c - w.p; S = w.sort_values("d").groupby("i").head(5).groupby("i").s.median().reindex(range(len(dias))).to_numpy(copy=True); S[~desc] = np.nan
    pd.DataFrame(dict(dia=num, S=S)).to_csv(Path(carpeta) / f"precio_{sym}.csv", index=False); r = pd.Series(np.log(S)).diff(); vr = r.rolling(20, min_periods=15).std().to_numpy(); q = []
    for h in (1, 5):
        u = t[(t.j == t.i + h) & (t.bid > 0) & (t.ask >= t.bid) & (t.expiration - t.date).dt.days.gt(0)]; u = u[desc[u.i] & desc[u.j]]
        for i, g in u.groupby("i"):
            j = i + h; L = {}
            if not np.isfinite(S[i] * S[j]): continue
            for tp in "pc":
                z = g[g.tipo == tp]
                for d in (.50, .25, .10):
                    k = (z.delta.abs() - d).abs()
                    if len(k) and k.min() <= (.12 if d == .5 else .07): L[tp, d] = z.loc[k.idxmin()] if k.idxmin() in z.index and not isinstance(z.loc[k.idxmin()], pd.DataFrame) else z.iloc[int(np.argmin(k.to_numpy()))]
            iv = np.nanmean([L[x].implied_volatility for x in (("p", .5), ("c", .5)) if x in L]) if any(x in L for x in (("p", .5), ("c", .5))) else np.nan
            for nom, patas in FORMAS.items():
                if not all((a, b) in L for a, b, _ in patas): continue
                P = [(a, s, L[a, b]) for a, b, s in patas]; anchos = [abs(P[x][2].strike - P[x + 1][2].strike) for x in range(0, len(P), 2)]
                if min(anchos) <= 0: continue
                cob = sum((-s) * (o.bid if s < 0 else o.ask) for _, s, o in P); medio = sum((-s) * (o.bid + o.ask) / 2 for _, s, o in P); pago = sum(s * max(0., (o.strike - S[j]) if a == "p" else (S[j] - o.strike)) for a, s, o in P)
                com = COMISION * len(P); delta = sum(s * o.delta for _, s, o in P); riesgo = max(anchos) - cob + com
                if riesgo <= 0: continue
                q.append(dict(etf=sym, plazo=h, forma=nom, dia=num[i], vence=num[j], corridos=int((dias[j] - dias[i]) / np.timedelta64(1, "D")), S=S[i], cobra=cob, riesgo=riesgo, bruto=medio + pago, neto=cob + pago - com, bolsa=delta * (S[j] - S[i]), iv=iv, vr=vr[i]))
    pd.DataFrame(q).to_parquet(Path(carpeta) / f"ops_{sym}.parquet"); print(sym, len(dias), "sin precio", int(np.isnan(S[desc]).sum()), pd.DataFrame(q).groupby(["plazo", "forma"]).size().to_dict())


def juntar(carpeta):
    d = pd.concat([pd.read_parquet(Path(carpeta) / f"ops_{s}.parquet") for s in ("SPY", "QQQ", "IWM")]); c = noticias.cargar(); c = c[c.evento.isin(["CPI", "NFP_EMPLOYMENT_SITUATION", "FOMC_DECISION"])].ts_utc.dt.tz_convert("America/New_York"); ev = set((c.dt.year * 10000 + c.dt.month * 100 + c.dt.day).tolist())
    for k in ("bruto", "neto", "bolsa"): d["r_" + k] = d[k] / d.riesgo
    d["r_sin_bolsa"] = d.r_neto - d.r_bolsa; d["rel"] = np.log(d.iv / d.vr); d["cara"] = d.groupby(["etf", "plazo", "forma"]).rel.transform(lambda x: x.rolling(250, min_periods=60).rank(pct=True)); d["anio"] = d.dia // 10000; q = []
    C = dict(todas=d.neto.notna(), dato=d.vence.isin(ev), sin_dato=~d.vence.isin(ev), finde=(d.corridos >= 3) & (d.plazo == 1), entre_semana=(d.corridos < 3), cara=d.cara >= .67, barata=d.cara <= .33)
    for h in (1, 5):
        for f in FORMAS:
            for nom, m in C.items():
                for et, me in (("los tres", d.etf.notna()), *((s, d.etf == s) for s in ("SPY", "QQQ", "IWM"))):
                    g = d[m & me & (d.plazo == h) & (d.forma == f)]
                    if len(g) < 60: continue
                    n, tn = por_operacion(g.r_neto, g.dia); sb, ts = por_operacion(g.r_sin_bolsa, g.dia); r = g[g.anio >= 2022]; n2, t2 = por_operacion(r.r_neto, r.dia); mes = g.groupby(g.dia // 100).r_neto.sum()
                    q.append(dict(plazo=h, forma=f, cuando=nom, etf=et, n=len(g), dias=g.dia.nunique(), bruto=g.r_bruto.mean(), neto=n, t=tn, sin_bolsa=sb, t_sb=ts, acierto=(g.neto > 0).mean(), peor=g.r_neto.min(), desde_2022=n2, t_2022=t2, riesgo_usd=g.riesgo.median() * 100, usd=g.neto.mean() * 100, sharpe_mes=mes.mean() / mes.std() * 12 ** .5))
    T = pd.DataFrame(q).round(4); T.to_csv(ACA / "opciones.csv", index=False); A = d[(d.plazo == 1)].groupby(["forma", "anio"]).r_neto.agg(["mean", "size"]).round(3).unstack(0); A.to_csv(ACA / "opciones_por_anio.csv"); print(T[T.etf == "los tres"].drop(columns="etf").to_string(index=False)); print(T[(T.etf != "los tres") & T.cuando.isin(["todas"])].to_string(index=False)); print(A.to_string())


if __name__ == "__main__": exigir_subido(ACA); {"armar": armar, "juntar": juntar}[sys.argv[1]](*sys.argv[2:])
