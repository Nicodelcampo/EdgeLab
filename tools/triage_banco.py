#!/usr/bin/env python3
"""¿La potencia previa calculada con lápiz (n, desvío, efecto, multiplicidad) predice si la cadena detecta una señal plantada?
Prueba 2 del pre-registro docs/research/triage_ideas_20261212/PREREGISTRO.md.

    python tools/triage_banco.py medir salida_dir [--reps 100] [--familias a,b] # exige el pre-registro contado (K51)

Base de ruido = el banco plantado (PR 210, `edgelab/discovery/banco_plantado.py`): tablas de eventos reales SÓLO de sesiones DESC de A5,
signo de cada día sorteado; una celda elegible recibe +efecto R neto. Semilla nueva (20261212): las réplicas no son las del PR 210.
La predicción de cada réplica se arma SÓLO con lo que se sabe antes de probar: tamaño de la celda plantada en pseudo-DESC y pseudo-REP,
desvío histórico de su R, cuántas celdas compiten y las puertas de la cadena. No mira Y.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from statistics import NormalDist

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "tools"))

PREREG = "docs/research/triage_ideas_20261212/PREREGISTRO.md"
FAMILIAS = tuple("edgelab.research." + f for f in ("reversion_extremos_mc", "orb_v2_multiclase", "externas_estructurales_a5", "orb_v3_mecanica"))
EFECTOS = (0.05, 0.07, 0.10, 0.15, 0.25)
PROTOCOLOS = ("cadena_tablas", "cadena_tablas_sin_mde")
SEMILLA = 20261212
_N = NormalDist()


def potencia_previa_celda(P, c: int, efecto: float, rep_mask: np.ndarray, n_elegibles: int, protocolo: str) -> dict:
    """Potencia en dos etapas, por aproximación normal y sin mirar desenlaces:
    p_sel  = P(la celda entra entre las K_MAX mejores t de pseudo-DESC) ≈ Φ(ef·√n_desc/sd − z_{1−K/M}), M = celdas elegibles;
    p_conf = P(pasa BH q 0,10 entre K hipótesis en pseudo-REP) ≈ Φ(ef·√n_rep/sd − z_{1−q/K});
    puertas = ≥ 30 sesiones en pseudo-REP y, en la cadena vigente, MDE80 = 2,49·sd/√n_rep ≤ 0,1 R."""
    from edgelab.discovery import banco_plantado as BP
    j = int(P.celdas.j.iat[c]); idx = np.asarray(P.A[c])
    r = P.r[idx, j]; sd = float(np.sqrt(np.nanmean(r ** 2))) or 1.0
    dias = P.dia_ev[idx]; rep = rep_mask[dias]
    n_desc, n_rep = int((~rep).sum()), int(rep.sum()); ses_rep = int(len(np.unique(dias[rep])))
    z_sel = _N.inv_cdf(1 - min(0.5, BP.K_MAX / max(n_elegibles, 1)))
    z_conf = _N.inv_cdf(1 - BP.Q_BH / BP.K_MAX)
    p_sel = _N.cdf(efecto * np.sqrt(n_desc) / sd - z_sel)
    p_conf = _N.cdf(efecto * np.sqrt(n_rep) / sd - z_conf) if n_rep else 0.0
    mde80 = 2.49 * sd / np.sqrt(n_rep) if n_rep else np.inf
    puerta = ses_rep >= 30 and (protocolo != "cadena_tablas" or mde80 <= 0.1)
    return dict(pred=float(p_sel * p_conf * puerta), p_sel=float(p_sel), p_conf=float(p_conf), puerta=bool(puerta), sd=sd,
                n_desc=n_desc, n_rep=n_rep, ses_rep=ses_rep, mde80=float(mde80), n_elegibles=int(n_elegibles))


def n_elegibles_desc(P, rep_mask) -> int:
    from edgelab.discovery import banco_plantado as BP
    BP._incidencia(P)
    n_des = P._N_dia[:, ~rep_mask].sum(1)
    return int(((n_des >= BP.N_MIN) & (P.celdas.fric_r.to_numpy() <= BP.FRICCION_MAX_R)).sum())


def correr_familia(familia: str, reps: int, efectos=EFECTOS) -> pd.DataFrame:
    from edgelab.discovery import banco_plantado as BP
    P = BP.panel_desde_tabla(familia)
    rep_mask = BP.particion_meses(P.fechas)
    D = BP.correr(P, efectos, reps, protocolos=list(PROTOCOLOS), seed=SEMILLA, rep_mask=rep_mask, mundo="realista")
    M = n_elegibles_desc(P, rep_mask)
    pre = [potencia_previa_celda(P, int(r.plantada), float(r.efecto), rep_mask, M, r.protocolo) for r in D.itertuples()]
    return pd.concat([D.reset_index(drop=True), pd.DataFrame(pre)], axis=1)


def auc(s, y):
    s = np.asarray(s, float); y = np.asarray(y, int); pos, neg = s[y == 1], s[y == 0]
    if not len(pos) or not len(neg):
        return float("nan")
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))


def evaluar(D: pd.DataFrame) -> dict:
    """Por protocolo: AUC de la predicción contra «detectó» DENTRO de cada (familia, efecto) — el efecto no cuenta, sólo qué celda
    tocó —, promedio ponderado por réplicas; pendiente de calibración (MCO de detectó sobre la predicción, todo junto); Brier contra
    la tasa constante de su (familia, efecto)."""
    out = {}
    for pn, G in D.groupby("protocolo"):
        aucs, pesos, celdas = [], [], []
        for (fam, ef), g in G.groupby(["familia", "efecto"]):
            a = auc(g.pred, g.detecto.astype(int))
            celdas.append(dict(familia=fam, efecto=ef, reps=len(g), potencia=round(float(g.detecto.mean()), 3),
                               pred_media=round(float(g.pred.mean()), 3), auc=None if np.isnan(a) else round(a, 3)))
            if not np.isnan(a):
                aucs.append(a); pesos.append(len(g))
        x, y = G.pred.to_numpy(float), G.detecto.to_numpy(float)
        pend = float(np.cov(x, y, ddof=0)[0, 1] / np.var(x)) if np.var(x) > 0 else float("nan")
        base = G.groupby(["familia", "efecto"]).detecto.transform("mean").to_numpy(float)
        out[pn] = dict(auc_dentro=float(np.average(aucs, weights=pesos)) if aucs else float("nan"), celdas_con_auc=len(aucs),
                       pendiente=pend, brier_pred=float(np.mean((x - y) ** 2)), brier_tasa_celda=float(np.mean((base - y) ** 2)),
                       potencia_media=float(y.mean()), pred_media=float(x.mean()), celdas=celdas)
        o = out[pn]
        o["vinculante"] = bool(o["auc_dentro"] >= 0.60 and 0.5 <= pend <= 1.5)
    return out


def medir(salida: str, reps: int, familias=FAMILIAS):
    from registro_global import exigir_contada
    exigir_contada(PREREG)
    d = Path(salida); d.mkdir(parents=True, exist_ok=True)
    partes = []
    for f in familias:
        X = correr_familia(f, reps); X.to_csv(d / f"replicas_{f}.csv.gz", index=False); partes.append(X)
        print(f, len(X), flush=True)
    D = pd.concat(partes, ignore_index=True)
    res = evaluar(D)
    (d / "evaluacion.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk != "celdas"} for k, v in res.items()}, indent=1))
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["medir"] and len(a) >= 2:
        reps = int(a[a.index("--reps") + 1]) if "--reps" in a else 100
        fams = tuple(a[a.index("--familias") + 1].split(",")) if "--familias" in a else FAMILIAS
        medir(a[1], reps, fams)
    else:
        print(__doc__); raise SystemExit(2)
