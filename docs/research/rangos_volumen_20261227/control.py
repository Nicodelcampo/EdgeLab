"""¿Algún dato de la entrada usa el futuro? Altera todo lo posterior a la señal en sesiones separadas y compara. Uso: control.py <matrices> <mercado>."""
# K68: ajusta — mismas matrices que `eventos.py`.
import sys
import numpy as np
import eventos as V
d, s = sys.argv[1:3]; A = V.mercado((s, d, False)); rng = np.random.default_rng(5); M0 = V.B.Mkt; m = M0(s, V.Path(d)); ses = np.asarray(m.ses); f = np.sort(A.fecha.unique()); el = A[A.fecha.isin(f[60::45])].groupby("fecha").sample(1, random_state=3); corte = dict(zip(el.fecha, el.ent.astype(int)))  # la vela de entrada queda intacta: los picos se miden desde ese precio


def alterado(*a):
    M = M0(*a)
    for k in ("O", "H", "L", "C", "V"): setattr(M, k, np.array(getattr(M, k), dtype=float))
    for fe, j in corte.items():
        i = int(np.searchsorted(ses, fe)); n = M.C.shape[1] - j - 1; b = M.C[i, j + 1:] * (1 + rng.normal(0, .01, n)); M.O[i, j + 1:] = b; M.C[i, j + 1:] = b; M.H[i, j + 1:] = b * 1.002; M.L[i, j + 1:] = b * .998; M.V[i, j + 1:] *= 7
    return M


V.B.Mkt = alterado; B = V.mercado((s, d, False)); K = ["fecha", "rango", "falsa", "j", "lado"]; Z = el.merge(B, on=K, how="left", suffixes=("", "_b")); print(s, "señales alteradas:", len(el), "| siguen apareciendo:", int(Z.ancho_b.notna().sum()))
Z = Z[Z.ancho_b.notna()]; print({c: int((~np.isclose(Z[c], Z[c + "_b"], equal_nan=True)).sum()) for c in ("ancho", "vol_rango", "vol_vela", "vela_a_favor", "abs_detras", "abs_delante", "barrio_otro", "segundo_intento", "vwap_z", "hvn", "stop", "picos_stop", "picos_delante", "velas_stop")}, "| resultados que cambian:", int((~np.isclose(Z.b_2h, Z.b_2h_b)).sum()))
