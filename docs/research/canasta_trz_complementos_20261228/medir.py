"""K68: intrasesión — todo entra y sale el mismo día. T+R+Z con las patas de Codex en Lucid Flex 50K, sólo DESC desde 2020. Uso: medir.py CARPETA_T_R_Z CARPETA_CODEX"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

AQUI = Path(__file__).parent; sys.path.insert(0, str(AQUI.parent / "optimizar_intradia_20261228"))
from base import tablas  # noqa: E402
from stop_rz import peor_y_final  # noqa: E402

from edgelab.holdout import a5_bloque  # noqa: E402
from edgelab.propfirm import rotacion as RT  # noqa: E402

PLAN = RT.lflex(3000, 2000, 1200, 150, 2000, 97.6, cons_e=.5, dmin=2); QUEDA = .5


def cuenta(J, p, lo):
    f = {}
    for h in (63, 252): r = RT.rotar(J[:, :h + 1].copy(), np.stack([p, p]), np.stack([lo, lo]), np.stack([PLAN]), np.zeros(1, np.int64), np.ones(1), np.ones(1), 500., 1., 1, 1, 1, 0, 1e18, 0, 0., 0., 0., -1, 10, 0); f |= {f"cobra_{h}": (r[:, 7] >= 0).mean(), f"caja_{h}": r[:, 1].mean(), f"pierde_{h}": (r[:, 1] < 0).mean()}
    return f


def main():
    trz, cdx = Path(sys.argv[1]), Path(sys.argv[2]); P = {}
    for n, s, M, x in tablas(trz):
        if n in ("T", "R", "Z"): x = x[x.fecha >= 20200101].reset_index(drop=True); u, q = peor_y_final(M, x, 0.0 if n == "T" else .4); P[n] = pd.DataFrame(dict(fecha=x.fecha, neto=u, peor=-q, bruto=np.nan)); dias = M.ses[M.pedidas() & (M.ses >= 20200101)]
    h = pd.read_csv(cdx / "HUECOS_OPS.csv.gz"); h = h[h.evento & (h.sesion >= 20200101)]; o = pd.read_csv(cdx / "OPERACIONES.csv.gz")
    for n, x in {"ORO": h[h.pata == "GC_inventario"], "RUSSELL": h[h.pata == "RTY_inventario"], **{k: g for k, g in o.groupby("pata")}}.items(): P[n] = pd.DataFrame(dict(fecha=x.sesion, neto=x.neto, peor=x.minimo, bruto=x.bruto))
    assert all(a5_bloque(int(d)) == "DESC" for x in P.values() for d in set(x.fecha)); dias = np.unique(np.r_[dias, *[x.fecha for x in P.values()]])

    def serie(n, queda):
        x = P[n]; neto = n in "TRZ"; q = (1 - queda) * max(0., (x.neto if neto else x.bruto).mean()); g = pd.DataFrame(dict(f=x.fecha, p=x.neto - q, l=np.minimum(x.peor, np.minimum(x.neto, 0)) - q)).groupby("f").sum().reindex(dias, fill_value=0.); return g.p.to_numpy(), g.l.to_numpy()
    F = []; b = [serie(k, QUEDA) for k in "TRZ"]; bp, bl = sum(v[0] for v in b), sum(v[1] for v in b); crudo = sum(serie(k, 1.)[0] for k in "TRZ"); cuatro = tuple(o.pata.unique())
    grupos = {"nada": (), "ORO": ("ORO",), "RUSSELL": ("RUSSELL",), "ORO+RUSSELL": ("ORO", "RUSSELL"), **{k: (k,) for k in cuatro}, "las cuatro viejas": cuatro}
    for n, L in grupos.items():
        for modo, q in (("mitad", QUEDA), ("sin ventaja", 0.)):
            if not L and q == 0: continue
            e = [serie(k, q) for k in L]; p, l = bp + sum(v[0] for v in e), bl + sum(v[1] for v in e)
            for sem in (5, 77):
                e1 = sum(serie(k, 1.)[0] for k in L) if L else np.zeros(len(dias)); F.append(dict(agrega=n, modo=modo, semilla=sem, ops=sum(len(P[k]) for k in L), corr=np.corrcoef(e1, crudo)[0, 1] if L else np.nan, **cuenta(RT.indices(4000, 253, len(dias), sem), p, l)))
    F = pd.DataFrame(F); F.round(4).to_csv(AQUI / "CUENTA.csv", index=False); pd.set_option("display.width", 220); print(F.round(3).to_string())
    R = [dict(pata=n, ops=len(x), neto=x.neto.mean(), t=x.neto.mean() / x.neto.std() * len(x) ** .5, sin5=x.neto.sort_values()[:-5].mean(), **{str(y): g.sum() for y, g in x.neto.groupby(x.fecha // 10000)}) for n, x in P.items()]; R = pd.DataFrame(R); R.round(2).to_csv(AQUI / "PATAS.csv", index=False); print(R.round(1).to_string())


if __name__ == "__main__": main()
