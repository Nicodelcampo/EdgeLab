"""Una fila por ruptura (rango de 15 y de 60 min) con su resultado y sus rasgos, todo conocido al cierre de la vela de ruptura.

Resultado: misma gestión congelada (stop 0,4 ATR, dos cierres del otro lado del VWAP, 15:55). Uso: senales.py NQ ES YM RTY"""
from base import *
from edgelab.costos import friccion_rt_puntos
FIN, STOP = 1315, .4
warn = np.seterr(all="ignore")
import warnings; warnings.filterwarnings("ignore")


def velas(sym):
    S = pd.read_pickle(TMP / f"dias_{sym}.pkl"); A = np.load(TMP / f"min_{sym}.npy").astype(float); N = len(S)
    x = A[:, AP:AP + 390].reshape(N, 78, 5, 5); c = pd.DataFrame(np.c_[S.px.to_numpy(), A[:, AP:AP + 390, 3]]).ffill(axis=1).to_numpy()[:, 5::5]
    h, l = np.fmax(np.nanmax(x[..., 1], 2), c), np.fmin(np.nanmin(x[..., 2], 2), c); v = np.nansum(x[..., 4], 2)
    o = np.c_[A[:, AP, 0], c[:, :-1]]; vw = np.cumsum((h + l + c) / 3 * v, 1) / np.maximum(np.cumsum(v, 1), 1)
    mo = x[..., 3] - x[..., 0]; vs = np.nansum(np.sign(mo) * x[..., 4], 2)                     # volumen con signo de cada minuto
    med = lambda y: pd.DataFrame(y).shift(1).rolling(20, min_periods=10).median().to_numpy()   # 20 sesiones DESC anteriores
    return dict(S=S, A=A, o=o, h=h, l=l, c=c, v=v, vw=vw, vs=vs, vn=med(v), cvn=med(np.cumsum(v, 1)), rn=med((h - l) / S.atr.to_numpy()[:, None]),
                an={n: med(((h[:, :n].max(1) - l[:, :n].min(1)) / S.atr.to_numpy())[:, None])[:, 0] for n in (3, 12)}, pos={int(f): i for i, f in enumerate(S.fe)})


def salir(x, lv, m, s, st):
    """Igual a regla.operaciones: devuelve (puntos brutos, minuto libre, fue stop)."""
    p = x[m, 0]; niv = p - s * st; u = p
    for r in range(m, FIN):
        o, hi, lo, ci = x[r, :4]
        if ci != ci: continue
        j = (r - AP) // 5 - 1
        if r > m and (r - AP) % 5 == 0 and lv[j] == -s and lv[j - 1] == -s: return s * (o - p), r, False
        if (lo <= niv) if s > 0 else (hi >= niv): return s * ((niv if r == m or s * (o - niv) > 0 else o) - p), r + 1, True
        u = ci
    return s * (u - p), FIN, False


def macro():
    t = pd.read_csv(RAIZ / "config/noticias/calendario_usd_tier1.csv", encoding="utf-8-sig"); t = t[t.impacto == "tier1"]
    q = pd.to_datetime(t.ts_utc.str.rstrip("Z")).dt.tz_localize("UTC").dt.tz_convert("America/New_York"); f = q.dt.strftime("%Y%m%d").astype(int); h = q.dt.hour * 60 + q.dt.minute
    return {k: set(f[q0]) for k, q0 in dict(m0830=h == 510, m1000=h == 600, m1400=(h >= 780), grande=t.evento.isin(["CPI", "NFP_EMPLOYMENT_SITUATION"])).items()}


