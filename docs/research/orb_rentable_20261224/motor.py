"""Gestión del ORB de NQ con contexto (regla congelada orb_contexto_nq_rep_20261223). Sólo DESC A5. Exploración."""
import sys, hashlib
import numpy as np, pandas as pd
sys.dont_write_bytecode = True
sys.path.insert(0, "E:/EdgeLab-sistema/docs/research/orb_contexto_nq_rep_20261223")
import regla as R
from edgelab.holdout import a5_bloque
from edgelab.costos import friccion_rt_puntos

AP, FIN, ULT, TK = 930, 1315, 1260, 0.25   # 9:30, 15:55, última entrada 15:00, tick
C1 = friccion_rt_puntos("NQ", "base")
C2 = max(friccion_rt_puntos("NQ", "adverso"), friccion_rt_puntos("MNQ", "adverso"))

def cargar():
    A, dias = R.sesiones(); atr, ayer, calma, noche = R.contexto(A, dias)
    fe = dias.strftime("%Y%m%d").astype(int).to_numpy(); D = []
    am = pd.Series(atr).rolling(250, min_periods=60).median().to_numpy()
    r15 = np.nanmax(A[:, AP:AP+15, 1], 1) - np.nanmin(A[:, AP:AP+15, 2], 1)
    r15m = pd.Series(r15 / atr).shift(1).rolling(250, min_periods=60).median().to_numpy()
    for d in np.flatnonzero((fe >= 20180101) & (fe <= 20260929) & np.isfinite(atr) & np.isfinite(A[:, 1300:FIN, 3]).any(1)):
        if a5_bloque(int(fe[d])) != "DESC": continue
        x = A[d]; b = x[AP:AP+390].reshape(78, 5, 5)
        c = pd.Series(np.r_[pd.Series(x[:AP, 3]).ffill().iloc[-1], x[AP:AP+390, 3]]).ffill().to_numpy()[5::5]
        h, l, v = np.fmax(np.nanmax(b[:, :, 1], 1), c), np.fmin(np.nanmin(b[:, :, 2], 1), c), np.nansum(b[:, :, 4], 1)
        vw = np.cumsum((h+l+c)/3*v) / np.maximum(np.cumsum(v), 1)
        D.append(dict(fe=int(fe[d]), x=x[:FIN, :4].tolist(), c=c.tolist(), lv=np.sign(c-vw).tolist(), h=h, l=l,
                      atr=float(atr[d]), base_ctx=int(ayer[d])+int(calma[d]), noche=float(noche[d]),
                      volr=float(atr[d]/am[d]) if am[d] == am[d] else 1.0,
                      r15=float(r15[d]/atr[d]/r15m[d]) if r15m[d] == r15m[d] else 1.0))
    return D

def pasa(d, s): return d["base_ctx"] + int(s*d["noche"] > .1) >= 2
def rango(d, n): return float(d["h"][:n].max()), float(d["l"][:n].min())

def senales(d):
    """Señal base: primer cierre de 5 min fuera del rango de 15 y de 60 min. (entrada_min, lado, n, precio)"""
    out = []
    for n in (3, 12):
        hi, lo = rango(d, n)
        for k in range(n, 66):
            c = d["c"][k]
            if c > hi or c < lo:
                s = 1 if c > hi else -1; m = AP+5*(k+1)
                if pasa(d, s):
                    p = d["x"][m][0]
                    if p == p: out.append((m, s, n, p))
                break
    out.sort(key=lambda q: q[0]); return out

