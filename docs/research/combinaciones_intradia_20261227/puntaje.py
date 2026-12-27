"""K68: excluye — parte de `operaciones.py`, sin empalmes. Som, Franklin y los módulos: en la cuenta, y si su bruto crece con el puntaje de causas escrito en IDEAS.md.
Uso: puntaje.py CARPETA_DE_OPERACIONES"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
from edgelab import costos
from edgelab.sdk import en_cuenta as E, senales as S
AQUI = Path(__file__).parent; INDICES = ("NQ", "ES", "RTY", "YM"); RUPTURAS = ("T", "V", "F", "N", "SOM", "FRANKLIN")
SEG, CON = ["ida_y_vuelta", "abrio_a_favor", "acompanan", "ultimos_45", "vix_alto"], ["solo", "estirado", "vix_alto", "ida_y_vuelta"]
def rellenar(C):
    i = np.where(np.isfinite(C), np.arange(C.shape[1]), -1); i = np.maximum.accumulate(i, 1); return np.where(i >= 0, np.take_along_axis(C, np.maximum(i, 0), 1), np.nan)
def mercados(): 
    with ThreadPoolExecutor(2) as ex: return dict(zip(INDICES, ex.map(lambda s: S.cargar_con_pasado(s, ("DESC",)), INDICES)))
def panel(M):
    a, pc = S.ancho_sesion(M), M.previo(M.ultimo(960)); ab, ci = M.primera(M.O, 570, 5), M.ultimo(960); h, l = M.rango(570, 960); cuerpo = np.abs(ci - ab) / np.maximum(h - l, 1e-9)
    med = pd.Series(cuerpo).rolling(250, min_periods=120).median().to_numpy(); v = S._cboe().vix_close.dropna(); vix = S._de_la_vispera(M, v.rolling(250, min_periods=120).rank(pct=True))
    return dict(C=rellenar(M.C), ancho=a, previo=pc, abre=ab, ida=M.previo((cuerpo < med).astype(float)), vix=vix, fila=pd.Series(np.arange(len(M.ses)), index=M.ses))
def reloj(o, M):
    """Minuto real de la entrada. Los módulos marcan el final de la vela: su precio es la apertura del minuto anterior; sin esto las condiciones veían un minuto del futuro."""
    if not np.isfinite(o.precio).any(): return o
    i = pd.Series(np.arange(len(M.ses)), index=M.ses).reindex(o.fecha).to_numpy().astype(int); m = (o.t_in.dt.hour * 60 + o.t_in.dt.minute).to_numpy(); c = np.clip(np.where(m >= 1080, m - 1440, m) - S.M0, 2, S.COLUMNAS_MIN - 1); igual = [np.nanmean(np.abs(o.precio.to_numpy() - M.O[i, c - k]) < .3) for k in (0, 1)]
    k = 0 if igual[0] > .9 else 1 if igual[1] > .9 else 2; print("   reloj: la entrada es", k, "minutos antes de la marca" if k < 2 else "(precio no reconocido: se usa lo más prudente)", np.round(igual, 2)); return o.assign(t_in=o.t_in - pd.Timedelta(minutes=k), t_out=o.t_out - pd.Timedelta(minutes=min(k, 1)))
def condiciones(o, s, MM, P):
    p, M = P[s], MM[s]; i = p["fila"].reindex(o.fecha).to_numpy(); assert np.isfinite(i).all(); i = i.astype(int); m = o.t_in.dt.hour.to_numpy() * 60 + o.t_in.dt.minute.to_numpy(); m = np.where(m >= 1080, m - 1440, m); L = o.lado.to_numpy(float)
    def en(q, k, mm): j = np.clip(mm - S.M0 - 1, 0, S.COLUMNAS_MIN - 1); return np.where(k >= 0, q["C"][np.maximum(k, 0), j], np.nan)          # último cierre conocido antes del minuto
    px, a = en(p, i, m), p["ancho"][i]; de = np.where(m > 575, p["abre"][i], p["previo"][i]); junto = []
    for x in INDICES:
        if x == s: continue
        q = P[x]; k = q["fila"].reindex(o.fecha).fillna(-1).to_numpy(int); d = np.where(m > 575, q["abre"][k], q["previo"][k]); junto.append(np.where(k >= 0, L * (en(q, k, m) - d), np.nan))
    J = np.array(junto); hay = np.isfinite(J).sum(0); fav = L * (px - en(p, i, m - 45)); dia = L * (px - p["previo"][i]) / a; b = lambda c, v: np.where(v, c, np.nan).astype(float)
    ap = np.where(m > 570, L * (p["abre"][i] - p["previo"][i]), L * (px - p["previo"][i])); X = pd.DataFrame(dict(ida_y_vuelta=p["ida"][i], abrio_a_favor=b(ap > 0, np.isfinite(ap)), acompanan=b((J > 0).sum(0) == hay, hay >= 2), ultimos_45=b(fav > 0, np.isfinite(fav)), vix_alto=b(p["vix"][i] > .5, np.isfinite(p["vix"][i])),
                     solo=b((J > 0).sum(0) > 0, hay >= 2), estirado=b(dia <= -.3, np.isfinite(dia))), index=o.index)
    t = o.t_out.dt.hour.to_numpy() * 60 + o.t_out.dt.minute.to_numpy(); t = np.where(o.fecha != o.sale, 1019, np.where(t >= 1080, t - 1440, t))
    peor = np.zeros(len(o))
    for n, (r, x, y, l, e) in enumerate(zip(i, m, t, L, np.where(np.isfinite(o.precio), o.precio, px))):
        w = slice(max(x - S.M0, 0), max(min(y - S.M0 + 1, S.COLUMNAS_MIN), x - S.M0 + 1)); z = l * ((M.L if l > 0 else M.H)[r, w] - e); peor[n] = -np.nanmin(np.r_[0.0, z])
    if "riesgo" in o: peor = np.minimum(peor, o.riesgo.to_numpy(float) * 1.05)
    c = E.contrato(s); v = costos.tick_value_usd(c) / costos.tick_size(c); hoy = p["C"][:, 960 - S.M0 - 1]; hoy = hoy[np.isfinite(hoy) & M.pedidas()][-1]; f = hoy / px * v
    return X.assign(m=m, R=o.bruto.to_numpy() / a, bruto=o.bruto.to_numpy() * f, mae=np.maximum(peor, np.maximum(-o.bruto.to_numpy(), 0)) * f, costo_usd=costos.friccion_rt_usd(c, "base"), costoR=costos.friccion_rt_usd(c, "base") / f / a, usd=1.0, clase="EVENTO", mercado=s, fecha=o.fecha, lado=L, sigue=fav > 0)
def t_dia(x, d): g = pd.DataFrame(dict(x=x, d=d)).dropna(); e = (g.x - g.x.mean()).groupby(g.d).sum(); return g.x.mean() / max((e ** 2).sum() ** .5 / len(g), 1e-12)
def pendiente(y, x, d, g):
    """Pendiente de y en x con media propia por grupo; error agrupado por día."""
    z = pd.DataFrame(dict(y=y, x=x, d=d, g=g)).dropna(); z[["y", "x"]] -= z.groupby("g")[["y", "x"]].transform("mean"); q = (z.x ** 2).sum(); b = (z.x * z.y).sum() / q; e = ((z.y - b * z.x) * z.x).groupby(z.d).sum(); return b, b / ((e ** 2).sum() ** .5 / q), len(z)
def main():
    D = Path(sys.argv[1]); MM = mercados(); P = {s: panel(M) for s, M in MM.items()}; T, F, C, Z = {}, [], [], E.conservacion()
    for r in sorted(D.glob("*_*.pkl")):
        k, s = r.stem.split("_"); o = pd.read_pickle(r); o = o[o.fecha == o.sale].reset_index(drop=True) if k in ("SOM", "FRANKLIN") else o; n = k if s == "NQ" else f"{k}_{s}"; print(n); T[n] = condiciones(reloj(o, MM[s]), s, MM, P)
    for n, x in T.items():
        base = n.split("_")[0]; sigue = x.sigue.mean() > .5; L = SEG if sigue else CON; ok = x[L].notna().all(axis=1); x["puntaje"] = np.where(ok, x[L].sum(axis=1), np.nan); q = Z["rupturas" if base in RUPTURAS else "otra"]; y = x[x.fecha >= 20180101]
        for v, w in (("todas", y), ("con 3 o más", y[y.puntaje >= 3]), ("con menos de 3", y[y.puntaje < 3])):
            j = E.juzgar(w, q); C.append(dict(regla=n, version=v, clase="seguidora" if sigue else "contraria", ops=len(w), queda=q, **({a: b for a, b in j.items() if a != "contratos"} if j else {})))
        for e, w in (("2018+", y), ("antes de 2018", x[x.fecha < 20180101])):
            if len(w) < 100: continue
            b, t, m = pendiente(w.R, w.puntaje, w.fecha, 0); par = w.fecha // 10000 % 2 == 0; F.append(dict(regla=n, etapa=e, clase="seguidora" if sigue else "contraria", ops=m, bruto=w.R.mean(), costo=w.costoR.mean(), por_punto=b, t=t, pares=pendiente(w.R[par], w.puntaje[par], w.fecha[par], 0)[0], impares=pendiente(w.R[~par], w.puntaje[~par], w.fecha[~par], 0)[0], **{f"p{i}": w.R[w.puntaje == i].mean() for i in range(6)}))
    pd.set_option("display.width", 260, "display.max_columns", 40); F, C = pd.DataFrame(F), pd.DataFrame(C); F.round(4).to_csv(AQUI / "PUNTAJE.csv", index=False); C.round(3).to_csv(AQUI / "CUENTA_MODULOS.csv", index=False); print(C.drop(columns=["queda", "bruto_sobre_costo"]).to_string()); print(F.round(3).to_string())
    A = pd.concat([x.assign(regla=n) for n, x in T.items()]); g = np.random.default_rng(1)
    for e, w in (("2018+", A[A.fecha >= 20180101]), ("antes de 2018", A[A.fecha < 20180101])):
        for c in ("seguidora", "contraria"):
            rs = [n for n in T if (T[n].sigue.mean() > .5) == (c == "seguidora")]; z = w[w.regla.isin(rs)]; b, t, m = pendiente(z.R, z.puntaje, z.fecha, z.regla); print(f"\nTODAS {c} {e}: por punto {b:+.4f} t {t:.2f} ops {m} | costo {z.costoR.mean():.3f}"); H = []
            for k in (SEG if c == "seguidora" else CON): H.append((k, *np.round(pendiente(z.R, z[k], z.fecha, z.regla)[:2], 3)))
            print("  cada causa sola:", H)
    A.to_pickle(D / "TODO.pkl")
if __name__ == "__main__": main()
