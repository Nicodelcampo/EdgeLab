#!/usr/bin/env python3
"""Ortogonalidad de las mesetas amplias: ¿la misma regla con otros parámetros es una estrategia descorrelacionada?

Pre-registro: docs/research/ortogonalidad_mesetas_20261208/PREREGISTRO.md (registro global ORTOGONALIDAD-MESETAS-20261208,
3 pruebas). Reutiliza `edgelab.research.regimen_offline.decodificar` (lector de cubos) y la semántica de celdas acumuladas de
`edgelab.research.grilla_masiva` (que se verifica contra `tensor` en `verificar_pertenencia`). Lo nuevo es la pertenencia de
cada operación a una celda, para medir el solapamiento de eventos entre variantes, y las canastas congeladas en DESC.

  python tools/ortogonalidad_mesetas.py [--dir data/cubos_regimen/x] [--max-cubos N]
"""
from __future__ import annotations

import glob
import json
import sys
import warnings
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from edgelab.research import grilla_masiva as GM  # noqa: E402
from edgelab.research import regimen_offline as RO  # noqa: E402

OUT = ROOT / "docs/research/ortogonalidad_mesetas_20261208"
CORTE_REP, FIN_REP = 20260401, 20260930
MIN_OPS, T_MIN, MAX_MESETA, MIN_MESETA = 30, 1.0, 200, 5
MAX_CORR, K_CANASTA, B_NULO, MAX_PARES = 0.45, 5, 200, 2000
EJEC = "ejecución"


def niveles_celda(p: GM.Perilla, c: int) -> np.ndarray:
    """Niveles crudos que abarca el índice acumulado `c` de una perilla (misma semántica que `grilla_masiva.acumular`)."""
    n = p.niveles
    if p.modo == "grupo": return np.array([c])
    if p.modo == "ge": return np.arange(c, n)
    if p.modo == "le": return np.arange(0, c + 1)
    if p.modo == "eq_any": return np.array([c]) if c < n else np.arange(n)
    if p.modo == "extremos": return np.array([0]) if c == 0 else np.array([n - 1]) if c == 1 else np.arange(n)
    raise ValueError(p.modo)


def mascara(cubo: RO.Cubo, coord, ejec_fija: int | None = None, omitir_eje: int | None = None) -> np.ndarray:
    """Operaciones que caen en la celda `coord` (tabla de búsqueda por eje). `omitir_eje` no filtra ese eje."""
    ok = np.isfinite(cubo.net).copy()
    for ax, (p, c) in enumerate(zip(cubo.perillas, coord)):
        ix = cubo.idx[:, ax]
        lut = np.zeros(p.niveles + 1, bool)
        if ax != omitir_eje:
            lut[niveles_celda(p, int(ejec_fija if (ejec_fija is not None and p.nombre == EJEC) else c))] = True
        else:
            lut[:p.niveles] = True
        ok &= lut[np.where((ix >= 0) & (ix < p.niveles), ix, p.niveles)]
    return ok


def verificar_pertenencia(cubo: RO.Cubo, coords, C_tot) -> None:
    for co in coords[:5]:
        n = int(mascara(cubo, co).sum())
        assert n == int(C_tot[tuple(co)]), (cubo.nombre, co, n, C_tot[tuple(co)])


def _t_diario(x: np.ndarray) -> float:
    s = x.std(ddof=1)
    return float(x.mean() / s * np.sqrt(len(x))) if s > 0 else 0.0


def _sharpe(x: np.ndarray) -> float:
    s = x.std(ddof=1)
    return float(x.mean() / s * np.sqrt(252)) if len(x) > 2 and s > 0 else 0.0


def _corr(A: np.ndarray) -> np.ndarray:
    with np.errstate(invalid="ignore", divide="ignore"):
        c = np.corrcoef(A.T)
    return np.nan_to_num(c)


def _greedy(orden, Cd, J=None, k=K_CANASTA):
    el = []
    for j in orden:
        if all(abs(Cd[j, i]) <= MAX_CORR and (J is None or J[j, i] == 0) for i in el):
            el.append(j)
        if len(el) == k: break
    return el


