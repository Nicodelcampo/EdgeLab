"""Exploración (sólo DESC): mínimo del día a 1 minuto del CRIPTO_COMBO, con y sin tope por moneda, y la cuenta HyroTrader con ese mínimo.

  python docs/research/cripto_tope_moneda_20261224/minuto.py   # después de medir.py -> CUENTAS_1M.json y MINIMOS_1M.csv.gz

Baja sólo los meses DESC y las monedas con peso; no guarda las velas. El camino usa cierres de 1 minuto simultáneos; `extremos` supone que en
cada minuto todas tocan a la vez su peor precio (cota pesimista)."""
import io
import json
import pickle
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[3]; AQUI = Path(__file__).parent; sys.path.insert(0, str(ROOT)); CACHE = ROOT / "data/cripto_tope_1m"
from edgelab.propfirm import cuenta as Q  # noqa: E402


def bajar(a):
    s, mes = a; u = urllib.parse.quote(f"https://data.binance.vision/data/futures/um/monthly/klines/{s}/1m/{s}-1m-{mes}.zip", safe=":/")
    for _ in range(4):
        try:
            z = zipfile.ZipFile(io.BytesIO(urllib.request.urlopen(u, timeout=60).read())); break
        except urllib.error.HTTPError as e:
            if e.code == 404: return s, None
        except Exception: pass
    else: raise RuntimeError(f"no bajó {s} {mes}")
    con = z.open(z.namelist()[0]); cab = con.readline().decode(); con.close()
    x = pd.read_csv(z.open(z.namelist()[0]), header=None, skiprows=0 if cab[0].isdigit() else 1, usecols=[0, 2, 3, 4], names=["t", "h", "l", "c"], dtype={"t": "int64"})
    x.index = pd.to_datetime(x.t, unit="ms"); return s, x[["h", "l", "c"]].astype("float32")


def mes_a_minimos(mes, dias, G, ex):
    f = CACHE / f"min_{mes}.pkl"
    if f.exists(): return pd.read_pickle(f)
    dd = dias[dias.strftime("%Y-%m") == mes]; t = pd.date_range(dd[0], dd[-1] + pd.Timedelta(hours=23, minutes=59), freq="min"); t = t[t.normalize().isin(dd)]
    usa = set()
    for g in G.values():
        for p in g:
            w = p["W"].shift(1); w = w[w.index.normalize().isin(dd)]; usa |= set(w.columns[(w.abs() > 0).any()])
    P = {s: x for s, x in ex.map(bajar, [(s, mes) for s in sorted(usa)]) if x is not None}; d1, d4 = t.normalize(), t.floor("4h"); out = {}
    for n, g in G.items():
        cie = np.zeros(len(t)); ext = np.zeros(len(t)); falta = tot = 0.0
        for p, k in ((g[0], d1), (g[1], d4)):
            w, c = p["W"].shift(1), p["C"].shift(1); r = pd.Series(0.0, index=t)
            for s in usa & set(w.columns):
                a = w[s].reindex(k).fillna(0.0).to_numpy(); tot += np.abs(a).sum()
                if s not in P: falta += np.abs(a).sum(); continue
                x = P[s].reindex(t); b = c[s].reindex(k).to_numpy(); q = np.nan_to_num(a * (x.c.to_numpy() / b - 1)); e = np.nan_to_num(np.where(a > 0, a * (x.l.to_numpy() / b - 1), a * (x.h.to_numpy() / b - 1)))
                cie += 0.5 * q; ext += 0.5 * e
        q4 = g[1]["neto"]; previo = (q4.groupby(q4.index.normalize()).cumsum() - q4).reindex(d4).fillna(0.0).to_numpy()
        fijo = 0.5 * previo + 0.5 * g[0]["flujo"].reindex(d1).fillna(0.0).to_numpy() + 0.5 * g[1]["flujo"].reindex(d4).fillna(0.0).to_numpy()
        out[n + "_min1m"] = pd.Series(cie + fijo, d1).groupby(level=0).min(); out[n + "_min1m_extremos"] = pd.Series(ext + fijo, d1).groupby(level=0).min(); out[n + "_falta"] = pd.Series(falta / max(tot, 1e-9), dd)
    out = pd.DataFrame(out); out.to_pickle(f); print(mes, len(P), out.filter(like="min1m").min().round(4).to_dict(), flush=True); return out


