"""Corre las tandas y guarda tablas. Uso: correr.py <series.npz> <tanda>. Elige con la mitad de los caminos y reporta con la otra."""
import sys, time, itertools, pathlib, numpy as np, pandas as pd
AQ = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(AQ)]
from rotacion import *
Z = np.load(sys.argv[1]); N, H = 1200, 504; L = len(Z["cal"]); J = indices(N, H, L, 11)
CES = {"T+R+Z": "TRZ", "T+R": "TR", "ORB": ["O"], "IBS4": ["I4"], "T+R+Z+ORB": "TRZO", "T+R+Z+ORB+IBS": ["T", "R", "Z", "O", "I"], "T": "T", "R+Z": "RZ"}; NOM = list(CES)
def serie(ks, f):
    p = sum(Z[k + "_p"] for k in ks); lo = sum(Z[k + "_lo"] for k in ks); act = p != 0; m = p.sum() / act.sum() * (1 - f)     # lo: suma de mínimos = cota pesimista
    p = np.where(act, p - m, 0); return p, np.minimum(np.minimum(np.where(act, lo - m, 0), p), 0)
def series(f, fb): 
    A = [serie(CES[k], f) for k in NOM] + [serie(CES[k], fb) for k in NOM]; return np.stack([a[0] for a in A]), np.stack([a[1] for a in A])
NIV = {"medida": 1., "mitad": .5, "cero": 0.}; SER = {k: series(v, v) for k, v in NIV.items()}; SER["medida, 3 meses a mitad"] = series(1., .5); SER["mitad, 3 meses a cuarto"] = series(.5, .25)
BASE = dict(plan="Lucid Flex 50K", ces="T+R+Z", ne=1, nf=1, k=1, bols=1000, reinv=1, cada=1, pordia=1, maxeva=10, pausa=0, tope=1e18, retiro=0, resto=0., freno=0., negado=0., cierre=-1, vuelve=10, blando=0)
def corre(c, niv):
    c = {**BASE, **c}; ps = c["plan"].split(" & "); k = c["k"]; lug = [ps[i % len(ps)] for i in range(k)]; cs = c["ces"].split(" | ")
    P, LO = SER[niv]; u = np.ones(k)
    return rotar(J, P, LO, np.stack([PLANES[x] for x in lug]), np.array([NOM.index(cs[i % len(cs)]) for i in range(k)]), u * c["ne"], u * c["nf"], float(c["bols"]), float(c["reinv"]), c["cada"], c["pordia"], c["maxeva"], c["pausa"], float(c["tope"]), c["retiro"], float(c["resto"]), float(c["freno"]), float(c["negado"]), c["cierre"], c["vuelve"], c["blando"])
