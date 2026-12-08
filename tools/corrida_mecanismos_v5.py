"""Corrida de CATALOGO_MECANISMOS_V5 (pre-registro `docs/research/catalogo_mecanismos_v5_20261208/PREREGISTRO.md`, enmienda 2).

¿Elegir as-of qué mecanismo × instrumento × contexto operar supera a sus placebos (dirección, momento con el mismo lado) y a la canasta de
pesos fijos? Sólo meses DESC de A5; REP, HOLDOUT, embargo y TERMINAL no se leen (ni para los placebos).

Dos fases:
1. `simular`: cada celda mecanismo × instrumento × contexto se simula UNA vez con el motor calibrado (`sqx_catalogo.simular`, M1 para el
   llenado y el orden dentro de la barra). Entradas anuladas fuera de DESC y en la última sesión de cada bloque DESC; salida forzada al
   cierre de la última sesión del bloque. La salida forzada usa la salida «de fin de semana» del motor (`viernes=True`) con el día de la
   semana reemplazado: vale 4 (viernes) en la última sesión de cada bloque y en toda sesión fuera de DESC, y 0 en el resto. Así el motor sale
   al cierre de esa sesión aun si la operación entró en ella (el camino de la salida por regla no puede: no evalúa la barra de entrada), sin
   tocar el motor. Ninguna operación de los mecanismos usa el día de la semana del `B` del motor: sus señales se calculan antes, con el `B` real.
2. `analizar`: series mensuales DESC por celda (R neto imputado al mes de salida, 0 sin operaciones, NaN antes de que exista el dato del
   instrumento), el selector pre-registrado en cada origen, P1/P2 (200 placebos cada uno, repitiendo la elección entera), P3 (bootstrap
   estacionario pareado), BH y descriptivos.

Aclaración de implementación del P2 (forzada por «REP, HOLDOUT y TERMINAL no se leen»): la sesión al azar j se toma entre las sesiones DESC del
mismo año e instrumento cuyo tramo [j, j+b] queda dentro del mismo bloque DESC; si ninguna del año lo permite, entre las de todo el período;
si ninguna, la operación vale −fricción. Se publica cuántas operaciones cayeron en cada caso.
"""
from __future__ import annotations

import argparse, json, subprocess, sys, time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))

CARPETA = ROOT / "docs/research/catalogo_mecanismos_v5_20261208"
PRE = CARPETA / "PREREGISTRO.md"
OPS = ROOT / "data/corridas/catalogo_mecanismos_v5/ops.parquet"         # dato local (gitignorado); el resumen va al repo
ORIGENES = tuple(range(2011, 2026))
K, TOPE_INST, TOPE_MEC, RHO_MAX, MIN_OPS = 10, 2, 2, 0.5, 30
N_PLACEBOS = 200
SEMILLA_P1, SEMILLA_P2, SEMILLA_P3, REPS_P3, BLOQUE_P3 = 0, 1000, 2026, 2000, 3
Q_BH = 0.10
# K38: año de publicación declarado en el pre-registro (mecanismos sin año declarado no entran a ese descriptivo).
PUBLICACION = {"TOM_L": 1987, "C2_TOM": 1987, "PRE_FERIADO": 1990, "D7_L": 2008, "D7_S": 2008, "C2_D7": 2008, "IBS_L": 2008, "IBS_S": 2008,
               "C2_IBS": 2008, "RSI2_L": 2008, "RSI2_S": 2008, "TSMOM21_LS": 2012, "TSMOM63_LS": 2012, "TSMOM126_LS": 2012, "TSMOM252_LS": 2012,
               "XSMOM_12_1": 2013, "OPEX_SEMANA": 2013, "PRE_FOMC_D1": 2015, "TURTLE_55_20": 2003, "TURTLE_20_10": 2003}


