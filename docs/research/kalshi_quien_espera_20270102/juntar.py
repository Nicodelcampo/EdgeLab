"""Resume todas las operaciones de Kalshi de días DESC: lo que ganó el que tenía la orden puesta, hasta el resultado. Uso: python juntar.py <carpeta fuera del repo>. K68: sin futuros."""
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import duckdb
import pandas as pd

from edgelab.holdout import a5_bloque
from tools.kalshi_operaciones import ORIGEN, dia_de

P = Path(sys.argv[1]); DIAS = pd.date_range("2021-06-01", "2026-09-30"); DESC = pd.DataFrame({"dia": [d.date() for d in DIAS if a5_bloque(int(d.strftime("%Y%m%d"))) == "DESC"]})


def bajar(n):
    f = P / n
    for _ in range(6):
        if f.exists(): break
        try: urllib.request.urlretrieve(f"{ORIGEN}/{n}", f"{f}.p"); Path(f"{f}.p").rename(f)
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(min(int(e.headers.get("Retry-After") or 60), 320))
    return f


def contratos():
    fs = [str(bajar(f"markets-{i:04d}.parquet")) for i in range(4)]; c = duckdb.connect(); c.register("desc_", DESC)
    m = c.execute("select ticker, any_value(event_ticker) ev, any_value(result) r, max(close_time) cierre, max(open_time) abre, max(volume) vol from read_parquet(?) where result in ('yes','no') and volume > 0 and cast(close_time as date) in (select dia from desc_) group by ticker", [fs]).df()
    e = pd.Series(m.ev.unique()); malos = {x for x in e if (d := dia_de(x)) and a5_bloque(d) != "DESC"}; m = m[~m.ev.isin(malos)]; m["serie"] = m.ev.str.split("-").str[0]; m.to_parquet(P / "contratos.parquet"); [Path(x).unlink() for x in fs]; return len(m), m.ev.nunique(), m.serie.nunique()


def resumir(i):
    f = bajar(f"trades-{i:04d}.parquet"); c = duckdb.connect(); c.execute("set threads=2; set memory_limit='4GB'; set TimeZone='UTC'"); c.register("desc_", DESC); s = P / f"res-{i:04d}.parquet"
    c.execute(f"""copy (with t as (select m.serie, m.ev, t.ticker, t.taker_side lado, t.count n, case when t.taker_side='yes' then t.yes_price else 100-t.yes_price end pago, (m.r = t.taker_side) gana,
      date_diff('minute', t.created_time::timestamptz, m.cierre::timestamptz)/60.0 h, strftime(t.created_time::timestamptz, '%Y%m') mes from read_parquet('{f}') t join read_parquet('{P}/contratos.parquet') m using (ticker)
      where cast(t.created_time::timestamptz as date) in (select dia from desc_))
      select serie, ev, lado, mes, case when pago<=5 then 1 when pago<=15 then 6 when pago<=35 then 16 when pago<=65 then 36 when pago<=85 then 66 else 86 end tramo, case when h<1 then 0 when h<6 then 1 when h<24 then 6 when h<168 then 24 else 168 end horas,
      count(*) ops, sum(n) contratos, sum(n*pago) cobrado, sum(case when gana then n*100 else 0 end) pagado, sum(pago - case when gana then 100 else 0 end) uno from t group by all) to '{s}.p' (format parquet)""")
    c.execute(f"""copy (select m.id::int id, (epoch(t.created_time::timestamptz))::int seg, t.yes_price::tinyint precio, t.count::int n, (t.taker_side='yes') compra from read_parquet('{f}') t join (select *, row_number() over (order by ticker) id from read_parquet('{P}/contratos.parquet')) m using (ticker)
      where cast(t.created_time::timestamptz as date) in (select dia from desc_) order by id, seg) to '{P}/ops-{i:04d}.parquet' (format parquet, compression zstd)"""); f.unlink(); Path(f"{s}.p").rename(s); return i


if __name__ == "__main__":
    if not (P / "contratos.parquet").exists(): print("contratos, eventos, series:", contratos(), flush=True)
    with ThreadPoolExecutor(1) as ex:
        for i in ex.map(resumir, [i for i in range(16) if not (P / f"ops-{i:04d}.parquet").exists()]): print("listo", i, flush=True)
