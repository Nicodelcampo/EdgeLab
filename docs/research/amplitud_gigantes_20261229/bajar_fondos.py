"""K68: no aplica, fondos sin contratos. Como bajar.py, pero guarda sólo los fondos de canastas.py, los índices y los apalancados de mineras; `top` dice si ese mes estaba entre los 200 más operados.
Uso: bajar_fondos.py CARPETA PARTE PARTES. El crudo pasa por /dev/shm."""
import sys, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import bajar as B
FONDOS = "SMH XLF XLE XBI KRE GDX GDXJ XOP FXI EEM EWZ TLT GLD SLV USO UNG XLK KWEB FNGS IBIT QQQ QQQQ SPY DIA IWM NUGT DUST JNUG JDST".split()


def main():
    car, i, n = Path(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); paso = Path(f"/dev/shm/paso{i}"); paso.mkdir(exist_ok=True); car.mkdir(exist_ok=True)
    M = sorted(set(B.meses_desc()) | {B.anterior(*x) for x in B.meses_desc()})[i::n]
    for y, m in M:
        nom = f"m_{y}{m:02d}.npz"
        if (car / nom).exists(): continue
        t0 = time.time(); B.mes(y, m, paso, i, fijos=FONDOS)
        if not (paso / nom).exists(): continue
        z = np.load(paso / nom); q = np.isin(z["tk"], FONDOS); np.savez_compressed(car / nom, A=z["A"][:, q], tk=z["tk"][q], dv=z["dv"][q], top=z["dv"][q] >= np.sort(z["dv"])[-200], ses=z["ses"]); (paso / nom).unlink(); print(y, m, int(q.sum()), round(time.time() - t0, 1), flush=True)


if __name__ == "__main__": main()
