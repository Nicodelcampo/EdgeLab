"""K68: excluye — `limpiar` de `combinaciones_intradia_20261227/operaciones.py`. Familia C: cada parámetro de la señal, de a uno y con vecinos. La primera pasada guarda las operaciones en local; la segunda elige.
Uso: parametros.py correr CARPETA_LOCAL PARTE/PARTES | parametros.py elegir CARPETA_LOCAL CARPETA_BASE"""
import sys
from multiprocessing import get_context
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from base import AQUI, DESDE  # noqa: E402

from edgelab.sdk import variantes as VA  # noqa: E402
import operaciones as OP  # noqa: E402

NADA = 1e9          # «sin tope»
# regla -> parámetro -> valores a los dos lados del original (el original va en su lugar, marcado con None)
LINEAS = {
    "R": dict(ema_period=(14, None, 30, 40), umbral=(60, 80, None, 120), vwap_atr_mult=(1.5, 2.0, None, 3.5, 50.0), osc_smooth_alpha=(.35, None, .7, 1.0), entry_end_min_et=(630, None, 720, 780), atr_period=(10, None, 20)),
    "Z": dict(min_efficiency_pct=(30., 38., None, 52., 60.), ema_period=(12, 16, None, 25, 30)),
    "T": dict(stop_orb_multiplier=(.75, 1.0, None, 1.5, 2.0), stop_max_points=(60., 80., None, 130., 200.), baseline_target_r=(2.0, 2.5, None, 4.0, 6.0), baseline_trigger_r=(.75, 1.0, None, 1.75, 2.5), knn_flip_probability_threshold=(.55, .6, None, .7, .8), knn_k=(9, None, 25, 40), admission_min_close_location=(.5, None, .7, .8), conditional_exit_minute_et=(900, None, 945)),
    "V": dict(noise_multiplier=(.25, .3, None, .5, .6), vwap_exit_bars=(1, None, 4, 8), latest_entry_eastern=(120000, 133000, None), maximum_trades_per_day=(1, 2, None), topes=(.5, .75, None, 1.5, 3.0), daily_atr_length=(20, 60, None)),
    "N": dict(num_days=(3, 4, None, 7, 10), acceptance_buffer_points=(0., 2., None, 8., 16.), failure_confirmation_bars=(3, None, 12, 30), last_entry_time=(110000, 130000, None), maximum_loss_prior_range_fraction=(.25, .5, None)),
    "C": dict(minimum_gap_points=(0., None, 5., 10.), prior_bars_lookback=(6, 9, None, 18, 24), entry_start_offset_minutes=(90, 120, None, 180), topes=(.5, .75, None, 1.5, 3.0)),
    "F": dict(dur_min=(15, None, 45, 60), tp_rr=(.75, None, 1.5, 2.0, 3.0), delta_threshold=(0, 100, None, 400), max_initial_risk_points=(80., None, 180., NADA), end_h=(12, None, 15)),
    "W": dict(allow_reentries=(False, None), cooldown_bars=(2, None, 15, 30), last_entry_time_central=(100000, 120000, None)),
    "S": dict(st_mult=(2.4, 2.8, None, 3.8), adx_threshold=(15., None, 25., 30.), post_block_min=(15, None, 60)),
    "E": dict(puntos=(.6, None, 1.5, 2.5), trend_period=(30, None, 60, 90), cvd_z_thresh=(0., None, .5, 1.0)),
    "A20": dict(absorb_vol_mult=(1.8, None, 3.2), absorb_price_thresh=(1.4, None, 2.4), hard_stop_atr_mult=(1.0, None, 2.5), st_mult=(1.5, None, 3.0)),
    "Q": dict(risk_reward=(.2, None, .6, 1.0, 2.0), break_margin_ticks=(2, None, 16)),
    "SOM": dict(fast_ema=(6, 9, None, 20, 30), sl_atr_mult=(4., 6., None, 10., 14.), trail_ema=(60, None, 200), trail_start_r=(.25, None, 1.0, 2.0), open_ny=("16:15", None, "16:45", "17:00")),
    "ORB_NQ": dict(stop_atr=(.2, .3, None, .5, .6), rangos=(15, None, 60, (15, 30, 60)), vela=(3, None, 15), salida_vwap=(1, None, 3, 0), minimo=(1, None, 3), hasta=(180, None, 360), disparos=(1, None, 3)),
    "RUPTURA_PREVIA": dict(stop_atr=(.08, .11, None, .2, .3), antes=(15, None, 60, 90), salida_vwap=(1, None, 3, 0), minimo=(1, None, 3), hasta=(120, None), disparos=(1, None, 3)),
}
MS = None


