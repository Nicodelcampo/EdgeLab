#!/usr/bin/env python3
"""FTMO_SWING_SIN_SWAP_20261216: IBS por sesión + PRE_FOMC + TEMPORADA_INTL4 con costos de CFD, en cuenta FTMO Swing.

  python tools/ftmo_swing_sin_swap_20261216.py   # -> docs/research/ftmo_swing_sin_swap_20261216/{RESULTADO.json,SERIES_DESC_REP.csv.gz}

Sólo DESC+REP de A5. K68: excluye — se descarta toda ventana con empalme. Reglas y costos: PREREGISTRO.md de la carpeta."""
from __future__ import annotations

import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(ROOT / "tools")):
    if _p not in sys.path: sys.path.insert(0, _p)

import registro_global as RG  # noqa: E402
from edgelab import costos, holdout  # noqa: E402
from edgelab.propfirm import cuenta as CU  # noqa: E402
from edgelab.sdk.datos import cargar_sesiones_dukascopy_m1  # noqa: E402
from edgelab.sdk.stats import bh_fdr, bloques_contiguos, bootstrap_p_mensual, sharpe_ic90_bloques  # noqa: E402
from huecos_intradia_prop_20261215 import cargar  # noqa: E402
from ibs_ejecucion_real_20261215 import TOPE, pares  # noqa: E402

DIR = ROOT / "docs/research/ftmo_swing_sin_swap_20261216"
FTMO = json.loads((ROOT / "config/propfirms/ftmo_indices_cfd.json").read_text(encoding="utf-8"))["indices"]
CFD = {"ES": "US500", "NQ": "US100", "YM": "US30", "RTY": "US2000"}
INTL = {"GER40": ("DEUIDXEUR", "Europe/Berlin", 540, 1050, 1045, 400), "FRA40": ("FRAIDXEUR", "Europe/Paris", 540, 1050, 1045, 400),
        "JP225": ("JPNIDXJPY", "Asia/Tokyo", 540, 925, 920, 250), "AUS200": ("AUSIDXAUD", "Australia/Sydney", 600, 960, 955, 280)}
NOCHES = 6; DESDE = 20160101


def eeuu(pb: dict[str, float]):
    """Tramos del IBS por sesión y de PRE_FOMC: bruto, costos y precio por ATR; y los mínimos por minuto de cada tramo."""
    E = pd.read_csv(ROOT / "docs/research/pre_fomc_limpio_20261127/EVENTOS_DESC_REP.csv.gz"); fomc = {int(x.replace("-", "")) for x in E[E.sym == "ES"].d_exit}
    filas, cam, dias = [], {"IBS": [], "FOMC": []}, set()
    for sym in CFD:
        if CFD[sym] not in pb: continue
        S, D = cargar(sym); fe = S.index.to_numpy(np.int64); dias |= {int(x) for x in fe}; g = D[(D.m > 570) & (D.m <= 960)].groupby("f")
        hh, ll, p16, ult = (x.reindex(S.index).to_numpy(float) for x in (g.h.max(), g.l.min(), g.c.last(), g.m.max()))
        with np.errstate(invalid="ignore", divide="ignore"): ibs = np.where(hh > ll, (p16 - ll) / (hh - ll), np.nan)
        p18 = D[(D.m >= 1080) & (D.m <= 1085)].groupby("f").c.last().reindex(S.index).to_numpy(float)
        n13 = D[(D.m > 570) & (D.m <= 835)].groupby("f"); p13, u13 = n13.c.last().reindex(S.index).to_numpy(float), n13.m.max().reindex(S.index).to_numpy(float)
        atr, emp, bid = S.atr.to_numpy(float), S.empalme.to_numpy(bool), S.bid.to_numpy(); bien = np.isfinite(p18) & np.isfinite(p16) & (ult >= 955)

        def ok(d, e):
            return bool(e < len(fe) and bid[e] == bid[d] and not emp[d:e + 1].any() and ult[d] >= 955 and bien[d + 1:e + 1].all() and np.isfinite(atr[d]) and atr[d] > 0)

        tr = [("IBS", k, p16[k], atr[d]) for d, e in pares(ibs, ok) for k in range(d + 1, e + 1)]
        tr += [("FOMC", k, p13[k], atr[k]) for k in range(1, len(fe)) if int(fe[k]) in fomc and bid[k] == bid[k - 1] and not emp[k] and np.isfinite(p18[k])
               and u13[k] >= 830 and np.isfinite(atr[k]) and atr[k] > 0]
        G = {f: x for f, x in D[D.f.isin([fe[k] for _, k, _, _ in tr])].groupby("f")}
        for pata, k, sal, a in tr:
            filas.append(dict(pata=pata, act=sym, fecha=int(fe[k]), bruto=(sal - p18[k]) / a, cfd=pb[CFD[sym]] * 1e-4 * p18[k] / a,
                              fut=costos.friccion_rt_puntos(sym, "base") / a, noc=p18[k] / a))
            x = G[fe[k]]; m = x.m.to_numpy(); fin = 960 if pata == "IBS" else 835; q = (m > 1085) | (m <= fin)
            cam[pata].append(pd.DataFrame(dict(f=int(fe[k]), m=(m[q] - 1080) % 1440, act=sym, v=(x.l.to_numpy(float)[q] - p18[k]) / a)))
    mins = {}
    for pata, L in cam.items():
        P = pd.concat(L).pivot_table(index=["f", "m"], columns="act", values="v", aggfunc="min")
        P = P.groupby(level=0).ffill().fillna(0.0).sum(axis=1) / len(pb); mins[pata] = P.groupby(level=0).min().clip(upper=0.0)
    return pd.DataFrame(filas), mins, sorted(dias)


