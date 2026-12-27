"""K68: excluye — parte de `operaciones.py`. ¿Qué suma a la mejor canasta conocida (T, R y Z con un micro)? Cada módulo entero y sólo con 3 puntos o más, Som y Franklin. Uso: canastas.py CARPETA"""
import sys
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import en_cuenta as E
def main():
    A = pd.read_pickle(Path(sys.argv[1]) / "TODO.pkl"); A = A[A.fecha >= 20180101]; q = E.conservacion(); f, orb, orb_peor = E._orb(); F = []
    def serie(n, v):
        x = A[A.regla == n]; x = x[x.puntaje >= 3] if v == "3 o más" else x[x.lado > 0] if v == "compras" else x; d = E.por_dia(x).reindex(f); hay = d.bruto.notna().to_numpy(); b, c, lo = (d[k].fillna(0.0).to_numpy() for k in ("bruto", "costo", "peor")); k = q["rupturas" if n.split("_")[0] in ("T", "V", "F", "N", "SOM", "FRANKLIN") else "otra"]; m = max(b[hay].mean(), 0); r = np.where(hay, m * (1 - k), 0.0); return b - c - r, lo - c - r
    def junta(ps): X = [serie(*p) for p in ps]; return sum(x[0] for x in X), sum(x[1] for x in X)          # el peor momento de cada una sumado: prudente
    B = [("T", "todas"), ("R", "todas"), ("Z", "todas")]; p0, l0 = junta(B); base = E.cuenta(p0, l0); print("T+R+Z", base, "| corr con ORB_NQ", np.corrcoef(p0, orb)[0, 1].round(2)); ob = E.cuenta(orb, orb_peor); print("ORB_NQ sola", ob); m = E.cuenta(p0 + orb, l0 + orb_peor); print("T+R+Z+ORB", m)
    for n in ["T"] + [k for k in A.regla.unique() if k not in "TRZ"]:
        for v in ("todas", "3 o más") + (("compras",) if n in ("SOM", "FRANKLIN", "FRANKLIN_ES") else ()):
            p, l = serie(n, v); ps = [(n, v), B[1], B[2]] if n == "T" else B + [(n, v)]; a, b = junta(ps); r = E.cuenta(a, b); s = E.cuenta(p, l); w = E.cuenta(p + orb, l + orb_peor); F.append(dict(regla=n, version=v, sola=s["neto"], sola_pierde=s["pierde"], suma_a_TRZ=r["neto"] - base["neto"], pierde_TRZ=r["pierde"] - base["pierde"], suma_a_ORB=w["neto"] - ob["neto"], pierde_ORB=w["pierde"] - ob["pierde"], corr_TRZ=np.corrcoef(p, p0)[0, 1], corr_ORB=np.corrcoef(p, orb)[0, 1]))
    F = pd.DataFrame(F); F.round(3).to_csv(Path(__file__).parent / "CANASTAS.csv", index=False); print(F.round(2).to_string())
if __name__ == "__main__": main()
