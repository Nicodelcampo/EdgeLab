# ---- corrida (LISTA, COSTES, DIAS_DESC, MODO, SALIDA inyectados)
import glob, gc, json, os, time
import pyarrow.parquet as pq
T0 = time.time(); HOLD = 20261001; NSM = 60_000_000_000
assert all(d < HOLD for d in DIAS_DESC)
TKS = {"NQ": .25, "ES": .25, "YM": 1.0, "RTY": .1, "GC": .1, "6E": .00005, "6J": 5e-7, "6B": .0001, "ZB": .03125, "MBT": 5.0}
for s in ("6E", "6J", "6B", "ZB", "MBT"):
    TICK[s] = TKS[s]; FILA[s] = {"ZB": 1, "6B": 1}.get(s, 2); RTH[s] = (570, 960) if s == "MBT" else (500, 900)
CONF = ((90.0, 200, False), (97.5, 100, False), (90.0, 200, True), (97.5, 100, True)); VELAS = (25, 50, 100, 200, 400, 800, 1600, 3200, 6400); OBJ = 10.0
def log(*a): print(f"[{time.time()-T0:6.0f}s]", *a, flush=True)
def velas1(T):
    k = T["td"] * 10000 + T["sm"]; n = len(k); st = np.flatnonzero(np.r_[True, k[1:] != k[:-1]]); i1 = np.r_[st[1:], n] - 1; p = T["px"]
    return dict(i0=st, i1=i1, o=p[st], c=p[i1], h=np.maximum.reduceat(p, st), l=np.minimum.reduceat(p, st), v=np.add.reduceat(T["vol"], st), td=T["td"][st])
