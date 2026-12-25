"""E, vuelta 2: vecinas de la orden límite nocturna en los 14 futuros. Sólo años impares."""
import warnings; warnings.filterwarnings("ignore")
from R2_c_e import *


def fila(nombre, d, ses=None):
    d = d[IMPAR(d.ses)]; r = med(d, nombre); r["mes"] = round(len(d) / d.ses.floordiv(100).nunique(), 1); r["neto_completo"] = round((d.g - d.full).mean(), 4); r["desde2017"] = round((d.g - d.c)[d.ses > 20170000].mean(), 4); return r


if __name__ == "__main__":
    base = lambda **k: pd.concat([limite(s, *[{**dict(ini=-355, fin=-240, k=.2, sal=120), **k}[x] for x in ("ini", "fin", "k", "sal")]) for s in F14])
    T = [fila("base 14 mercados", base())]
    for k in (.15, .25, .3, .4): T.append(fila(f"k {k}", base(k=k)))
    for a in (-330, -300): T.append(fila(f"desde {a}", base(ini=a)))
    for f in (-300, -180, -120, 0): T.append(fila(f"hasta {f}", base(fin=f)))
    for x in (-120, -60, 0, 60, 180, 240, 480): T.append(fila(f"sale {x}", base(sal=x)))
    ver(T); b = base(); b = b[IMPAR(b.ses)]; q = pd.to_datetime(b.ses.astype(str)).dt.dayofweek
    print(b.assign(n=b.g - b.c).groupby("sym")[["g", "c", "full", "n"]].mean().join(b.groupby("sym").size().rename("ops")).round(3).T.to_string())
    print("día de la sesión:", b.assign(n=b.g - b.c).groupby(q.to_numpy()).n.agg(["mean", "size"]).round(3).T.to_string()); b3 = base(k=.3); b3 = b3[IMPAR(b3.ses)]; print("compra / venta:", {})
