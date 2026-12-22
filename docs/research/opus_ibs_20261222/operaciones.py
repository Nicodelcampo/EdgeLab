"""Opus IBS 2026-12-22, paso 1: operaciones DESC de otras formas de sobreventa y del lado corto sobre el motor de fichas; un mercado por corrida.
Uso: python operaciones.py <carpeta_temporal> <ES|NQ|YM|RTY>. Guarda OPS_<sym>.parquet y DIAS_<sym>.parquet (tabla diaria para el swing)."""
import sys, gc
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import fichas as F, senales as S
IND = S.INDICES; M0 = S.M0

def _limpio(M, k):
    """Sin huecos ni empalmes en la sesión y las k anteriores (lo que cruza sesiones se mide sólo ahí)."""
    malo = pd.Series((~M.contigua | M.empalme).astype(float)); return (malo.rolling(k, min_periods=k).max() == 0).to_numpy()

def _dia(M):
    if not hasattr(M, "_d"):
        h, l = M.rango(570, 955); c = M.primera(M.O, 955, 5); H, L = M.rango(M0, 955); ho, lo = M.rango(M0, 570); hh, ll = M.rango(570, 956)
        u = pd.Series(np.where(hh > ll, hh - ll, np.nan)).rolling(20, min_periods=10).mean().to_numpy()   # incluye hoy: se usa sólo vía previo
        M._d = dict(h=h, l=l, c=c, H=H, L=L, ho=ho, lo=lo, u=u, o=M.primera(M.O, 570, 5), o18=M.primera(M.O, M0, 30), c15=M.primera(M.O, 900, 5))
    return M._d

def _ibs(M):
    d = _dia(M); return np.where(d["h"] > d["l"], (d["c"] - d["l"]) / (d["h"] - d["l"]), np.nan)

def _rsi2(M):
    c = _dia(M)["c"]; ok = _limpio(M, 6); x = np.r_[np.nan, np.diff(c)]; y = pd.Series(np.where(np.isfinite(x), x, 0.0))
    a, b = y.clip(lower=0).rolling(6).apply(lambda v: np.average(v, weights=.5 ** np.arange(5, -1, -1)), raw=True), (-y.clip(upper=0)).rolling(6).apply(lambda v: np.average(v, weights=.5 ** np.arange(5, -1, -1)), raw=True)
    return np.where(ok & (a + b > 0), 100 * a / (a + b), np.nan)

def vispera(M, que="ibs", tope=0.10, lado=1):
    """Medida de la sesión anterior (conocida a las 15:55 de la víspera) por debajo de `tope` (compra) o por encima (venta)."""
    d = _dia(M); c = d["c"]; prev = lambda x: np.r_[np.nan, x[:-1]]
    with np.errstate(all="ignore"):
        if que == "ibs": x = _ibs(M)
        elif que == "ibs_noche": x = (c - d["L"]) / (d["H"] - d["L"])
        elif que == "ibs_tarde": h, l = M.rango(780, 955); x = (c - l) / (h - l)
        elif que == "rsi2": x = _rsi2(M)
        elif que == "perfora": x = np.where(_limpio(M, 1), (c - prev(d["l"])) / d["u"], np.nan)
        elif que == "vwap":
            s = slice(M.col(570), M.col(955)); v = np.nan_to_num(M.V[:, s]); t = np.nan_to_num((M.H[:, s] + M.L[:, s] + M.C[:, s]) / 3); x = (c - (v * t).sum(1) / v.sum(1)) / d["u"]
        elif que == "ibs5": h, l = (pd.Series(d[k]).rolling(5) for k in "hl"); h, l = h.max().to_numpy(), l.min().to_numpy(); x = np.where(_limpio(M, 4), (c - l) / (h - l), np.nan)
        elif que.startswith("racha"): k = int(que[5:]); n = np.r_[np.nan, np.diff(c)]; x = np.where(_limpio(M, k), pd.Series(np.sign(n)).rolling(k).max().to_numpy(), np.nan)
        elif que == "ult_hora": x = (c - d["c15"]) / d["u"]
        elif que == "ibs_bajista": m = pd.Series(c).rolling(20).mean().to_numpy(); x = np.where(_limpio(M, 19), np.where(c < m, _ibs(M), 0.5), np.nan)
    x = M.previo(x); return S._r(x < tope if lado > 0 else x > tope, np.isfinite(x), lado)

def temprano(M, que="on_dip", tope=-0.5):
    """Sobreventa del mismo día, conocida al abrir la vela de 09:31 (usa velas hasta la de 09:30)."""
    d = _dia(M); u = M.previo(d["u"]); p = M.primera(M.O, 571, 3)
    with np.errstate(all="ignore"):
        if que == "on_dip": x = (p - d["o18"]) / u
        elif que == "bajo_min": x = (p - M.previo(d["l"])) / u; x[M.empalme] = np.nan
        else: h, l = M.rango(M0, 571); x = np.where(h - l > .3 * u, (p - l) / (h - l), .5); x[~np.isfinite(u)] = np.nan
    return S._r(x < tope, np.isfinite(x))

def en_curso(M, hora=780, ibs=0.10, caida=0.75):
    """A la hora `hora` el precio está en el fondo del rango RTH y a `caida` ATR o más del máximo RTH."""
    d = _dia(M); u = M.previo(d["u"]); h, l = M.rango(570, hora); p = M.primera(M.O, hora, 3)
    with np.errstate(all="ignore"): x = (p - l) / (h - l); y = (h - p) / u
    ok = np.isfinite(x) & np.isfinite(y); return S._r((x < ibs) & (y >= caida), ok)