def una(SYM):
    TK = TKS[SYM]; pf = pq.ParquetFile(glob.glob(f"{ENTRADA}/**/{SYM}_ticks.parquet", recursive=True)[0]); md = pf.metadata; nom = pf.schema_arrow.names
    pide = lambda *o: next(c for c in o if c in nom)
    cts, cv, cpx, cb, ca, cc = pide("ts_utc_ns", "ts_ns"), pide("volume", "vol"), pide("price_ticks"), pide("bid_ticks"), pide("ask_ticks"), pide("contract")
    it = nom.index(cts); R = [md.row_group(g).column(it).statistics for g in range(md.num_row_groups)]; R = [(x.min, x.max) for x in R]
    log(SYM, "filas", md.num_rows, "grupos", len(R), "bid/ask", cb, ca)
    td_de = lambda u: (lambda t: np.asarray(t.year * 10000 + t.month * 100 + t.day, np.int64))(pd.to_datetime(u * NSM, utc=True).tz_convert("America/New_York") + pd.Timedelta(hours=6))
    bl = [[DIAS_DESC[0]]]
    for a, b in zip(DIAS_DESC[:-1], DIAS_DESC[1:]):
        if (pd.Timestamp(str(b)) - pd.Timestamp(str(a))).days > 4: bl.append([])
        bl[-1].append(b)
    ev, est, info, vela = [], [], [], None
    for b in bl:
        lo = pd.Timestamp(str(b[0])).value - 86_400_000_000_000; hi = pd.Timestamp(str(b[-1])).value + 86_400_000_000_000; P0 = []
        for g, (x, y) in enumerate(R):
            if y < lo or x > hi: continue
            t = pf.read_row_group(g, columns=[cts, cpx, cb, ca, cv, cc]).to_pandas(); u, inv = np.unique(t[cts].to_numpy(np.int64) // NSM, return_inverse=True)
            t = t[np.isin(td_de(u), b)[inv]]
            if len(t): P0.append(t)
        if not P0: continue
        d = pd.concat(P0, ignore_index=True); del P0
        o = np.argsort(d[cts].to_numpy(np.int64), kind="stable"); d = d.iloc[o]; ts = d[cts].to_numpy(np.int64).copy(); u, inv = np.unique(ts // NSM, return_inverse=True)
        ny = pd.to_datetime(u * NSM, utc=True).tz_convert("America/New_York"); mn = np.asarray(ny.hour * 60 + ny.minute, np.int64)[inv]; td = td_de(u)[inv]
        g = lambda c: np.nan_to_num(d[c].to_numpy(float)).astype(np.int64)
        T = dict(px=g(cpx), vol=d[cv].to_numpy(float).copy(), bid=g(cb), ask=g(ca), td=td, sm=(mn + 360) % 1440); con = d[cc].astype("category").cat.codes.to_numpy().copy(); del d; gc.collect()
        ses = session_ids(ts)
        if vela is None:
            med = {}
            for v in VELAS: med[v] = float(np.mean(bt2a_rapido(T["px"], T["vol"], T["bid"], T["ask"], ses, v, 101.0, 10**9, TK)[2]))
            vela = 25 if SYM == "NQ" else min(VELAS, key=lambda v: abs(np.log(max(med[v], .1) / 11.4))); info.append(dict(rangos=med, vela=vela)); log(SYM, "rango medio por vela", med, "->", vela)
        M = velas1(T); P = dict(sym=SYM, fe=M["td"], mn=mn[M["i0"]], o=M["o"] * TK, h=M["h"] * TK, l=M["l"] * TK, c=M["c"] * TK, v=M["v"]); w, ini = np.unique(P["fe"], return_index=True)
        P.update(dias=w, ini=ini, fin=np.r_[ini[1:], len(P["fe"])]); k0 = con[M["i0"]]; P["empalme"] = {int(P["fe"][a]) for k, a in enumerate(ini[1:], 1) if k0[a] != k0[ini[k - 1]]}
        P["atr5"] = marco(P, 5)["atr_m1"]; dia, cierre = matriz_dia(P); mm = P["mn"]; vale = ((mm < 900) | (mm >= 1085)) & (P["atr5"] > 0); prev = np.r_[np.nan, P["c"][:-1]]
        NIV = {}
        for q, fu in enumerate(("rth_prev", "full_prev")):
            NIV[1 + q] = niveles(P, fu)
            for j, m in enumerate(("+", "-", "otro")): NIV[3 + 3 * q + j] = nivel_falso(P, fu, m)
        def roto(lv, s):
            x = np.nan_to_num((P["c"] - lv) * s - .25 * P["atr5"], nan=-1.0) > 0; cs = np.cumsum(x); b0 = cs[P["ini"][dia]] - x[P["ini"][dia]]; return (cs - x - b0) > 0
        Z = {c: (roto(v[0], 1), roto(v[1], -1)) for c, v in NIV.items()}
        coste = COSTES[SYM] / P["atr5"]
        def fila(i, s, cod, cfg, px=None):
            r = retornos(P, i, dia, cierre) * np.asarray(s)[:, None]; px = prev[i] if px is None else px; lv = np.where(s == 1, NIV[cod][0][i], NIV[cod][1][i]) if cod else px
            return pd.DataFrame(dict(cfg=np.int8(cfg), cod=np.int8(cod), fecha=P["fe"][i].astype(np.int32), mn=mm[i].astype(np.int16), lado=np.asarray(s, np.int8), dist=((px - lv) * s / P["atr5"][i]).astype(np.float32), coste=coste[i].astype(np.float32),
                       r15=r[:, 0].astype(np.float32), r30=r[:, 1].astype(np.float32), r60=r[:, 2].astype(np.float32), r120=r[:, 3].astype(np.float32), rc=r[:, 4].astype(np.float32)))
        for c in (1, 2):                                                     # todas las velas en el mismo estado
            for s in (1, -1):
                lv = NIV[c][0 if s == 1 else 1]; i = np.flatnonzero(vale & Z[c][0 if s == 1 else 1] & (np.abs(prev - lv) <= .5 * P["atr5"])); 
                if len(i): est.append(fila(i, np.full(len(i), s), c, -1))
        for q, (pct, mh, nuc) in enumerate(CONF):
            i, s, _ = bt2a_rapido(T["px"], T["vol"], T["bid"], T["ask"], ses, vela, pct, mh, TK, 500, nuc); e = np.searchsorted(M["i0"], i, "right"); ok = e < len(P["fe"]); e, s, i = e[ok], s[ok], i[ok]
            ok = (P["fe"][e] == T["td"][i]) & vale[e]; e, s, i = e[ok], s[ok], i[ok]; _, uu = np.unique(e * 2 + (s > 0), return_index=True); e, s, i = e[uu], s[uu], i[uu]; px = T["px"][i] * TK
            if len(e): ev.append(fila(e, s, 0, q, px))
            for c in NIV:
                lv = np.where(s == 1, NIV[c][0][e], NIV[c][1][e]); h = np.where(s == 1, Z[c][0][e], Z[c][1][e]) & (np.abs(px - lv) <= .5 * P["atr5"][e])
                if h.any(): ev.append(fila(e[h], s[h], c, q, px[h]))
        info.append(dict(desde=int(b[0]), hasta=int(b[-1]), dias=len(w), ticks=len(ts), px_med=float(np.median(P["c"])), atr5_med=float(np.nanmedian(P["atr5"])), coste_med=float(np.nanmedian(coste)))); log(SYM, info[-1]); del T, M, P, Z, NIV; gc.collect()
    E = pd.concat(ev + est, ignore_index=True).assign(sym=SYM); E.to_parquet(f"{SALIDA}/bt2a_{SYM}.parquet", compression="zstd"); json.dump(info, open(f"{SALIDA}/info_{SYM}.json", "w"), indent=1); log(SYM, "FIN", len(E), E[E.cfg >= 0].groupby(["cfg", "cod"]).size().to_dict())
for s in LISTA:
    try: una(s)
    except Exception as ex:
        import traceback; traceback.print_exc(); log("FALLA", s, ex)