def ajustes(k, p, v):
    from edgelab.research.fundedsyncstack.paridad_vendedor import obtener_config_modulo
    c = obtener_config_modulo(k, perfil="il_fabrica")
    if p == "umbral": return dict(upper_threshold=float(v), lower_threshold=-float(v))
    if p == "topes" and k == "V": return dict(profit_target_usd_per_contract=c.profit_target_usd_per_contract * v, stop_loss_usd_per_contract=c.stop_loss_usd_per_contract * v)
    if p == "topes": return dict(profit_target_amount=c.profit_target_amount * v, stop_loss_amount=c.stop_loss_amount * v)
    if p == "puntos": return dict(stop_points=c.stop_points * v, target_points=c.target_points * v)
    return {p: v}


def una(tarea):
    k, p, v, D = tarea; f = D / f"{k}__{p}__{str(v).replace(':', '')}.pkl"
    if f.exists(): return f.name, -1
    if k == "SOM": o = som(p, v)
    elif k in ("ORB_NQ", "RUPTURA_PREVIA"): o = ficha(k, p, v)
    else:
        from edgelab.research.fundedsyncstack import correr_modulo
        d = correr_modulo(k, MS, perfil="il_fabrica", **({} if v is None else ajustes(k, p, v))).reset_index(drop=True); o = OP.limpiar(pd.DataFrame(dict(t_in=OP.ny(d.entry_time_utc), t_out=OP.ny(d.exit_time_utc), lado=d.side, precio=d.entry_price, bruto=d.pnl_pts, mae=0.0)), "NQ")
    o.to_pickle(f); return f.name, len(o)


def som(p, v):
    import edgelab.research.quantlab_mt5.contracts as K
    viejo = K.SessionOpenMomentumConfig; nuevo = (lambda *a, **q: viejo(*a, **({p: v} | q))) if v is not None else viejo; K.SessionOpenMomentumConfig = nuevo
    try: return OP.som("2006-01-01")
    finally: K.SessionOpenMomentumConfig = viejo


def ficha(k, p, v):
    from copy import deepcopy

    from edgelab.sdk import estrategias as X, fichas as F, senales as S
    f = deepcopy(X.catalogo()[k]["ficha"]); e = f["entrada"].setdefault("parametros", {})
    if v is not None:
        if p == "stop_atr": f["stop_atr"] = v
        elif p == "disparos": f["entrada"]["disparos"] = v
        elif p == "minimo": f["parametros"] = dict(f.get("parametros") or {}, minimo=v)
        else: e[p] = v
        if p in ("antes",): e["vela"] = min(e.get("vela", 5), 15)
    o = F.operar(S.cargar_con_pasado("NQ", ("DESC",)), F.completar(f), detalle=True); o = o[o.clase == "EVENTO"].reset_index(drop=True); t = pd.to_datetime(o.fecha.astype(str)); h = lambda m: pd.to_timedelta(m, "m"); return pd.DataFrame(dict(t_in=t + h(o.m_ent), t_out=t + h(o.m_sal), lado=o.lado, precio=o.p_ent, bruto=o.bruto * o.riesgo_pts, mae=0.0, fecha=o.fecha, sale=o.fecha))


def tareas(D): return [(k, p, v, D) for k, L in LINEAS.items() for p, V in L.items() for v in V if v is not None] + [(k, "original", None, D) for k in LINEAS]


def comprobar(D):
    falta = [f"{k} {p} {v}" for k, p, v, _ in tareas(D) if not (D / f"{k}__{p}__{str(v).replace(':', '')}.pkl").exists()]
    if falta: raise SystemExit(f"faltan {len(falta)} variantes (un proceso sin memoria se muere sin avisar): " + ", ".join(falta))


