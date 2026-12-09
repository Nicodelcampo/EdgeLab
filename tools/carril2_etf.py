#!/usr/bin/env python3
"""CARRIL2-ETF (pre-registro docs/research/carril2_etf_20261209/PREREGISTRO.md): las reglas de Carril 2, congeladas, en 21 ETF que
nunca se usaron para ellas (8 sectores de EE. UU. + IYR + 12 de países). Sólo meses DESC y REP de A5; nada del HOLDOUT ni del terminal.

  python tools/carril2_etf.py bajar     # OHLC diario de Yahoo → data/carril2_etf/ (procedencia con sha256)
  python tools/carril2_etf.py correr    # P1 sectores, P2 países (DESC+REP), control N, desde 2009

Reusa sin cambios `confianza_sin_forward` (lector de Yahoo, `_operar` = reglas de `tools/carril2.py` + motor calibrado
`sqx_catalogo.simular`, `_canasta`, `_t`). Las operaciones con entrada o salida fuera de DESC/REP se descartan apenas salen del
motor, antes de cualquier agregado (`holdout.mascara_a5_limpia`).
"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
import confianza_sin_forward as C
from edgelab.holdout import mascara_a5_limpia, a5_bloque

OUT = ROOT / "docs/research/carril2_etf_20261209"; DATA = ROOT / "data/carril2_etf"
SECTORES = ["XLB", "XLE", "XLF", "XLI", "XLP", "XLU", "XLV", "XLY", "IYR"]
PAISES = ["EWA", "EWC", "EWG", "EWH", "EWJ", "EWP", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ"]
REGLAS_SECT = ("C2_IBS", "C2_D7", "C2_TT", "C2_TOM", "C2_VBB")
REGLAS_PAIS = ("C2_IBS", "C2_D7", "C2_TT", "C2_TOM")              # sin VBB: el VIX de EE. UU. no mide su volatilidad (K61, H1)
BPS = {"SECT": {"base": 3.0, "estres": 6.0}, "PAIS": {"base": 5.0, "estres": 10.0}}   # ESTIMADOS y declarados (K34)


def bajar() -> int:
    DATA.mkdir(parents=True, exist_ok=True); proc = {}
    for s in SECTORES + PAISES + ["^VIX"]:
        D, sha = C._yahoo(s); D.to_parquet(DATA / f"{s.lstrip('^')}.parquet")
        proc[s] = dict(desde=str(D.index[0].date()), hasta=str(D.index[-1].date()), n=len(D), sha256_respuesta=sha); print(s, proc[s], flush=True)
    (DATA / "PROCEDENCIA.json").write_text(json.dumps(dict(fuente="query1.finance.yahoo.com v8 chart (OHLC sin ajustar)", archivos=proc), indent=1))
    return 0


def _ops(grupo: str, esc: str) -> pd.DataFrame:
    C.DATA = DATA; partes = []
    for s in (SECTORES if grupo == "SECT" else PAISES):
        B = C._barras(s)
        if len(B) < 300: continue
        T = C._operar(B, REGLAS_SECT if grupo == "SECT" else REGLAS_PAIS, BPS[grupo][esc])   # VIX de EE. UU. en DATA/VIX.parquet
        if not len(T): continue
        f = B.fecha.to_numpy(); fs = f[np.minimum(T.i0.to_numpy() + T.barras.to_numpy(), len(f) - 1)]
        T = T[np.asarray(mascara_a5_limpia(T.fecha.to_numpy(), fs), bool)].copy()          # HOLDOUT/embargo/terminal: fuera, sin mirar
        T["bloque"] = [a5_bloque(x) for x in T.fecha]
        partes.append(T.assign(indice=s, serie=lambda d: d.definicion + "_" + s))
    return pd.concat(partes, ignore_index=True)


def _resumen(T: pd.DataFrame) -> dict:
    out = {}
    for b in ("DESC+REP", "DESC", "REP"):
        X = T[T.bloque.isin(b.split("+"))]; reg = C._canasta(X)
        ctl = C._canasta(X[X.definicion.str.endswith("N")].assign(definicion=lambda d: d.definicion.str[:-1]))
        dif = (reg - ctl.reindex(reg.index).fillna(0.0))
        out[b] = dict(regla=C._t(reg), control_N=C._t(ctl), regla_menos_control=C._t(dif),
                      regla_desde_2009=C._t(reg[reg.index >= pd.Period("2009-01", "M")]),
                      dif_desde_2009=C._t(dif[dif.index >= pd.Period("2009-01", "M")]),
                      ops=int((~X.definicion.str.endswith("N")).sum()), meses_calendario=int(X.fecha.floordiv(100).nunique()))
    out["por_mercado_REP"] = {m: C._t(C._canasta(T[(T.bloque == "REP") & (T.indice == m)])) for m in sorted(T.indice.unique())}
    out["por_regla_REP"] = {r: C._t(C._canasta(T[(T.bloque == "REP") & (T.definicion == r)])) for r in sorted(T.definicion.unique()) if not r.endswith("N")}
    return out


def _meses(grupo: str, bloques) -> int:
    """Meses calendario con datos de al menos un mercado del grupo en los bloques pedidos (sin retornos)."""
    f = set()
    for m in (SECTORES if grupo == "SECT" else PAISES):
        B = C._barras(m); f |= {x // 100 for x in B.fecha if a5_bloque(x) in bloques}
    return len(f)


def potencia() -> int:
    """Potencia ex ante sin mirar retornos: Sharpe anual supuesto 0,50 (H1 extranjeros) y 0,35 (contraído), prueba de una cola al 5 %."""
    from math import erf, sqrt
    C.DATA = DATA; res = {}
    for g in ("SECT", "PAIS"):
        res[g] = {}
        for nombre, bl in (("DESC+REP", ("DESC", "REP")), ("HOLDOUT", ("HOLDOUT",))):
            n = _meses(g, bl)
            res[g][nombre] = dict(meses=n, **{f"potencia_sh{sh}": round(0.5 * (1 + erf((sh / sqrt(12) * sqrt(n) - 1.645) / sqrt(2))), 3)
                                              for sh in (0.35, 0.50)})
    (OUT / "POTENCIA.json").write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1)); return 0


def correr() -> int:
    res = {}
    for g in ("SECT", "PAIS"):
        res[g] = {esc: _resumen(T) for esc in ("base", "estres") for T in [_ops(g, esc)]}
        Tb = _ops(g, "base")
        Tb.drop(columns=[c for c in Tb.columns if c not in ("fecha", "indice", "definicion", "lado", "R", "Rb", "fricR", "bloque")]) \
          .to_csv(OUT / f"OPS_{g}.csv.gz", index=False)
    p = {g: res[g]["base"]["DESC+REP"]["regla"]["p_una_cola"] for g in res}
    orden = sorted(p, key=p.get); bh = {}
    for k, g in enumerate(orden, 1): bh[g] = p[g] <= 0.10 * k / 2
    if bh[orden[0]] is False: bh = {g: False for g in p}
    for g in res:
        r = res[g]["base"]["DESC+REP"]
        res[g]["veredicto"] = ("CONFIRMA_REP" if bh[g] and r["regla_desde_2009"]["media"] > 0 and r["dif_desde_2009"]["media"] > 0
                               else "NO_CONFIRMA")
    res["bh_q010"] = bh
    (OUT / "RESULTADO.json").write_text(json.dumps(res, indent=1, default=str)); print(json.dumps(
        {g: dict(DR=res[g]["base"]["DESC+REP"], DESC=res[g]["base"]["DESC"]["regla"], REP=res[g]["base"]["REP"]["regla"], estres=res[g]["estres"]["DESC+REP"]["regla"], v=res[g]["veredicto"]) for g in ("SECT", "PAIS")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit({"bajar": bajar, "potencia": potencia, "correr": correr}[sys.argv[1]]())
