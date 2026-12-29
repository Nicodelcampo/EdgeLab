"""K68: no aplica, fondos sin contratos. BANDA de medir.py, sin tocarla, en fondos cotizados de canasta, y la comprobación del medidor en índices. Uso: canastas.py CARPETA (la de bajar_fondos.py) -> CANASTAS.csv"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import medir as M
CAN = "SMH XLF XLE XBI KRE GDX GDXJ XOP FXI EEM EWZ TLT GLD SLV USO UNG XLK KWEB FNGS IBIT".split(); IND = "QQQ SPY DIA IWM".split()


def dentro(car, x, s):
    """¿estaba entre los 200 más operados el mes ANTERIOR? Preguntarlo por el mes que se mide es mirar el futuro (error corregido el 2026-12-29); por eso exige la carpeta de bajar_fondos.py, que guarda el fondo aunque salga de la lista."""
    z = np.load(car / "m_{}{:02d}.npz".format(*x)); return bool(z["top"][z["tk"] == s][0]) or s in ("QQQ", "SPY")


def uno(a):
    car, y, m = a; ant = M.anterior(y, m)
    if not all((car / "m_{}{:02d}.npz".format(*x)).exists() for x in (ant, (y, m))): return []
    X, Y = M.cargar(car, *ant), M.cargar(car, y, m); idx = [np.flatnonzero(np.isin(z[1], CAN + IND + ["QQQQ"])) for z in (X, Y)]; X, Y = ((z[0][:, i], z[1][i], z[2][i], z[3]) for z, i in zip((X, Y), idx)); M.etfs = lambda c: set(); M.cargar = lambda c, yy, mm: Y if (yy, mm) == (y, m) else X; out = []
    for s in CAN + IND:
        if s in X[1] and s in Y[1] and dentro(car, ant, s): M.lista = lambda c, yy, mm, e, n=60: (X[0], X[1], [int(np.flatnonzero(X[1] == s)[0])]); out += [(s, *r[1:]) for r in M.mes((car, y, m))[0] if r[0] == "BANDA" and np.isfinite(r[2])]
    return out


def fila(n, e, k):
    ne = k.bruto - k.costo; pl = k.filter(regex=r"^p\d").mean(); return dict(grupo=n, epoca=e, dias=len(k), bruto=1e4 * k.bruto.mean(), t_bruto=k.bruto.mean() / k.bruto.std() * len(k) ** .5, costo=1e4 * k.costo.mean(), neto=1e4 * ne.mean(), t_neto=ne.mean() / ne.std() * len(k) ** .5, sharpe=ne.mean() / ne.std() * 252 ** .5, tarde=1e4 * (k.tarde - k.costo).mean(), control=1e4 * pl.mean(), p_control=(1 + (pl >= k.bruto.mean()).sum()) / 101)


def main():
    car = Path(sys.argv[1])
    with ProcessPoolExecutor(3, max_tasks_per_child=1) as ex: Z = [r for z in ex.map(uno, [(car, *x) for x in M.meses_desc()]) for r in z]
    T = pd.DataFrame(Z, columns=["s", "fecha", "bruto", "costo", "tarde", "cambios"] + [f"p{i}" for i in range(100)]); T.to_pickle(car / "canastas.pkl"); f = []
    for n, l in (("CANASTAS", CAN), ("INDICES", IND), *((s, [s]) for s in IND + CAN)):
        for e, a in (("todo", 0), ("desde 2018", 2018e4)):
            k = T[T.s.isin(l) & (T.fecha > a)].groupby("fecha").mean(numeric_only=True)
            if len(k) > 60: f.append(fila(n, e, k))
    F = pd.DataFrame(f).round(3); F.to_csv(Path(__file__).resolve().parent / "CANASTAS.csv", index=False); print(F.to_string())


if __name__ == "__main__": main()
