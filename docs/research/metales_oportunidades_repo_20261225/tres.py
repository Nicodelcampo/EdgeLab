"""Vender tras n sesiones seguidas en baja. `tres.py pares` mira vecinas; `tres.py prueba` hace la lectura única."""
from probar import *

FIN = dict(XAUUSD=20080220, XAGUSD=20080304, XCUUSD=20120506)


def baja(p, n, h, t=0, caen=True):
    """Venta después de n sesiones seguidas en baja (o en alza si caen=False)."""
    x = pd.Series((p.r < 0 if caen else p.r > 0).astype(float)); s = x.rolling(n).sum().to_numpy() == n
    for j in range(n - 1): s &= np.r_[np.zeros(j, bool), p.cont[:p.n - j]]
    return ops(p, prev(p, s) == 1, -1, H("18:31"), H("15:55"), h, t)


def linea(n, d, P, par_=None):
    """P: paneles para el placebo (mismo lado y cantidad, días al azar del mismo grupo de años)."""
    r = dict(fila(n, d), t_mes=mes(d), t_mes_b=mes(d, "bruto"), adv=round((d.bruto - 2 * d.costo).mean(), 3)); g = []
    for p in P:
        y, c = ventana(p, H("18:31"), H("15:55"), int(n.split("h")[-1][0])); v = np.isfinite(y) & (True if par_ is None else (p.ses // 10000) % 2 == par_); g.append((-y[v]).mean() * (d.sym == p.s).sum())
    r["placebo_bruto"] = round(sum(g) / len(d), 4); return r


if __name__ == "__main__":
    F, M = [], [fut(s) for s in MET]
    for q, caen in (("CAIDAS", True), ("SUBIDAS", False)):
        if sys.argv[1] == "pares":
            for n in (2, 3, 4):
                for h in (1, 2, 3, 5): F.append(linea(f"pares {q}{n} h{h}", par(pd.concat([baja(p, n, h, 0, caen) for p in M])), M, 0))
            continue
        for t in (0, 1):
            d = pd.concat([baja(p, 3, 3, t, caen) for p in M]); i = impar(d); F.append(linea(f"{q} IMPARES tarde{t} h3", i, M, 1)); F.append(linea(f"{q} IMPARES costo de hoy tarde{t} h3", con_hoy("G|tres|3", i), M, 1))
        A = [oanda(s) for s in ("XPTUSD", "XPDUSD")]; d = pd.concat([baja(p, 3, 3, 0, caen) for p in A]).dropna(); F.append(linea(f"{q} PLATINO Y PALADIO bruto h3", d, A))
        A = [oanda(s) for s in FIN]; d = pd.concat([baja(p, 3, 3, 0, caen) for p in A]).dropna(); d = d[d.ses <= d.sym.map(FIN)]; F.append(linea(f"{q} oro, plata, cobre OANDA antes h3", d, A))
    F = pd.DataFrame(F); F.to_csv(AQUI / f"TRES_{sys.argv[1].upper()}.csv", index=False); print(F.to_string(index=False))
