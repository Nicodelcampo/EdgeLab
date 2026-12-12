"""Analizador genérico de tablas de eventos (2026-11-11, AUTOMATIZACION_PROCESOS_20261111 F1–F4, C1).

`explorar(mod, T)`: la búsqueda completa sobre una tabla de DESARROLLO (definición × ejecución × filtro) por fuente y período, en R
neto con la fricción de `edgelab/costos.py`, con la guarda de fricción (≤ 0,08 R), el control declarado, la estabilidad de las de
arriba y el NULO DE LA BÚSQUEDA (mejor t por azar con todas las celdas, invirtiendo el signo de cada sesión en todas a la vez).
Nada de lo que sale de acá confirma: ordena qué congelar.

`congelar(...)` escribe las hipótesis elegidas (≤ K_MAX) con su hash ANTES de generar la tabla de confirmación; `confirmar(...)` las
prueba UNA vez sobre esa tabla: R neto por sesión, p por inversión de signo, 5 sub-bloques, BH q 0,10 sobre las k, MDE y un
veredicto por regla fija (CONFIRMADA / EN_CONTRA / NO_GANA / NO_CONCLUYENTE / SIN_POTENCIA). El informe se genera del JSON, sin texto
libre en el veredicto.

Enmienda MDE-A1 (2026-12-12, aprobada por Nico, `docs/incidents/AMENDMENT_MDE-A1_2026-12-12.md`): la potencia se exige ANTES de
gastar la confirmación (`congelar` con `potencia_replica`), no como freno después de verla. `confirmar` publica el MDE80 pero ya no
lo usa como veto; `regla="cadena_2026"` relee una campaña que declaró la puerta vieja (MDE80 ≤ 0,1 R).
"""
from __future__ import annotations

import hashlib
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd

from edgelab.costos import friccion_rt_puntos
from edgelab.research import banco_eventos as BE
from edgelab.research import tablas as TB

FRICCION_MAX_R = 0.08
OPS_MES_MIN = 2.0  # referencia no excluyente por activo (~24/año)
OPS_MES_IDEAL = 15.0  # referencia ideal (~1/día hábil)
K_MAX = 10
Q_BH = 0.10
# Confirmación con forward de una sola mirada (UMBRAL_MUESTRA_20261212, adoptada 2026-12-12 en el PR 225): el horizonte se fija al
# congelar (12 o 24 meses enteros después del mes en que se congela), se mira UNA vez con la tabla ya completa y BH usa q 0,08.
# q 0,08 salió de calibrar en 8.000 mundos nulos (semilla 20261213) y verificar en 12.000 mundos nuevos (semilla 20261214).
Q_BH_FORWARD = 0.08
HORIZONTES_FORWARD = (12, 24)
UTIL_R = 0.10          # efecto útil mínimo en R neto por operación (MDE-A1)
POTENCIA_MIN = 0.5     # potencia planeada mínima de la confirmación (MDE-A1)


def fisher(ps) -> float:
    """Combinación de Fisher (cola chi² de 2k grados de libertad en forma cerrada; sin scipy)."""
    import math
    ps = [min(max(float(p), 1e-12), 1.0) for p in ps]; h = -sum(math.log(p) for p in ps)
    return float(math.exp(-h) * sum(h ** i / math.factorial(i) for i in range(len(ps))))


def friccion_filas(mod, T: pd.DataFrame) -> np.ndarray:
    """Fricción en puntos de cada fila: una consulta por fuente, no por fila (2026-11-11: era el cuello de botella).
    Si el módulo declara ACEPTA_SPREAD_ESTIMADO (K33 con pre-registro), habilita spreads estimados para fuentes como CL/6J;
    si CME 6J se evalúa sobre spot JPY/USD (ref > 1.0), escala por ref^2 como en generador_viable.py."""
    if "fuente" not in T:
        return np.full(len(T), np.nan)
    from contextlib import nullcontext
    from edgelab import costos as C

    motivo = getattr(mod, "ACEPTA_SPREAD_ESTIMADO", None)
    ctx_mgr = C.estimados_permitidos(str(motivo)) if motivo else nullcontext()
    with ctx_mgr:
        fuentes = list(pd.unique(T.fuente))
        insts = {f: TB.fuente_costo(mod, f) for f in fuentes}
        base = {f: friccion_rt_puntos(insts[f]) for f in fuentes}
    out = T.fuente.map(base).to_numpy(float)
    if "ref" in T:
        ref = T["ref"].to_numpy(float)
        es_6j_spot = T.fuente.map(lambda f: insts.get(f) in ("6J", "MJY")).to_numpy(bool) & (ref > 1.0)
        if es_6j_spot.any():
            out = np.where(es_6j_spot, out * (ref ** 2), out)
    return out


