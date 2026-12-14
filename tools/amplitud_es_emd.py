"""Amplitud de mercado ES / EMD / RTY (2026-12-12): (a) quién lidera a quién en 1 y 5 minutos; (b) filtros de amplitud y rotación.

  python tools/amplitud_es_emd.py liderazgo      # descriptivo, sólo DESC (PREREGISTRO_LIDERAZGO.md)
  python tools/amplitud_es_emd.py condiciones    # tabla de filtros por sesión (cache), para el lote 3 de filtros masivos

Sincronización (efecto Epps): EMD no opera en ~55 % de los minutos. Las series se llevan a una grilla común de minutos RTH
(09:31–16:00 NY, marca de cierre) con el último precio válido; un minuto sin operación da retorno 0 y se marca. La correlación con
desfase se mide también en barras de 5 minutos y sólo con minutos donde los dos operaron, para separar liderazgo real del artefacto
de negociación no sincrónica (que por sí solo hace que el líquido «lidere»).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import filtros_masivos_correr as FMC  # noqa: E402
from edgelab.metasimu import roll_nt8 as R  # noqa: E402
from edgelab.research import catalogo_condiciones as CC  # noqa: E402

OUT = ROOT / "docs/research/filtros_masivos_20261212"


def grilla_rth(M: pd.DataFrame) -> pd.DataFrame:
    """Último precio por minuto RTH (marca de cierre 09:31..16:00) con flag de operación real en ese minuto."""
    m = M.index.hour * 60 + M.index.minute
    X = M[(m >= 9 * 60 + 31) & (m <= 16 * 60)][["c"]].copy()
    X["ses"] = CC.fecha_operativa(X.index)
    return X


def _alinear(A: pd.DataFrame, B: pd.DataFrame, minutos: int) -> pd.DataFrame:
    """Retornos log por barra de `minutos` en la grilla común, dentro de cada sesión (sin cruzar sesiones). opero_* = hubo velas."""
    out = []
    for ses in np.intersect1d(A.ses.unique(), B.ses.unique()):
        a, b = A[A.ses == ses].c, B[B.ses == ses].c
        dia = pd.Timestamp(str(ses))
        g = pd.date_range(dia + pd.Timedelta(hours=9, minutes=30 + minutos), dia + pd.Timedelta(hours=16), freq=f"{minutos}min")
        ra = a.resample(f"{minutos}min", label="right", closed="right").last()
        rb = b.resample(f"{minutos}min", label="right", closed="right").last()
        pa_, pb = ra.reindex(g), rb.reindex(g)
        D = pd.DataFrame(dict(opa=pa_.notna(), opb=pb.notna(), a=np.log(pa_.ffill()), b=np.log(pb.ffill())), index=g)
        D["ra"], D["rb"] = D.a.diff(), D.b.diff(); D["ses"] = ses
        out.append(D.iloc[1:])
    return pd.concat(out)


def liderazgo():
    desc = FMC.sesiones_desc(20180101, 20260930)          # régimen reciente, sólo DESC
    M = {s: FMC.leer_m1_desc(s, desc) for s in ("ES", "EMD")}
    G = {s: grilla_rth(M[s]) for s in M}
    res = {"sesiones_desc": int(len(desc)), "frac_minutos_rth_con_operacion": {}}
    for s in G:
        n_ses = G[s].ses.nunique(); res["frac_minutos_rth_con_operacion"][s] = round(len(G[s]) / (n_ses * 390), 3)
    for minutos, lags in ((1, range(-5, 6)), (5, range(-3, 4))):
        D = _alinear(G["ES"], G["EMD"], minutos).dropna(subset=["ra", "rb"])
        fila = {}
        for k in lags:     # k > 0: EMD en t vs ES en t+k (EMD lidera); k < 0: ES lidera
            rb_ = D.groupby("ses").rb.shift(0); ra_k = D.groupby("ses").ra.shift(-k)
            ok = ra_k.notna()
            sync = ok & D.opa & D.opb & D.groupby("ses").opa.shift(-k).fillna(False).astype(bool)
            fila[str(k)] = dict(corr=round(float(np.corrcoef(rb_[ok], ra_k[ok])[0, 1]), 4),
                                corr_sincronico=round(float(np.corrcoef(rb_[sync], ra_k[sync])[0, 1]), 4), n=int(ok.sum()))
        # regresión predictiva: ES(t+1) ~ ES(t) + EMD(t), t robusto por sesión (cluster)
        y = D.groupby("ses").ra.shift(-1); X = D[["ra", "rb"]]; ok = y.notna()
        yv, Xv = y[ok].to_numpy(), np.c_[np.ones(ok.sum()), X[ok].to_numpy()]
        beta = np.linalg.lstsq(Xv, yv, rcond=None)[0]; e = yv - Xv @ beta
        XtX = np.linalg.inv(Xv.T @ Xv); g = D.ses[ok].to_numpy(); S = np.zeros((3, 3))
        for gi in np.unique(g):
            sc = Xv[g == gi].T @ e[g == gi]; S += np.outer(sc, sc)
        se = np.sqrt(np.diag(XtX @ S @ XtX))
        por_anio = {}
        for a in sorted({s // 10000 for s in g}):
            mk = (g // 10000) == a
            if mk.sum() > 1000:
                por_anio[str(a)] = round(float(np.linalg.lstsq(Xv[mk], yv[mk], rcond=None)[0][2]), 4)
        res[f"{minutos}min"] = dict(cruzada=fila, beta_EMD_t=round(float(beta[2] / se[2]), 2), beta_EMD=float(beta[2]),
                                    beta_ES_t=round(float(beta[1] / se[1]), 2), beta_EMD_por_anio=por_anio)
        print(minutos, "min ok", flush=True)
    (OUT / "LIDERAZGO_ES_EMD.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1)[:3000])


# ---------------------------------------------------------------------------------------------------- filtros de amplitud
def _diario(M: pd.DataFrame, sym: str) -> pd.DataFrame:
    S = CC.resumen_sesiones(M, CC.saltos_por_empalme(M, sym, R))
    tr = np.maximum(S.h - S.l, np.maximum((S.h - S.c.shift()).abs(), (S.l - S.c.shift()).abs()))
    S["atrp"] = (tr / S.c_crudo).rolling(20, min_periods=15).mean()
    S["r"] = np.log(S.c).diff().where(S.contigua)
    return S


def _1030(M: pd.DataFrame) -> pd.DataFrame:
    """Por sesión: máximo, mínimo y cierre de las velas con marca 09:31..10:30 (primera hora RTH)."""
    m = M.index.hour * 60 + M.index.minute
    X = M[(m >= 9 * 60 + 31) & (m <= 10 * 60 + 30)].copy(); X["ses"] = CC.fecha_operativa(X.index)
    return X.groupby("ses").agg(h=("h", "max"), l=("l", "min"), c=("c", "last"), n=("c", "size"))


def condiciones():
    desc = FMC.sesiones_desc()
    M = {s: FMC.leer_m1_desc(s, desc) for s in ("ES", "EMD", "RTY")}
    S = {s: _diario(M[s], s) for s in M}
    F = pd.DataFrame(index=pd.Index(desc, name="fecha"))
    for otro in ("EMD", "RTY"):
        d = (S[otro].r - S["ES"].r).reindex(desc)
        blq = np.cumsum(~S["ES"].contigua.reindex(desc).fillna(False).to_numpy(bool))
        for w in (5, 10):
            suma = CC._ventana_contigua(d.to_numpy(float), blq, w, np.sum)
            prev = CC._previo(suma)
            F[f"rot_{otro.lower()}{w}_pos"] = CC._bool(prev > 0, np.isfinite(prev))
    vr = (S["EMD"].atrp / S["ES"].atrp).reindex(desc).to_numpy(float); vrp = CC._previo(vr)
    pc = FMC._pctl(vrp); F["volrel_emd_alta"] = CC._bool(pc > 80, np.isfinite(pc))
    A, B = _1030(M["ES"]).reindex(desc), _1030(M["EMD"]).reindex(desc)
    ok = (A.n >= 50) & (B.n >= 20) & (A.h > A.l) & (B.h > B.l)
    pa_, pb = (A.c - A.l) / (A.h - A.l), (B.c - B.l) / (B.h - B.l)           # posición del cierre de las 10:30 en su rango
    # v2 (2026-12-12, por cobertura y sin mirar R): con 0,9/0,5 la condición salía en 0,9 % / 0,4 % de las sesiones (correlación
    # 0,85 entre los dos). Divergencia = ES en el tercio alto (bajo) de su primera hora y EMD al menos 0,25 por debajo (encima).
    d = pa_ - pb
    F["div_1030_techo"] = CC._bool((pa_ >= 0.67) & (d >= 0.25), ok.to_numpy())
    F["div_1030_piso"] = CC._bool((pa_ <= 0.33) & (d <= -0.25), ok.to_numpy())
    FMC.CACHE.mkdir(parents=True, exist_ok=True)
    F.reset_index().to_parquet(FMC.CACHE / "amplitud.parquet")
    print(F.mean().round(3).to_dict(), F.notna().mean().round(2).to_dict())


MOMENTO = {"rot_emd5_pos": "cierre_previo", "rot_emd10_pos": "cierre_previo", "rot_rty5_pos": "cierre_previo",
           "rot_rty10_pos": "cierre_previo", "volrel_emd_alta": "cierre_previo", "div_1030_techo": "rango_inicial",
           "div_1030_piso": "rango_inicial"}

if __name__ == "__main__":
    {"liderazgo": liderazgo, "condiciones": condiciones}[sys.argv[1]]()
