"""¿Algo de la señal mira el futuro? Altera todo lo posterior a una señal por sesión y compara. Uso: control.py <matrices> <chica|grande> <mercado> <mercado>…"""
# K68: ajusta — mismas matrices que `eventos.py`.
import sys
import numpy as np
import eventos as V   # en la escala grande, una señal por año: con más, una sesión alterada entra en el perfil de 20 días de otra señal
d, esc = sys.argv[1:3]; rng = np.random.default_rng(5); MKT = V.B.Mkt; SE = ["d", "df", "db", "t", "tf", "tb", "s", "sf", "sb", "poc", "poc_t", "poc_s", "dir", "orden", "hondo", "prof", "wu"]; K = ["fecha", "perfil", "min", "zona", "lado"]
for s in sys.argv[3:]:
    V.B.Mkt = MKT; A = V.mercado((s, d, True, None, esc)); f = np.sort(A.fecha.unique()); el = A[A.fecha.isin(f[5::9] if esc == "chica" else [x[0] for x in np.split(f, np.flatnonzero(np.diff(f // 10000)) + 1)])].groupby("fecha").sample(1, random_state=3); corte = dict(zip(el.fecha, el["min"] - V.M0)); ses = MKT(s, V.Path(d)).ses

    def alterado(*a):
        M = MKT(*a)
        for k in ("O", "H", "L", "C", "F", "V"): setattr(M, k, np.array(getattr(M, k), dtype=float))
        for fe, j in corte.items():
            i = int(np.searchsorted(ses, fe)); n = M.C.shape[1] - j - 1; b = M.C[i, j + 1:] * (1 + rng.normal(0, .01, n)); M.O[i, j + 1:] = b; M.C[i, j + 1:] = b; M.F[i, j + 1:] = M.C[i, j] * 1.01; M.H[i, j + 1:] = b * 1.002; M.L[i, j + 1:] = b * .998; M.V[i, j + 1:] *= 7
        return M
    V.B.Mkt = alterado; Z = el.merge(V.mercado((s, d, True, None, esc)), on=K, how="left", suffixes=("", "_b")); q = Z.d_b.notna()
    print(s, "señales alteradas:", len(el), "| siguen:", int(q.sum()), "| rasgos que cambian:", {c: int(n) for c in SE if (n := (~np.isclose(Z[c][q], Z[c + "_b"][q], equal_nan=True)).sum())}, "| resultados que cambian:", int((~np.isclose(Z.b2[q], Z.b2_b[q])).sum()), flush=True)