def temporada(mult: float = 1.0):
    """P&L diario marcado al cierre, mínimo pesimista (peor del día + flotante perdido) y operaciones, 1/4 por índice y en ATR."""
    pnl, mn, ops = [], [], []
    for c, (inst, tz, ap, ci, mi, mv) in INTL.items():
        S = cargar_sesiones_dukascopy_m1(inst, tz, ap, ci, mi, min_velas=mv); fe = S.fecha.to_numpy(np.int64); bid = bloques_contiguos(fe, S.blq.to_numpy(str))
        o, l, cl, atr, sp = (S[k].to_numpy(float) for k in ("o", "l", "c", "atr", "spread")); D = [dt.date(int(f) // 10000, int(f) // 100 % 100, int(f) % 100) for f in fe]
        sw = -FTMO[c]["swap_largo_puntos"] / cl[-1]; sem: dict[dt.date, list[int]] = {}; x, y = np.zeros(len(fe)), np.zeros(len(fe))
        for i, d in enumerate(D): sem.setdefault(d - dt.timedelta(days=d.weekday()), []).append(i)
        for lun, ii in sem.items():
            a, b = ii[0], ii[-1]; qm = (lun.month - 1) // 3 * 3; fin = dt.date(lun.year - 1, 12, 31) if qm == 0 else dt.date(lun.year, qm + 1, 1) - dt.timedelta(days=1)
            if a >= b or bid[a] != bid[b] or D[a].weekday() > 1 or D[b].weekday() < 3 or not (np.isfinite(atr[a]) and atr[a] > 0) or not 10 <= (lun - fin).days <= 45: continue
            cos = mult * (sp[a] + sw * NOCHES * o[a]) / atr[a]; ref = o[a]; ab = 0.0
            for k in range(a, b + 1):
                g = (cl[k] - ref) / atr[a] - (cos if k == a else 0.0); y[k] = min(0.0, (l[k] - ref) / atr[a] - (cos if k == a else 0.0)) + min(0.0, ab); x[k] = g; ab += g; ref = cl[k]
            ops.append(dict(act=c, fecha=int(fe[a]), R=(cl[b] - o[a]) / atr[a] - cos, costo=cos, noc=o[a] / atr[a]))
        pnl.append(pd.Series(x / 4, fe)); mn.append(pd.Series(y / 4, fe))
    return pd.concat(pnl, axis=1).fillna(0.0).sum(axis=1), pd.concat(mn, axis=1).fillna(0.0).sum(axis=1), pd.DataFrame(ops)


def resumen(s: pd.Series) -> dict:
    m = s.groupby(s.index // 100).sum().to_numpy(float); sh, ic = sharpe_ic90_bloques(m, seed=20261216)
    return dict(meses=len(m), media_mes=round(float(m.mean()), 4), t=round(float(m.mean() / (m.std(ddof=1) / np.sqrt(len(m)))), 2), sharpe=round(sh, 2), ic90_bajo=round(ic[0], 2),
                ic90_alto=round(ic[1], 2), p=round(bootstrap_p_mensual(m, seed=20261216), 4), meses_pos=round(float((m > 0).mean()), 2))


def main():
    RG.exigir_contada(DIR / "PREREGISTRO.md"); pb = json.loads((ROOT / "docs/research/spread_cfd_indices_20261216/RESULTADO.json").read_text(encoding="utf-8"))["ida_y_vuelta_pb"]
    T, mins, dias = eeuu(pb); n = len(pb); bl = {d: holdout.a5_bloque(d) for d in dias}; ix = pd.Index(dias, name="fecha"); R: dict = dict(spread_pb=pb)
    s = lambda pata, costo, mu=1.0: (lambda x: ((x.bruto - mu * (x[costo] if costo else 0.0)) / n).groupby(x.fecha).sum().reindex(ix).fillna(0.0))(T[T.pata == pata])
    ibs = s("IBS", "cfd"); R["ibs_cfd"] = resumen(ibs); R["ibs_futuros"] = resumen(s("IBS", "fut")); R["ibs_doble_costo"] = resumen(s("IBS", "cfd", 2.0))
    I = T[T.pata == "IBS"]; R["ibs_tramos"] = dict(n=int(len(I)), bruto=round(float(I.bruto.mean()), 4), costo_cfd=round(float(I.cfd.mean()), 4), costo_futuros=round(float(I.fut.mean()), 4))
    for b in ("DESC", "REP"): R[f"ibs_cfd_{b}"] = resumen(ibs[[bl[d] == b for d in ix]])
    tp, tm, to = temporada(); tp2, _, _ = temporada(2.0); d16 = [d for d in dias if d >= DESDE]; todos = sorted(set(d16) | {int(x) for x in tp.index if x >= DESDE})
    Z = pd.DataFrame(index=pd.Index(todos, name="fecha")); Z["IBS"], Z["FOMC"], Z["TEMP"] = ibs, s("FOMC", "cfd"), tp
    Z2 = pd.DataFrame(index=Z.index); Z2["IBS"], Z2["FOMC"], Z2["TEMP"] = s("IBS", "cfd", 2.0), s("FOMC", "cfd", 2.0), tp2
    M = pd.DataFrame(index=Z.index); M["IBS"], M["FOMC"], M["TEMP"] = mins["IBS"], mins["FOMC"], tm; cs = T.groupby(["pata", "fecha"]).cfd.sum() / n
    for k in ("IBS", "FOMC"): M[k] = M[k] - cs[k].reindex(M.index).fillna(0.0)
    Z, Z2, M = Z.fillna(0.0), Z2.fillna(0.0), M.fillna(0.0); blq = np.array([holdout.a5_bloque(int(d)) for d in Z.index]); assert set(blq) <= {"DESC", "REP"}
    w = 1.0 / Z[blq == "DESC"].std(ddof=1); w = w / w.sum(); combo = (Z * w).sum(axis=1); R["pesos"] = w.round(3).to_dict(); R["combo"] = resumen(combo); R["combo_doble_costo"] = resumen((Z2 * w).sum(axis=1))
    for b in ("DESC", "REP"): R[f"combo_{b}"] = resumen(combo[blq == b])
    R["patas_desde_2016"] = {k: resumen(Z[k]) for k in Z}; R["correlacion_patas"] = {f"{a}_{b}": round(float(Z[a].corr(Z[b])), 3) for a, b in (("IBS", "FOMC"), ("IBS", "TEMP"), ("FOMC", "TEMP"))}
    R["temporada"] = dict(n=int(len(to)), R_op=round(float(to.R.mean()), 4), costo_op=round(float(to.costo.mean()), 4))
    S = pd.DataFrame(dict(bloque=blq, ibs=Z.IBS, ibs_min=M.IBS, fomc=Z.FOMC, temporada=Z.TEMP, combo=combo, combo_min=(M * w).sum(axis=1))); S.round(6).to_csv(DIR / "SERIES_DESC_REP.csv.gz")
    R["cuenta"] = {nom: CU.evaluar(S[c], S[c + "_min"], ["FTMO_DOS_PASOS", "FTMO_UN_PASO"]) for nom, c in (("combo", "combo"), ("ibs_solo", "ibs"))}
    for nom in R["cuenta"]:
        C = R["cuenta"][nom]; V = {k: v for k, v in C["tabla"].items() if k.startswith("FTMO_DOS_PASOS") and k.endswith("|contraida")}; C["elegido_dos_pasos"] = max(V, key=lambda k: V[k]["neto12"])
        e, z = C["tabla"][C["elegido_dos_pasos"]], C["tabla"][C["elegido_dos_pasos"].replace("contraida", "cero")]; C["apta_dos_pasos"] = bool(e["p_retiro12"] >= 0.5 and e["neto12"] > max(0, z["neto12"])); C["resumen_elegido"] = e
        k = int(C["elegido_dos_pasos"].split("|vol")[1].split("|")[0]) / 100 / C["vol_anual_1x"]; W = w if nom == "combo" else pd.Series(dict(IBS=1.0, FOMC=0.0))
        N = (T.noc / n * T.pata.map(W)).groupby(T.fecha).sum() * k; C["nocional_sobre_cuenta"] = dict(p95=round(float(N[N > 0].quantile(.95)), 2), maximo=round(float(N.max()), 2), peor_dia=round(float(S[("combo" if nom == "combo" else "ibs") + "_min"].min() * k), 4))
    R["p"] = [R["ibs_cfd"]["p"], R["combo"]["p"]]; pasa, q = bh_fdr(R["p"], 0.10); R["q_bh"] = [round(float(x), 4) for x in q]
    R["apta_senal"] = bool(all(pasa) and R["ibs_cfd"]["media_mes"] > 0 and R["combo_doble_costo"]["media_mes"] > 0); R["apta_cuenta"] = R["cuenta"]["combo"]["apta_dos_pasos"]
    R["veredicto"] = "APTA" if R["apta_senal"] and R["apta_cuenta"] else "NO_APTA"
    (DIR / "RESULTADO.json").write_text(json.dumps(R, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({k: v for k, v in R.items() if k != "cuenta"}, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