def analizar_cubo(path: str, rng) -> dict | None:
    d = json.loads(Path(path).read_text(encoding="utf-8"))
    nombre = Path(path).stem
    cubo = RO.decodificar(d["cubo"], nombre)
    idx = [cubo.idx[:, j] for j in range(cubo.idx.shape[1])]
    desc = cubo.ses < CORTE_REP
    S_d, SS_d, C_d = GM.tensor(cubo.perillas, [ix[desc] for ix in idx], cubo.net[desc])
    _, _, C_tot = GM.tensor(cubo.perillas, idx, cubo.net)
    elig = np.flatnonzero(C_d.ravel() >= MIN_OPS)
    if len(elig) < MIN_MESETA: return None
    dias = np.unique(cubo.ses[cubo.ses <= FIN_REP])
    dd, dr = dias < CORTE_REP, dias >= CORTE_REP
    rop = S_d.ravel()[elig] / C_d.ravel()[elig]
    cand = elig[rop > 0]
    sm = elig[rng.choice(len(elig), min(300, len(elig)), replace=False)]
    juntar = np.unique(np.r_[cand, sm])
    # series diarias por celda con el tensor del día (misma semántica que regimen_offline.series_diarias)
    Xall = np.zeros((len(dias), len(juntar)), np.float32)
    orden = np.argsort(cubo.ses, kind="stable"); ses_o = cubo.ses[orden]
    cortes = np.searchsorted(ses_o, dias, side="left").tolist() + [int(np.searchsorted(ses_o, FIN_REP, side="right"))]
    for t in range(len(dias)):
        o = orden[cortes[t]:cortes[t + 1]]
        if len(o):
            St, _, _ = GM.tensor(cubo.perillas, [ix[o] for ix in idx], cubo.net[o])
            Xall[t] = St.ravel()[juntar]
    col = {int(c): i for i, c in enumerate(juntar)}
    tt = np.array([_t_diario(Xall[dd, col[int(c)]].astype(float)) for c in cand])
    ok = tt >= T_MIN
    mes_flat, mes_t = cand[ok], tt[ok]
    if len(mes_flat) < MIN_MESETA:
        return dict(cubo=nombre, elegibles=int(len(elig)), meseta=int(len(mes_flat)), entra=False)
    o = np.argsort(-mes_t)[:MAX_MESETA]; mes_flat, mes_t = mes_flat[o], mes_t[o]
    mes_c = np.array(np.unravel_index(mes_flat, C_d.shape)).T
    m = len(mes_c)
    verificar_pertenencia(cubo, [tuple(c) for c in mes_c], C_tot)
    X = Xall[:, [col[int(c)] for c in mes_flat]].astype(float)
    pos = np.searchsorted(dias, cubo.ses)
    for i in range(min(3, m)):                                # la serie del tensor = la de la pertenencia por operación
        mk = mascara(cubo, mes_c[i]) & (cubo.ses <= FIN_REP)
        assert np.allclose(np.bincount(pos[mk], weights=cubo.net[mk], minlength=len(dias)), X[:, i], atol=1e-3), nombre
    XD, XR = X[dd], X[dr]
    if XR.shape[0] < 40: return None
    Cd, Cr = _corr(XD), _corr(XR)
    nombres = [p.nombre for p in cubo.perillas]
    ia = nombres.index(EJEC) if EJEC in nombres else None
    # Jaccard de eventos con bits empaquetados; la ejecución se evalúa en el nivel de la primera celda del par
    base = [mascara(cubo, c, omitir_eje=ia) for c in mes_c]
    J = np.zeros((m, m))
    niveles_e = [None] if ia is None else sorted({int(c[ia]) for c in mes_c})
    for e in niveles_e:
        filas = np.ones(len(cubo.net), bool) if e is None else np.isin(cubo.idx[:, ia], niveles_celda(cubo.perillas[ia], e))
        P = np.array([np.packbits(bm[filas]) for bm in base])
        n_ = np.bitwise_count(P).sum(1).astype(float)
        sel = np.arange(m) if e is None else np.flatnonzero(mes_c[:, ia] == e)
        for a in sel:
            inter = np.bitwise_count(P[a] & P).sum(1).astype(float)
            J[a] = inter / np.maximum(n_[a] + n_ - inter, 1)
    cls = np.full((m, m), "", dtype=object)
    for a in range(m):
        for b in range(m):
            if a == b: continue
            dif_ej = ia is not None and mes_c[a][ia] != mes_c[b][ia]
            cls[a, b] = "disjuntos" if J[a, b] == 0 else ("misma_entrada_otra_salida" if dif_ej and J[a, b] >= 0.8 else "solapados")
    J = np.maximum(J, J.T)                                    # el greedy B3 exige Jaccard 0 en ambos sentidos
    iu = np.triu_indices(m, 1)
    if len(iu[0]) > MAX_PARES:
        s = rng.choice(len(iu[0]), MAX_PARES, replace=False); iu = (iu[0][s], iu[1][s])
    pares = [dict(clase=str(cls[a, b]), cd=float(Cd[a, b]), cr=float(Cr[a, b]), J=float(J[a, b])) for a, b in zip(*iu)]

    orden = list(range(m))                                   # ya ordenado por t DESC decreciente
    can = {"B0": [0], "B1": orden, "B2": _greedy(orden, Cd), "B3": _greedy(orden, Cd, J)}
    meses = (dias[dr] // 100)
    res = {}
    for k, el in can.items():
        r = XR[:, el].mean(1)
        res[k] = dict(n=len(el), sh_rep=_sharpe(r), sh_desc=_sharpe(XD[:, el].mean(1)), R_dia_rep=float(r.mean()),
                      t_rep=_t_diario(r), R_mes={int(mm): float(r[meses == mm].sum()) for mm in np.unique(meses)})
    k2 = len(can["B2"])
    nul = [_sharpe(XR[:, rng.choice(m, k2, replace=False)].mean(1)) for _ in range(B_NULO)]
    ev = np.linalg.eigvalsh(Cd); ev = ev[ev > 0]
    rho_b2 = float(np.mean([Cd[i, j] for i in can["B2"] for j in can["B2"] if i < j])) if k2 > 1 else 0.0
    s_ind = float(np.mean([_sharpe(XD[:, j]) for j in can["B2"]]))
    perillas_dif = {}
    for i in can["B2"][1:]:
        for ax, p in enumerate(cubo.perillas):
            if mes_c[i][ax] != mes_c[0][ax]: perillas_dif[p.nombre] = perillas_dif.get(p.nombre, 0) + 1
    # rentabilidad REP de la meseta frente a una muestra de las elegibles (contracción por selección)
    rep_mes = XR.sum(0)
    rep_all = np.array([Xall[dr, col[int(c)]].sum() for c in sm])
    return dict(
        cubo=nombre, familia=nombre.rsplit("-", 2)[0], entra=True, elegibles=int(len(elig)), meseta=int(m),
        n_eff_meseta=float(ev.sum() ** 2 / (ev ** 2).sum()), canastas=res,
        nulo_sh_rep_mediana=float(np.median(nul)), nulo_sh_rep_q90=float(np.quantile(nul, 0.9)),
        sh_b2_predicho=float(s_ind * np.sqrt(k2 / (1 + (k2 - 1) * rho_b2))) if k2 else 0.0, rho_desc_b2=rho_b2,
        rho_rep_b2=float(np.mean([Cr[i, j] for i in can["B2"] for j in can["B2"] if i < j])) if k2 > 1 else 0.0,
        perillas_que_diferencian_B2=perillas_dif,
        frac_meseta_rep_pos=float(np.mean(rep_mes > 0)), frac_elegibles_rep_pos=float(np.mean(rep_all > 0)),
        pares=pares,
    )


def _t1(x):
    x = np.asarray([v for v in x if np.isfinite(v)])
    if len(x) < 3: return dict(media=float(x.mean()) if len(x) else float("nan"), t=float("nan"), n=len(x), p=float("nan"))
    from statistics import NormalDist
    t = float(x.mean() / (x.std(ddof=1) / np.sqrt(len(x))))
    return dict(media=float(x.mean()), t=t, n=len(x), p=float(1 - NormalDist().cdf(t)), mde_pot80=float(2.487 * x.std(ddof=1) / np.sqrt(len(x))))


def agregar(cubos: list[dict]) -> dict:
    ent = [c for c in cubos if c.get("entra")]
    fam = sorted({c["familia"] for c in ent})

    def por_fam(f):
        return [float(np.mean([f(c) for c in ent if c["familia"] == g and np.isfinite(f(c))] or [np.nan])) for g in fam]

    P1 = _t1(por_fam(lambda c: c["canastas"]["B2"]["sh_rep"] - c["canastas"]["B0"]["sh_rep"]))
    P2 = _t1(por_fam(lambda c: c["canastas"]["B2"]["sh_rep"] - c["nulo_sh_rep_mediana"]))
    P3 = _t1(por_fam(lambda c: c["canastas"]["B3"]["sh_rep"] - c["canastas"]["B2"]["sh_rep"] if c["canastas"]["B3"]["n"] >= 2 else np.nan))
    ps = sorted([(P1["p"], "P1"), (P2["p"], "P2"), (P3["p"], "P3")], key=lambda x: (np.nan_to_num(x[0], nan=1.0)))
    q, prev = {}, 1.0
    for i in range(len(ps) - 1, -1, -1):
        prev = min(prev, np.nan_to_num(ps[i][0], nan=1.0) * 3 / (i + 1)); q[ps[i][1]] = prev
    pares = [p for c in ent for p in c["pares"]]
    clases = {}
    for k in ("disjuntos", "solapados", "misma_entrada_otra_salida"):
        sub = [p for p in pares if p["clase"] == k]
        if len(sub) < 10: clases[k] = dict(n=len(sub)); continue
        cd, cr = np.array([p["cd"] for p in sub]), np.array([p["cr"] for p in sub])
        rk = lambda v: np.argsort(np.argsort(v))
        clases[k] = dict(n=len(sub), corr_desc_mediana=float(np.median(cd)), corr_rep_mediana=float(np.median(cr)),
                         spearman_desc_rep=float(np.corrcoef(rk(cd), rk(cr))[0, 1]),
                         frac_rep_le_045_si_desc_le_045=float(np.mean(cr[cd <= MAX_CORR] <= MAX_CORR)) if (cd <= MAX_CORR).any() else None)
    canastas = {}
    for k in ("B0", "B1", "B2", "B3"):
        canastas[k] = dict(
            sh_rep_fam=_t1(por_fam(lambda c: c["canastas"][k]["sh_rep"])),
            R_dia_rep_fam=_t1(por_fam(lambda c: c["canastas"][k]["R_dia_rep"])),
            sh_desc_mediana=float(np.median([c["canastas"][k]["sh_desc"] for c in ent])),
            n_medio=float(np.mean([c["canastas"][k]["n"] for c in ent])),
        )
    return dict(
        cubos_total=len(cubos), cubos_con_meseta=len(ent), familias_con_meseta=len(fam),
        P1_B2_vs_B0=P1 | {"q_bh": q["P1"]}, P2_B2_vs_nulo=P2 | {"q_bh": q["P2"]}, P3_B3_vs_B2=P3 | {"q_bh": q["P3"]},
        clases_de_pares=clases, canastas=canastas,
        sh_b2_predicho_mediana=float(np.median([c["sh_b2_predicho"] for c in ent])),
        sh_b2_rep_mediana=float(np.median([c["canastas"]["B2"]["sh_rep"] for c in ent])),
        rho_b2_desc_mediana=float(np.median([c["rho_desc_b2"] for c in ent])),
        rho_b2_rep_mediana=float(np.median([c["rho_rep_b2"] for c in ent])),
        frac_meseta_rep_pos_mediana=float(np.median([c["frac_meseta_rep_pos"] for c in ent])),
        frac_elegibles_rep_pos_mediana=float(np.median([c["frac_elegibles_rep_pos"] for c in ent])),
        n_eff_meseta_mediana=float(np.median([c["n_eff_meseta"] for c in ent])),
        meseta_mediana=float(np.median([c["meseta"] for c in ent])),
    )


def main(a: list[str]) -> None:
    warnings.filterwarnings("ignore")
    dr = a[a.index("--dir") + 1] if "--dir" in a else str(ROOT / "data/cubos_regimen/x")
    fs = sorted(glob.glob(f"{dr}/*.json"))
    if "--max-cubos" in a: fs = fs[:int(a[a.index("--max-cubos") + 1])]
    rng = np.random.default_rng(20261208)
    cubos = []
    for f in fs:
        r = analizar_cubo(f, rng)
        if r is not None:
            cubos.append(r)
            print(r["cubo"], r.get("meseta"), r.get("entra"), flush=True)
    res = dict(agregado=agregar(cubos), cubos=[{k: v for k, v in c.items() if k != "pares"} for c in cubos])
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "RESULTADOS.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(res["agregado"], indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])