def tabla(sym, V, M):
    Z = V[sym]; S = Z["S"]; otros = [q for q in V if q != sym]; fr = friccion_rt_puntos(sym, "base"); out = []
    for i, d in enumerate(S.itertuples()):
        x, a = Z["A"][i], d.atr; c, h, l, v, vw, o = (Z[k][i] for k in ("c", "h", "l", "v", "vw", "o")); lv = np.sign(c - vw)
        oi = {q: V[q]["pos"].get(int(d.fe)) for q in otros}; oi = {q: j for q, j in oi.items() if j is not None}
        for n in (3, 12):
            H, L = h[:n].max(), l[:n].min(); f = np.flatnonzero((c[n:] > H) | (c[n:] < L))
            if not len(f) or f[0] + n >= 66: continue
            k = f[0] + n; s = 1 if c[k] > H else -1; m = AP + 5 * (k + 1)
            if not np.isfinite(x[m, 3]) or not a > 0 or np.isfinite(x[AP:m, 3]).mean() < .8 or not np.isfinite(o[0]): continue
            g, fin, stp = salir(x, lv, m, s, STOP * a); p = c[k]; rg = H - L; st = STOP * a
            borde = H if s > 0 else L; m1 = x[AP:AP + 5 * n, 3]; m1 = m1[np.isfinite(m1)]
            # otros índices, a la misma hora
            rot, mv, dentro = [], [], []
            for q, j in oi.items():
                Y = V[q]; hq, lq = Y["h"][j, :n].max(), Y["l"][j, :n].min(); cq = Y["c"][j, k]
                rot.append(cq > hq if s > 0 else cq < lq); mv.append(s * (cq - Y["o"][j, 0]) / Y["S"].atr.iat[j]); dentro.append(s * (cq - (hq + lq) / 2) / max(hq - lq, 1e-9))
            mvn = s * (p - o[0]) / a; pd_ext, pd_op = (d.pdh, d.pdl) if s > 0 else (d.pdl, d.pdh); ok = abs(d.salto) < .5 * a   # reapertura con salto grande: posible empalme, sin nivel de ayer
            nx = d.nh if s > 0 else d.nl; cr = np.sign(c[:k + 1] - vw[:k + 1])
            hv, mn = max(h[k] - l[k], 1e-9), 5 * (k + 1)
            out.append(dict(fe=int(d.fe), n=n, k=int(k), m=m, lado=s, fin=fin, stp=stp, bruto=g / st, costo=fr / st, R=(g - fr) / st, atr=a, atr_pct=a / d.px, atr_rel=d.atr_rel, vix=d.vix,
                ayer=bool(d.ayer), calma=bool(d.calma), nocheok=bool(s * d.noche > .1), ctx=int(d.ayer) + int(d.calma) + int(s * d.noche > .1),
                c_ayer=d.p_ayer, c_calma=1 - d.p_vix, c_noche=s * d.noche,
                # volumen
                v_rango=v[:n].sum() / Z["cvn"][i, n - 1], v_vela=v[k] / Z["vn"][i, k], v_acum=v[:k + 1].sum() / Z["cvn"][i, k], v_acelera=(v[k] / Z["vn"][i, k]) / (v[:n].sum() / Z["cvn"][i, n - 1]),
                v_signo_rango=s * Z["vs"][i, :n].sum() / max(v[:n].sum(), 1), v_signo_vela=s * Z["vs"][i, k] / max(v[k], 1), v_signo_acum=s * Z["vs"][i, :k + 1].sum() / max(v[:k + 1].sum(), 1),
                # tamaño
                r_atr=rg / a, r_habitual=rg / a / Z["an"][n][i], b_exceso=s * (p - borde) / a, b_cuerpo=s * (c[k] - o[k]) / hv, b_rango=hv / a / Z["rn"][i, k], b_cierre=((c[k] - l[k]) if s > 0 else (h[k] - c[k])) / hv,
                hora=k, espera=k - n, d_vwap=s * (p - vw[k]) / a, mov_dia=mvn, recorrido=(h[:k + 1].max() - l[:k + 1].min()) / a,
                # otros índices
                o_rompen=np.mean(rot) if rot else np.nan, o_mueven=np.mean(mv) if mv else np.nan, o_lidera=mvn - np.mean(mv) if mv else np.nan, o_lugar=np.mean(dentro) if dentro else np.nan, o_disp=np.std(mv + [mvn]) if mv else np.nan,
                # tendencia por dentro
                t_deriva=s * (c[n - 1] - o[0]) / max(rg, 1e-9), t_limpia=s * (m1[-1] - m1[0]) / max(np.abs(np.diff(m1)).sum(), 1e-9), t_lugar=(((c[n - 1] - L) if s > 0 else (H - c[n - 1])) / max(rg, 1e-9)),
                t_cruces=int((cr[1:] != cr[:-1]).sum()), t_mismo_vwap=float((cr == s).mean()), t_opuesto=float((h[n:k].max() > H if s < 0 else l[n:k].min() < L) if k > n else 0), t_ult3=s * (c[k] - c[k - 3]) / a,
                # niveles
                l_ayer=s * (pd_ext - p) / a if ok else np.nan, l_ayer_op=s * (p - pd_op) / a if ok else np.nan, l_noche=s * (nx - p) / a, l_fuera_ayer=float(s * (p - pd_ext) > 0) if ok else np.nan, l_fuera_noche=float(s * (p - nx) > 0),
                l_gap=s * (o[0] - d.pdc) / a if ok else np.nan, l_min_nivel=min([y for y in (s * (nx - p) / a, s * (pd_ext - p) / a if ok else np.nan) if y > 0] or [2.]),
                # macro
                m_0830=float(d.fe in M["m0830"]), m_1000=float(d.fe in M["m1000"]), m_1400=float(d.fe in M["m1400"]), m_grande=float(d.fe in M["grande"]), m_nada=float(not any(d.fe in M[z] for z in ("m0830", "m1000", "m1400")))))
    T = pd.DataFrame(out).sort_values(["fe", "m", "n"], kind="stable").reset_index(drop=True); assert all(a5_bloque(int(f)) == "DESC" for f in T.fe.unique())
    T.to_pickle(TMP / f"sen_{sym}.pkl"); return T


def elegir(T, q):
    """Una posición por vez entre las señales marcadas: índice de las tomadas."""
    fe, m, fin, q = T.fe.to_numpy(), T.m.to_numpy(), T.fin.to_numpy(), np.asarray(q, bool); idx = np.flatnonzero(q)
    if not len(idx): return idx
    choca = np.r_[False, (fe[idx][1:] == fe[idx][:-1]) & (m[idx][1:] < fin[idx][:-1])]; return idx[~choca]      # a lo sumo dos señales por día


if __name__ == "__main__":
    V = {s: velas(s) for s in ("NQ", "ES", "YM", "RTY")}; M = macro()
    for s in sys.argv[1:]:
        T = tabla(s, V, M); t = T[T.fe >= 20180101].reset_index(drop=True); i = elegir(t, t.ctx >= 2); e = t.iloc[i]; g = e.R.groupby(e.fe // 100).sum()
        print(s, len(T), "2018+ ctx2", len(e), "bruto", round(e.bruto.mean(), 4), "neto", round(e.R.mean(), 4), "Sharpe", round(g.mean() / g.std() * 12 ** .5, 2), flush=True)
