"""¿Me llenan a mí? Oferta a un precio fijo durante una hora, llenada sólo si alguien pagó más. Uso: python me_llenan.py <carpeta de juntar.py> <series.json> <salida.json> [segundos de la ventana]. K68: sin futuros."""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

P = Path(sys.argv[1]); W = int(sys.argv[4]) if len(sys.argv) > 4 else 3600; SER = {s["ticker"]: (s.get("category") or "?", s.get("fee_type") or "?") for s in json.load(open(sys.argv[2]))["series"]}; c = duckdb.connect(); c.execute("set threads=4; set memory_limit='9GB'; set TimeZone='UTC'")
m = c.execute(f"select row_number() over (order by ticker) id, ev, serie, r='yes' si, epoch(cierre::timestamptz)::bigint cierre from '{P}/contratos.parquet'").df(); viejo = {s[2:]: v for s, v in SER.items() if s.startswith("KX")}
inf = {s: SER.get(s) or viejo.get(s) or ("Financials" if s[:3] in ("INX", "NAS") else "?", "quadratic") for s in m.serie.unique()}; m["cat"] = m.serie.map(lambda s: "Combinadas" if "MVE" in s or "MULTIGAME" in s else inf[s][0]); m["fee"] = m.serie.map(lambda s: .0175 if "maker" in inf[s][1] else 0.); c.register("m", m)
c.execute(f"""create table b as select id, seg//{W} b, arg_max(precio, seg)::int ult, max(precio) filter (compra)::int alto, min(precio) filter (not compra)::int bajo, count(*) ops, sum(n) n from '{P}/ops-*.parquet' group by 1, 2""")
# el último precio es el de la ventana anterior con operaciones, hasta 24 horas atrás: nada de la ventana en curso
T = c.execute(f"""with x as (select *, lag(ult) over w p, lag(b) over w pb from b window w as (partition by id order by b)) select x.id, x.b, p, alto, bajo, x.ops, m.cat, m.fee, m.ev, m.si, (m.cierre - x.b*{W})/3600.0 h from x join m using (id) where p is not null and x.b - pb <= {86400 // W}""").df()
T["dia"] = T.b * W // 86400; T["par"] = pd.to_datetime(T.dia, unit="D").dt.strftime("%Y%m").rank(method="dense").astype(int) % 2 == 0; print("ventanas con operaciones", len(T), flush=True)


def orden(T, lado, k, dura):
    """SÍ: vendo a p+k. NO: compro SÍ a p−k (es vender NO). Devuelve las llenas con lo ganado en centavos."""
    q = T.p + k if lado == "SÍ" else T.p - k; toca = (T.alto > q if dura else T.alto >= q) if lado == "SÍ" else (T.bajo < q if dura else T.bajo <= q); x = T[toca & (q >= 1) & (q <= 99)]; q = q[x.index]
    g = (q - 100 * x.si if lado == "SÍ" else 100 * x.si - q) - x.fee * q * (100 - q) / 100; return x.assign(q=q, pago=q if lado == "SÍ" else 100 - q, g=g)


def res(x):
    if len(x) < 30: return {"llenas": len(x)}
    d = x.groupby("dia").g.agg(["sum", "size"]); c_ = d["sum"].sum() / d["size"].sum(); se = np.sqrt(((d["sum"] - c_ * d["size"]) ** 2).sum()) / d["size"].sum(); pone = (100 - x.pago).mean()
    return {"llenas": len(x), "por día": round(len(x) / len(d)), "centavos": round(float(c_), 2), "t por día": round(float(c_ / se), 1), "días a favor": round(float((d["sum"] > 0).mean()), 2), "% sobre lo puesto": round(float(c_ / pone * 100), 2), "eventos": x.ev.nunique()}


S = {}; CATS = ["Crypto", "Climate and Weather", "Entertainment", "Mentions", "Combinadas", "Sports", "Financials", "Politics", "Economics"]
for dura in (True, False):
    for lado in ("SÍ", "NO"):
        x = orden(T, lado, 1, dura); f = {}
        for cat in CATS:
            for b, z in (("1-15", x.pago <= 15), ("16-99", x.pago > 15)):
                y = x[(x.cat == cat) & z]; r = res(y); r["impares"], r["pares"] = (f"{(s := res(y[w])).get('centavos')} (t {s.get('t por día')})" for w in (~y.par, y.par)); f[f"{cat} {b}"] = r
        S[f"{'dura' if dura else 'blanda'} {lado}"] = f; print("==", "DURA" if dura else "BLANDA", lado); print(pd.DataFrame(f).T.to_string())
S["más lejos, dura"] = {f"{cat} {lado} +{k}": res(y[y.pago > 15]) for cat in CATS[:4] for lado in ("SÍ", "NO") for k in (2, 3, 5) for y in [orden(T[T.cat == cat], lado, k, True)]}; print(pd.DataFrame(S["más lejos, dura"]).T.to_string())
Path(sys.argv[3]).write_text(json.dumps(S, indent=1, ensure_ascii=False, default=float))
