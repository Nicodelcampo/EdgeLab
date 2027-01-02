"""Las pistas que no son fichas: misma regla con la unidad vieja (cruza huecos) y la corregida (por tramo). Correr después de mercados.py.
Uso: python copias.py <carpeta temporal> ibs|oro|europa|swing|id08"""
import os, sys, types
from pathlib import Path

import numpy as np
import pandas as pd

A = Path(__file__).resolve().parent; RAIZ = A.parents[2]; R = A.parent; sys.path[:0] = [str(RAIZ), str(RAIZ / "tools")]
from edgelab import costos, holdout  # noqa: E402
from edgelab.sdk.senales import MICRO, _cboe, media_previa  # noqa: E402

TMP = Path(sys.argv[1]); VER = ("viejo", "nuevo"); COL = ["ficha", "version", "fecha", "mercado", "clase", "bruto", "costo", "R", "precio"]
hueco = lambda f, d=5: (pd.to_datetime(pd.Series(np.asarray(f)).astype(str)).diff().dt.days.fillna(99) > d).to_numpy()  # noqa: E731


def guardar(L, n): D = pd.concat(L, ignore_index=True); assert all(holdout.a5_bloque(int(f)) == "DESC" for f in D.fecha.unique()); D[COL].to_pickle(TMP / f"ops_x_{n}.pkl"); print(D[D.clase == "EVENTO"].groupby(["ficha", "version"]).R.agg(["size", "mean"]).round(4))


def ibs():
    """U = desvío de 120 sesiones previas del retorno 09:30-15:55. `nuevo`: por tramo, mínimo 10; `nuevo60`: por tramo, mínimo original."""
    import ibs_dia_siguiente_rth_20261217 as IB, ibs_retroceso_ejecucion_20261219 as RE
    from edgelab.research import lente_direccional as LD
    IB.BLOQUES = ("DESC",); L = []; crudo = IB.MC.aperturas; ses = {}
    IB.MC.aperturas = lambda s, m, b: ses.setdefault(s, crudo(s, m, b))
    for d, mic in IB.INDICES.items():
        t0 = IB.tabla(d); g = pd.Series(np.cumsum(hueco(ses[d].index)), ses[d].index)      # t0 perdió las filas sin U: se rehace desde el retorno del día
        IB.VENTANA_R, v = 2, IB.VENTANA_R; todo = IB.tabla(d); IB.VENTANA_R = v
        for ver, mn in (("viejo", 60), ("nuevo", 10), ("nuevo60", 60)):
            x = t0.U if ver == "viejo" else todo.dia.groupby(g.reindex(todo.index)).transform(lambda y: y.rolling(120, min_periods=mn).std().shift(1)); t = todo.assign(U=x).dropna(subset=["U"])
            s = pd.DataFrame(dict(d=1.0, clase=np.where(t.ibs_prev < IB.IBS_TOPE, "EVENTO", "NADA"), unidad_pb=t.U, bloque=t.blq), index=t.index)
            o = LD.medir(s, d, mic, ("DESC",), entradas={"A": RE.retroceso_atraviesa(.25, RE.TICK[d], "12:00")}); L.append(o.assign(ficha="IBS_RETROCESO", version=ver, precio=t.p.reindex(o.fecha).to_numpy()))
    guardar(L, "ibs")


def oro():
    sys.path.insert(0, str(R / "opus_nuevo_flujos_20261222")); import base as B
    L = []
    for v in VER:
        q = TMP / f"p_{v}"; q.mkdir(exist_ok=True)
        if not (q / "panel").exists(): os.symlink(TMP / f"panel_{v}", q / "panel")
        B.A = q; p = B.P("GC"); t = np.array([B._loc(int(f), "Asia/Shanghai", "15:00") for f in p.ses]); s = (p.px(t) - p.px("19:00")) / p.u
        for k, clase in ((np.abs(s) > .3, "EVENTO"), (np.abs(s) <= .3, "NADA")):
            o = B.ops(p, np.where(k, np.sign(s), 0), t + 5, "16:30", stop=.75); L.append(o.assign(R=o.bruto - o.costo, mercado="GC", clase=clase, ficha="ORO_MADRUGADA", version=v, precio=pd.Series(p.px("09:30"), p.ses).reindex(o.fecha).to_numpy()))
    guardar(L, "oro")


