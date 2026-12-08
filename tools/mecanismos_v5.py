"""Catálogo v5 de mecanismos del Mini-Builder (2026-12-08): cada bloque ES la función fuente, importada, no una traducción.

Origen: `docs/research/auditoria_bloques_builder_20261208/AUDITORIA.md` (los bloques v1–v4 tenían el nombre del mecanismo y no su regla:
IBS precisión 0,09, TOM 0 % de coincidencia, el contexto de IV muerto). Acá cada mecanismo devuelve el `sig` del motor D1 calibrado
(`edgelab.research.sqx_catalogo.simular`: lado, tipo, sl, tp, salida, tope) construido por la función que ya usa EdgeLab:

- Carril 2, lotes 1 y 2 (`tools/carril2.py::_senales`, `_senales2`): reglas selladas de la canasta PROBABLE (sin sus controles «N»).
- Plantillas D1 del MetaSimu de Antigravity (`edgelab/metasimu/generador.py::_rules_cme_d1`): la serie de posición se convierte a
  entradas (cambio de posición) y salida «la posición deja de ser ese lado»; stop de catástrofe 3 × ATR20 declarado (la plantilla no
  tiene stop y el motor mide en R). Los placebos (`*_PLAC`) quedan fuera del universo.
- Estrategias públicas de StrategyQuant (`edgelab/research/sqx_catalogo.py::ESTRATEGIAS`, las D1 sin datos externos).
- Tesoros fin de mes (`EDGES_PROBABLES.md`, TESOROS_FIN_MES_LARGO): no existe versión en futuros; se escribe acá y la fija un test.

Datos: D1 de sesión ajustado por roll (K68, `edgelab.metasimu.datos_fut.barras_futuro`). Compuertas en código (pedido de Nico 2026-12-08):
`compuerta_tasa` (bloque muerto o trivial) y `paridad` (recall/precisión de disparos contra la fuente o entre mecanismos)."""
from __future__ import annotations

import json, sys
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

TASA_MIN, TASA_MAX = 0.005, 0.80          # fracción de sesiones con entrada: < 0,5 % muerto, > 80 % trivial
PARIDAD_MIN = 0.95                       # recall y precisión de disparos para declarar dos bloques «el mismo mecanismo»
STOP_CATASTROFE_ATR = 3.0                # plantillas sin stop propio (MetaSimu): unidad de riesgo declarada
INDICES = ("ES", "NQ", "YM", "RTY", "EMD")
UNIVERSO_INST = ("ES", "NQ", "YM", "RTY", "EMD", "GC", "SI", "HG", "CL", "NG", "ZN", "ZB", "6E", "6B")


class DatoFaltante(RuntimeError):
    """Un mecanismo necesita un dato que no está: se corta la corrida, nunca se devuelve «sin señal» en silencio (auditoría, hallazgo 3)."""


@dataclass(frozen=True)
class Mecanismo:
    id: str
    fuente: str                           # ruta::función de origen
    familia: str                          # CARRIL2 | METASIMU | METASIMU_ETF | SQX_PUBLICA | EDGELAB_PROPIA
    lado: str                             # L, S o LS
    prior: bool                           # fundamento económico declarado por la fuente
    requiere: tuple = ()                  # datos externos: "vix", "vxn", "vix9d", "es_gc_mensual"
    solo: tuple = ()                      # instrumentos a los que la obliga el dato (vacío = todo el universo)


# ------------------------------------------------------------------------------------------------------------------------------ fuentes
def _carril2_l1(B, ctx):
    import carril2
    if ctx.get("vix_ok") is None: raise DatoFaltante("C2 lote 1 necesita vix_ok (VIX > SMA100)")
    return {k: v for k, v in carril2._senales(B, ctx["vix_ok"]).items() if not k.endswith("N")}


def _carril2_l2(B, ctx):
    import carril2
    if ctx.get("V") is None: raise DatoFaltante("C2 lote 2 necesita la serie CBOE (VIX/VXN/VIX9D)")
    S = carril2._senales2(B, ctx["inst"], ctx["V"], ctx["mens"])
    return {k: v for k, v in S.items() if not k.endswith("N")}


