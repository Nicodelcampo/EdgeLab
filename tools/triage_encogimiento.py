#!/usr/bin/env python3
"""Recalibra el triage con los resultados reales de la ronda 2 (pre-registro docs/research/triage_encogimiento_20261212/PREREGISTRO.md).

    python tools/triage_encogimiento.py casos                # arma la tabla de casos (esperado del asignador contra medido en DESC)
    python tools/triage_encogimiento.py medir salida.json    # la medición pre-registrada (exige el pre-registro contado, K51)

Unidad común: q = bruto por evento / costo por evento (sin unidad). Esperado q_esp = calc.bruto / calc.costo del asignador
(efecto publicado × 0,42); medido q_med = bruto / fricción medidos en DESC. El factor de encogimiento es q_med / q_esp: igual a
«bruto medido / bruto esperado» cuando el costo se estimó bien, y además corrige el costo cuando no. Sólo lee resultados DESC ya
publicados en el repo; no toca REP, HOLDOUT, EMBARGO ni TERMINAL, ni datos de mercado.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO)); sys.path.insert(0, str(REPO / "tools"))
from triage_ideas import auc  # noqa: E402

PREREG = "docs/research/triage_encogimiento_20261212/PREREGISTRO.md"
LOTE6 = REPO / "docs/research/ideas_baratas_20261212"
KAPPA = 2.0
SEMILLA = 20261212
B = 2000
PUERTA = 2.0  # bruto medido ≥ 2 × costo medido (puerta COSTO_ALTO del asignador)
T_NETO = 1.5

# Lotes 4 y 5 de la ronda 2 (desvíos del retorno diario). Esperado = lo que declaró el pre-registro de cada lote, con el bruto encogido
# × 0,42 como lo haría hoy el asignador; medido = RESULTADO.md de cada lote. Los lotes 1 a 3 no declararon bruto esperado por evento.
RONDA2 = [
    # id, familia, clase, bruto publicado, costo declarado, bruto medido, costo medido, t neto de la canasta, β declarado, fuente
    ("ANUNCIOS_MACRO__ES", "ANUNCIOS_MACRO", "Equity_US", 0.10, 0.032, 0.0005, 0.053, -0.56, 0.54, "anuncios_macro_20261212"),
    ("ANUNCIOS_MACRO__RTY", "ANUNCIOS_MACRO", "Equity_US", 0.10, 0.023, -0.071, 0.018, -0.56, 0.54, "anuncios_macro_20261212"),
    ("ANUNCIOS_MACRO__ZN", "ANUNCIOS_MACRO", "Rates", 0.05, 0.13, 0.067, 0.13, -0.56, 0.50, "anuncios_macro_20261212"),
    ("ANUNCIOS_MACRO__ZB", "ANUNCIOS_MACRO", "Rates", 0.05, 0.13, 0.099, 0.13, -0.56, 0.50, "anuncios_macro_20261212"),
    ("CARRY_FUTUROS__CANASTA14", "CARRY_FUTUROS", "multiactivo", 0.35, 0.02, 0.052, 0.041, -1.0, 0.58, "carry_futuros_20261212"),
]


def _num(s: str) -> float:
    return float(s.strip().replace("−", "-").replace(",", "."))


def familia(cid: str) -> str:
    return re.sub(r"_K\d+$", "", cid.split("__")[0])


def _lote6(dir_: Path | None = None) -> list[dict]:
    d = LOTE6 if dir_ is None else Path(dir_)
    ideas = {}
    for f in ("IDEAS_T1.json", "IDEAS_T2.json"):
        for i in json.loads((d / f).read_text(encoding="utf-8"))["ideas"]:
            ideas[i["id"]] = i
    out = []
    for ln in (d / "RESULTADO_LOTE6_DESC.md").read_text(encoding="utf-8").splitlines():
        c = [x.strip() for x in ln.strip().strip("|").split("|")]
        if len(c) != 12 or c[0] not in ideas:
            continue
        i = ideas[c[0]]; k = i["calc"]
        bruto, fric, t = _num(c[3]), _num(c[4]), _num(c[7])
        out.append(dict(id=c[0], familia=familia(c[0]), clase=i["familia_corr"].split("/")[0], lote="6",
                        q_esp=k["bruto"] / k["costo"], q_med=bruto / fric, t_neto=t, beta=k["beta"], beta_encogido=True,
                        gana=c[9] == "GANA"))
    return out


def casos(dir_: Path | None = None) -> list[dict]:
    from edgelab.generador_prior.presupuesto import bruto_esperado
    C = _lote6(dir_)
    for cid, fam, cls, pub, cd, bm, cm, t, beta, _ in RONDA2:
        C.append(dict(id=cid, familia=fam, clase=cls, lote="4" if fam == "ANUNCIOS_MACRO" else "5",
                      q_esp=bruto_esperado(pub, True) / cd, q_med=bm / cm, t_neto=t, beta=beta, beta_encogido=False, gana=False))
    for c in C:
        c["y1"] = int(c["q_med"] >= PUERTA); c["y2"] = int(c["t_neto"] >= T_NETO)
    return C


def _factor(qm, qe, f_glob, kappa):
    n = len(qm)
    f_raw = float(np.sum(qm) / np.sum(qe)) if n else f_glob
    return max(0.0, (n * f_raw + kappa * f_glob) / (n + kappa))


def puntajes(C: list[dict], kappa: float | None = None) -> dict:
    """q predicho fuera de muestra. A: q_esp (el triage de hoy). B: factor de la familia sin la propia celda (LOCO), encogido hacia el
    global con κ. C: factor de la clase de activo con las OTRAS familias (LOFO), encogido hacia el global de las otras familias."""
    kappa = KAPPA if kappa is None else kappa
    qe = np.array([c["q_esp"] for c in C]); qm = np.array([c["q_med"] for c in C])
    fam = np.array([c["familia"] for c in C]); cls = np.array([c["clase"] for c in C])
    A, Bp, Cp = qe.copy(), np.zeros(len(C)), np.zeros(len(C))
    for i in range(len(C)):
        otros = np.arange(len(C)) != i
        g = float(qm[otros].sum() / qe[otros].sum())
        m = otros & (fam == fam[i])
        Bp[i] = qe[i] * _factor(qm[m], qe[m], max(0.0, g), kappa)
        of = fam != fam[i]
        g2 = float(qm[of].sum() / qe[of].sum())
        m2 = of & (cls == cls[i])
        Cp[i] = qe[i] * _factor(qm[m2], qe[m2], max(0.0, g2), kappa)
    return dict(A=A, B=Bp, C=Cp)


def boot_familias(C, s_alt, s_base, y, b=None, seed=None):
    """Bootstrap por conglomerado (familia): ΔAUC y ΔMAE pareados. Los puntajes ya son fuera de muestra; se remuestrean familias."""
    b = B if b is None else b; seed = SEMILLA if seed is None else seed
    rng = np.random.default_rng(seed); fams = sorted({c["familia"] for c in C})
    idx = {f: [i for i, c in enumerate(C) if c["familia"] == f] for f in fams}
    qm = np.array([c["q_med"] for c in C]); d_auc, d_mae = [], []
    for _ in range(b):
        ii = np.concatenate([idx[f] for f in rng.choice(fams, len(fams))])
        if y[ii].min() == y[ii].max():
            continue
        d_auc.append(auc(s_alt[ii], y[ii]) - auc(s_base[ii], y[ii]))
        d_mae.append(np.mean(np.abs(s_alt[ii] - qm[ii])) - np.mean(np.abs(s_base[ii] - qm[ii])))
    d_auc, d_mae = np.array(d_auc), np.array(d_mae)
    return dict(delta_auc_ic90=[float(np.percentile(d_auc, 5)), float(np.percentile(d_auc, 95))],
                p_delta_auc_pos=float(np.mean(d_auc > 0)), delta_mae_ic90=[float(np.percentile(d_mae, 5)), float(np.percentile(d_mae, 95))],
                n_boot=int(len(d_auc)))


def decidir(d_auc: float, p_pos: float, d_mae: float) -> str:
    return "VINCULANTE" if d_auc >= 0.05 and p_pos >= 0.80 and d_mae <= 0 else "NO_MEJORA"


def medir(salida: str):
    from registro_global import exigir_contada
    exigir_contada(PREREG)
    C = casos(); S = puntajes(C)
    y1 = np.array([c["y1"] for c in C]); y2 = np.array([c["y2"] for c in C]); qm = np.array([c["q_med"] for c in C])
    res = dict(n=len(C), familias=len({c["familia"] for c in C}), positivos_y1=int(y1.sum()), positivos_y2=int(y2.sum()), pruebas={})
    for k in ("B", "C"):
        da = auc(S[k], y1) - auc(S["A"], y1); dm = float(np.mean(np.abs(S[k] - qm)) - np.mean(np.abs(S["A"] - qm)))
        bt = boot_familias(C, S[k], S["A"], y1)
        res["pruebas"][k] = dict(auc=auc(S[k], y1), auc_base=auc(S["A"], y1), delta_auc=da, mae=float(np.mean(np.abs(S[k] - qm))),
                                 mae_base=float(np.mean(np.abs(S["A"] - qm))), delta_mae=dm, **bt,
                                 decision=decidir(da, bt["p_delta_auc_pos"], dm))
    # Descriptivo (no decide)
    desc = {}
    for k in ("A", "B", "C"):
        desc[f"auc_y2_{k}"] = auc(S[k], y2)
    beta = np.array([c["beta"] for c in C]); enc = np.array([c["beta_encogido"] for c in C])
    gana = np.array([c["gana"] for c in C])
    desc["beta"] = dict(suma_beta_lote6=float(beta[enc].sum()), gana_lote6=int(gana[enc].sum()), n_lote6=int(enc.sum()),
                        suma_beta_ronda2=float(beta[~enc].sum()), gana_ronda2=int(gana[~enc].sum()), n_ronda2=int((~enc).sum()),
                        auc_beta_gana_lote6=auc(beta[enc], gana[enc].astype(int)))
    fams = {}
    for f in sorted({c["familia"] for c in C}):
        m = [c for c in C if c["familia"] == f]
        fams[f] = dict(n=len(m), factor=float(sum(c["q_med"] for c in m) / sum(c["q_esp"] for c in m)), y1=sum(c["y1"] for c in m))
    desc["factor_por_familia"] = fams
    desc["factor_global"] = float(qm.sum() / sum(c["q_esp"] for c in C))
    sin_r2 = [i for i, c in enumerate(C) if c["lote"] == "6"]
    Cs = [C[i] for i in sin_r2]; Ss = puntajes(Cs); ys = np.array([c["y1"] for c in Cs])
    desc["sensibilidad_sin_lotes_4_5"] = {k: auc(Ss[k], ys) - auc(Ss["A"], ys) for k in ("B", "C")}
    y1b = np.array([int(c["q_med"] >= 1.0) for c in C])
    desc["sensibilidad_puerta_1x"] = {k: auc(S[k], y1b) - auc(S["A"], y1b) for k in ("B", "C")}
    desc["sensibilidad_kappa"] = {str(kp): {k: auc(puntajes(C, kp)[k], y1) - auc(S["A"], y1) for k in ("B", "C")} for kp in (0.5, 5.0)}
    res["descriptivo"] = desc
    res["casos"] = [dict(c, pred_B=float(S["B"][i]), pred_C=float(S["C"][i])) for i, c in enumerate(C)]
    Path(salida).write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float), encoding="utf-8")
    for k, v in res["pruebas"].items():
        print(k, {x: (round(y, 3) if isinstance(y, float) else y) for x, y in v.items()})
    print(json.dumps(desc, indent=1, default=float)[:3000])


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "casos":
        for c in casos():
            print(f"{c['id']:32s} {c['familia']:22s} {c['clase']:12s} q_esp {c['q_esp']:6.2f} q_med {c['q_med']:7.2f} y1 {c['y1']} y2 {c['y2']}")
    elif len(sys.argv) >= 3 and sys.argv[1] == "medir":
        medir(sys.argv[2])
    else:
        print(__doc__)