def europa():
    """DAX: sólo hay velas sin ask (data/m1dk, 2016+): costo 0,0094 ATR, el medido en la original. CAC: bid/ask reales."""
    s = (R / "s2i_neon_temporada/local_intl_companion.py").read_text().replace('Path(r"E:\\EdgeLab-wt-s2i-neon-kaggle-20261221")', f'Path("{RAIZ}")'); C = types.ModuleType("compa"); sys.modules["compa"] = C; exec(compile(s, "compa", "exec"), C.__dict__)
    q = TMP / "dk"; C.DK_ROOT = q
    for n in ("DEUIDXEUR", "FRAIDXEUR"): (q / n).mkdir(parents=True, exist_ok=True)
    if not (q / "FRAIDXEUR/FRAIDXEUR_m1.parquet").exists(): os.symlink(RAIZ / "data/dukascopy_m1/FRAIDXEUR_m1.parquet", q / "FRAIDXEUR/FRAIDXEUR_m1.parquet")
    f = q / "DEUIDXEUR/DEUIDXEUR_m1.parquet"
    if not f.exists():
        P = []
        for d in pd.read_csv(RAIZ / "data/m1dk/DEUIDXEUR-M1-.csv", chunksize=800000):
            d = d[(d.Date >= 20160101) & (d.Date < 20260930)]; d = d[d.Date.map({x: holdout.a5_bloque(int(x)) == "DESC" for x in d.Date.unique()}).astype(bool)]
            if len(d): t = pd.to_datetime(d.Date.astype(str) + " " + d.Time, format="%Y%m%d %H:%M:%S").to_numpy("datetime64[ns]").astype(np.int64); P.append(pd.DataFrame(dict(time_utc_ns=t, **{f"{a}_{b}": d[c].to_numpy(float) for a in ("bid", "ask") for b, c in (("open", "Open"), ("high", "High"), ("low", "Low"), ("close", "Close"))})))
        pd.concat(P).sort_values("time_utc_ns").drop_duplicates("time_utc_ns").to_parquet(f)
    vix = pd.DataFrame(dict(fecha=[20060101, 20060102], vc=[1., 1.], sma20=[1., 1.])); O = {}      # el VIX no entra en estas reglas
    for n, tz in (("DEUIDXEUR", "Europe/Berlin"), ("FRAIDXEUR", "Europe/Paris")):
        x = C.load_dk_cme_aligned(n, tz, vix); S = x["S"]; h, l, c = (S[k].to_numpy(float) for k in "hlc"); cp = np.r_[np.nan, c[:-1]]; ok = S.contig.to_numpy(bool) & np.isfinite(cp); tr = np.where(ok, np.fmax(h, cp) - np.fmin(l, cp), h - l)
        for v in VER:
            u = S.atr.to_numpy(float) if v == "viejo" else media_previa(tr, S.contig.to_numpy(bool), 20, 15); g, net, _, co, _ = C.sim_window_dk(x["AO"], x["BO"], x["BH"], x["BL"], x["BC"], x["MO"], x["MC"], u, np.isfinite(u) & (u > 0), 930, 1315, 15, 1.5)
            if n[:3] == "DEU": co = np.where(np.isfinite(g), .0094 / 1.5, np.nan); net = g - co
            fe = S.fecha.to_numpy(); O[n[:3], v] = pd.DataFrame(dict(fecha=fe, dow=S.dow.to_numpy(), temp=C.season_mask_dates(fe), bruto=g, costo=co, R=net, precio=c, mercado=n[:3])).dropna(subset=["R"])
        del x
    y = pd.read_pickle(TMP / "ops_RTY.pkl"); y = y[y.ficha == "TEMP_RTY"]; y = y.assign(dow=pd.to_datetime(y.fecha.astype(str)).dt.dayofweek, temp=y.clase == "EVENTO")
    for v in VER: O["RTY", v] = y[(y.version == v) & (y.fecha >= 20160101)][["fecha", "dow", "temp", "bruto", "costo", "R", "precio", "mercado"]]
    L = []
    for n, ms, dd in (("DAX_LUN_MAR_VIE", ("DEU",), (0, 1, 4)), ("DAX_CAC_MAR_VIE", ("DEU", "FRA"), (1, 4)), ("DAX_RTY_LUN_MAR", ("DEU", "RTY"), (0, 1))):
        for v in VER: z = pd.concat([O[m, v] for m in ms]); z = z[z.dow.isin(dd)]; L.append(z.assign(ficha=n, version=v, clase=np.where(z.temp, "EVENTO", "NADA")))
    guardar(L, "europa")