def posicion_a_sig(pos, B) -> dict:
    """Serie de posición (−1/0/+1 por barra, decidida al cierre) → sig del motor: entra cuando la posición cambia a un lado no nulo y sale al
    cierre de la barra en que deja de ser ese lado. Stop de catástrofe 3 × ATR20."""
    from edgelab.research import sqx_catalogo as Q
    p = np.nan_to_num(np.asarray(pos, float)); p = np.sign(p)
    prev = np.r_[0.0, p[:-1]]
    lado = np.where((p != prev) & (p != 0), p, 0).astype(int)
    h, l, c = (B[k].to_numpy(float) for k in "hlc")
    return dict(lado=lado, tipo="mkt", sl=STOP_CATASTROFE_ATR * Q.atr(h, l, c, 20), tp=np.nan, salida=lambda i, ld: p[i] != ld)


def _metasimu(B, ctx):
    from edgelab.metasimu import generador as G
    df = B[["o", "h", "l", "c", "fecha", "dow"]].copy()
    return {nm: posicion_a_sig(pos, B) for nm, _arq, _lado, _h, _prior, pos in G._rules_cme_d1(df) if not nm.endswith("_PLAC")}


ETF_SOLO = ("RSI5_L", "RSI5_S", "PB_SMA20_L", "DONCH20_C_L", "DONCH50_C_LS")   # reglas D1 que el MetaSimu sólo tenía en ETF


def _metasimu_etf(B, ctx):
    from edgelab.metasimu import generador as G
    df = B[["o", "h", "l", "c", "fecha", "dow"]].copy()
    return {nm: posicion_a_sig(pos, B) for nm, _arq, _lado, _h, _prior, pos in G._rules_etf_d1(df) if nm in ETF_SOLO}


SQX_D1 = ("MR_A", "MR_B", "BUY_DIPS", "PRICE_DIP", "DOUBLE7", "TURTLE_55_20", "TURTLE_20_10")


def _universo_sqx(k: str) -> tuple:
    from edgelab.research import sqx_catalogo as Q
    return tuple(i for i in Q.ESTRATEGIAS[k][2] if i in UNIVERSO_INST)


def _sqx(B, ctx):
    from edgelab.research import sqx_catalogo as Q
    c = {"fric": ctx["fric_pts"]}
    if ctx["inst"] in INDICES:
        if ctx.get("es_sobre_sma200") is None: raise DatoFaltante("PRICE_DIP en índices necesita el filtro del S&P sobre su SMA200")
        c["filtro_mercado"] = ctx["es_sobre_sma200"]
    return {k: Q.ESTRATEGIAS[k][0](B, c) for k in SQX_D1 if ctx["inst"] in _universo_sqx(k)}


def tesoros_fin_de_mes(B) -> dict:
    """TESOROS_FIN_MES_LARGO (EDGES_PROBABLES.md): compra al cierre del antepenúltimo día hábil del mes y vende al cierre del último.
    Días hábiles = sesiones del propio calendario de barras (sin mirar el futuro: el calendario de feriados se conoce de antemano)."""
    from edgelab.research import sqx_catalogo as Q
    f = B["fecha"].to_numpy(); mes = f // 100; n = len(f)
    desde_fin = np.zeros(n, int)
    for m in np.unique(mes):
        ix = np.flatnonzero(mes == m); desde_fin[ix] = np.arange(len(ix), 0, -1)
    h, l, c = (B[k].to_numpy(float) for k in "hlc")
    return dict(lado=(desde_fin == 3).astype(int), tipo="mkt", sl=STOP_CATASTROFE_ATR * Q.atr(h, l, c, 20), tp=np.nan,
                salida=lambda i, ld: desde_fin[i] == 1, tope=3)


def _propias(B, ctx):
    return {"TESOROS_FIN_MES": tesoros_fin_de_mes(B)}


FUENTES: dict[str, Callable] = {"CARRIL2_L1": _carril2_l1, "CARRIL2_L2": _carril2_l2, "METASIMU": _metasimu, "METASIMU_ETF": _metasimu_etf, "SQX_PUBLICA": _sqx,
                                "EDGELAB_PROPIA": _propias}