# ================================================================================================================ fase 1: simulación
def bloques_desc(fecha: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """(DESC por sesión, última sesión de cada bloque DESC, id de bloque: −1 fuera de DESC)."""
    from edgelab.holdout import a5_bloque
    val = np.array([a5_bloque(int(f)) == "DESC" for f in fecha])
    fin = val & ~np.r_[val[1:], False]
    ini = val & ~np.r_[False, val[:-1]]
    bid = np.where(val, np.cumsum(ini) - 1, -1)
    return val, fin, bid


def preparar_sig(sig: dict, val: np.ndarray, fin: np.ndarray) -> dict:
    """Anula entradas fuera de DESC y en la última sesión de cada bloque (la salida de regla sigue usando la serie original)."""
    s = dict(sig); cero = ~val | fin
    for k in ("lado", "lado_l", "lado_s"):
        if k in s: s[k] = np.where(cero, 0, np.nan_to_num(np.asarray(s[k], float))).astype(int)
    return s


def b_motor(B: pd.DataFrame, val: np.ndarray, fin: np.ndarray) -> pd.DataFrame:
    """`B` para el motor con la salida forzada: «viernes» = última sesión de bloque o fuera de DESC."""
    b = B.copy(); b["dow"] = np.where(fin | ~val, 4, 0); return b


def ops_celda(B, sig, val, fin, bid, m1) -> pd.DataFrame:
    from edgelab.research import sqx_catalogo as Q
    op = Q.simular(b_motor(B, val, fin), preparar_sig(sig, val, fin), viernes=True, m1=m1)
    if op.empty: return op
    op = op[val[op.i0.to_numpy()]].copy()                          # una orden pendiente que llenó fuera de DESC no es una entrada DESC
    op["i_sal"] = op.i0 + op.barras - 1
    malas = (bid[op.i_sal.to_numpy()] != bid[op.i0.to_numpy()]) | ~val[op.i_sal.to_numpy()]
    if malas.any(): raise AssertionError(f"{int(malas.sum())} operaciones cruzan el borde del bloque DESC")
    return op


def _celdas_inst(inst: str) -> pd.DataFrame:
    import mecanismos_v5 as M
    B, ctx, M1 = _G["B"][inst], _G["ctx"], _G["M1"][inst]
    tasas = _G["tasas"]; ci = M.ctx_inst(ctx, inst, B)
    f = B.fecha.to_numpy(); val, fin, bid = bloques_desc(f)
    c = B.c.to_numpy(float); fr = B.fric_rt_pct.to_numpy(float)
    S = M.senales(inst, B, ci); filas = []
    for mec, sig in sorted(S.items()):
        for cx in M.CONTEXTOS:
            if not M.contexto_aplica(cx, inst): continue
            clave = f"{inst}|{mec}|{cx}"
            if clave not in tasas: raise AssertionError(f"{clave} no está en la auditoría sin retornos")
            op = ops_celda(B, M.con_contexto(sig, M.contexto(cx, B, ci)), val, fin, bid, M1)
            if op.empty: continue
            i0, isal = op.i0.to_numpy(), op.i_sal.to_numpy()
            dist = (op.entrada - op.stop0).abs().to_numpy(float)
            if not (dist > 0).all(): raise AssertionError(f"{clave}: stop inicial nulo")
            filas.append(pd.DataFrame(dict(
                inst=inst, mec=mec, cx=cx, i0=i0, i_sal=isal, fecha_ent=f[i0], fecha_sal=f[isal], mes=f[isal] // 100,
                lado=op.lado.to_numpy(int), barras=op.barras.to_numpy(int), entrada=op.entrada.to_numpy(float), dist=dist,
                motivo=op.motivo.to_numpy(), bruto_R=op.lado.to_numpy() * (op.salida_px - op.entrada).to_numpy(float) / dist,
                fric_R=fr[i0] * op.entrada.to_numpy(float) / dist, bloque=bid[i0])))
    out = pd.concat(filas, ignore_index=True) if filas else pd.DataFrame()
    print(f"  {inst}: {len(out)} operaciones en {out[['mec', 'cx']].drop_duplicates().shape[0] if len(out) else 0} celdas", flush=True)
    return out


_G: dict = {}


def correr_celdas(insts=None, procesos: int = 4) -> pd.DataFrame:
    import multiprocessing as mp
    import mecanismos_v5 as M
    import registro_global
    registro_global.exigir_contada(PRE)                             # K51: antes de leer un solo dato
    insts = tuple(insts or M.UNIVERSO_INST)
    t0 = time.time(); B, ctx, M1 = M.cargar(str(PRE), con_m1=True); print(f"datos cargados en {time.time() - t0:.0f} s", flush=True)
    _G.update(B=B, ctx=ctx, M1=M1, tasas=json.loads((CARPETA / "AUDITORIA_V5.json").read_text())["tasas"])
    with mp.get_context("fork").Pool(procesos) as pool:
        partes = pool.map(_celdas_inst, insts, chunksize=1)
    ops = pd.concat([p for p in partes if len(p)], ignore_index=True)
    ops["neto_R"] = ops.bruto_R - ops.fric_R
    # cierres DESC por instrumento para el placebo de momento (sólo sesiones DESC: nada de REP/HOLDOUT/embargo)
    cier = {}
    for s in insts:
        f = B[s].fecha.to_numpy(); val, fin, bid = bloques_desc(f)
        cier[s] = pd.DataFrame(dict(fecha=f[val], i=np.flatnonzero(val), c=B[s].c.to_numpy(float)[val], bloque=bid[val]))
    OPS.parent.mkdir(parents=True, exist_ok=True); ops.to_parquet(OPS)
    pd.concat([d.assign(inst=s) for s, d in cier.items()], ignore_index=True).to_parquet(OPS.with_name("cierres_desc.parquet"))
    print(f"simulación: {len(ops)} operaciones, {time.time() - t0:.0f} s", flush=True)
    return ops


# ================================================================================================================ fase 2: análisis
def sharpe(x) -> float:
    x = np.asarray(x, float); sd = x.std(ddof=1)
    return float(x.mean() / sd * np.sqrt(12)) if len(x) > 1 and sd > 0 else float("nan")


def t_mensual(x) -> float:
    x = np.asarray(x, float); sd = x.std(ddof=1)
    return float(x.mean() / sd * np.sqrt(len(x))) if len(x) > 1 and sd > 0 else float("nan")


class Universo:
    """Celdas, meses DESC y la asignación operación → (celda por instrumento, mes) para rearmar las series con cualquier vector de R."""

    def __init__(self, ops: pd.DataFrame, auditoria: dict, meses: np.ndarray, primer_mes: dict, aplica_cart: dict):
        self.meses = np.asarray(meses); self.mi = {m: j for j, m in enumerate(self.meses)}
        ops = ops[ops.mes.isin(self.mi)]
        self.ops = ops.reset_index(drop=True)
        self.inst_celdas = sorted(auditoria["tasas"])                  # todas las celdas por instrumento (las carteras incluyen a las que no pasan)
        ci = {k: j for j, k in enumerate(self.inst_celdas)}
        self.op_celda = np.array([ci[f"{a}|{b}|{c}"] for a, b, c in zip(ops.inst, ops.mec, ops.cx)])
        self.op_mes = np.array([self.mi[m] for m in ops.mes])
        nI, nM = len(self.inst_celdas), len(self.meses)
        # NaN antes del primer mes DESC con dato del instrumento
        self.mask_inst = np.ones((nI, nM), bool)
        for j, k in enumerate(self.inst_celdas):
            self.mask_inst[j] = self.meses >= primer_mes[k.split("|")[0]]
        sel_inst = [k for k in self.inst_celdas if auditoria["tasas"][k]["pasa"]]
        sel_cart = sorted(k for k, v in auditoria["carteras"].items() if v["pasa"])
        # matriz de pesos celda elegible ← celda por instrumento
        filas = []; W = np.zeros((len(sel_inst) + len(sel_cart), nI))
        for r, k in enumerate(sel_inst): W[r, ci[k]] = 1.0; filas.append(k)
        for r, k in enumerate(sel_cart, start=len(sel_inst)):
            _, mec, cx = k.split("|"); miem = aplica_cart[(mec, cx)]
            for s in miem: W[r, ci[f"{s}|{mec}|{cx}"]] = 1.0 / len(miem)
            filas.append(k)
        self.celdas = filas; self.W = W
        self.idx_inst = np.array([ci[k] for k in sel_inst], int); self.Wc = W[len(sel_inst):]
        self.inst_de = np.array(["CARTERA" if k.startswith("CARTERA|") else k.split("|")[0] for k in filas])
        self.mec_de = np.array([k.split("|")[1] for k in filas]); self.cx_de = np.array([k.split("|")[2] for k in filas])
        disp = (W > 0).astype(float) @ self.mask_inst.astype(float)
        self.mask = disp > 0                                             # celda con dato en el mes
        cnt = np.zeros((nI, nM)); np.add.at(cnt, (self.op_celda, self.op_mes), 1.0)
        self.N = ((W > 0).astype(float) @ cnt)                           # operaciones por celda elegible y mes
        self.N_cum = np.cumsum(self.N, axis=1)

    def matriz(self, R: np.ndarray) -> np.ndarray:
        X = np.zeros((len(self.inst_celdas), len(self.meses))); np.add.at(X, (self.op_celda, self.op_mes), R)
        Y = np.vstack([X[self.idx_inst], self.Wc @ X])
        return np.where(self.mask, Y, np.nan)


def elegir(U: Universo, X: np.ndarray, j_origen: int, k: int = K) -> list[int]:
    """Selector pre-registrado: meses DESC antes del origen, ≥ MIN_OPS operaciones, orden por t mensual, K con topes y |ρ| ≤ RHO_MAX."""
    if j_origen <= 1: return []
    Z = X[:, :j_origen]; n = np.isfinite(Z).sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        mu = np.nanmean(Z, 1); sd = np.nanstd(Z, 1, ddof=1); t = mu / sd * np.sqrt(n)
    ok = (U.N_cum[:, j_origen - 1] >= MIN_OPS) & np.isfinite(t) & (n > 1)
    cand = np.flatnonzero(ok); orden = cand[np.argsort(-t[cand], kind="stable")]
    sel, por_i, por_m = [], {}, {}
    for j in orden:
        ii, mm = U.inst_de[j], U.mec_de[j]
        if por_i.get(ii, 0) >= TOPE_INST or por_m.get(mm, 0) >= TOPE_MEC: continue
        malo = False
        for s in sel:
            a, b = Z[j], Z[s]; f = np.isfinite(a) & np.isfinite(b)
            if f.sum() > 2 and a[f].std() > 0 and b[f].std() > 0 and abs(np.corrcoef(a[f], b[f])[0, 1]) > RHO_MAX: malo = True; break
        if malo: continue
        sel.append(int(j)); por_i[ii] = por_i.get(ii, 0) + 1; por_m[mm] = por_m.get(mm, 0) + 1
        if len(sel) >= k: break
    return sel


def proceso(U: Universo, X: np.ndarray, k: int = K) -> tuple[np.ndarray, np.ndarray, dict]:
    """Serie fuera de muestra (meses DESC de cada año de origen, suma de R de las celdas elegidas) y las elecciones."""
    anios = U.meses // 100; serie, idx, eleg = [], [], {}
    for y in ORIGENES:
        j0 = int(np.searchsorted(U.meses, y * 100 + 1)); cols = np.flatnonzero(anios == y)
        if not len(cols): continue
        s = elegir(U, X, j0, k); eleg[y] = s
        v = np.nansum(X[np.ix_(s, cols)], axis=0) if s else np.zeros(len(cols))
        serie.append(v); idx.append(cols)
    return np.concatenate(serie), np.concatenate(idx), eleg


def placebo_direccion(U: Universo, semilla: int) -> np.ndarray:
    rng = np.random.default_rng(semilla); o = U.ops
    return rng.choice((-1.0, 1.0), len(o)) * o.bruto_R.to_numpy() - o.fric_R.to_numpy()


class Momento:
    """Placebo de momento con el mismo lado: el movimiento de b barras sale de otra sesión DESC del mismo año e instrumento, con el tramo
    [j, j+b] dentro de un mismo bloque DESC (si ninguna del año lo permite, de todo el período; si ninguna, sólo la fricción)."""

    def __init__(self, U: Universo, cierres: pd.DataFrame):
        o = U.ops; self.n = len(o); self.casos = dict(mismo_anio=0, otro_anio=0, ninguno=0); self.grupos = []
        lado_all, b_all, i0_all = o.lado.to_numpy(), o.barras.to_numpy(), o.i0.to_numpy(); ya_all = o.fecha_ent.to_numpy() // 10000
        for inst, d in cierres.groupby("inst"):
            d = d.sort_values("i"); i = d.i.to_numpy(); c = d.c.to_numpy(float); bl = d.bloque.to_numpy(); anio = d.fecha.to_numpy() // 10000
            posicion = pd.Series(np.arange(len(i)), index=i)
            holgura = pd.Series(np.arange(len(i))).groupby(bl).transform("max").to_numpy() - np.arange(len(i))   # sesiones DESC hacia adelante en el bloque
            sel = np.flatnonzero((o.inst == inst).to_numpy())
            for y in np.unique(ya_all[sel]):
                ops_y = sel[ya_all[sel] == y]; b_y = b_all[ops_y]
                propio = posicion.reindex(i0_all[ops_y] - 1).to_numpy()           # el cierre previo a la propia entrada
                hecho = np.zeros(len(ops_y), bool)
                for alcance, pool in (("mismo_anio", np.flatnonzero(anio == y)), ("otro_anio", np.arange(len(i)))):
                    pend = np.flatnonzero(~hecho)
                    if not len(pend): break
                    ordn = pool[np.argsort(-holgura[pool], kind="stable")]
                    kk = np.searchsorted(-holgura[ordn], -b_y[pend], side="right")    # del pool, cuántas tienen holgura ≥ b
                    ok = kk >= 2
                    if ok.any():
                        self.grupos.append(dict(ops=ops_y[pend[ok]], b=b_y[pend[ok]], kk=kk[ok], ordn=ordn, c=c, propio=propio[pend[ok]]))
                    hecho[pend[ok]] = True; self.casos[alcance] += int(ok.sum())
                self.casos["ninguno"] += int((~hecho).sum())
        self.lado = lado_all.astype(float); self.dist = o.dist.to_numpy(float); self.fric = o.fric_R.to_numpy(float)

    def R(self, semilla: int) -> np.ndarray:
        rng = np.random.default_rng(semilla); bruto = np.zeros(self.n)
        for g in self.grupos:
            u = np.floor(rng.random(len(g["ops"])) * g["kk"]).astype(int)
            igual = g["ordn"][u] == g["propio"]                            # «otra» sesión: si sale la propia, la siguiente del pool
            u[igual] = (u[igual] + 1) % g["kk"][igual]; j = g["ordn"][u]
            bruto[g["ops"]] = g["c"][j + g["b"]] - g["c"][j]
        return self.lado * bruto / self.dist - self.fric


def indices_estacionarios(n: int, reps: int, b: float, semilla: int) -> np.ndarray:
    """Índices del bootstrap estacionario (Politis–Romano, formulación de Bernoulli con wrap circular, como
    `edgelab.stats.bootstrap_estacionario`, que devuelve sólo el resumen y no sirve para un estadístico pareado de dos series)."""
    rng = np.random.default_rng(semilla); pos = np.arange(n)
    ini = rng.integers(0, n, size=(reps, n)); nuevo = rng.random((reps, n)) < 1.0 / b; nuevo[:, 0] = True
    arr = np.maximum.accumulate(np.where(nuevo, pos[None, :], 0), axis=1)
    return (np.take_along_axis(ini, arr, axis=1) + pos[None, :] - arr) % n


def p3_bootstrap(a: np.ndarray, b: np.ndarray) -> dict:
    d = sharpe(a) - sharpe(b); I = indices_estacionarios(len(a), REPS_P3, BLOQUE_P3, SEMILLA_P3)
    A, Bb = a[I], b[I]
    sa = A.mean(1) / A.std(1, ddof=1) * np.sqrt(12); sb = Bb.mean(1) / Bb.std(1, ddof=1) * np.sqrt(12); ds = sa - sb
    p = (1 + int(((ds - d) >= d).sum())) / (REPS_P3 + 1)
    return dict(dif_sharpe=round(d, 3), ic90=[round(float(np.nanpercentile(ds, 5)), 3), round(float(np.nanpercentile(ds, 95)), 3)], p=round(p, 4))


def bh(p, q=Q_BH) -> list[bool]:
    from edgelab.audit import benjamini_hochberg
    return [bool(x) for x in benjamini_hochberg(p, q)]


def resumen_serie(x) -> dict:
    x = np.asarray(x, float)
    return dict(sharpe=round(sharpe(x), 3), r_mes=round(float(x.mean()), 3), t=round(t_mensual(x), 2), pct_pos=round(float((x > 0).mean()), 3),
                meses=int(len(x)))


def contexto_universo(auditoria: dict, ops: pd.DataFrame):
    import mecanismos_v5 as M
    from edgelab.holdout import a5_bloque
    insts = sorted({k.split("|")[0] for k in auditoria["tasas"]})
    cier = pd.read_parquet(OPS.with_name("cierres_desc.parquet"))
    meses = np.array(sorted({int(f) // 100 for f in cier.fecha if a5_bloque(int(f)) == "DESC"}))
    primer = cier.groupby("inst").fecha.min().floordiv(100).to_dict()
    aplica_cart = {}
    for k in auditoria["tasas"]:
        s, mec, cx = k.split("|"); aplica_cart.setdefault((mec, cx), []).append(s)
    return meses, primer, aplica_cart, cier


def analizar(n_placebos: int = N_PLACEBOS) -> dict:
    import mecanismos_v5 as M
    import registro_global
    registro_global.exigir_contada(PRE)
    t0 = time.time()
    aud = json.loads((CARPETA / "AUDITORIA_V5.json").read_text()); ops = pd.read_parquet(OPS)
    meses, primer, aplica_cart, cier = contexto_universo(aud, ops)
    U = Universo(ops, aud, meses, primer, aplica_cart)
    R = U.ops.neto_R.to_numpy(); X = U.matriz(R)
    serie, cols, eleg = proceso(U, X)
    real = sharpe(serie); out = dict(meses_fuera=int(len(serie)), sharpe_proceso=round(real, 3), proceso=resumen_serie(serie))
    print(f"proceso real: Sharpe {real:.3f} en {len(serie)} meses ({time.time() - t0:.0f} s)", flush=True)

    # P1 y P2: la elección entera se repite en cada placebo
    p1 = np.array([sharpe(proceso(U, U.matriz(placebo_direccion(U, SEMILLA_P1 + s)))[0]) for s in range(n_placebos)])
    print(f"P1 listo ({time.time() - t0:.0f} s)", flush=True)
    mo = Momento(U, cier)
    p2 = np.array([sharpe(proceso(U, U.matriz(mo.R(SEMILLA_P2 + s)))[0]) for s in range(n_placebos)])
    print(f"P2 listo ({time.time() - t0:.0f} s)", flush=True)
    pv1 = (1 + int((p1 >= real).sum())) / (n_placebos + 1); pv2 = (1 + int((p2 >= real).sum())) / (n_placebos + 1)

    # P3: canasta de pesos fijos (celdas SIN_FILTRO por instrumento de mecanismos con prior que pasan), 1 R por operación, sin elegir
    fija = [j for j, k in enumerate(U.celdas) if not k.startswith("CARTERA|") and U.cx_de[j] == "SIN_FILTRO" and M.POR_ID[U.mec_de[j]].prior]
    canasta = np.nansum(X[np.ix_(fija, cols)], axis=0)
    p3 = p3_bootstrap(serie, canasta)
    pv = [pv1, pv2, p3["p"]]; pasa = bh(pv)
    if all(pasa): veredicto = "COMBINACION_APORTA"
    elif pasa[0] and pasa[1]: veredicto = "MECANISMOS_SI_COMBINACION_NO"
    else: veredicto = "NO_LANZAR"
    out.update(pruebas=dict(
        P1_DIRECCION=dict(p=round(pv1, 4), placebos=dict(media=round(float(np.nanmean(p1)), 3), p95=round(float(np.nanpercentile(p1, 95)), 3)), pasa_bh=pasa[0]),
        P2_MOMENTO=dict(p=round(pv2, 4), placebos=dict(media=round(float(np.nanmean(p2)), 3), p95=round(float(np.nanpercentile(p2, 95)), 3)), pasa_bh=pasa[1],
                        casos_sesion=mo.casos),
        P3_CANASTA_FIJA=dict(**p3, pasa_bh=pasa[2], celdas_canasta=len(fija), canasta=resumen_serie(canasta))), veredicto=veredicto)
    # IC del Sharpe del proceso (bootstrap estacionario, bloque 3) y MDE declarado
    I = indices_estacionarios(len(serie), REPS_P3, BLOQUE_P3, SEMILLA_P3 + 1); S = serie[I]
    ss = S.mean(1) / S.std(1, ddof=1) * np.sqrt(12)
    out["ic90_sharpe_proceso"] = [round(float(np.percentile(ss, 5)), 3), round(float(np.percentile(ss, 95)), 3)]
    out["mde_sharpe_anual"] = dict(una_prueba=0.90, tres=0.72, nota="pre-registro, potencia 0,8 al nivel de BH (K42)")

    # ---------------------------------------------------------------------------------------------------- descriptivos
    D = {}
    D["elecciones"] = {int(y): [dict(celda=U.celdas[j], t_is=None) for j in s] for y, s in eleg.items()}
    D["sharpe_por_origen"] = {}
    anios = U.meses[cols] // 100
    for y in eleg:
        m = anios == y; D["sharpe_por_origen"][int(y)] = dict(proceso_r_sum=round(float(serie[m].sum()), 2), canasta_r_sum=round(float(canasta[m].sum()), 2),
                                                              meses=int(m.sum()))
    sel_todas = [U.celdas[j] for s in eleg.values() for j in s]
    D["episodios"] = dict(celdas_distintas=len(set(sel_todas)), mecanismos_distintos=len({c.split("|")[1] for c in sel_todas}),
                          instrumentos_distintos=len({c.split("|")[0] for c in sel_todas}),
                          por_contexto=pd.Series([c.split("|")[2] for c in sel_todas]).value_counts().to_dict(),
                          por_familia=pd.Series([M.POR_ID[c.split("|")[1]].familia for c in sel_todas]).value_counts().to_dict())
    gana, gemela_tambien = 0, 0
    for y, s in eleg.items():
        nombres = {U.celdas[j] for j in s}
        for c in nombres:
            a, mec, cx = c.split("|")
            if cx != "SIN_FILTRO":
                gana += 1; gemela_tambien += f"{a}|{mec}|SIN_FILTRO" in nombres
    D["contexto_vs_gemela"] = dict(elecciones_con_contexto=gana, gemela_sin_filtro_tambien_elegida=gemela_tambien,
                                   elecciones_sin_filtro=len(sel_todas) - gana)
    # K = 20 descriptivo
    s20, _, _ = proceso(U, X, k=20); D["K20"] = resumen_serie(s20)
    # canasta fija con todos los contextos
    fija_cx = [j for j, k in enumerate(U.celdas) if not k.startswith("CARTERA|") and M.POR_ID[U.mec_de[j]].prior]
    D["canasta_fija_todos_contextos"] = dict(celdas=len(fija_cx), **resumen_serie(np.nansum(X[np.ix_(fija_cx, cols)], axis=0)))
    # canasta sellada de Carril 2
    pes = json.loads((ROOT / "docs/research/canasta_amplia_20261127/PESOS_CARRIL2_SELLADA.json").read_text())
    Xi = np.zeros((len(U.inst_celdas), len(U.meses))); np.add.at(Xi, (U.op_celda, U.op_mes), R)
    ci = {k: j for j, k in enumerate(U.inst_celdas)}; c2 = np.zeros(len(cols)); faltan = []
    for k, w in pes.items():
        mec, inst = k.rsplit("_", 1); cel = f"{inst}|{mec}|SIN_FILTRO"
        if cel in ci: c2 += w * Xi[ci[cel], cols]
        else: faltan.append(k)
    D["carril2_sellada"] = dict(**resumen_serie(c2), patas_sin_celda=faltan)
    # cada mecanismo solo (celdas SIN_FILTRO por instrumento que pasan, igual peso)
    solo = {}
    for mec in sorted(set(U.mec_de)):
        js = [j for j, k in enumerate(U.celdas) if not k.startswith("CARTERA|") and U.mec_de[j] == mec and U.cx_de[j] == "SIN_FILTRO"]
        if js: solo[mec] = dict(celdas=len(js), familia=M.POR_ID[mec].familia, prior=M.POR_ID[mec].prior,
                                **resumen_serie(np.nansum(X[np.ix_(js, cols)], axis=0) / len(js)))
    D["mecanismo_solo"] = solo
    # fricción por familia
    fam = U.ops.mec.map(lambda m: M.POR_ID[m].familia)
    D["friccion_R_por_familia"] = U.ops.groupby(fam).fric_R.agg(["mean", "median", "size"]).round(4).to_dict("index")
    # K38: antes y después de la publicación (todas las celdas SIN_FILTRO por instrumento del mecanismo, todos los meses DESC)
    k38 = {}
    for mec, anio in PUBLICACION.items():
        js = [j for j, k in enumerate(U.celdas) if not k.startswith("CARTERA|") and U.mec_de[j] == mec and U.cx_de[j] == "SIN_FILTRO"]
        if not js: continue
        v = np.nansum(X[js], axis=0) / len(js); antes = U.meses // 100 < anio
        k38[mec] = dict(publicacion=anio, antes=resumen_serie(v[antes]) if antes.sum() > 12 else "sin meses suficientes",
                        despues=resumen_serie(v[~antes]) if (~antes).sum() > 12 else "sin meses suficientes")
    D["K38_publicacion"] = k38
    # paisaje completo (todos los meses DESC, nunca usado para elegir)
    pais = {}
    for j, k in enumerate(U.celdas):
        v = X[j][np.isfinite(X[j])]
        pais[k] = dict(sharpe=round(sharpe(v), 3) if len(v) > 2 else None, ops=int(U.N[j].sum()))
    D["paisaje_resumen"] = dict(celdas=len(pais), sharpe_mediana=round(float(np.nanmedian([v["sharpe"] for v in pais.values() if v["sharpe"] is not None])), 3),
                                frac_sharpe_pos=round(float(np.mean([v["sharpe"] > 0 for v in pais.values() if v["sharpe"] is not None])), 3))
    (CARPETA / "PAISAJE_CELDAS.json").write_text(json.dumps(pais, indent=0, ensure_ascii=False), encoding="utf-8")
    # frecuencia del proceso: operaciones de las celdas elegidas en sus años fuera de muestra
    from edgelab.research.diagnostico_grilla import frecuencia
    fo = []
    for y, s in eleg.items():
        for j in s:
            m = U.W[j] > 0; insts_c = np.flatnonzero(m)
            mask_ops = np.isin(U.op_celda, insts_c) & (U.meses[U.op_mes] // 100 == y)
            fo.append(pd.DataFrame(dict(mes=U.meses[U.op_mes[mask_ops]], R=R[mask_ops] * U.W[j, U.op_celda[mask_ops]])))
    fr = frecuencia(pd.concat(fo), meses_totales=len(serie)); D["frecuencia_proceso"] = fr
    D["frecuencia_canasta_fija"] = frecuencia(pd.DataFrame(dict(mes=U.meses[U.op_mes], R=R))[np.isin(U.op_celda, [ci[U.celdas[j]] for j in fija]) & np.isin(U.op_mes, cols)],
                                              meses_totales=len(serie))
    out["descriptivos"] = D
    out["placebos_sharpe"] = dict(P1=[round(float(x), 4) for x in p1], P2=[round(float(x), 4) for x in p2])
    out["procedencia"] = dict(commit=subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
                              arbol_limpio=subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], capture_output=True, text=True, cwd=ROOT).stdout.strip() == "",
                              operaciones=int(len(U.ops)), celdas_elegibles=len(U.celdas), meses_desc=int(len(U.meses)), segundos=round(time.time() - t0))
    (CARPETA / "RESULTADOS.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("sharpe_proceso", "pruebas", "veredicto", "ic90_sharpe_proceso")}, indent=1, default=str))
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("fase", choices=["simular", "analizar", "todo"])
    ap.add_argument("--insts", nargs="*"); ap.add_argument("--procesos", type=int, default=4); ap.add_argument("--placebos", type=int, default=N_PLACEBOS)
    a = ap.parse_args()
    if a.fase in ("simular", "todo"): correr_celdas(a.insts, a.procesos)
    if a.fase in ("analizar", "todo"): analizar(a.placebos)