def salir(d, m, s, p, st, vw=2, tsal=None, trail=None, tgt=None, frac=1.0, be=False, ts=None, mismo=False):
    """Devuelve (bruto en puntos, minuto libre, fue_stop). mismo=True: entrada intrabarra, el stop vale en esa vela."""
    x, lv = d["x"], d["lv"]; nivel = p - s*st; u = p; mejor = p; parte = 0.0; resto = 1.0
    obj = None if tgt is None else p + s*tgt*st
    for r in range(m, FIN):
        o, hi, lo, ci = x[r]
        if ci != ci: continue
        if r > m:
            if tsal is not None and r >= tsal: return parte + resto*s*(o-p), r, False
            if vw and (r-AP) % 5 == 0:
                j = (r-AP)//5 - 1
                if all(lv[j-i] == -s for i in range(vw)): return parte + resto*s*(o-p), r, False
            if ts is not None and r == m+ts[0] and s*(u-p) <= ts[1]*st: return parte + resto*s*(o-p), r, False
        if (lo <= nivel) if s > 0 else (hi >= nivel):
            px = nivel if r == m or s*(o-nivel) > 0 else o
            return parte + resto*s*(px-p), r+1, s*(px-p) < 0
        if obj is not None and not (mismo and r == m) and ((hi >= obj+TK) if s > 0 else (lo <= obj-TK)):
            px = o if r > m and s*(o-obj) > 0 else obj
            if frac >= 1: return s*(px-p), r+1, False
            parte = frac*s*(px-p); resto = 1-frac; obj = None
            if be: nivel = p if s*(p-nivel) > 0 else nivel
        if trail is not None:
            mejor = max(mejor, hi) if s > 0 else min(mejor, lo)
            t = mejor - s*trail
            if s*(t-nivel) > 0: nivel = t
        u = ci
    return parte + resto*s*(u-p), FIN, False

def stop_pts(d, s, n, p, modo):
    a = d["atr"]
    if modo == "extremo" or modo == "mitad":
        hi, lo = rango(d, n); niv = (lo if s > 0 else hi) if modo == "extremo" else (hi+lo)/2
        return max(s*(p-niv), .05*a)
    return modo*a

def correr(D, stop=.4, entrada="mercado", lim=None, re=None, peso=None, detalle=False, **kw):
    out = []
    for d in D:
        a = d["atr"]; sig = []
        if entrada == "mercado":
            sig = [(m, s, n, p, False) for m, s, n, p in senales(d)]
        elif entrada == "stop":
            for n in (3, 12):
                hi, lo = rango(d, n)
                for m in range(AP+5*n, ULT+1):
                    o, h, l, c = d["x"][m]
                    if c != c: continue
                    up, dn = h >= hi+TK, l <= lo-TK
                    if up or dn:
                        s = (1 if o >= (hi+lo)/2 else -1) if (up and dn) else (1 if up else -1)
                        if pasa(d, s): sig.append((m, s, n, max(hi+TK, o) if s > 0 else min(lo-TK, o), True))
                        break
        else:  # límite en el retesteo: lim=(tipo, valor, minutos de espera)
            tipo, val, esp = lim
            for m, s, n, p in senales(d):
                hi, lo = rango(d, n); niv = hi if s > 0 else lo
                L = niv + val*(p-niv) if tipo == "rango" else p - s*val*a
                L = round(L/TK)*TK
                for r in range(m, min(m+esp, ULT+1)):
                    o, h, l, c = d["x"][r]
                    if c != c: continue
                    if (l <= L-TK) if s > 0 else (h >= L+TK):
                        px = min(L, o) if s > 0 else max(L, o)
                        sig.append((r, s, n, px, o != px)); break
        sig.sort(key=lambda q: q[0]); libre = -1
        for m, s, n, p, intra in sig:
            if m < libre: continue
            cola = [(m, p, intra, 0)]
            while cola:
                m1, p1, intra1, nr = cola.pop()
                st = stop_pts(d, s, n, p1, stop)
                g, fin, fue = salir(d, m1, s, p1, st, mismo=intra1, **kw); libre = fin
                w = 1.0 if peso is None else peso(d, st)
                out.append((d["fe"], w*g/st, w*C1/st, w*C2/st, fin-m1, g/a, (C1)/a, w))
                if re and fue and nr == 0:
                    hi, lo = rango(d, n); niv = hi if s > 0 else lo
                    if re == "precio":
                        for r in range(fin, ULT+1):
                            o, h, l, c = d["x"][r]
                            if c == c and ((h >= p1+TK) if s > 0 else (l <= p1-TK)):
                                cola.append((r, max(p1+TK, o) if s > 0 else min(p1-TK, o), True, 1)); break
                    else:
                        dentro = False
                        for k in range(max((fin-AP)//5, n), 66):
                            c = d["c"][k]; m2 = AP+5*(k+1)
                            fuera = s*(c-niv) > 0
                            if not fuera: dentro = True
                            elif (re == "cierre" or dentro) and m2 >= fin and d["x"][m2][0] == d["x"][m2][0]:
                                cola.append((m2, d["x"][m2][0], False, 1)); break
    return pd.DataFrame(out, columns=["fecha", "bruto", "costo", "costo_adv", "dur", "bruto_atr", "costo_atr", "w"])
