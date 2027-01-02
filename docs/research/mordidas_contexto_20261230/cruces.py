"""K68: delega en `edgelab.sdk.ticks` (extraer.py) y en las matrices M1 de base.py, una sesión, un contrato. Segunda vuelta: 9 empujes por 10 estados de la mordida, a 1 o 2 horas y hasta 16:55. Uso: cruces.py CARPETA_PV CARPETA_MATRICES. Sólo DESC.
RECORRIDO: máximos y mínimos de la sesión sólo hasta el minuto anterior a decidir, para saber cuánto del rango normal ya se hizo."""
import sys
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import numpy as np, pandas as pd
from edgelab.sdk import barrido, datos, tanda
AQ = Path(__file__).resolve().parent
_s = spec_from_file_location("base", AQ.parent / "momentum_con_motivo_20261226" / "base.py"); B = module_from_spec(_s); sys.modules["base"] = B; _s.loader.exec_module(B)
EMP = ["empuje60", "empuje_dia", "veloz10", "neta30", "neta_mordida", "hermano", "hacia_centro", "ayer", "cinco_dias"]; EST = ["paso_unico", "edad", "hondura", "actividad", "ny", "tamano", "vix", "vix_sube", "rango_hecho", "dentro"]


def del_dia(Q, mat):
    """Suma ayer, cinco días y rango hecho de cada mercado, y el VIX del último cierre anterior."""
    v = datos.cargar_vix_dtb3_causal(); vc, _, z6, _ = datos.vix_dtb3_previo_para_fechas(Q.ses.to_numpy(), v); Q["vix"], Q["vix_sube"] = vc, z6
    for c in ("ayer", "cinco_dias", "rango_hecho"): Q[c] = np.nan
    for s, q in Q.groupby("sym"):
        if not (mat / f"{s}_C.npy").exists(): print("sin velas M1:", s); continue
        M = B.Mkt(s, mat); c = pd.DataFrame(M.C[:, :1375]).ffill(axis=1).iloc[:, -1].to_numpy(float); H, L = np.fmax.accumulate(M.H, 1), np.fmin.accumulate(M.L, 1); R = pd.Series(H[:, 1374] - L[:, 1374]).rolling(10, min_periods=5).mean().shift(1).to_numpy(float); j = np.searchsorted(M.ses, q.ses); j = np.where(M.ses[np.minimum(j, len(M.ses) - 1)] == q.ses, j, -1); ok = j > 6; j = np.where(ok, j, 7); t = q.t.to_numpy()
        Q.loc[q.index, "ayer"] = np.where(ok, q.lado * (c[j - 1] - c[j - 2]) / R[j], np.nan); Q.loc[q.index, "cinco_dias"] = np.where(ok, q.lado * (c[j - 1] - c[j - 6]) / R[j], np.nan); Q.loc[q.index, "rango_hecho"] = np.where(ok, (H[j, t - 1] - L[j, t - 1]) / R[j], np.nan)
    return Q


def main(D, mat):
    tanda.exigir_subido(AQ); Q = del_dia(pd.read_pickle(D / "CONTEXTO.pkl").sort_values(["ses", "t"], kind="stable").reset_index(drop=True), mat); Q["hacia_centro"] = Q.hacia_centro * 2 - 1; az = np.random.default_rng(32); F = []
    print(Q[EMP + EST].isna().mean().loc[lambda x: x > 0].round(3).to_dict())
    S = Q[EMP] / Q.groupby(["sym"])[EMP].transform("std"); S = S.clip(-3, 3).fillna(0.); E = Q.groupby("sym")[EST].rank(pct=True).mul(2).sub(1).fillna(0.); b = Q.ses // 100; b = np.where(b <= 202508, 1, np.where(b < 202600, 2, np.where(b <= 202602, 3, np.where(b <= 202603, 4, np.where(b <= 202605, 5, 6)))))
    for m in ("verla", "tocarla"):
        for y in ("y", "y_fin"):
            for g in (1, 0):
                z = ((Q.momento == m) & (Q.tipo == g)).to_numpy(); s, e = S[z].reset_index(drop=True), E[z].reset_index(drop=True); X = pd.concat([s, e, barrido.cruces(s, e, corte=1 / 3)], axis=1).astype(np.float32); X = X.loc[:, X.std() > 0]; v = Q[y][z].clip(-3, 3).to_numpy(); bb, dia, co = b[z], Q.ses[z].to_numpy(), Q.costo[z].to_numpy(); f = dict(momento=m, plazo="corto" if y == "y" else "cierre", grupo="mordida" if g else "sana", casos=len(v)); f |= barrido.eligen_afuera(X, v, bb <= 3, az, mejores=30, veces=300, dia=dia)
                for forma, X1 in (("solos", X.iloc[:, :19]), ("con_cruces", X)):
                    P = barrido.adelante(X1, v[:, None], bb, "juntos", freno=10., aprende_min=300)[:, 0]; k = np.isfinite(P); p, w = P[k], v[k]; d = pd.Series((p - p.mean()) * (w - w.mean())).groupby(dia[k]).sum(); fu = np.abs(p) >= np.quantile(np.abs(p), .75); u = np.sign(p) * w; f |= {f"{forma}_acierto": np.corrcoef(p, w)[0, 1], f"{forma}_t": d.sum() / np.sqrt((d ** 2).sum()), f"{forma}_cuarto_bruto": u[fu].mean(), f"{forma}_cuarto_neto": (u - co[k])[fu].mean()}
                F.append(f)
    F = pd.DataFrame(F).round(3); F.to_csv(AQ / "CRUCES.csv", index=False); print(F.T.to_string())


if __name__ == "__main__": main(Path(sys.argv[1]), Path(sys.argv[2]))
