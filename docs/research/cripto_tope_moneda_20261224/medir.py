"""Exploración (sólo DESC): ¿cuánto del CRIPTO_COMBO sale de una moneda y qué queda con un tope por moneda en los dos lados?

  python docs/research/cripto_tope_moneda_20261224/medir.py   # -> RESULTADO.json y SERIES_DESC.csv.gz

Las señales y pesos son los congelados de tools/cripto_prop_hyro_20261215.py. El tope recorta |peso| y vuelve a igualar las dos patas."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; AQUI = Path(__file__).parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]
import cripto_prop_hyro_20261215 as H  # noqa: E402
import edgelab.cripto_builder_4h as B4  # noqa: E402
import edgelab.cripto_builder_v2 as B1  # noqa: E402
import edgelab.cripto_simulador as CS  # noqa: E402
from edgelab.holdout import a5_bloque  # noqa: E402

TOPES = (None, 0.10, 0.075, 0.05, 0.03)


def topar(W, c):
    if c is None: return W
    a, b = W.clip(lower=0, upper=c), (-W).clip(lower=0, upper=c); sa, sb = a.sum(axis=1), b.sum(axis=1); m = np.minimum(sa, sb)
    return a.mul(m / sa.where(sa > 0), axis=0).fillna(0.0) - b.mul(m / sb.where(sb > 0), axis=0).fillna(0.0)


def sh(x): return round(float(x.mean() / x.std() * 365 ** .5), 2)


def main():
    P1, P4 = B1.cargar_paneles_ohlc_flujo(), B4.cargar_paneles_4h_pit(); B1.cargar_paneles_ohlc_flujo = lambda: P1; B4.cargar_paneles_4h_pit = lambda: P4
    orig = CS.simular_cartera_cripto; R = {}; ser = {}; fijo = None; guarda = {}
    for c in TOPES:
        cap = []
        def espia(O, Hi, L, C, QV, F, W, **k):
            W = topar(W, c); r = orig(O, Hi, L, C, QV, F, W, **k); cap.append((W, r, k["r_override"], F, C)); return r
        CS.simular_cartera_cripto = espia; S = H.series(True); idx = S.index.tz_localize(None) if S.index.tz is not None else S.index
        S.index = idx; d = np.array([x >= pd.Timestamp(H.DESDE) and a5_bloque(int(x.strftime("%Y%m%d"))) == "DESC" for x in idx]); S = S[d]
        # aporte bruto (precio + funding) por moneda, a 1x del combo
        ap = 0
        for W, r, ro, F, _ in cap[:2]:
            w = W.reindex(index=ro.index, columns=ro.columns).shift(1).fillna(0.0); a = 0.5 * w * (ro.fillna(0.0) - F.reindex(index=ro.index, columns=ro.columns).fillna(0.0))
            a.index = a.index.tz_localize(None) if a.index.tz is not None else a.index; ap = a.resample("D").sum() + (ap if isinstance(ap, pd.DataFrame) else 0) if not isinstance(ap, pd.DataFrame) else ap.add(a.resample("D").sum(), fill_value=0.0)
        ap = ap.reindex(S.index)
        plano = lambda x: x.set_axis(x.index.tz_localize(None) if x.index.tz is not None else x.index)
        diario = lambda i, k: plano(cap[i][1][k] / H.CAPITAL).resample("D").sum().reindex(S.index).fillna(0.0)
        costo = -0.5 * (diario(0, "pnl_costos") + diario(1, "pnl_costos")); bruto_w = 0.5 * plano(cap[0][0].abs().sum(axis=1)).shift(1).reindex(S.index) + 0.5 * plano(cap[1][0].abs().sum(axis=1)).resample("D").mean().reindex(S.index)
        if c in (None, 0.05): guarda["sin_tope" if c is None else f"tope_{c}"] = [dict(W=plano(x[0]), C=plano(x[4]), flujo=plano((x[1]["pnl_funding"] + x[1]["pnl_costos"]) / H.CAPITAL), neto=plano(x[1]["pnl_neto"] / H.CAPITAL)) for x in cap[:2]]
        if c is None:
            pub = pd.read_csv(H.DIR / "SERIES_DESC_REP.csv.gz", usecols=["bloque"]); pub = pd.read_csv(H.DIR / "SERIES_DESC_REP.csv.gz", skiprows=set(pub.index[pub.bloque != "DESC"] + 1), index_col=0)
            pub.index = pd.to_datetime(pub.index).tz_localize(None); fijo = float((S.taker.reindex(pub.index) - pub.taker).abs().max())
            R["replica_publicada"] = dict(dias=len(pub), error_max=fijo)
        n = "sin_tope" if c is None else f"tope_{c}"; t = S.taker; m = t.groupby(t.index.strftime("%Y%m")).sum(); tot = ap.sum(); mayor = ap.abs().max(axis=1)
        R[n] = dict(sharpe=sh(t), sharpe_40pb=sh(S.estres), sharpe_sin_2026=sh(t[t.index.year < 2026]), suma_pct=round(float(t.sum() * 100), 1), t_mensual=round(float(m.mean() / m.std() * len(m) ** .5), 2),
                    por_anio={int(y): round(float(x.sum() * 100), 1) for y, x in t.groupby(t.index.year)}, cinco_mejores_dias_pct=round(float(t.nlargest(5).sum() / t.sum()), 2),
                    peor_dia_min4h=round(float(S.min_4h.min()), 4) if c is None else None, bruto_medio=round(float(bruto_w.mean()), 3), costo_anual_pct=round(float(costo.mean() * 36500), 1), rotacion=round(float(S.rot.iloc[0]), 1),
                    monedas_top5={k: round(float(v * 100), 1) for k, v in tot.nlargest(5).items()}, monedas_peor3={k: round(float(v * 100), 1) for k, v in tot.nsmallest(3).items()},
                    parte_moneda_mayor=round(float(tot.max() / tot.sum()), 2), mayor_aporte_de_una_moneda_en_un_dia=round(float(mayor.max()), 4),
                    sharpe_sin_la_mejor_moneda=sh(t - ap[tot.idxmax()]))
        ser[n] = t; ser.update({n + "_min4h": S.min_4h} if c is None else {}); ser[n + "_antes_de_costos"] = t + costo; print(n, json.dumps(R[n]), flush=True)
    (ROOT / "data/cripto_tope_1m").mkdir(exist_ok=True); pickle.dump(guarda, open(ROOT / "data/cripto_tope_1m/pesos.pkl", "wb"))
    pd.DataFrame(ser).round(6).to_csv(AQUI / "SERIES_DESC.csv.gz"); (AQUI / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); print(R["replica_publicada"])


if __name__ == "__main__":
    main()