def resumen(R, pre=""):
    n12, n24 = R[:, 0], R[:, 1]; o = np.sort(n24)[:len(n24) // 10]; ok = R[:, 7] >= 0
    return {pre + "neto12": n12.mean(), pre + "med12": np.median(n12), pre + "P_perder12": (n12 < 0).mean(), pre + "neto24": n24.mean(), pre + "med24": np.median(n24), pre + "P_perder24": (n24 < 0).mean(), pre + "peor10_24": o.mean(), pre + "bolsa_media": -R[:, 2].mean(), pre + "bolsa_p90": np.quantile(-R[:, 2], .9), pre + "compradas": R[:, 3].mean(), pre + "quemadas": R[:, 4].mean(), pre + "fondeadas": R[:, 5].mean(), pre + "cobran": R[:, 9].mean(), pre + "retiros": R[:, 6].mean(), pre + "mes_1er_cobro": np.median(R[ok, 7]) / 21 if ok.any() else np.nan, pre + "P_cobrar": ok.mean(), pre + "cobro_por_dolar": (R[:, 1] + R[:, 10]).sum() / max(R[:, 10].sum(), 1)}
def tanda(nom, combos, nivs=("medida", "mitad", "cero")):
    t = time.time(); F = []
    for c in combos:
        f = {**BASE, **c}
        for v in nivs:
            R = corre(c, v); f[f"{v}|e_neto12"] = R[::2, 0].mean(); f[f"{v}|e_perder12"] = (R[::2, 0] < 0).mean(); f.update(resumen(R[1::2], v + "|"))
        F.append(f)
    d = pd.DataFrame(F).round(3); d.to_csv(AQ / f"{nom}.csv.gz", index=False, compression=dict(method="gzip", mtime=0)); print(nom, len(d), "combinaciones", round(time.time() - t), "s", flush=True); return d
G = lambda **k: [dict(zip(k, v)) for v in itertools.product(*k.values())]
if __name__ == "__main__":
    q = sys.argv[2]
    if q == "1":      # firma/plan x canasta x riesgo, de a una cuenta por vez
        d = tanda("T1_PLANES", [c for c in G(plan=list(PLANES), ces=["T+R+Z", "T+R", "ORB", "IBS4", "T+R+Z+ORB", "R+Z"], ne=[1, 2, 3, 4], nf=[1, 2, 3]) if c["nf"] <= c["ne"] + 1])
        d["s"] = d["mitad|e_neto12"]; b = d.sort_values("s", ascending=False).groupby("plan").head(2).sort_values("s", ascending=False)
        print(b[["plan", "ces", "ne", "nf", "medida|neto12", "mitad|neto12", "mitad|med12", "mitad|P_perder12", "cero|neto12", "cero|P_perder12", "mitad|compradas", "mitad|cobran", "mitad|mes_1er_cobro", "mitad|cobro_por_dolar", "cero|cobro_por_dolar"]].to_string(index=False))
    ORDEN = {"junta": dict(cada=1, pordia=10), "cada 1 sem": dict(cada=5), "cada 2 sem": dict(cada=10), "cada 4 sem": dict(cada=20), "sólo si quemó o aprobó": dict(cada=1, maxeva=1)}
    OPC = {"Lucid Flex 50K": [(1, 1), (1, 2)], "Lucid Flex 150K": [(2, 2), (2, 3)], "Lucid Flex 25K": [(1, 1)], "Lucid Daily 50K": [(1, 1), (2, 2)], "Lucid Pro 50K": [(1, 1), (2, 1)], "MFFU Builder 50K": [(2, 1)], "Topstep Combine 50K": [(2, 1)], "Lucid Flex 100K": [(2, 2)]}
    if q in ("2a", "2b"):
        pls = list(OPC)[:4] if q == "2a" else list(OPC)[4:]
        cs = [dict(plan=p, ne=a, nf=b, bols=w, k=k, orden=o, **ORDEN[o]) for p in pls for a, b in OPC[p] for w in (200, 500, 1000, 2500, 5000) for k in (1, 2, 3, 5, 10) for o in ORDEN if not (k == 1 and o != "junta")]
        d = tanda("T2_ROTACION_" + q, cs, ("medida", "mitad", "cero"))
    F5 = dict(plan="Lucid Flex 50K", ne=1, nf=1, cada=1, pordia=10)
    if q == "3":      # frontera de quema y políticas vecinas
        cs = [dict(F5, k=1, bols=90 * m + 1, reinv=r, que="cuántas pruebas pagar antes de parar", m=m) for m in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 40) for r in (0, 1)]
        cs += [dict(F5, plan="Lucid Daily 50K", k=1, bols=122 * m + 1, reinv=r, que="cuántas pruebas pagar antes de parar", m=m) for m in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20) for r in (0, 1)]
        cs += [dict(F5, k=k, bols=500 * k, que="políticas", **x) for k in (2, 5) for x in ([{}] + G(retiro=[1]) + G(resto=[.25, .5, .75, 1.]) + G(pausa=[5, 10, 21, 42]) + G(tope=[90, 180, 270, 450]) + G(reinv=[0]) + G(maxeva=[1, 2, 3]))]
        cs += [dict(plan=p, ne=a, nf=b, k=2, bols=c, cada=1, pordia=10, freno=f, que="riesgo y freno") for p, c in (("Lucid Flex 50K", 1000), ("Lucid Flex 100K", 1700), ("Lucid Flex 150K", 2500), ("Lucid Daily 50K", 1200)) for a in (1, 2, 3, 4, 5, 6, 8) for b in (1, 2, 3, 4, 6) for f in (0, .35, .6) if not (f and a == 1 and b == 1)]
        d = tanda("T3_VECINOS", cs)
    if q == "4":      # golpes y mezclas
        R4 = [("200", dict(k=1, bols=200)), ("500", dict(k=1, bols=500)), ("1000", dict(k=2, bols=1000)), ("2500", dict(k=5, bols=2500)), ("5000", dict(k=5, bols=5000)), ("5000x10", dict(k=10, bols=5000)), ("5000 Lucid+MFFU", dict(k=8, bols=5000, plan=" & ".join(["Lucid Flex 50K"] * 5 + ["MFFU Rapid EOD 50K"] * 3))), ("5000 Flex+Daily", dict(k=6, bols=5000, plan="Lucid Flex 50K & Lucid Daily 50K")), ("2500 Lucid+Topstep Challenge", dict(k=5, bols=2500, plan="Lucid Flex 50K & Lucid Flex 50K & Lucid Flex 50K & Topstep Challenge 3K & Topstep Challenge 3K")), ("2500 Lucid+Topstep Combine", dict(k=5, bols=2500, plan="Lucid Flex 50K & Lucid Flex 50K & Lucid Flex 50K & Topstep Combine 50K & Topstep Combine 50K"))]
        GO = {"base": {}, "1 de 5 cobros negado": dict(negado=.2), "cierra al mes 9": dict(cierre=189), "sin volver tras pase a real": dict(vuelve=0), "todo junto": dict(negado=.2, cierre=189, vuelve=0)}
        cs = [{**F5, **r, "receta": n, "golpe": g, **x} for n, r in R4 for g, x in GO.items()]
        cs += [{**F5, "k": k, "bols": 500 * k, "receta": f"{500*k}", "golpe": "estrategias " + c, "ces": c} for k in (2, 5) for c in ("T+R+Z", "T+R+Z | ORB", "T | R+Z", "T+R+Z+ORB", "T+R+Z+ORB+IBS", "ORB", "IBS4", "T+R")]
        d = tanda("T4_GOLPES", cs); cs = [{**F5, **r, "receta": n, "golpe": "3 primeros meses a mitad de ventaja", "blando": 63} for n, r in R4]; d = tanda("T4_BLANDO", cs, ("medida, 3 meses a mitad", "mitad, 3 meses a cuarto"))
    if q == "5":      # precio de lista, sin límite diario, consistencia 50 %, arranque con una sola cuenta en Topstep o FTMO
        PLANES["Flex 50K precio de lista"] = lflex(3000, 2000, 1200, 150, 2000, 128.43); PLANES["Flex 50K sin límite diario"] = lflex(3000, 2000, 0, 150, 2000, 124.9); PLANES["Flex 50K consistencia 50 %"] = lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2)
        cs = [dict(F5, plan=p, k=k, bols=500 * k) for p in ("Lucid Flex 50K", "Flex 50K precio de lista", "Flex 50K sin límite diario", "Flex 50K consistencia 50 %", "Lucid Pro 50K", "FTMO Futures Growth 50K", "Topstep Combine 50K", "Tradeify Select Flex 50K", "MFFU Rapid EOD 50K") for k in (1, 2, 5)]
        d = tanda("T5_PRECIO", cs); print(d[["plan", "k", "medida|neto12", "mitad|neto12", "mitad|P_perder12", "cero|neto12"]].to_string(index=False))
    if q == "6":      # la tabla de la recomendación: Flex 50K con el agregado de consistencia 50 %
        PLANES["Lucid Flex 50K c50"] = lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2)
        cs = [dict(F5, plan="Lucid Flex 50K c50", receta=f"{b} USD, {k} cuentas", k=k, bols=b, golpe=g, **x) for b, k in ((200, 1), (500, 1), (1000, 2), (2500, 5), (5000, 5), (5000, 10)) for g, x in (("base", {}), ("todo junto", dict(negado=.2, cierre=189, vuelve=0)))]
        d = tanda("T6_RECOMENDADA", cs); print(d[["receta", "golpe", "mitad|e_neto12"] + [f"{v}|{m}" for v in ("mitad", "cero", "medida") for m in ("neto12", "med12", "P_perder12", "neto24", "P_perder24")] + ["mitad|" + m for m in ("bolsa_media", "bolsa_p90", "quemadas", "cobran", "mes_1er_cobro", "peor10_24", "cobro_por_dolar")]].T.to_string())
