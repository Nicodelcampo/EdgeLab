"""Segunda ronda: mismo extractor sobre meses que nadie miró. Uso: python -I R2_extraer.py <tmp> <nuevos|etf>
nuevos: DESC de 2003 a 2010-06 y los meses DESC sueltos de 2010-07 en adelante; acciones y ETF, con recorrido por minuto de toda acción de
        >= 100 M USD y volumen relativo >= 2 (archivos n_AAAAMM). etf: los meses ya vistos, pero sólo los ETF líquidos (archivos e_AAAAMM)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extraer as E  # noqa: E402
from edgelab.holdout import a5_bloque, a5_meses  # noqa: E402

VISTOS = {y * 100 + m for a, b in E.ELECCION + E.RESERVA for y, m in E.meses(a, b)}


def bloques_nuevos():
    """tramos de meses DESC contiguos, sin los ya vistos."""
    ms = [y * 100 + m for y in range(2003, 2027) for m, v in sorted(a5_meses(y).items()) if v == "DESC" and y * 100 + m <= 202603]
    out = []
    for x in ms:
        if x in VISTOS: continue
        k = x // 100 * 12 + x % 100
        if out and k - (out[-1][-1] // 100 * 12 + out[-1][-1] % 100) == 1: out[-1].append(x)
        else: out.append([x])
    return out


def main():
    tmp, cual = Path(sys.argv[1]), sys.argv[2]
    etf = set()
    for lin in (tmp / "nasdaqtraded.txt").read_text().splitlines()[1:]:
        c = lin.split("|")
        if len(c) > 8 and c[7] != "Y" and c[5] == "Y": etf.add(c[1])
    E.CFG.update(etf=True, acciones=cual == "nuevos", ruta_liquidas=True, prefijo="n_" if cual == "nuevos" else "e_")
    bl = bloques_nuevos() if cual == "nuevos" else [[y * 100 + m for y, m in E.meses(a, b)] for a, b in E.ELECCION + E.RESERVA]
    for ms in bl:
        if all((tmp / f"{E.CFG['prefijo']}{x}.npz").exists() for x in ms): continue
        estado = {"h": {}, "n": 0}
        for x in ms: E.correr_mes(x // 100, x % 100, tmp, estado, etf, True)


if __name__ == "__main__":
    if len(sys.argv) > 2: main()
    else:
        b = bloques_nuevos(); print(len(b), sum(map(len, b)), b); print({a5_bloque(x * 100 + 15) for z in b for x in z})