def _ses(s): t = pd.read_pickle(TMP / f"ses_{s}.pkl"); return t, t.off.to_numpy(float), np.cumsum(~t.contigua.to_numpy(bool)), costos.friccion_rt_puntos(MICRO.get(s, s), "base")
def _vix(f): c = _cboe(); c = c[["vix_close", "vix9d_close"]].copy(); c["rel"] = c.vix_close / c.vix_close.rolling(10, min_periods=6).mean(); r = c.vix9d_close / c.vix_close; c["cruce"] = (r < 1) & (r.shift(1) >= 1); c["pico"] = r.rolling(10).max(); return c.reindex(pd.to_datetime(pd.Series(f).astype(str)))      # cierre del mismo día, se usa 18:05


def swing():
    L = []
    for s in ("ES", "NQ", "YM", "RTY", "EMD"):
        t, off, g, k = _ses(s); c, ap = t.c1555.to_numpy() + off, t.ap.to_numpy() + off; ib = ((t.c1555 - t.l) / (t.h - t.l)).to_numpy(); r = (t.hi - t.lo).where(~t.empalme); rel = _vix(t.ses).rel.to_numpy(); f = t.ses.to_numpy(); n = len(t)
        for v in VER:
            a = (r.rolling(20, min_periods=12).mean() if v == "viejo" else r.groupby(g).transform(lambda y: y.rolling(20, min_periods=12).mean())).to_numpy(); amp = ((t.h - t.l) / a); amplio = (amp > amp.rolling(250, min_periods=60).median()).to_numpy()
            for nom, q in (("IBS30_CON_MIEDO", rel >= 1.1), ("IBS30_SIN_MIEDO", rel < 1.1), ("IBS30_RANGO_AMPLIO", amplio), ("IBS30_RANGO_CHICO", ~amplio)):
                pos = -1
                for i in range(n - 1):
                    if i <= pos or not (ib[i] < .3 and q[i] and np.isfinite(a[i]) and np.isfinite(c[i])): continue
                    w = [j for j in range(i + 1, min(i + 6, n)) if g[j] == g[i] and np.isfinite(c[j])]
                    if not w or not np.isfinite(ap[w[0]]): continue
                    e = next((j for j in w if ib[j] > .5), w[-1]); b = (c[e] - ap[w[0]]) / a[i]; pos = e
                    L.append((nom, v, int(f[w[0]]), s, "EVENTO", b, k / a[i], b - k / a[i], float(t.c1555.iloc[i])))
    guardar([pd.DataFrame(L, columns=COL)], "swing")


def id08():
    """El código original no está en el repo: se prueban entradas y stops hasta dar con 29/29/29/13 operaciones y +0,267."""
    L = []; P = []
    for s in ("ES", "NQ", "YM", "RTY"):
        t, off, g, k = _ses(s); h, l, c = t.hs.to_numpy(), t.ls.to_numpy(), t.c.to_numpy(); V = _vix(t.ses); sg = (V.cruce & (V.pico >= 1.1)).to_numpy(bool); n = len(t); cp = np.r_[np.nan, c[:-1]]; ok = t.contigua.to_numpy(bool); tr = np.where(ok, np.fmax(h, cp) - np.fmin(l, cp), h - l); x = pd.Series(tr)
        for v in VER:
            u = (x.rolling(20, min_periods=15).mean().shift(1) if v == "viejo" else x.groupby(g).transform(lambda y: y.rolling(20, min_periods=15).mean().shift(1))).to_numpy()
            for st in (1., 1.5, 2., 2.5, 0.):
                for lag in (0, 1):
                    i = 0
                    while i < n - 4:
                        d = i - lag
                        if d >= 0 and sg[d] and g[d] == g[i] and np.isfinite(u[i]) and g[i + 4] == g[i]:
                            rie = u[i] * (st or 1); y = c[i + 4]
                            if st and (l[i + 1:i + 5] <= c[i] - rie).any(): y = c[i] - rie
                            b = (y - c[i]) / rie; P.append((f"ID08_s{st}_l{lag}", v, int(t.ses.iloc[i]), s, "EVENTO", b, k / rie, b - k / rie, float(t.c1555.iloc[i]))); i += 4
                        else: i += 1
    D = pd.DataFrame(P, columns=COL); print(D[D.version == "viejo"].pivot_table(index="ficha", columns="mercado", values="R", aggfunc=["size", "mean"]).round(3)); D.to_pickle(TMP / "id08_pruebas.pkl"); guardar([D], "id08")


if __name__ == "__main__": globals()[sys.argv[2]]()
