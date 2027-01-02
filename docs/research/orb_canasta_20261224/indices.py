"""(1) Regla congelada tal cual en NQ, ES, YM, RTY y EMD: sola y en canasta."""
from motor import *
import pickle
IX = ["NQ", "ES", "YM", "RTY", "EMD"]
if __name__ == "__main__":
    S, P = [], {}
    for s in IX:
        dat = sesiones(s); S.append(senales(s, datos=dat)); fe = dat[1].strftime("%Y%m%d").astype(int).to_numpy(); atr, *_ = contexto(*dat)
        for i in np.flatnonzero((fe >= 20180101) & np.isfinite(atr)):
            if a5_bloque(int(fe[i])) == "DESC": P[s, int(fe[i])] = (dat[0][i, :1380, :].astype(np.float64), atr[i])
        del dat
    S = pd.concat(S, ignore_index=True); S.to_pickle(TMP / "senales.pkl"); pickle.dump(P, open(TMP / "panel.pkl", "wb"), protocol=4)
    for nom, ini, fin in (("2018+", 201801, 202609), ("2008-2017", 200801, 201712)):
        T = []; X = S[(S.fecha // 100 >= ini) & (S.fecha // 100 <= fin)]
        for s in IX:
            for et, f in (("con", nctx(X) >= 2), ("sin", nctx(X) < 2)):
                o = elegir(X, f & (X.sym == s)); 
                if len(o) < 60: continue
                for c, k in (("base", costo(s)), ("adv", costo(s, "adverso")), ("micro", costo(s, "base", True) if s != "EMD" else np.nan)): o[c] = o.bruto - k / o.st
                o["R"] = o.base; r = resumen(o, max(ini, 201801 if s == "RTY" else ini), hasta=fin); r.update(adv=round(o.adv.mean(), 3), micro=round(o.micro.mean(), 3)); T.append(dict(sym=s, ctx=et, costo=round((o.bruto - o.R).mean(), 3), **r))
        print("\n", nom); print(pd.DataFrame(T).to_string(index=False)); pd.DataFrame(T).to_csv(f"indices_{ini // 100}.csv", index=False)
