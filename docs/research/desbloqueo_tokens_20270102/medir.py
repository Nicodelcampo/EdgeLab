#!/usr/bin/env python3
"""Las seis pruebas de IDEAS.md: vender la moneda contra BTC antes de un desbloqueo grande. Sólo DESC. K68: no aplica, sin futuros de CME.
Uso: python medir.py CARPETA (la que llenó datos.py). Escribe RESULTADOS.json; el funding sale de edgelab.sdk.funding (K87)."""
import json
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).resolve().parent; ROOT = AQUI.parents[2]; sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.sdk import funding as F  # noqa: E402
from edgelab.sdk.tanda import exigir_subido  # noqa: E402

DIA = pd.Timedelta(days=1); COSTO = .30; VOL = 5e6; SORTEOS = 4000
PRUEBAS = {"P1": ("venden", .05, 9e9, -7, 0, -1, False), "P2": ("todos", .05, 9e9, -7, 0, -1, False), "P3": ("venden", .05, 9e9, -7, 0, -1, True),
           "P4": ("venden", .01, .05, -7, 0, -1, False), "P5": ("venden", .05, 9e9, -3, 0, -1, False), "P6": ("venden", .05, 9e9, 1, 8, 1, False)}


def simbolos_bien(E, K):
    """Precio de la moneda según su ficha contra el perpetuo del mismo día: si difieren más de 10 %, el símbolo es de otra."""
    q = {s: x.iloc[len(x) // 2] for s, x in K.groupby("s")}; mal, sin = [], []; pares = E[["s", "gecko"]].drop_duplicates(); por = {}
    for r in pares.itertuples():
        if r.s in q and r.gecko: por.setdefault(int(q[r.s].t.timestamp()), []).append(r)
    for t, rs in por.items():
        u = f"https://coins.llama.fi/prices/historical/{t}/" + ",".join(f"coingecko:{r.gecko}" for r in rs)
        c = json.load(urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-client"}), timeout=60))["coins"]
        for r in rs:
            p = c.get(f"coingecko:{r.gecko}", {}).get("price"); b = q[r.s].o / (1000 if r.s.startswith("1000") else 1)
            if p is None: sin.append(r.s)
            elif abs(p / b - 1) > .1: mal.append((r.s, r.gecko, round(p / b, 3)))
    return mal, sin


class Mercado:
    def __init__(self, K, G):
        self.o = {s: x.set_index("t").o for s, x in K.groupby("s")}; self.v = {s: x.set_index("t").usd for s, x in K.groupby("s")}; self.f = {s: F.limpio(x.set_index("t").tasa) for s, x in G.groupby("s")}; self.desc = {}; self.memo = {}; self.sin_funding = 0

    def es_desc(self, t):
        if t not in self.desc: self.desc[t] = a5_bloque(int(t.strftime("%Y%m%d"))) == "DESC"
        return self.desc[t]

    def op(self, s, t, a, b, lado):
        """% de la pata en la moneda: (precio, funding). None si no se puede operar o toca un día que no es DESC."""
        k = (s, t, a, b, lado)
        if k not in self.memo: self.memo[k] = self._op(*k)
        return self.memo[k]

    def _op(self, s, t, a, b, lado):
        i, j = t + a * DIA, t + b * DIA; o, B = self.o.get(s), self.o["BTCUSDT"]
        if o is None or i not in o.index or j not in o.index or i < o.index[0] + 30 * DIA or not all(self.es_desc(i + n * DIA) for n in range((j - i).days + 1)): return None
        v = self.v[s]; v = v[(v.index < i) & (v.index >= i - 60 * DIA)].tail(7)
        if len(v) < 7 or v.mean() < VOL: return None
        try: f = F.entre(self.f[s], i, j) - F.entre(self.f["BTCUSDT"], i, j)
        except (ValueError, KeyError): self.sin_funding += 1; return None
        return 100 * lado * ((o[j] / o[i]) - (B[j] / B[i])), -100 * lado * f


def medir(E, m, regla, az):
    col, u0, u1, a, b, lado, primero = regla; X = E[(E[col] >= u0) & (E[col] < u1)].sort_values("t")
    if primero: X = X.groupby("s").head(1)
    R, C = [], []; W = b - a
    for r in X.itertuples():
        p = m.op(r.s, r.t, a, b, lado)
        if p is None: continue
        ev = E.t[E.s == r.s]; c = [q for n in range(-180, 181) if abs(n) >= 7 and (abs((r.t + n * DIA - ev).dt.days) >= 7).all() and (q := m.op(r.s, r.t + n * DIA, a, b, lado))]
        R.append(dict(s=r.s, t=r.t, tam=getattr(r, col), precio=p[0], funding=p[1], bruto=sum(p), azar=np.mean([sum(q) for q in c]) if c else np.nan, n_azar=len(c))); C.append(np.array([sum(q) for q in c]))
    R = pd.DataFrame(R); R["neto"] = R.bruto - COSTO; mes = R.groupby(R.t.dt.to_period("M")).neto; sm = mes.sum(); n = len(R); ok = np.array([len(c) >= 10 for c in C]); real = R.bruto[ok].mean()
    z = np.mean([az.choice(c, SORTEOS) for c, k in zip(C, ok) if k], axis=0); e = R.neto - R.neto.mean(); se = np.sqrt((e.groupby(R.t.dt.to_period("M")).sum() ** 2).sum()) / n
    d = dict(casos=n, monedas=int(R.s.nunique()), meses=len(sm), precio=R.precio.mean(), funding=R.funding.mean(), bruto=R.bruto.mean(), neto=R.neto.mean(), neto_caro=R.neto.mean() - COSTO, t_mes=R.neto.mean() / se, gana=100 * (R.neto > 0).mean(),
             mediana=R.neto.median(), peor=R.neto.min(), sin_5=R.neto.sort_values()[:-5].mean(), hasta_2024=R.neto[R.t < "2025"].mean(), desde_2025=R.neto[R.t >= "2025"].mean(), desde_2026=R.neto[R.t >= "2026"].mean(), azar=float(z.mean()), con_azar=int(ok.sum()), p_azar=float((1 + (z >= real).sum()) / (1 + SORTEOS)), dias=W)
    return {k: round(float(v), 4) for k, v in d.items()}, R


def main(dest):
    exigir_subido(AQUI); az = np.random.default_rng(7); E = pd.read_parquet(dest / "eventos.parquet"); K = pd.read_parquet(dest / "klines.parquet"); G = pd.read_parquet(dest / "fundingRate.parquet")
    K = K.sort_values("t"); mal, sin = simbolos_bien(E, K); print("símbolo de otra moneda:", mal, "| sin precio de control:", sin); E = E[~E.s.isin([x[0] for x in mal])]; m = Mercado(K, G); J = dict(otra_moneda=mal, sin_control=sin, pruebas={})
    for k, r in PRUEBAS.items():
        J["pruebas"][k], R = medir(E, m, r, az); print(k, J["pruebas"][k])
        if k == "P1": P1 = R
        if k == "P4": P4 = R
    Q = pd.concat([P4, P1]); g = Q.groupby(pd.cut(Q.tam, [0, .02, .05, .1, 9e9], labels=["1 a 2 %", "2 a 5 %", "5 a 10 %", "10 % o más"]), observed=True)
    J["escalera"] = {k: dict(casos=len(x), neto=round(x.neto.mean(), 3), sobre_azar=round((x.bruto - x.azar).mean(), 3)) for k, x in g}; print(J["escalera"]); J["funding_incompleto"] = m.sin_funding; print("ventanas sin funding completo:", m.sin_funding)
    p = J["pruebas"]["P1"]; J["pasa_P1"] = bool(p["neto"] > 0 and p["t_mes"] >= 2 and p["p_azar"] <= .05 and p["sin_5"] > 0 and p["hasta_2024"] > 0 and p["desde_2025"] > 0 and J["escalera"]["10 % o más"]["neto"] > P4.neto.mean()); print("pasa P1:", J["pasa_P1"])
    (AQUI / "RESULTADOS.json").write_text(json.dumps(J, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__": main(Path(sys.argv[1]))
