"""Agrega las 6 series. Escribe tablas/variantes.csv, pasos.csv, salidas.csv, por_mercado.csv, resumen.json."""
import json, math
from pathlib import Path
import numpy as np, pandas as pd
from correr_a import variantes, SALIDAS, CFG_SAL
AQUI = Path(__file__).parent; T = AQUI / "tablas"; T.mkdir(exist_ok=True)
SYMS = ["NQ","ES","YM","RTY","GC","CL"]; H = ["15","30","60","120","c"]
meta = {s: json.loads((AQUI/f"res/meta_{s}.json").read_text()) for s in SYMS}
MESES = sum(m["dias"] for m in meta.values())/len(SYMS)/21

D = pd.concat([pd.read_parquet(AQUI/f"res/trades_{s}.parquet").assign(sym=i) for i,s in enumerate(SYMS)], ignore_index=True)
D["per"] = np.where(D.fecha < 20220000, 0, 1).astype(np.int8)
for h in H: D[f"n{h}"] = (D[f"r{h}"] - D.coste).astype(np.float32)

def clus(x, f):
    """media y error estándar agrupado por día."""
    ok = np.isfinite(x); x, f = x[ok], f[ok]
    n = len(x)
    if n < 30: return (np.nan, np.nan, n)
    m = x.mean()
    s = pd.Series(x - m).groupby(f).sum().to_numpy()
    return (m, math.sqrt((s**2).sum()) / n, n)

L, solas = variantes()
def desc(vid):
    if vid >= 1000:
        t, tf, kw = solas[vid-1000]
        return dict(tipo="absorcion_sola", fuente="-", tf=tf, tend="-", d=np.nan, rechazo=f"{t}{kw}")
    t, c = L[vid]
    return dict(tipo=t, fuente=c.fuente, tf=c.tf, tend=c.tend, d=c.d, rechazo=c.rechazo if t=="retest" else "-")

filas, mercado = [], []
G = D.groupby(["vid","nivel"], sort=True)
cache = {}
for (vid, niv), g in G:
    f = g.fecha.to_numpy()
    row = dict(vid=vid, nivel=niv, **desc(vid), n=len(g), ops_mes_por_mercado=len(g)/len(SYMS)/MESES, coste_atr=float(g.coste.mean()))
    for h in H:
        for k, col in (("bruto",f"r{h}"),("neto",f"n{h}"),("exceso",f"x{h}")):
            m, se, _ = clus(g[col].to_numpy(float), f)
            row[f"{k}_{h}"] = m; row[f"t_{k}_{h}"] = m/se if se else np.nan
    for p, nom in ((0,"1821"),(1,"2226")):
        q = g[g.per==p]
        for h in ("30","60","c"):
            row[f"neto_{h}_{nom}"] = q[f"n{h}"].mean(); row[f"exceso_{h}_{nom}"] = q[f"x{h}"].mean()
    pm = g.groupby("sym")[["n60","x60"]].mean()
    row["mercados_x60_pos"] = int((pm.x60>0).sum()); row["mercados_n60_pos"] = int((pm.n60>0).sum())
    filas.append(row)
    if niv == "real":
        for s, q in g.groupby("sym"):
            mercado.append(dict(vid=vid, **desc(vid), sym=SYMS[s], n=len(q), bruto_60=q.r60.mean(), neto_60=q.n60.mean(), exceso_60=q.x60.mean(), neto_c=q.nc.mean(), exceso_c=q.xc.mean()))
V = pd.DataFrame(filas)
# BH sobre las variantes reales (retesteo, sin retesteo y absorción sola), 5 horizontes
real = V[V.nivel=="real"]
p = []
for h in H:
    for i, r in real.iterrows():
        t = r[f"t_exceso_{h}"]
        if np.isfinite(t): p.append((math.erfc(abs(t)/math.sqrt(2)), i, h))
p.sort(); m = len(p); q = np.minimum.accumulate(np.array([x[0]*m/(k+1) for k,x in enumerate(p)])[::-1])[::-1]
V["q_min_exceso"] = np.nan
for (pv, i, h), qq in zip(p, q):
    if not V.loc[i,"q_min_exceso"] <= qq: V.loc[i,"q_min_exceso"] = qq
V.round(4).to_csv(T/"variantes.csv", index=False)
pd.DataFrame(mercado).round(4).to_csv(T/"por_mercado.csv", index=False)

# ---- qué aporta cada paso (mismas variantes de tendencia/distancia juntadas) ----
info = pd.DataFrame([dict(vid=v, **desc(v)) for v in range(len(L))])
def pool(vids, niveles):
    q = D[D.vid.isin(vids) & D.nivel.isin(niveles)]
    return q
def dif(a, b, col):
    ma, sa, na = clus(a[col].to_numpy(float), a.fecha.to_numpy()); mb, sb, nb = clus(b[col].to_numpy(float), b.fecha.to_numpy())
    # error de la diferencia agrupando por día las dos muestras juntas
    x = pd.concat([pd.Series((a[col].to_numpy(float)-ma)/na, index=a.fecha.to_numpy()), pd.Series(-(b[col].to_numpy(float)-mb)/nb, index=b.fecha.to_numpy())]).dropna()
    se = math.sqrt((x.groupby(level=0).sum()**2).sum())
    return ma, mb, ma-mb, (ma-mb)/se
