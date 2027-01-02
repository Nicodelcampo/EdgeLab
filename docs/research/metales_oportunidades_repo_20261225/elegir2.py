"""Segunda vuelta en años pares: las mismas 116 con el costo de hoy (mediana 2024-2026 en ATR por metal y ventana)."""
from elegir import *


@lru_cache(None)
def hoy(s, a, b): p = fut(s); return float(np.nanmedian(costo(s, a, b, p.u)[p.ses >= 20240101]))


def con_hoy(k, d):
    if k[0] == "H": a, b = d.sym.iloc[0].split("/"); return d.assign(costo=hoy(a, *VENT["sesion"]) + hoy(b, *VENT["sesion"]))
    a, b = (H("09:30"), H(k.split("|")[2])) if k[0] == "A" else ventana_de(k)[:2]; return d.assign(costo=d.sym.map({s: hoy(s, a, b) for s in MET}))


if __name__ == "__main__":
    R = todas(); E1 = pd.read_csv(AQUI / "ELECCION.csv").set_index("regla"); F = []; rng = np.random.default_rng(5); T = []
    for k, d in R.items():
        d = par(d).dropna(subset=["bruto", "costo"]); 
        if not len(d): continue
        d = con_hoy(k, d); r = fila(k, d); r["p_placebo"] = E1.p.get(k); F.append(r)
        if k[0] in "AH" and "t" in r: T.append((k, r["t"]))
    F = pd.DataFrame(F).sort_values("t", ascending=False); F.to_csv(AQUI / "ELECCION_COSTO_HOY.csv", index=False); print(F.head(25).to_string(index=False)); print({(s, w): round(hoy(s, *VENT[w]), 4) for s in MET for w in VENT})