# ------------------------------------------------------------------------------------------------------------------------------ catálogo
CATALOGO: tuple[Mecanismo, ...] = (
    # Carril 2 (tools/carril2.py): lado según la regla; las de VIX/VXN sólo en índices con su serie
    Mecanismo("C2_IBS", "tools/carril2.py::_senales", "CARRIL2", "L", True, ("vix",), INDICES),
    Mecanismo("C2_D7", "tools/carril2.py::_senales", "CARRIL2", "L", True),
    Mecanismo("C2_TT", "tools/carril2.py::_senales", "CARRIL2", "L", True, (), INDICES),
    Mecanismo("C2_TOM", "tools/carril2.py::_senales", "CARRIL2", "L", True, (), INDICES),
    Mecanismo("C2_VBB", "tools/carril2.py::_senales2", "CARRIL2", "L", True, ("vix", "vxn"), ("ES", "NQ", "YM")),
    Mecanismo("C2_P80", "tools/carril2.py::_senales2", "CARRIL2", "L", True, ("vix", "vxn"), ("ES", "NQ", "YM")),
    Mecanismo("C2_EVRP", "tools/carril2.py::_senales2", "CARRIL2", "L", True, ("vix", "vxn", "vix9d"), ("ES", "NQ", "YM")),
    Mecanismo("C2_VZ", "tools/carril2.py::_senales2", "CARRIL2", "L", True, ("vix", "vxn", "vix9d"), ("ES", "NQ", "YM")),
    Mecanismo("C2_DBO", "tools/carril2.py::_senales2", "CARRIL2", "LS", True),
    Mecanismo("C2_ROT", "tools/carril2.py::_senales2", "CARRIL2", "L", True, ("es_gc_mensual",), ("ES", "GC")),
    # MetaSimu D1 (edgelab/metasimu/generador.py::_rules_cme_d1), prior según la fuente
    *(Mecanismo(m, "edgelab/metasimu/generador.py::_rules_cme_d1", "METASIMU", ld, pr) for m, ld, pr in (
        ("IBS_L", "L", True), ("IBS_S", "S", True), ("RSI2_L", "L", True), ("RSI2_S", "S", False), ("D7_L", "L", True),
        ("D7_S", "S", False), ("Z3_MR_L", "L", True), ("Z3_MR_S", "S", False), ("FADE_ATR_L", "L", False), ("FADE_ATR_S", "S", False),
        ("DONCH20_LS", "LS", True), ("DONCH50_LS", "LS", True), ("DONCH20_L", "L", True), ("TSMOM21_LS", "LS", True),
        ("TSMOM63_LS", "LS", True), ("TSMOM126_LS", "LS", True), ("EMA10_40_LS", "LS", True), ("EMA20_100_LS", "LS", True),
        ("KELT20_LS", "LS", True), ("NR_BO_LS", "LS", True), ("VOL_PANIC_L", "L", True), ("VOL_SPIKE_S", "S", False),
        ("LOWVOL_MOM_L", "L", True), ("HIGHVOL_MR_L", "L", True), ("TOM_L", "L", True), ("TURN_TUE_L", "L", True),
        ("TURN_TUE_S", "S", False), ("MON_EFF_L", "L", False))),
    # MetaSimu D1 que sólo existían en el universo de ETF (edgelab/metasimu/generador.py::_rules_etf_d1): transferidas a futuros
    *(Mecanismo(m, "edgelab/metasimu/generador.py::_rules_etf_d1", "METASIMU_ETF", ld, pr) for m, ld, pr in (
        ("RSI5_L", "L", True), ("RSI5_S", "S", False), ("PB_SMA20_L", "L", True), ("DONCH20_C_L", "L", True), ("DONCH50_C_LS", "LS", True))),
    # StrategyQuant públicas D1 (edgelab/research/sqx_catalogo.py::ESTRATEGIAS)
    # cada una en el universo de instrumentos que declara su fuente (ESTRATEGIAS[k][2] ∩ universo), como Carril 2
    *(Mecanismo(m, "edgelab/research/sqx_catalogo.py::ESTRATEGIAS", "SQX_PUBLICA", ld, True, (), _universo_sqx(m)) for m, ld in (
        ("MR_A", "L"), ("MR_B", "LS"), ("BUY_DIPS", "L"), ("PRICE_DIP", "L"), ("DOUBLE7", "L"), ("TURTLE_55_20", "LS"),
        ("TURTLE_20_10", "LS"))),
    Mecanismo("TESOROS_FIN_MES", "tools/mecanismos_v5.py::tesoros_fin_de_mes", "EDGELAB_PROPIA", "L", True, (), ("ZN", "ZB")),
)
POR_ID = {m.id: m for m in CATALOGO}
_FUENTE_DE = {m.id: ("CARRIL2_L1" if m.fuente.endswith("_senales") else "CARRIL2_L2" if m.fuente.endswith("_senales2") else
                     m.familia) for m in CATALOGO}