pasos = []
def paso(nombre, fu, tf, a, b):
    for h in ("30","60","c"):
        ma, mb, d_, t = dif(a, b, f"x{h}")
        pasos.append(dict(paso=nombre, fuente=fu, tf=tf, h=h, con=ma, sin=mb, diferencia=d_, t=t, n_con=len(a), n_sin=len(b)))
for fu in ("rth_prev","full_prev","dev"):
    for tf in (1,5):
        b = info[(info.fuente==fu)&(info.tf==tf)]
        sr = b[b.tipo=="sin_retest"].vid; rc = b[(b.tipo=="retest")&(b.rechazo=="close")].vid
        paso("1 ruptura real vs nivel falso", fu, tf, pool(sr,["real"]), pool(sr,["+","-","otro"]))
        paso("2 retesteo+rechazo vs entrar en la ruptura", fu, tf, pool(rc,["real"]), pool(sr,["real"]))
        paso("3 retesteo real vs retesteo en nivel falso", fu, tf, pool(rc,["real"]), pool(rc,["+","-","otro"]))
        for te, nom in ((b[b.tend=="ema"].vid, "ema"),):
            no = b[b.tend=="no"].vid
            paso("4 con tendencia EMA50 vs sin filtro (retesteo)", fu, tf, pool(set(te)&set(rc),["real"]), pool(set(no)&set(rc),["real"]))
        def r(nom): return pool(b[(b.tipo=="retest")&(b.rechazo==nom)].vid, ["real"])
        paso("5 rechazo por mecha vs cierre a favor", fu, tf, r("wick"), r("close"))
        paso("6 absorción vs volumen alto sin absorción (en el extremo)", fu, tf, r("absorb"), r("vol_sin_abs"))
        paso("7 absorción vs misma mecha sin volumen (en el extremo)", fu, tf, r("absorb"), r("mecha_sin_vol"))
        ab = b[(b.tipo=="retest")&(b.rechazo=="absorb")].vid
        paso("8 absorción en el extremo real vs en nivel falso", fu, tf, pool(ab,["real"]), pool(ab,["+","-","otro"]))
pd.DataFrame(pasos).round(4).to_csv(T/"pasos.csv", index=False)

# ---- salidas ----
S = pd.concat([pd.read_parquet(AQUI/f"res/salidas_{s}.parquet").assign(sym=s) for s in SYMS], ignore_index=True)
out = []
for (c, niv, st, j), g in S.groupby(["cfg","nivel","stop","sal"]):
    f = g.fecha.to_numpy()
    m, se, n = clus(g.R_neto.to_numpy(float), f)
    out.append(dict(fuente=CFG_SAL[c].fuente, nivel=niv, stop=st, salida=str(SALIDAS[j] or "cierre"), n=n, ops_mes_por_mercado=n/6/MESES,
                    R_bruto=g.R_bruto.mean(), R_neto=m, t_neto=m/se, R_neto_1821=g[g.fecha<20220000].R_neto.mean(), R_neto_2226=g[g.fecha>=20220000].R_neto.mean(),
                    mercados_pos=int((g.groupby("sym").R_neto.mean()>0).sum())))
pd.DataFrame(out).round(4).to_csv(T/"salidas.csv", index=False)
n_ent = len(L)+len(solas); n_sal = len(CFG_SAL)*2*len(SALIDAS)
res = dict(variantes_entrada=n_ent, de_ellas_control_sin_retest=sum(t=="sin_retest" for t,_ in L), variantes_salida=n_sal, total=n_ent+n_sal,
           meses_desc=MESES, pruebas_bh=len(p), meta=meta)
(T/"resumen.json").write_text(json.dumps(res, indent=1))
pd.set_option("display.width",250); pd.set_option("display.max_rows",500)
print(res["total"], n_ent, n_sal, MESES, m)
P = pd.DataFrame(pasos)
print(P[P.h=="60"].drop(columns="h").round(3).to_string(index=False))
r = V[V.nivel=="real"]
c = ["vid","tipo","fuente","tf","tend","d","rechazo","n","ops_mes_por_mercado","neto_30","neto_60","neto_c","exceso_60","t_exceso_60","q_min_exceso","neto_60_1821","neto_60_2226","mercados_n60_pos"]
for h in ("60","c"):
    print("TOP neto", h); print(r.sort_values(f"neto_{h}",ascending=False).head(12)[c].round(3).to_string(index=False))
print("positivas netas 60:", (r.neto_60>0).sum(), "/", len(r), "; en ambos periodos:", ((r.neto_60_1821>0)&(r.neto_60_2226>0)).sum(), "; q<0.1:", (r.q_min_exceso<0.1).sum())
print(r[r.q_min_exceso<0.1][c+["exceso_30","t_exceso_30","exceso_c","t_exceso_c","exceso_15","t_exceso_15"]].round(3).to_string(index=False))
S_ = pd.DataFrame(out)
print(S_[S_.nivel=="real"].sort_values("R_neto",ascending=False).head(10).round(3).to_string(index=False))
print(S_.groupby(["nivel"])[["R_bruto","R_neto"]].mean())