def neto(mod, T: pd.DataFrame, ej: str, fr=None):
    """R neto y fricción en R de la ejecución `ej` (nombre de ejecucion.nombre) para cada fila."""
    fr = friccion_filas(mod, T) if fr is None else fr
    k = T[f"k_{ej}"].to_numpy(float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return T[f"r_{ej}"].to_numpy(float) - fr / k, fr / k


def _ses_sum(y, ses) -> pd.Series:
    m = np.isfinite(y)
    return pd.Series(y[m]).groupby(np.asarray(ses)[m]).sum()


def _t(s: pd.Series) -> float:
    d = float((s ** 2).sum()); return float(s.sum() / np.sqrt(d)) if d > 0 else 0.0


def celdas(mod, T: pd.DataFrame):
    """Itera (definición, ejecución, filtro, máscara de filas, R neto, fricción en R)."""
    from edgelab.research.ejecucion import nombre
    defs = list(getattr(mod, "DEFINICIONES", []) or []) or [None]
    fil = {"todos": None, **TB.filtros(mod, T)}
    fr = friccion_filas(mod, T); mf = {fn: (TB.filtro(T, f) if f else np.ones(len(T), bool)) for fn, f in fil.items()}
    netos = {nombre(s): neto(mod, T, nombre(s), fr) for s in mod.EJECUCIONES}
    for dfn in defs:
        m0 = T[dfn].astype(bool).to_numpy() if dfn else np.ones(len(T), bool)
        for ej, (y, cr) in netos.items():
            for fn in fil:
                m = m0 & mf[fn]
                yield dfn, ej, fn, m, np.where(m, y, np.nan), cr


def serie(mod, T: pd.DataFrame, dfn, ej: str, fn: str = "todos") -> np.ndarray:
    """R neto de UNA celda (sin recorrer la búsqueda)."""
    f = TB.filtros(mod, T).get(fn) if fn != "todos" else None
    m = (T[dfn].astype(bool).to_numpy() if dfn else np.ones(len(T), bool)) & (TB.filtro(T, f) if f else True)
    return np.where(m, neto(mod, T, ej)[0], np.nan)


def nulo_busqueda(sumas, n_perm=300, seed=17) -> dict:
    if not sumas: return {}
    M = pd.concat(sumas, axis=1).fillna(0.0).to_numpy().T
    den = np.sqrt((M ** 2).sum(1)); den[den == 0] = np.inf; rng = np.random.default_rng(seed)
    mx = np.array([np.max((M @ rng.choice([-1.0, 1.0], M.shape[1])) / den) for _ in range(n_perm)])
    return dict(celdas=int(M.shape[0]), t_max_p50=float(np.median(mx)), t_max_p95=float(np.percentile(mx, 95)))


def explorar(mod, T: pd.DataFrame, top: int = 25, n_min: int = 30) -> dict:
    """Búsqueda completa por corte (todos, y cada fuente × período). Devuelve dict serializable."""
    mod = TB.cargar(mod); T = T.copy(); T["periodo"] = TB.periodo(mod, T.ses)
    if "fuente" not in T: T["fuente"] = "?"
    cortes = [("todos", T)] + [(f"{f}/{p}", g) for (f, p), g in T.groupby(["fuente", "periodo"])]
    out = dict(modulo=mod.__name__, eventos=int(len(T)), cortes={})
    for clave, S in cortes:
        S = S.reset_index(drop=True); filas, sumas = [], []
        meses_corte = max(len({int(x) // 100 for x in S.ses}), 1)
        n_fuentes = max(int(S["fuente"].nunique()), 1)
        for dfn, ej, fn, m, y, cr in celdas(mod, S):
            n = int(np.isfinite(y).sum())
            if n < 20: continue
            ops_mes = float(n / (meses_corte * n_fuentes))
            frec_tag = "ALTA" if ops_mes >= OPS_MES_IDEAL else ("OK" if ops_mes >= OPS_MES_MIN else "BAJA")
            s = _ses_sum(y, S.ses.to_numpy()); r = S[f"r_{ej}"].to_numpy(float)
            filas.append(dict(defn=dfn, ejec=ej, filtro=fn, n=n, ops_mes=ops_mes, frec_tag=frec_tag, sesiones=int(len(s)), r_bruto=float(np.nanmean(np.where(m, r, np.nan))),
                              r_neto=float(np.nanmean(y)), t=_t(s), fric_r=float(np.nanmedian(np.where(m, cr, np.nan)))))
            if n >= n_min: sumas.append(s)
        P = pd.DataFrame(filas)
        if not len(P): out["cortes"][clave] = dict(celdas=0); continue
        nu = nulo_busqueda(sumas)
        P["elegible"] = (P.n >= n_min) & (P.fric_r <= FRICCION_MAX_R)
        arriba = P[P.elegible].sort_values("t", ascending=False).head(top).copy()
        est = []
        for r in arriba.itertuples():
            y = serie(mod, S, r.defn, r.ejec, r.filtro)
            m = np.isfinite(y); e = BE.estabilidad(y[m], S.ses.to_numpy()[m], BE._sesiones(S[m].assign(inst=S.fuente[m], fecha=S.ses[m])), n_perm=2000)
            est.append((e.get("bloques_pos"), e.get("p_media")))
        arriba["bloques"] = [x[0] for x in est]; arriba["p"] = [x[1] for x in est]
        arriba["sobre_nulo_p95"] = arriba.t > nu.get("t_max_p95", np.inf)
        ctrl = []
        for dfn, cdef in (getattr(mod, "CONTROL", {}) or {}).items():                  # real − control con la misma ejecución
            for ej in P.ejec.unique():
                a = P[(P.defn == dfn) & (P.ejec == ej) & (P.filtro == "todos")]; b = P[(P.defn == cdef) & (P.ejec == ej) & (P.filtro == "todos")]
                if len(a) and len(b): ctrl.append(dict(defn=dfn, control=cdef, ejec=ej, real=float(a.r_neto.iloc[0]), ctrl=float(b.r_neto.iloc[0]),
                                                       diferencia=float(a.r_neto.iloc[0] - b.r_neto.iloc[0])))
        out["cortes"][clave] = dict(eventos=int(len(S)), celdas=int(len(P)), nulo_busqueda=nu, arriba=arriba.to_dict("records"),
                                    control=ctrl, todas=P.to_dict("records"))
    return out


def _bloque_confianza_v3(c: dict, res: dict) -> list[str]:
    arriba = [r for r in c.get("arriba", []) if float(r.get("fric_r", 1.0)) <= FRICCION_MAX_R][:5]
    if not arriba:
        return []
    try:
        from edgelab.metasimu import confianza_v3 as V3
        cal = V3.cargar_calibracion()
        if not cal:
            return []
    except Exception:
        return []
    m_celdas = max(int(c.get("celdas", 1)), 1)
    lin = [
        "### Calibración histórica de confianza (V3)",
        "",
        V3.resumen_linea(cal),
        "",
        "| definición | filtro | ops/mes | t obs | t adj(M) | banda | peso | veredicto cartera | OOS equiv. (Sh / Tim) |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in arriba:
        blq = float(r.get("bloques") or 0) / 5.0
        ev = V3.evaluar_candidata(
            t_is=float(r.get("t", 0.0)),
            retencion_2x=max(0.0, (float(r.get("r_neto", 0.0)) - float(r.get("fric_r", 0.0))) / max(float(r.get("r_neto", 0.0)), 1e-6))
            if float(r.get("r_neto", 0.0)) > 0 else 0.0,
            pct_anios_pos=blq,
            timeframe="H1",
            archetype="TREND_BO",
            fric_r=float(r.get("fric_r", 0.05)),
            t_reciente=float(r.get("t", 0.0)) * (0.7 if blq >= 0.6 else 0.2),
            m_pruebas=m_celdas,
            n_eff_actual=1.0,
            cal=cal,
        )
        esp = ev.get("esperado_oos") or {}
        sh_s = f"{esp.get('sh_oos_medio', float('nan')):+.2f} / {esp.get('tim_oos_medio', float('nan')):+.2f}" if esp else "—"
        frec_s = f"{r.get('ops_mes', float('nan')):.1f} ({r.get('frec_tag', '—')})"
        lin.append(
            f"| {r['defn']} | {r['filtro']} | {frec_s} | {ev['t_observado']:+.2f} | {ev['t_ajustado_m']:+.2f} | "
            f"`{ev['banda']}` | {ev['peso_sugerido']:.2f} | `{ev['veredicto_cartera']}` | {sh_s} |"
        )
    lin.append("")
    return lin


def informe_exploracion(res: dict) -> str:
    md = [f"# Exploración — {res['modulo']} (NO confirma nada)", "",
          "Generado por `edgelab/research/analizar_tabla.py`. Una celda por debajo del percentil 95 del nulo de la búsqueda no se distingue",
          f"del azar; las de fricción > {FRICCION_MAX_R} R no son elegibles. `ops/mes` es informativo (no excluyente; referencia ≥ {OPS_MES_MIN:.0f}/mes, ideal ~1/día ≥ {OPS_MES_IDEAL:.0f}/mes). Lo que se congele se prueba en datos no mirados (`congelar`).", ""]
    for clave, c in res["cortes"].items():
        nu = c.get("nulo_busqueda") or {}
        md += [f"## {clave} — {c.get('eventos', 0)} eventos, {c.get('celdas', 0)} celdas", "",
               f"Nulo de la búsqueda: mejor t por azar mediana {nu.get('t_max_p50', float('nan')):.2f}, p95 {nu.get('t_max_p95', float('nan')):.2f}.", "",
               "| definición | ejecución | filtro | n | ops/mes | R bruto | R neto | t | bloques + | p | fricción R | ¿sobre el nulo? |", "|---|---|---|---|---|---|---|---|---|---|---|---|"]
        md += [f"| {r['defn']} | {r['ejec']} | {r['filtro']} | {r['n']} | {r.get('ops_mes', float('nan')):.1f} ({r.get('frec_tag', '—')}) | {r['r_bruto']:+.3f} | {r['r_neto']:+.3f} | {r['t']:+.2f} | {r['bloques']} | "
               f"{r['p']:.3f} | {r['fric_r']:.3f} | {'sí' if r['sobre_nulo_p95'] else 'no'} |" for r in c.get("arriba", [])]
        if c.get("control"):
            mejores = sorted(c["control"], key=lambda x: -x["diferencia"])[:5]
            md += ["", "Real − control (misma ejecución, R neto): " + "; ".join(f"{x['defn']} vs {x['control']} {x['ejec']}: {x['diferencia']:+.3f}" for x in mejores)]
        md += [""]
        md += _bloque_confianza_v3(c, res)
    return "\n".join(md) + "\n"


# ----------------------------------------------------------------------------------------------- congelar y confirmar
def potencia_replica(efecto_desarrollo: float, sd_op: float, ops: float, k: int = 1, q: float | None = None) -> dict:
    """Potencia planeada de la confirmación (MDE-A1): efecto supuesto = mitad del efecto de desarrollo, mínimo UTIL_R (descuenta la
    maldición del ganador); α unilateral = q/k (el umbral más exigente de BH con k hipótesis). Sólo usa lo declarado: no mira datos."""
    from statistics import NormalDist   # sin scipy (fuera del lock): Φ y Φ⁻¹ difieren de scipy en ≤ 1e-15
    norm = NormalDist()
    q = Q_BH if q is None else q
    d = max(UTIL_R, abs(float(efecto_desarrollo)) / 2.0); alfa = q / max(int(k), 1)
    se = float(sd_op) / np.sqrt(max(float(ops), 1.0))
    beta = float(norm.cdf(d / se - norm.inv_cdf(1 - alfa)))
    return dict(efecto_supuesto=d, alfa=alfa, ops=float(ops), sd_op=float(sd_op), potencia=beta,
                plan="CONFIRMABLE" if beta >= POTENCIA_MIN else "SOLO_VALOR_ESPERADO")


def congelar(mod, hipotesis: list, familia: str, carpeta: Path, ventana_confirmacion: dict, registro=None,
             horizonte_forward_meses=None) -> Path:
    """Escribe CONGELADAS_<ts>.json con las hipótesis (defn, ejec, filtro; signo siempre > 0 en R neto), su hash, la ventana de
    confirmación declarada y registra k pruebas en el contador global. Falla si k > K_MAX o una hipótesis no existe en el módulo.

    MDE-A1: si la hipótesis declara `efecto_desarrollo`, `sd_op` y `ops_confirmacion` (operaciones esperadas en la ventana), se
    calcula su potencia planeada y se CLASIFICA, nunca se frena: CONFIRMABLE si llega a POTENCIA_MIN, SOLO_VALOR_ESPERADO si no
    (la réplica no podrá confirmarla y su ruta es la cartera de ventajas débiles; Nico, 2026-12-12: «La mayoría no tendrá
    potencia y eso lo sabemos. Se puede ser rentable igual.»). Sin esos campos queda `plan_replica = SIN_DECLARAR`.

    Con `horizonte_forward_meses` (12 o 24) el horizonte queda dentro del hash: la confirmación junta la ventana declarada con esos
    meses de forward, se hace una sola vez cuando están completos y usa BH q Q_BH_FORWARD (también en la potencia planeada). Sin él,
    todo sigue como antes (q Q_BH)."""
    from edgelab.research.ejecucion import nombre
    mod = TB.cargar(mod); ejs = {nombre(s) for s in mod.EJECUCIONES}; defs = set(getattr(mod, "DEFINICIONES", []) or []) | {None}
    fil = {"todos"} | set(TB.filtros(mod))
    if not 0 < len(hipotesis) <= K_MAX: raise ValueError(f"entre 1 y {K_MAX} hipótesis")
    for h in hipotesis:
        if h.get("ejec") not in ejs or h.get("defn") not in defs or h.get("filtro", "todos") not in fil: raise ValueError(f"hipótesis inválida: {h}")
    hipotesis = [dict(h) for h in hipotesis]
    for h in hipotesis:
        if all(h.get(c) is not None for c in ("efecto_desarrollo", "sd_op", "ops_confirmacion")):
            pr = potencia_replica(h["efecto_desarrollo"], h["sd_op"], h["ops_confirmacion"], k=len(hipotesis),
                                  q=Q_BH_FORWARD if horizonte_forward_meses is not None else None)
            h["potencia_replica"] = pr; h["plan_replica"] = pr["plan"]
        else:
            h["plan_replica"] = "SIN_DECLARAR"
    cuerpo = dict(modulo=mod.__name__, familia=familia, hipotesis=hipotesis, ventana_confirmacion=ventana_confirmacion,
                  ts=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    if horizonte_forward_meses is not None:
        if horizonte_forward_meses not in HORIZONTES_FORWARD: raise ValueError(f"horizonte de forward: uno de {HORIZONTES_FORWARD} meses")
        mes0 = int(cuerpo["ts"][:7].replace("-", ""))
        cuerpo["forward"] = dict(horizonte_meses=int(horizonte_forward_meses), q_bh=Q_BH_FORWARD, mirada="una",
                                 desde_mes=_sumar_meses(mes0, 1), hasta_mes=_sumar_meses(mes0, int(horizonte_forward_meses)))
    h = hashlib.sha256(json.dumps(cuerpo, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
    p = Path(carpeta) / f"CONGELADAS_{cuerpo['ts'][:10].replace('-', '')}_{h[:8]}.json"
    p.parent.mkdir(parents=True, exist_ok=True); p.write_text(json.dumps(dict(cuerpo, sha256=h), indent=1, ensure_ascii=False), encoding="utf-8")
    if registro is not None: registro.ensure(f"{familia.lower()}/confirmacion_{h[:8]}", familia, len(hipotesis), f"congeladas en {p.name}")
    return p


def _sumar_meses(aaaamm: int, k: int) -> int:
    a, m = divmod(int(aaaamm), 100); i = a * 12 + (m - 1) + int(k)
    return (i // 12) * 100 + i % 12 + 1


def tabla_forward(C: dict, T: pd.DataFrame) -> pd.DataFrame:
    """Recorta la tabla de una confirmación con forward: las filas hasta el día en que se congeló (la ventana declarada) más los
    meses enteros del horizonte. Falla si los datos todavía no llegan al último mes del horizonte: no se mira antes."""
    fw = C["forward"]; H = int(fw["horizonte_meses"])
    if H not in HORIZONTES_FORWARD: raise ValueError(f"horizonte de forward inválido: {H}")
    dia0 = int(C["ts"][:10].replace("-", "")); m0, m1 = int(fw["desde_mes"]), int(fw["hasta_mes"])
    if m1 != _sumar_meses(m0, H - 1) or m0 != _sumar_meses(dia0 // 100, 1): raise ValueError("forward incoherente con la fecha de congelado")
    ses = T.ses.astype(int).to_numpy(); mes = ses // 100
    if not len(ses) or mes.max() < m1:
        raise ValueError(f"mirada anticipada: el forward cierra en {m1} y los datos llegan a {int(mes.max()) if len(ses) else '—'}")
    return T[(ses <= dia0) | ((mes >= m0) & (mes <= m1))].reset_index(drop=True)


def verificar_congeladas(p: Path) -> dict:
    d = json.loads(Path(p).read_text(encoding="utf-8")); h = d.pop("sha256")
    if hashlib.sha256(json.dumps(d, sort_keys=True, ensure_ascii=False).encode()).hexdigest() != h: raise ValueError(f"{p}: el contenido no coincide con su hash")
    return dict(d, sha256=h)


VIGENCIA_MDE_A1 = "2026-12-12"


def regla_de(C: dict) -> str:
    """Regla con que se lee una confirmación: la vigente cuando se congeló (las campañas ya congeladas no se releen con otra)."""
    return "MDE-A1" if str(C.get("ts", ""))[:10] >= VIGENCIA_MDE_A1 else "cadena_2026"


def confirmar(mod, T: pd.DataFrame, congeladas: Path, alfa_mde: float = 0.10, regla: str | None = None, con_forward=None) -> dict:
    """Prueba UNA vez las hipótesis congeladas sobre la tabla de confirmación. Veredicto por regla.

    regla="MDE-A1" (vigente desde 2026-12-12): CONFIRMADA = nominada por BH (q 0,10; q 0,08 si se congeló con forward), ≥ 4/5
    sub-bloques positivos y R neto > 0; SIN_POTENCIA = menos de 30 sesiones (no hay muestra para leer nada); si el extremo alto del
    IC 90 % (R neto + 1,645·EE) queda bajo UTIL_R: EN_CONTRA si R neto ≤ 0, NO_GANA si es positivo pero inútil; NO_CONCLUYENTE = el
    resto. El MDE80 se publica y no veta.

    regla="cadena_2026" (la anterior, para campañas que la declararon): EN_CONTRA = R neto ≤ 0 con potencia (MDE80 ≤ |efecto de
    desarrollo| si se declaró, si no ≤ 0,1 R); SIN_POTENCIA = n < 30 sesiones o MDE80 > 0,1 R; NO_CONCLUYENTE = el resto.

    Sin `regla`, se usa la vigente cuando se congelaron las hipótesis (`regla_de`). `con_forward` None: se usa el forward si las
    congeladas lo declaran (la apertura del holdout pasa False); con forward la tabla se recorta a la ventana declarada más el
    horizonte (`tabla_forward`) y BH usa q Q_BH_FORWARD."""
    if regla is not None and regla not in ("MDE-A1", "cadena_2026"): raise ValueError(f"regla desconocida: {regla}")
    mod = TB.cargar(mod); C = verificar_congeladas(congeladas); filas = []
    regla = regla or regla_de(C)
    fw = C.get("forward") if (con_forward is None or con_forward) else None
    if con_forward and not fw: raise ValueError("las congeladas no declaran forward")
    q = Q_BH_FORWARD if fw else Q_BH
    if fw: T = tabla_forward(C, T)
    for h in C["hipotesis"]:
        y = serie(mod, T, h.get("defn"), h["ejec"], h.get("filtro", "todos"))
        m = np.isfinite(y); S = T[m]; s = _ses_sum(y, T.ses.to_numpy())
        if m.sum() < 10:
            filas.append(dict(h, n=int(m.sum()), p=1.0, veredicto="SIN_POTENCIA")); continue
        e = BE.estabilidad(y[m], S.ses.to_numpy(), BE._sesiones(S.assign(inst=S.get("fuente", "?"), fecha=S.ses)), n_perm=4000)
        se = float(s.std(ddof=1) * np.sqrt(len(s)) / max(m.sum(), 1)) if len(s) > 1 else np.inf    # error de la media por sesión
        filas.append(dict(h, n=int(m.sum()), sesiones=int(len(s)), r_neto=float(y[m].mean()), p=float(e.get("p_media") or 1.0),
                          bloques=e.get("bloques_pos"), mde80=float(2.49 * se), ee=se, ic90_alto=float(y[m].mean() + 1.645 * se)))
    nom = BE.bh([f["p"] for f in filas], q)
    for f, nb in zip(filas, nom):
        f["nominada_bh"] = bool(nb)
        if "veredicto" in f: continue
        if regla == "cadena_2026":
            umbral = abs(f.get("efecto_desarrollo") or 0.1)
            if f["sesiones"] < 30 or f["mde80"] > umbral: f["veredicto"] = "SIN_POTENCIA" if f["r_neto"] > 0 or not np.isfinite(f["mde80"]) else "EN_CONTRA_SIN_POTENCIA"
            elif nb and (f["bloques"] or 0) >= 4 and f["r_neto"] > 0: f["veredicto"] = "CONFIRMADA"
            elif f["r_neto"] <= 0: f["veredicto"] = "EN_CONTRA"
            else: f["veredicto"] = "NO_CONCLUYENTE"
            continue
        if f["sesiones"] < 30 or not np.isfinite(f["ee"]): f["veredicto"] = "SIN_POTENCIA"
        elif nb and (f["bloques"] or 0) >= 4 and f["r_neto"] > 0: f["veredicto"] = "CONFIRMADA"
        elif f["ic90_alto"] < UTIL_R: f["veredicto"] = "EN_CONTRA" if f["r_neto"] <= 0 else "NO_GANA"
        else: f["veredicto"] = "NO_CONCLUYENTE"
    out = dict(congeladas=str(congeladas), sha256=C["sha256"], hipotesis=filas, q_bh=q, regla=regla)
    if fw: out["forward"] = dict(fw, filas_tabla=int(len(T)))
    return out


def informe_confirmacion(res: dict) -> str:
    md = [f"# Confirmación — {Path(res['congeladas']).name}", "", f"Hash de las congeladas: `{res['sha256']}`. BH q {res['q_bh']}. "
          f"Veredicto por regla fija (`analizar_tabla.confirmar`, regla {res.get('regla', 'cadena_2026')}).", "",
          *([f"Forward de una sola mirada: {res['forward']['horizonte_meses']} meses ({res['forward']['desde_mes']}–{res['forward']['hasta_mes']}), "
             "fijado al congelar (UMBRAL_MUESTRA_20261212).", ""] if res.get("forward") else []),
          "| definición | ejecución | filtro | n | sesiones | R neto | p | bloques + | MDE80 | BH | veredicto |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for f in res["hipotesis"]:
        md.append(f"| {f.get('defn')} | {f['ejec']} | {f.get('filtro', 'todos')} | {f['n']} | {f.get('sesiones', '—')} | {f.get('r_neto', float('nan')):+.3f} | "
                  f"{f['p']:.3f} | {f.get('bloques', '—')} | {f.get('mde80', float('nan')):.3f} | {'sí' if f.get('nominada_bh') else 'no'} | **{f['veredicto']}** |")
    return "\n".join(md) + "\n"
