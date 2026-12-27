"""Condiciones candidatas y sus combinaciones; `lectura` las aplica con los cortes fijos. Uso: python -I congelar.py <tmp> <eleccion|reserva>."""
# K68: no aplica — acciones al contado.
import json, sys; sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pathlib import Path
import numpy as np, pandas as pd
import medir as W, motor as M  # medir primero: motor agrega la carpeta vieja, que tiene otro medir.py
AQ = Path(__file__).resolve().parent


def abrir(tmp, cual):
    """Meses de elegir, reservados, o «tercero»: los que no están en ninguno de los dos."""
    if cual != "tercero": return M.cargar(tmp, cual)
    v = {f"{a}{m:02d}" for z in (M.E.ELECCION, M.E.RESERVA) for b in z for a, m in M.E.meses(*b)}; return M.cargar(tmp, None, sorted({f.stem[2:] for f in Path(tmp).glob("p_*.npz")} - v))


def condiciones(G, ent, tmp, cortes):
    x = G["x"]; s = ent[:, 0]; P = M.picos(G["p"], G["pic"], x["at"].to_numpy(), ent, 2, 1.); bal, _, _ = W.fundamentales(tmp, x); g0 = ((x.base / x.ay - 1) / x.atr).to_numpy() * s
    return {"A volumen previo alto": (x.rvpre > cortes["rvpre"]).to_numpy(), "B con balance": bal == 1, "C sin velas previas hacia el stop": P[:, 3] <= cortes["velas"], "D salto en contra > 1 ATR": g0 < -1, "E sin comprar las más fuertes": ~((x.q5 >= .8).to_numpy() & (s > 0))}


def reglas(C):
    n = sum(C[k].astype(int) for k in list(C)[:4]); e = C["E sin comprar las más fuertes"]; return {**C, **{f"{k} de A a D, con E": (n >= k) & e for k in (1, 2, 3)}, "ninguna de A a D": n == 0, "C con E": C["C sin velas previas hacia el stop"] & e}


if __name__ == "__main__":
    tmp, cual = sys.argv[1:3]; G = abrir(tmp, cual); x = G["x"]; top = (x.pos <= 20).to_numpy(); b, ent = M.simular(G); b1, ent1 = M.simular(G, tarde=1); J = top & np.isfinite(b.r); f = AQ / "CONGELADO.json"
    if cual == "eleccion" and not f.exists(): P = M.picos(G["p"], G["pic"], x["at"].to_numpy(), ent, 2, 1.); f.write_text(json.dumps(dict(rvpre=float(np.nanquantile(x.rvpre[J], 2 / 3)), velas=float(np.nanquantile(P[J, 3], 1 / 3)))))
    cor = json.loads(f.read_text()); print(cual, cor, "días", x.dia.nunique()); R = reglas(condiciones(G, ent, tmp, cor)); L = []; pd.set_option("display.width", 250)
    for sal, kw in (("cierre", {}), ("sigue picos k4", dict(sigue=4)), ("sigue picos k8", dict(sigue=8))):
        T, T1 = (M.simular(G, ent=e, **kw)[0] for e in (ent, ent1))
        for n, q in {"base": top, **R}.items(): r = M.res(G, T, q & top, n); r1 = M.res(G, T1, q & top, n); L.append(dict(salida=sal, **r, tarde=r1["neto"], t_tarde=r1["t_n"], neto_10pb=r["bruto"] - 10, neto_15pb=r["bruto"] - 15))
    L = pd.DataFrame(L); L.round(2).to_csv(AQ / f"{cual.upper()}_CONGELADO.csv", index=False); print(L.drop(columns=["neto_op", "por_op", "t_b"]).round(1).to_string(index=False))