S.SENALES.update(V=S.Senal(vispera, IND, M0, "opus"), T=S.Senal(temprano, IND, 571, "opus"), C11=S.Senal(en_curso, IND, 660, "opus", parametros=dict(hora=660)),
                 C13=S.Senal(en_curso, IND, 780, "opus", parametros=dict(hora=780)), C15=S.Senal(en_curso, IND, 900, "opus", parametros=dict(hora=900)))
EJ = dict(S0=dict(ventana=["18:30", "16:35"]), S15=dict(ventana=["18:30", "16:35"], stop_atr=1.5), G50=dict(ventana=["18:30", "16:35"], stop_atr=1.0, entrada=dict(disparador="giro", parametros=dict(atr=0.5), disparos=3)), R10=dict(ventana=["09:30", "15:55"], stop_atr=1.0))
VIS = dict(IBS10=("ibs", .10), IBSNOCHE10=("ibs_noche", .10), IBSTARDE10=("ibs_tarde", .10), RSI2_10=("rsi2", 10), RSI2_5=("rsi2", 5), PERFORA=("perfora", 0.0), PERFORA25=("perfora", -.25), VWAP25=("vwap", -.25), VWAP40=("vwap", -.40), IBS5D10=("ibs5", .10), RACHA3=("racha3", 0), ULTHORA25=("ult_hora", -.25))
COR = dict(IBS90=("ibs", .90), IBS95=("ibs", .95), IBS80BAJ=("ibs_bajista", .80), IBS5D95=("ibs5", .95), RSI2_95=("rsi2", 95))
L = [dict(id=f"{k}__{e}", senal="V", parametros=dict(que=q, tope=t), **x) for k, (q, t) in VIS.items() for e, x in EJ.items()]
L += [dict(id=f"C_{k}__{e}", senal="V", parametros=dict(que=q, tope=t, lado=-1), **x) for k, (q, t) in COR.items() for e, x in EJ.items()]
TE = dict(ONDIP50=("on_dip", -.5), ONDIP75=("on_dip", -.75), BAJOMIN=("bajo_min", 0.0), BAJOMIN25=("bajo_min", -.25), IBSNOC10=("ibs", .10))
g = lambda a, n=2, mem=60: dict(disparador="giro", parametros=dict(atr=a, memoria=mem), disparos=n)
for k, (q, t) in TE.items():
    L += [dict(id=f"{k}__R10", senal="T", parametros=dict(que=q, tope=t), ventana=["09:31", "15:55"], stop_atr=1.0), dict(id=f"{k}__RG30", senal="T", parametros=dict(que=q, tope=t), ventana=["09:31", "15:55"], stop_atr=1.0, entrada=g(.3))]
for s, h in (("C11", "11:00"), ("C13", "13:00"), ("C15", "15:00")):
    for c in (.75, 1.25): L.append(dict(id=f"{s}_{int(c*100)}__R10", senal=s, parametros=dict(caida=c), ventana=[h, "15:55"], stop_atr=1.0))
    L.append(dict(id=f"{s}_75__N", senal=s, parametros=dict(caida=.75), ventana=[h, "16:35"], stop_atr=1.0))
for a in (.75, 1.0, 1.5): L.append(dict(id=f"TODOS_G{int(a*100)}_RTH", senal="SIEMPRE", ventana=["09:30", "15:55"], stop_atr=1.0, entrada=g(a, 2, 240)))
L2 = [dict(id=f"{k}__{e}", senal="V", parametros=dict(que=q, tope=t), **EJ[e]) for k, (q, t) in dict(VWAP30=("vwap", -.30), VWAP35=("vwap", -.35), VWAP45=("vwap", -.45), VWAP50=("vwap", -.50), VWAP60=("vwap", -.60), RSI2_3=("rsi2", 3), RSI2_15=("rsi2", 15),
      RACHA2=("racha2", 0), RACHA4=("racha4", 0), IBS15=("ibs", .15), IBS20=("ibs", .20)).items() for e in ("S0", "S15")]      # lote 2: vecinos
for f in L + L2: f["mercados"] = list(IND)

if __name__ == "__main__":
    D, sym = Path(sys.argv[1]), sys.argv[2]; dos = "2" in sys.argv[3:]; M = S.cargar(sym, ("DESC",)); assert set(M.bloque) == {"DESC"}
    out = []
    for f in (L2 if dos else L):
        o = F.operar(M, f); o["id"] = f["id"]; o["act"] = o.clase == "EVENTO"; o["mult"] = f["stop_atr"] if f.get("stop_atr") else 1.0
        out.append(o[["id", "fecha", "lado", "act", "bruto", "costo", "R", "R_adv", "unidad", "mult", "mae"]])
    pd.concat(out).to_parquet(D / f"OPS{2 * dos or ''}_{sym}.parquet")
    d = _dia(M); hh, ll = M.rango(570, 956)
    T = dict(ses=M.ses, contigua=M.contigua, empalme=M.empalme, o=d["o"], h=hh, l=ll, c=d["c"], h55=d["h"], l55=d["l"], o1830=M.primera(M.O, -330, 15), c1635=M.primera(M.O, 995, 15), lnoche=d["lo"], hs=M.rango(M0, 1000)[0], ls=M.rango(M0, 1000)[1])
    pd.DataFrame(T).to_parquet(D / f"DIAS_{sym}.parquet"); print(sym, len(M.ses), len(L), M.ses[0], M.ses[-1])
