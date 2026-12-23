"""No mirada al futuro: truncar la serie no cambia las señales anteriores al corte (serie sintética)."""
import numpy as np, pandas as pd
import va_retest as V

def sintetica(dias=25, semilla=1):
    rng = np.random.default_rng(semilla); partes = []
    for d in pd.bdate_range("2024-03-04", periods=dias):
        i = pd.date_range(d - pd.Timedelta(hours=6), periods=1380, freq="min")
        partes.append(i)
    idx = partes[0].append(partes[1:])
    c = 15000 + np.cumsum(rng.standard_t(4, len(idx))*4); o = np.r_[c[0], c[:-1]]
    h = np.maximum(o,c) + rng.exponential(2,len(idx)); l = np.minimum(o,c) - rng.exponential(2,len(idx))
    v = rng.lognormal(5,1,len(idx))
    return pd.DataFrame(dict(o=o,h=h,l=l,c=c,v=v), index=idx)

def corre(df):
    P = V.preparar(df, "NQ", excluir_empalmes=False); out = {}
    cfgs = [V.Cfg(fu,tf,te,0.25,rechazo=r, retesteo=rt) for fu in ("rth_prev","full_prev","dev") for tf in (1,5)
            for te in ("no","ema") for r in ("close","absorb") for rt in (True,False)]
    for c in cfgs:
        for m in (None,"+"):          # 'otro' permuta días: depende del conjunto de días, se prueba aparte
            S = V.senales(P, c, None if m is None else V.nivel_falso(P, c.fuente, m))
            out[(c,m)] = [(df.index[e], int(s), round(float(n),6), round(float(x),6)) for e,s,n,x in zip(S["e"],S["lado"],S["nivel"],S["ext"])]
    for tf in (1,5):
        for t in ("abs","vol_sin_abs","mecha_sin_vol"):
            S = V.absorcion_sola(P, tf, t, rvol=1.5)
            out[(t,tf)] = [(df.index[e], int(s), float(x)) for e,s,x in zip(S["e"],S["lado"],S["ext"])]
    return out

if __name__ == "__main__":
    df = sintetica(); full = corre(df); total = 0
    for corte in (5000, 9137, 15011, 20000, 27003, 31999):
        trunc = corre(df.iloc[:corte]); tc = df.index[corte-1]
        for k, v in full.items():
            a = [x for x in v if x[0] <= tc]
            assert a == trunc[k], (corte, k, len(a), len(trunc[k]))
            total += len(a)
    print("OK truncamiento; señales comparadas:", total, "claves:", len(full))