def main():
    G = pickle.load(open(CACHE / "pesos.pkl", "rb")); S = pd.read_csv(AQUI / "SERIES_DESC.csv.gz", index_col=0, parse_dates=True); parte = sys.argv[1:] and [int(v) for v in sys.argv[1].split("/")]
    meses = sorted(S.index.strftime("%Y-%m").unique())
    if parte: meses = meses[parte[0]::parte[1]]
    with ThreadPoolExecutor(8) as ex: M = pd.concat([mes_a_minimos(m, S.index, G, ex) for m in meses]).sort_index()
    if parte: return
    R = {"dias": len(S), "peso_sin_vela_max": round(float(M.filter(like="falta").max().max()), 4), "minimos": {}, "cuentas": {}}; M.filter(like="min1m").round(6).to_csv(AQUI / "MINIMOS_1M.csv.gz"); plan = Q.planes()["HYRO_UN_PASO"]
    from cripto_prop_hyro_20261215 import COSTO_PLANO
    res = json.loads((AQUI / "RESULTADO.json").read_text(encoding="utf-8"))
    for n in G:
        t = S[n]; mu, sd = t.mean(), t.std() * 365 ** .5
        for k in (("_min4h",) if n == "sin_tope" else ()) + ("_min1m", "_min1m_extremos"):          # H.series arma el mínimo de 4 h con pesos sin tope
            lo = np.minimum(S[n + k] if k == "_min4h" else M[n + k].reindex(S.index), np.minimum(t, 0.0)); R["minimos"][n + k] = dict(peor=round(float(lo.min()), 4), p1=round(float(lo.quantile(.01)), 4))
            for v in (0.10, 0.12, 0.15, 0.20):
                e = v / sd
                for caso, m in (("mitad", mu / 2), ("neto_cero", 0.0), ("bruto_cero", mu - S[n + "_antes_de_costos"].mean())):
                    x = Q.correr((t - mu + m) * e, np.minimum(lo - mu + m, 0.0) * e, plan, caminos=6000, dias=730, costo_plano=COSTO_PLANO * e * res[n]["bruto_medio"]); z = Q.resumir(x, 365); R["cuentas"][f"{n}|vol{round(v * 100)}|{caso}|{k[1:]}"] = {q: z[q] for q in ("p_retiro12", "p_una12", "neto12", "evals24", "meses_primer_retiro")}
    R["sin_2026_mitad"] = {}; q = S.index.year < 2026                                                                    # control: ¿depende la cuenta de 2026?
    for n in G:
        t = S[n][q]; lo = np.minimum(M[n + "_min1m"].reindex(t.index), np.minimum(t, 0.0)); mu, sd = t.mean(), t.std() * 365 ** .5
        for v in (0.15, 0.20):
            z = Q.resumir(Q.correr((t - mu / 2) * v / sd, np.minimum(lo - mu / 2, 0.0) * v / sd, plan, caminos=6000, dias=730, costo_plano=COSTO_PLANO * v / sd * res[n]["bruto_medio"]), 365)
            R["sin_2026_mitad"][f"{n}|vol{round(v * 100)}"] = {k: z[k] for k in ("p_retiro12", "p_una12", "neto12", "evals24")}
    R["costo_pb_ida_y_vuelta"] = {n: round(res[n]["costo_anual_pct"] * 100 / (res[n]["rotacion"] * 12), 1) for n in G}
    (AQUI / "CUENTAS_1M.json").write_text(json.dumps(R, indent=1, ensure_ascii=False) + "\n", encoding="utf-8"); print(json.dumps(R["minimos"], indent=0), R["peso_sin_vela_max"])
    for k, v in R["cuentas"].items(): print(k, v)


if __name__ == "__main__": sys.path.insert(0, str(ROOT / "tools")); main()