def correr(D, parte):
    global MS
    a, b = map(int, parte.split("/")); D.mkdir(parents=True, exist_ok=True); T = [t for t in tareas(D) if not (D / f"{t[0]}__{t[1]}__{str(t[2]).replace(':', '')}.pkl").exists()]; T = sorted(T, key=lambda t: t[0] == "SOM")[a::b]
    if any(t[0] not in ("SOM", "ORB_NQ", "RUPTURA_PREVIA") for t in T):
        from edgelab.research.fundedsyncstack import build_multi_series, load_m1_data
        m = OP.velas("NQ", "2010-01-01"); r = pd.DataFrame({"ts_ns": m.index.astype("datetime64[ns]").asi8, **{c: m[c].to_numpy() for c in ("open", "high", "low", "close", "volume")}}); MS = build_multi_series(load_m1_data(r, tz_input="UTC", allow_sellado=False), tz_input="UTC", allow_sellado=False)
    with get_context("fork").Pool(2, maxtasksperchild=8) as P:
        for n in P.imap_unordered(una, T): print(*n, flush=True)
    comprobar(D)


def matriz(D, k, p, V, M, ancho, cierre):
    """Una fila por operación de cada variante; se compara la suma por día, que es lo que ve la cuenta."""
    from edgelab import costos
    c = costos.friccion_rt_usd("MNQ", "base") / 2; hoy = cierre[np.isfinite(cierre) & M.pedidas()][-1]; f = pd.Series(np.arange(len(M.ses)), M.ses); X = []; n = []
    for v in V:
        o = pd.read_pickle(D / f"{k}__{'original' if v is None else p}__{str(v).replace(':', '')}.pkl"); o = o[(o.fecha == o.sale)] if k == "SOM" else o; i = f.reindex(o.fecha).to_numpy().astype(int); r = (o.bruto.to_numpy() - c * o.precio.to_numpy() / hoy) / ancho[i]; s = pd.Series(r).groupby(o.fecha.to_numpy()).sum(); X.append(s); n.append(s.size and len(o))
    d = pd.concat(X, axis=1, keys=range(len(V))); return d.dropna(how="all").sort_index(), n


def main_elegir(D):
    from edgelab.sdk import senales as S
    comprobar(D); M = S.cargar_con_pasado("NQ", ("DESC",)); a, ci = S.ancho_sesion(M), M.ultimo(960); G, dif = [], {}
    for k, L in LINEAS.items():
        for p, V in L.items():
            j = V.index(None); orden = [j] + [q for q in range(len(V)) if q != j]; d, n = matriz(D, k, p, V, M, a, ci); X = d.to_numpy()[:, orden]; ve = [[orden.index(q + e) for e in (-1, 0, 1) if 0 <= q + e < len(V)] for q in orden]; r, z = VA.elegir_afuera(X, d.index.to_numpy(), ve); q = d.index >= DESDE; G.append(dict(regla=k, parametro=p, valor=V[orden[r["elegida"]]]) | r | dict(sumas=" ".join(f"{V[o] if V[o] is not None else 'ORIG'}:{np.nansum(d.to_numpy()[q][:, o]):+.1f}/{np.nansum(d.to_numpy()[~q][:, o]):+.1f}({n[o]})" for o in range(len(V))))); dif[k, p] = z
    G = pd.DataFrame(G); G.round(4).to_csv(AQUI / "PARAMETROS.csv", index=False); pd.set_option("display.width", 330, "display.max_columns", 40, "display.max_colwidth", 150); print(G.drop(columns=["elegida"]).round(3).to_string()); d = pd.concat(dif.values()).groupby(level=0).sum(); print("todas juntas, año afuera:", round(d.sum(), 1), "t", round(d.mean() / d.std() * len(d) ** .5, 2), "| dentro", round(G.dentro.sum(), 1), "| antes", round(G.previo.sum(), 1))


if __name__ == "__main__":
    if sys.argv[1] == "correr": correr(Path(sys.argv[2]), sys.argv[3])
    else: main_elegir(Path(sys.argv[2]))
