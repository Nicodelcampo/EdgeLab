"""K68: excluye — descarta la operación cuya sesión de entrada o de salida es la de un empalme o la siguiente. Genera (sólo en local) las operaciones DESC de los módulos, Som al cierre y Franklin.
Uso: operaciones.py SALIDA MODULOS|SOM|FRANKLIN [desde]. Las operaciones no se publican: los módulos son de un producto con licencia."""
import sys, time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import senales as S
from edgelab.sdk.datos import raiz_datos
ROOT = Path(__file__).resolve().parents[3]; sys.path.insert(0, str(ROOT / "tools")); sys.path.insert(0, str(ROOT))
def velas(sym, desde):
    d = pd.read_parquet(raiz_datos() / "m1nt8" / f"{sym}_M1_nonadj_utc.parquet", filters=[("datetime", ">=", pd.Timestamp(desde)), ("datetime", "<", pd.Timestamp("2026-10-01"))]); return d[~d.index.duplicated(keep="last")].sort_index()
def ny(ns): return pd.to_datetime(ns, unit="ns", utc=True).dt.tz_convert("America/New_York").dt.tz_localize(None)
def limpiar(o, sym):
    M = S.cargar_con_pasado(sym, ("DESC",)); e = M.empalme.copy(); e[1:] |= M.empalme[:-1]; bien = set(M.ses[M.pedidas() & ~e].tolist()); ses = lambda t: (t + pd.Timedelta(hours=6)).dt.strftime("%Y%m%d").astype(int)
    o["fecha"], o["sale"] = ses(o.t_in), ses(o.t_out); return o[o.fecha.isin(bien) & o.sale.isin(bien)].reset_index(drop=True)
def modulos(ks, desde):
    from edgelab.research.fundedsyncstack import build_multi_series, correr_modulo, load_m1_data
    m = velas("NQ", desde); r = pd.DataFrame({"ts_ns": m.index.astype("datetime64[ns]").asi8, **{c: m[c].to_numpy() for c in ("open", "high", "low", "close", "volume")}}); del m
    ms = build_multi_series(load_m1_data(r, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False); del r
    for k in ks:
        t0 = time.time(); d = correr_modulo(k, ms, perfil="il_fabrica"); d = d.reset_index(drop=True); o = pd.DataFrame(dict(t_in=ny(d.entry_time_utc), t_out=ny(d.exit_time_utc), lado=d.side, precio=d.entry_price, bruto=d.pnl_pts, mae=(d.mae_usd.abs() / (d.qty * 20)))); print(k, len(d), round(time.time() - t0), "s", flush=True); yield k, limpiar(o, "NQ")
def som(desde):
    from dataclasses import replace
    from edgelab.research.quantlab_mt5 import correr_session_open_momentum
    from edgelab.research.quantlab_mt5.contracts import SessionOpenMomentumConfig
    m = velas("NQ", desde); i = m.index if m.index.tz is None else m.index.tz_convert("UTC").tz_localize(None); t = i.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7); q = ~t.duplicated(keep="last"); m, t = m[q], t[q].tz_localize("UTC")
    df = pd.DataFrame(dict(time=t, ts_ns=np.asarray((t - pd.Timestamp(0, tz="UTC")) // pd.Timedelta("1ns"), dtype=np.int64), **{c: m[c].to_numpy(float) for c in ("open", "high", "low", "close", "volume")})).sort_values("ts_ns").reset_index(drop=True)
    T = correr_session_open_momentum(df, config=replace(SessionOpenMomentumConfig(), close_eod=True, spread_price=0.0), instrument="NQ"); a = lambda c: pd.to_datetime(T[c], unit="ns") - pd.Timedelta(hours=7)
    r = (T.entry_price - T.stop_price).abs(); o = pd.DataFrame(dict(t_in=a("entry_time_utc"), t_out=a("exit_time_utc"), lado=T.side.astype(int), precio=T.entry_price, bruto=T.pnl_pts, mae=np.nan, riesgo=r)); print("SOM_CIERRE", len(o), flush=True); return limpiar(o, "NQ")
def _franklin_mes(D):
    from edgelab.research.estrategias_scrapeadas import ctx_de_m1, franklin as F
    return F(ctx_de_m1(D))
def franklin(sym, desde):
    m = velas(sym, desde); i = m.index if m.index.tz is None else m.index.tz_convert("UTC").tz_localize(None); i = i.tz_localize("UTC").tz_convert("America/New_York").tz_localize(None); q = ~i.duplicated(keep="last")
    D = pd.DataFrame(dict(o=m.open, h=m.high, l=m.low, c=m.close, v=m.volume)).set_axis(i)[q]; 
    with ProcessPoolExecutor(4) as ex: x = pd.concat(ex.map(_franklin_mes, [g for _, g in D.groupby(D.index.year * 100 + D.index.month)]), ignore_index=True)          # el índice va en hora de Nueva York; la etiqueta es el inicio del minuto
    x = x[x.celda.map(lambda c: c[0] != "2R")]; assert x.fecha.is_unique, x.celda.unique(); f = pd.to_datetime(x.fecha.astype(str)); o = pd.DataFrame(dict(t_in=f + pd.Timedelta(hours=10), t_out=f + pd.Timedelta(hours=15, minutes=59), lado=x.lado, precio=np.nan, bruto=x.bruto, mae=np.nan, riesgo=x.riesgo)); print("FRANKLIN", sym, len(o), flush=True); return limpiar(o, sym)
def main():
    S_, que, desde = Path(sys.argv[1]), sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "2010-01-01"; S_.mkdir(parents=True, exist_ok=True)
    if que == "SOM": som(desde).to_pickle(S_ / "SOM_NQ.pkl")
    elif que == "FRANKLIN": [franklin(s, desde).to_pickle(S_ / f"FRANKLIN_{s}.pkl") for s in ("NQ", "ES")]
    else: [o.to_pickle(S_ / f"{k}_NQ.pkl") for k, o in modulos(que.split(","), desde)]
if __name__ == "__main__": main()