# Contextos pre-declarados (condición conocida al cierre de la barra de señal). Sólo filtran la entrada.
CONTEXTOS = ("SIN_FILTRO", "TEND_SMA200", "VIX_ALTO", "COMPRESION_ATR")


def contexto(nombre: str, B, ctx) -> tuple[np.ndarray, np.ndarray]:
    """(máscara de largos, máscara de cortos), conocidas al cierre de la barra de señal. Los contextos de tendencia son DIRECCIONALES
    (largo sólo sobre la SMA200, corto sólo debajo); los de régimen filtran los dos lados por igual."""
    from edgelab.research import sqx_catalogo as Q
    h, l, c = (B[k].to_numpy(float) for k in "hlc"); n = len(c)
    if nombre == "SIN_FILTRO":
        m = np.ones(n, bool); return m, m
    if nombre == "TEND_SMA200":
        s = Q.sma(c, 200); ok = ~np.isnan(s)
        return ok & (c > np.nan_to_num(s)), ok & (c < np.nan_to_num(s))
    if nombre == "VIX_ALTO":
        if ctx.get("vix_ok") is None: raise DatoFaltante("VIX_ALTO necesita vix_ok")
        m = np.asarray(ctx["vix_ok"], bool); return m, m
    if nombre == "COMPRESION_ATR":
        with np.errstate(invalid="ignore", divide="ignore"):
            m = np.nan_to_num(Q.atr(h, l, c, 5) / Q.atr(h, l, c, 20) < 0.8, nan=0).astype(bool)
        return m, m
    raise KeyError(nombre)


# Duplicados declarados (auditoría v5: entradas idénticas, recall = precisión = 1 en DESC en todo instrumento donde coexisten). Se conserva la
# fuente de Carril 2 (la de la canasta sellada) y el duplicado sale sólo donde la conservada aplica.
DUPLICADOS = {"DOUBLE7": "C2_D7", "TURN_TUE_L": "C2_TT"}


def aplica(m: Mecanismo, inst: str, dedup: bool = True) -> bool:
    if inst not in (m.solo or UNIVERSO_INST): return False
    if dedup and m.id in DUPLICADOS: return not aplica(POR_ID[DUPLICADOS[m.id]], inst, dedup=False)
    return True


def senales(inst: str, B, ctx, dedup: bool = True) -> dict[str, dict]:
    """{id: sig} de todos los mecanismos que aplican a `inst`. Un dato faltante corta (DatoFaltante)."""
    ctx = dict(ctx, inst=inst); out = {}
    for fuente in {_FUENTE_DE[m.id] for m in CATALOGO if aplica(m, inst, dedup)}:
        S = FUENTES[fuente](B, ctx)
        for k, v in S.items():
            if k in POR_ID and _FUENTE_DE[k] == fuente and aplica(POR_ID[k], inst, dedup): out[k] = v
    falta = [m.id for m in CATALOGO if aplica(m, inst, dedup) and m.id not in out]
    if falta: raise DatoFaltante(f"{inst}: la fuente no devolvió {falta}")
    return out


def con_contexto(sig: dict, mascaras) -> dict:
    """Filtra sólo la ENTRADA: `lado` con signo usa la máscara de su lado; `lado_l`/`lado_s` la suya. Acepta una máscara única."""
    ml, ms = mascaras if isinstance(mascaras, tuple) else (mascaras, mascaras)
    s = dict(sig)
    if "lado" in s:
        x = np.nan_to_num(np.asarray(s["lado"], float)); s["lado"] = np.where((x > 0) & ml | (x < 0) & ms, x, 0).astype(int)
    if "lado_l" in s: s["lado_l"] = np.where(ml, np.nan_to_num(np.asarray(s["lado_l"], float)), 0).astype(int)
    if "lado_s" in s: s["lado_s"] = np.where(ms, np.nan_to_num(np.asarray(s["lado_s"], float)), 0).astype(int)
    return s


