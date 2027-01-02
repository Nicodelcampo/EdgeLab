"""Cinco avisos de miedo contra la canasta de hoy (plan en IDEAS.md). Sólo DESC.

K68: excluye — las operaciones salen del motor de fichas y de docs/estrategias, que ya sacan el cambio de contrato."""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.sdk import aporte as A
from edgelab.sdk import en_cuenta as Q
from edgelab.sdk import fichas as F
from edgelab.sdk import senales as S
from edgelab.sdk.causa import por_operacion
from edgelab.sdk.tanda import exigir_subido

AQUI = Path(__file__).parent; IND = ["ES", "NQ", "YM", "RTY"]; SORTEOS = 4000
CAIDA = {"senal": "REBALANCEO_60_40", "parametros": {"solo": 1, "medida": "r1"}}; V20 = {"senal": "MIEDO", "parametros": {"desde": 20.0}}
SES = dict(mercados=IND, ventana=["18:05", "16:35"], stop_atr=None); DOM = dict(mercados=IND, ventana=["18:20", "09:25"], stop_atr=None)
FICHAS = [
    dict(id="DOMINGO", senal="GAP_DOMINGO", filtro=V20, **DOM),
    dict(id="REFUGIO_SIN_IBS", senal="COMBINADA", parametros={"de": [CAIDA], "sin": ["IBS10"]}, **SES),
    dict(id="IBS_Y_REFUGIO", senal="COMBINADA", parametros={"de": ["IBS10", CAIDA], "minimo": 2}, **SES),
    dict(id="IBS_Y_ESTRES", senal="COMBINADA", parametros={"de": ["IBS10", "ESTRES_VIX"], "minimo": 2}, **SES),
    dict(id="VIX9D", senal="DESCOMPRESION_VIX9D", **SES),
    dict(id="CONTROL_SESION", senal="MIEDO", parametros={"desde": 20.0}, **SES), dict(id="CONTROL_DOMINGO", senal="MIEDO", parametros={"desde": 20.0}, **DOM)]
CAND = ["DOMINGO", "REFUGIO_SIN_IBS", "IBS_Y_REFUGIO", "IBS_Y_ESTRES", "VIX9D"]


def canasta(meses: list[int]) -> pd.DataFrame:
    """Neto por mes de cada familia, a riesgo parejo; vacío antes de su primera operación."""
    out = {}
    aud = json.loads((A.ROOT / "docs/estrategias/AUDITORIA.json").read_text(encoding="utf-8"))
    for f, d in A.familias().items():
        L = []
        for i in d["estrategias"]:
            p = A.ROOT / "docs/estrategias" / f"{i}.csv.gz"
            if not p.exists(): continue
            e = pd.read_csv(p); e["neto"] = e.R_bruto - (e.costo if "costo" in e else float(aud[i]["costo"])); x = e.groupby(e.sesion // 100).neto.sum().reindex(meses).fillna(0.0); x[x.index < e.sesion.min() // 100] = np.nan
            if x.std() > 0: L.append(x / x.std())
        if L: out[f] = pd.concat(L, axis=1).mean(axis=1)
    return pd.DataFrame(out)


def control(o: pd.DataFrame, pozo: pd.DataFrame, rng: np.random.Generator, mismo_dia: bool) -> tuple[float, float]:
    """Mismas operaciones y lados en otras sesiones con miedo: su media y la chance de igualar a la regla."""
    P = pozo.pivot_table(index="fecha", columns="mercado", values="bruto").dropna(); C = pozo.pivot_table(index="fecha", columns="mercado", values="costo").reindex(P.index)
    if mismo_dia: d = pd.to_datetime(o.fecha.astype(str)).dt.dayofweek.unique(); k = pd.to_datetime(P.index.astype(str)).dayofweek.isin(d); P, C = P[k], C[k]
    f, j = pd.factorize(o.fecha)[0], [list(P.columns).index(m) for m in o.mercado]; l, n = o.lado.to_numpy(float), o.fecha.nunique(); X, c = P.to_numpy(), C.to_numpy(); m = np.empty(SORTEOS)
    for i in range(SORTEOS): r = rng.choice(len(X), n, replace=n > len(X))[f]; m[i] = (X[r, j] * l - c[r, j]).mean()
    return float(m.mean()), float((1 + (m >= (o.bruto - o.costo).mean()).sum()) / (SORTEOS + 1))


def main() -> None:
    exigir_subido(AQUI); ops = {k: v[v.fecha >= 20110101].reset_index(drop=True) for k, v in F.avisos(F.operaciones(FICHAS, procesos=2)).items()}; rng = np.random.default_rng(20261230)
    meses = A.meses_desc(201101, 202609); B = canasta(meses); M = S.cargar_con_pasado("ES")
    r = pd.Series(np.nan_to_num(S.retorno16(M.S)), index=M.ses.astype(int)); r = r[[int(x) // 100 in set(meses) for x in r.index]]; bolsa = r.groupby(r.index // 100).sum().reindex(meses).fillna(0.0); filas = []
    for i in CAND:
        for nombre, o in [(i, ops[i])] + ([("DOMINGO sólo compras (vista después)", ops[i][ops[i].lado > 0])] if i == "DOMINGO" else []):
            o = o.reset_index(drop=True); neto = o.bruto - o.costo; media, t = por_operacion(neto.to_numpy(), o.fecha.to_numpy()); cm, pc = control(o, ops["CONTROL_DOMINGO" if i == "DOMINGO" else "CONTROL_SESION"], rng, i == "DOMINGO")
            x = (neto.groupby(o.fecha // 100).sum() / 4).reindex(meses).fillna(0.0); s = A.suma_a_canasta(B, x, bolsa, pc); otras = {k: round(float(B[k].corr(x)), 2) for k in B}; dia = neto.groupby(o.fecha).mean().sort_values()
            s30 = A.suma_a_canasta(B - .7 * B.mean(), x - .7 * x.mean(), bolsa, pc)
            q = Q.juzgar(o, .3); filas.append(dict(id=nombre, ops=len(o), dias=int(o.fecha.nunique()), dias_mes=round(o.fecha.nunique() / len(meses), 2), neto=round(media, 4), t_operacion=round(t, 2), desde_2018=round(float(neto[o.fecha >= 20180101].mean()), 4), sin_5_dias=round(float(dia.iloc[:-5].mean()), 4), control=round(cm, 4), **s, canasta_30=[s30["canasta_antes"], s30["canasta_despues"]], parecido=otras, cuenta=q and {k: q[k] for k in ("neto_usd", "con_orb_neto", "con_orb_pierde", "veredicto")}))
    json.dump(filas, open(AQUI / "RESULTADOS.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for q in filas: print(json.dumps(q, ensure_ascii=False), "\n")


if __name__ == "__main__": main()