def entradas(sig: dict) -> np.ndarray:
    """Barras con señal de entrada (cualquier lado), como bool."""
    x = np.zeros(len(next(np.asarray(sig[k]) for k in ("lado", "lado_l", "lado_s") if k in sig)), bool)
    for k in ("lado", "lado_l", "lado_s"):
        if k in sig: x |= np.nan_to_num(np.asarray(sig[k], float)) != 0
    return x


# ------------------------------------------------------------------------------------------------------------------------------ compuertas
def compuerta_tasa(sig: dict, validas: np.ndarray | None = None) -> tuple[bool, float]:
    """(pasa, fracción de sesiones con entrada). < TASA_MIN = muerto; > TASA_MAX = trivial."""
    e = entradas(sig)
    if validas is not None: e = e[validas]
    t = float(e.mean()) if len(e) else 0.0
    return (TASA_MIN <= t <= TASA_MAX), t


def paridad(a: np.ndarray, b: np.ndarray) -> dict:
    """Disparos de `a` contra `b` (bool por barra): recall de b, precisión de a y si son el mismo mecanismo (ambas ≥ PARIDAD_MIN)."""
    a, b = np.asarray(a, bool), np.asarray(b, bool); ab = int((a & b).sum())
    r = ab / max(int(b.sum()), 1); p = ab / max(int(a.sum()), 1)
    return dict(n_a=int(a.sum()), n_b=int(b.sum()), ambos=ab, recall=round(r, 4), precision=round(p, 4), mismo=bool(r >= PARIDAD_MIN and p >= PARIDAD_MIN))


# ------------------------------------------------------------------------------------------------------------------------------ datos
def n_efectivo(X: np.ndarray) -> float:
    """Número efectivo de columnas por participación de autovalores de la correlación: (Σλ)² / Σλ². Columnas constantes fuera."""
    X = np.asarray(X, float); X = X[:, X.std(0) > 0]
    if X.shape[1] < 2: return float(X.shape[1])
    lam = np.clip(np.linalg.eigvalsh(np.corrcoef(X, rowvar=False)), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum())


def contexto_datos(B_por_inst: dict, V: pd.DataFrame | None) -> dict:
    """Datos externos compartidos: VIX(t−1) > SMA100(t−1) por fecha, razón mensual ES/GC (lote 2) y S&P sobre su SMA200."""
    ctx = {"V": V}
    if V is not None:
        vc = V.vix_close.copy(); vc.index = pd.to_datetime(vc.index).normalize()
        ctx["vix_reg"] = (vc > vc.rolling(100).mean()).shift(1)
    if "ES" in B_por_inst and "GC" in B_por_inst:
        cm = {k: B_por_inst[k].assign(mes=lambda b: b.fecha // 100).groupby("mes").c.last() for k in ("ES", "GC")}
        mens = (cm["ES"] / cm["GC"]).dropna(); mens.attrs["sma"] = mens.rolling(20).mean(); ctx["mens"] = mens
    if "ES" in B_por_inst:
        E = B_por_inst["ES"]; ctx["es_sma200"] = pd.Series((E.c > E.c.rolling(200).mean()).to_numpy(), index=E.fecha.to_numpy())
    return ctx


def ctx_inst(ctx: dict, inst: str, B) -> dict:
    c = dict(ctx); f = B.fecha.to_numpy()
    if "vix_reg" in ctx:
        c["vix_ok"] = ctx["vix_reg"].reindex(pd.to_datetime(B.fecha.astype(str))).fillna(False).to_numpy(bool)
    if "es_sma200" in ctx:
        c["es_sobre_sma200"] = ctx["es_sma200"].reindex(f).fillna(False).to_numpy(bool)
    c["fric_pts"] = float(np.nanmedian(B["fric_rt_pct"].to_numpy(float) * B["c"].to_numpy(float))) if "fric_rt_pct" in B else 0.0
    return c


def cargar(pre_path: str, insts=UNIVERSO_INST) -> tuple[dict, dict]:
    """Barras D1 ajustadas por roll (K68) y contexto de datos. Lee sólo hasta antes del TERMINAL (lo garantiza `barras_futuro`)."""
    from edgelab.metasimu.datos_fut import barras_futuro
    B = {s: barras_futuro(s, "D1", pre_path) for s in insts}
    V = pd.read_parquet(ROOT / "data/m1nt8/cboe_volatility_daily.parquet")
    return B, contexto_datos(B, V)


# ------------------------------------------------------------------------------------------------------------------------------ auditoría
def auditar(pre_path: str, insts=UNIVERSO_INST, bloque: str = "DESC") -> dict:
    """Target-free: tasa de entrada por mecanismo × instrumento × contexto en `bloque` (catálogo deduplicado), pares de mecanismos casi
    idénticos (sobre el catálogo SIN deduplicar, para verificar DUPLICADOS) y si cada duplicado declarado es idéntico donde coexiste."""
    from edgelab.holdout import a5_bloque
    B, ctx = cargar(pre_path, insts); tasas, dup, verif, mens_e = {}, [], [], {}
    for inst in insts:
        b = B[inst]; ci = ctx_inst(ctx, inst, b)
        val = np.array([a5_bloque(int(f)) == bloque for f in b.fecha.to_numpy()])
        S = senales(inst, b, ci, dedup=False)
        for k, sig in S.items():
            if not aplica(POR_ID[k], inst): continue
            for cx in CONTEXTOS:
                if cx == "VIX_ALTO" and "vix_ok" not in ci: continue
                ok, t = compuerta_tasa(con_contexto(sig, contexto(cx, b, ci)), val)
                tasas[f"{inst}|{k}|{cx}"] = dict(tasa=round(t, 4), pasa=ok)
        ids = sorted(S)
        E = {k: entradas(S[k]) & val for k in ids}
        for i, x in enumerate(ids):
            for y in ids[i + 1:]:
                p = paridad(E[x], E[y])
                if p["recall"] >= 0.8 or p["precision"] >= 0.8: dup.append(dict(inst=inst, x=x, y=y, **p))
        for k, sig in S.items():                                   # entradas por mes DESC de cada celda que pasa (para N efectivo)
            if not aplica(POR_ID[k], inst): continue
            for cx in CONTEXTOS:
                if tasas.get(f"{inst}|{k}|{cx}", {}).get("pasa"):
                    e = entradas(con_contexto(sig, contexto(cx, b, ci))) & val
                    mens_e.setdefault("_mes", {})[inst] = b.fecha.to_numpy() // 100
                    mens_e[f"{inst}|{k}|{cx}"] = pd.Series(e.astype(float)).groupby(b.fecha.to_numpy() // 100).sum()
        for d, keep in DUPLICADOS.items():
            if d in E and keep in E: verif.append(dict(inst=inst, duplicado=d, conserva=keep, **paridad(E[d], E[keep])))
    mens_e.pop("_mes", None)
    M = pd.DataFrame(mens_e).fillna(0.0); M = M[M.sum(axis=1) > 0]
    fam = {k: k.split("|")[1] for k in M.columns}
    neff = dict(celdas=int(M.shape[1]), meses=int(M.shape[0]), n_efectivo_celdas=round(n_efectivo(M.to_numpy()), 1),
                n_efectivo_sin_filtro=round(n_efectivo(M[[k for k in M if k.endswith("SIN_FILTRO")]].to_numpy()), 1),
                n_efectivo_mecanismos=round(n_efectivo(M.T.groupby(pd.Series(fam)).sum().T.to_numpy()), 1),
                nota="correlación de entradas por mes DESC (target-free, sin retornos): proxy del número efectivo de hipótesis")
    return dict(bloque=bloque, tasas=tasas, parecidos=dup, duplicados_verificados=verif, n_efectivo=neff)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(); ap.add_argument("accion", choices=["auditar"]); ap.add_argument("--pre", required=True)
    ap.add_argument("--out", default="docs/research/catalogo_mecanismos_v5_20261208/AUDITORIA_V5.json")
    a = ap.parse_args()
    r = auditar(a.pre)
    Path(ROOT / a.out).parent.mkdir(parents=True, exist_ok=True)
    (ROOT / a.out).write_text(json.dumps(r, indent=1, ensure_ascii=False), encoding="utf-8")
    malos = {k: v for k, v in r["tasas"].items() if not v["pasa"]}
    print(f"{len(r['tasas'])} combinaciones; {len(malos)} no pasan la compuerta de tasa; {sum(d['mismo'] for d in r['parecidos'])} pares idénticos (sin deduplicar); duplicados declarados idénticos: {sum(v['mismo'] for v in r['duplicados_verificados'])}/{len(r['duplicados_verificados'])}"); print(r["n_efectivo"])
