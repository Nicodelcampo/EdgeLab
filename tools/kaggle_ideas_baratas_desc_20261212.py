#!/usr/bin/env python3
"""Lote 6 de la ronda 2 del generador (2026-12-12): lectura DESC de las celdas de las tandas T1 y T2 de «ideas baratas» que corren sobre
futuros NT8 M1, en un notebook privado de Kaggle sobre `nicolasbuttaro/edgelab-nt8-m1-futuros`.

Las reglas, la puerta de costo y la familia están congeladas y contadas en el registro global por el hilo de relectura (PR 224):
`docs/research/ideas_baratas_20261212/PREREGISTRO.md` (IDEAS_BARATAS_T1, 40) y `PREREGISTRO_T2.md` (IDEAS_BARATAS_T2, 72). Este
script NO agrega pruebas: mide 32 de esas celdas, sólo en meses DESC de A5 (nunca REP, ni nada desde la sesión del 2026-10-01). Lo
que queda fuera y por qué está en `EXCLUIDAS` y en `docs/research/ideas_baratas_20261212/LOTE6_DESC.md`.

Lector: el del catálogo de condiciones (PR 216) — tramos DESC filtrados en pyarrow antes de pandas, `assert` por sesión, empalmes con
el criterio de `roll_nt8` y ajuste por suma a nivel sesión; las condiciones son `catalogo_condiciones.condiciones_mercado` sin cambios.
Salida por operación: (celda, día, x neto en R, fricción en R) = `cartera_debil_uso.Medida`. Preguntas 1 y 2 como en el pre-registro.

  python tools/kaggle_ideas_baratas_desc_20261212.py > /tmp/lote6.py
"""
from __future__ import annotations

import importlib.util
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# K68: excluye — toda ventana de tenencia con un empalme de contrato (criterio de roll_nt8) en cualquiera de sus sesiones no se opera
DOCS = ROOT / "docs" / "research" / "ideas_baratas_20261212"
PALABRAS_VEDADAS = re.compile(r"hold\s*out|termina[l]|sellad", re.I)
SEMILLA = 20261212

# Celdas elegibles de T1/T2 que NO mide este lote, con el motivo (se declaran, no se esconden).
EXCLUIDAS = {
    "PRE_FERIADO__ES_RTY": "su DESC ya se miró (desc_ya_mirado): el pre-registro la lee sólo en REP, que este lote no toca",
    "RUPTURA_SEMANAL__CANASTA9": "Donchian 55/20 semanal: las posiciones duran más que los tramos DESC y necesitarían precios fuera de DESC",
    "VIX_ALTO__ES": "necesita el VIX diario; el dataset de futuros no lo trae y no se suma otra fuente a este lote",
    "VIX_ALTO__RTY": "necesita el VIX diario; el dataset de futuros no lo trae y no se suma otra fuente a este lote",
}
# Reglas sobre condiciones del catálogo v1: columna de entrada (apertura CME 'o' o 09:30 NY 'p930').
VENTANA = {"ESTIRADO_REV": "o", "RACHA_REV": "o", "EXTREMO10_TEND": "o", "SHOCK_REV": "o", "CIERRE_EXTREMO_CONT": "o",
           "GAP_CONT": "p930", "FUERA_RANGO_CONT": "p930"}
ESPECIALES = ("TEMPORADA_RESULTADOS", "ROLO_INDICES", "IBS")
# Meses de rolo del GSCI/BCOM (mes en que el índice pasa al contrato siguiente). Implementación declarada de «sólo los meses de rolo».
MESES_ROLO = {"CL": list(range(1, 13)), "NG": list(range(1, 13)), "GC": [1, 3, 5, 7, 11], "SI": [2, 4, 6, 8, 11], "HG": [2, 4, 6, 8, 11]}
IBS_TOPE = 10      # tenencia máxima de IBS en sesiones (la regla de NQ no la fija; se declara antes de medir)


def _modulo_tool(nombre: str):
    spec = importlib.util.spec_from_file_location(f"_{nombre}", Path(__file__).resolve().parent / f"{nombre}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


def celdas() -> list[dict]:
    """Celdas elegibles (puerta de costo) de T1 y T2 con datos NT8, menos `EXCLUIDAS`: [{id, tanda, regla, mercado, k}]."""
    out = []
    for tanda, archivo in (("T1", "IDEAS_T1.json"), ("T2", "IDEAS_T2.json")):
        for i in json.loads((DOCS / archivo).read_text(encoding="utf-8"))["ideas"]:
            if i["calc"].get("decision") == "COSTO_ALTO" or "NT8" not in i.get("datos", "") or i["id"] in EXCLUIDAS:
                continue
            nombre, mercado = i["id"].split("__")
            m = re.fullmatch(r"(.+)_K(\d+)", nombre)
            regla, k = (m.group(1), int(m.group(2))) if m else (nombre, 5)
            if regla not in VENTANA and regla not in ESPECIALES:
                raise ValueError(f"regla sin implementar en el lote 6: {i['id']}")
            out.append(dict(id=i["id"], tanda=tanda, regla=regla, mercado=mercado, k=k))
    return out


def friccion(mercados) -> dict:
    from edgelab import costos
    from edgelab.generador_prior import ideas_baratas_t1
    with costos.estimados_permitidos(ideas_baratas_t1.MOTIVO_K33), costos.costos_al(ideas_baratas_t1.REGISTRO):
        return {s: {"base": round(costos.friccion_rt_puntos(s), 8), "adverso": round(costos.friccion_rt_puntos(s, "adverso"), 8)}
                for s in sorted(set(mercados))}


def sin_scipy(texto: str) -> str:
    """El cuerpo con Φ⁻¹ de la biblioteca estándar (statistics.NormalDist) en vez de scipy, que no está en el lock
    (test_dependencias_lock). Para los kernels de los lotes 8 y 9; `armar` de los lotes 6 y 7 no cambia (corrieron así).
    NormalDist().inv_cdf(0,95) y (0,8) difieren de scipy.stats.norm.ppf en ≤ 1e-15: `mde80_mes` cambia, como mucho, en el
    último decimal."""
    viejo = ("from scipy import stats\n", "(stats.norm.ppf(0.95) + stats.norm.ppf(0.8))")
    nuevo = ("from statistics import NormalDist\n", "(NormalDist().inv_cdf(0.95) + NormalDist().inv_cdf(0.8))")
    for a, b in zip(viejo, nuevo):
        if texto.count(a) != 1:
            raise ValueError(f"el cuerpo del lote 6 cambió: no encuentro {a!r}")
        texto = texto.replace(a, b)
    return texto

CUERPO = r'''
from math import sqrt
from scipy import stats
SEMILLA = __SEMILLA__
CELDAS = __CELDAS__
FRIC = __FRIC__
VENTANA = __VENTANA__
MESES_ROLO = __MESES_ROLO__
IBS_TOPE = __IBS_TOPE__
MERCADOS = sorted(set(c['mercado'] for c in CELDAS))

__AYUDAS__

def atr_previo(S):
    """ATR20 conocido al abrir cada sesión (misma construcción que condiciones_mercado)."""
    h, l, c = (S[k].to_numpy(float) for k in ('h', 'l', 'c'))
    cp = CC._previo(c); ok = S['contigua'].to_numpy(bool) & np.isfinite(cp)
    tr = np.where(ok, np.maximum(h, cp) - np.minimum(l, cp), h - l)
    return CC._previo(pd.Series(tr).rolling(CC.VENTANA_ATR, min_periods=15).mean().to_numpy())

def con_ibs(M, S):
    """Precio de las 15:55 y máximo/mínimo de 09:31 a 15:55 NY por sesión, con el mismo ajuste de empalme que S."""
    idx = pd.DatetimeIndex(M.index); f = CC.fecha_operativa(idx); mi = idx.hour * 60 + idx.minute
    D = pd.DataFrame(dict(f=f, h=M['h'].to_numpy(float), l=M['l'].to_numpy(float), c=M['c'].to_numpy(float), m=np.asarray(mi)))
    D = D[(D['m'] > 9 * 60 + 30) & (D['m'] <= 15 * 60 + 55)]
    g = D.groupby('f')
    T = pd.DataFrame(dict(p1555=g['c'].last(), rh=g['h'].max(), rl=g['l'].min())).reindex(S.index)
    off = (S['c'] - S['c_crudo']).to_numpy(float)
    for k in T.columns: T[k] = T[k].to_numpy(float) + off
    return T

def direcciones(regla, S, X):
    """Lado (+1/-1/0) de cada sesión d para las reglas sobre el catálogo v1, conocido al momento de entrar."""
    o, h, l, c = (S[k].to_numpy(float) for k in ('o', 'h', 'l', 'c'))
    act = lambda col: X[col].to_numpy(float) == 1.0
    if regla == 'ESTIRADO_REV':
        sma = CC._ventana_contigua(c, CC._bloques(S), CC.VENTANA_NIVEL, np.mean)
        lado = -np.sign(CC._previo(c - sma)); a = act('lejos_media')
    elif regla == 'EXTREMO10_TEND':
        lado = np.where(act('max_10'), 1.0, np.where(act('min_10'), -1.0, 0.0)); a = lado != 0
    elif regla == 'RACHA_REV':
        dif = np.r_[np.nan, np.diff(c)]; dif[~S['contigua'].to_numpy(bool)] = np.nan
        lado = -np.sign(CC._previo(dif)); a = act('racha_3')
    elif regla == 'SHOCK_REV':
        lado = -np.sign(CC._previo(c - o)); a = act('expansion_rango')
    elif regla == 'CIERRE_EXTREMO_CONT':
        pos = np.where(h - l > 0, (c - l) / np.where(h - l > 0, h - l, 1.0), np.nan); pp = CC._previo(pos)
        lado = np.where(pp >= 0.9, 1.0, np.where(pp <= 0.1, -1.0, 0.0)); a = act('cierre_extremo')
    elif regla == 'GAP_CONT':
        lado = np.sign(S['p930'].to_numpy(float) - CC._previo(S['c16'].to_numpy(float))); a = act('gap_grande')
    elif regla == 'FUERA_RANGO_CONT':
        p = S['p930'].to_numpy(float)
        lado = np.where(p > CC._previo(h), 1.0, np.where(p < CC._previo(l), -1.0, 0.0)); a = act('abre_fuera_rango')
    else:
        raise ValueError(regla)
    lado = np.where(a & np.isfinite(lado), lado, 0.0)
    return lado

_GEOM = {}
def geometria(S):
    """Bloques contiguos y empalmes de S, calculados una vez por mercado."""
    _GEOM.clear(); _GEOM[id(S)] = (CC._bloques(S), S['empalme'].to_numpy(bool))

def ventana_ok(S, ent, sal, d, e, atr):
    """d..e dentro de un mismo bloque contiguo, sin empalme en ninguna sesión y con precios y ATR definidos."""
    if e >= len(S) or d < 0: return False
    b, emp = _GEOM[id(S)]
    if b[e] != b[d] or emp[d:e + 1].any(): return False
    return bool(np.isfinite(ent[d]) and np.isfinite(sal[e]) and np.isfinite(atr[d]) and atr[d] > 0)

def oper(s, dia, lado, x_bruto, atr):
    fb, fa = FRIC[s]['base'] / atr, FRIC[s]['adverso'] / atr
    return dict(dia=int(dia), lado=int(lado), bruto=float(x_bruto), x=float(x_bruto - fb), xa=float(x_bruto - fa), fric=float(fb))

def reglas_ventana(s, S, X, atr, regla, k):
    ent = S[VENTANA[regla]].to_numpy(float); sal = S['c16'].to_numpy(float)
    lado = direcciones(regla, S, X); out, libre = [], 0
    for d in range(len(S)):
        if d < libre or lado[d] == 0: continue
        e = d + k - 1
        if not ventana_ok(S, ent, sal, d, e, atr): continue
        out.append(oper(s, S.index[d], lado[d], lado[d] * (sal[e] - ent[d]) / atr[d], atr[d])); libre = d + k
    validos = [d for d in range(len(S)) if ventana_ok(S, ent, sal, d, d + k - 1, atr)]
    pasivo = np.array([(sal[d + k - 1] - ent[d]) / atr[d] for d in validos])
    return out, dict(validos=validos, pasivo=pasivo, ent=ent, sal=sal, k=k)

def _semana(f):
    d = dt.date(f // 10000, f // 100 % 100, f % 100); return d - dt.timedelta(days=d.weekday())

def _dias_desde_trimestre(lunes):
    qm = (lunes.month - 1) // 3 * 3
    fin = dt.date(lunes.year - 1, 12, 31) if qm == 0 else dt.date(lunes.year, qm + 1, 1) - dt.timedelta(days=1)
    return (lunes - fin).days

def temporada(s, S, atr):
    """Semanas lunes (apertura CME) a viernes (16:00 NY) compradas si el lunes cae 10 a 45 días después del cierre de trimestre."""
    o = S['o'].to_numpy(float); sal = S['c16'].to_numpy(float); fe = S.index.to_numpy()
    grupos = {}
    for i, f in enumerate(fe): grupos.setdefault(_semana(int(f)), []).append(i)
    trat, ctrl = [], []
    for lunes, ii in sorted(grupos.items()):
        a, b = ii[0], ii[-1]
        da, db = dt.date(fe[a] // 10000, fe[a] // 100 % 100, fe[a] % 100), dt.date(fe[b] // 10000, fe[b] // 100 % 100, fe[b] % 100)
        if da.weekday() > 1 or db.weekday() < 3 or not ventana_ok(S, o, sal, a, b, atr): continue
        r = oper(s, fe[a], 1, (sal[b] - o[a]) / atr[a], atr[a])
        (trat if 10 <= _dias_desde_trimestre(lunes) <= 45 else ctrl).append(r)
    return trat, ctrl

def rolo(s, S, atr):
    """Venta de la apertura CME del día hábil 5 al cierre 16:00 NY del día hábil 9, en los meses de rolo del mercado."""
    o = S['o'].to_numpy(float); sal = S['c16'].to_numpy(float); fe = S.index.to_numpy(); pos = {int(f): i for i, f in enumerate(fe)}
    trat, usadas = [], set()
    for ym in sorted(set(int(f) // 100 for f in fe)):
        y, m = ym // 100, ym % 100
        if m not in MESES_ROLO[s]: continue
        hab = CC._habiles_del_mes(y, m)
        if len(hab) < 9: continue
        a, b = pos.get(int(hab[4].strftime('%Y%m%d'))), pos.get(int(hab[8].strftime('%Y%m%d')))
        if a is None or b is None or not ventana_ok(S, o, sal, a, b, atr): continue
        trat.append(oper(s, fe[a], -1, -(sal[b] - o[a]) / atr[a], atr[a])); usadas.update(range(a, b + 1))
    ctrl = [oper(s, fe[d], -1, -(sal[d + 4] - o[d]) / atr[d], atr[d]) for d in range(len(S))
            if ventana_ok(S, o, sal, d, d + 4, atr) and not (set(range(d, d + 5)) & usadas)]
    return trat, ctrl

def ibs(s, S, T, atr):
    """Compra 15:55 NY si IBS < 0,10; vende 15:55 del primer día con IBS > 0,5 (tope IBS_TOPE sesiones)."""
    p = T['p1555'].to_numpy(float); rg = (T['rh'] - T['rl']).to_numpy(float)
    v = np.where(rg > 0, (p - T['rl'].to_numpy(float)) / np.where(rg > 0, rg, 1.0), np.nan)
    out, d, fe = [], 0, S.index.to_numpy()
    while d < len(S):
        if not (np.isfinite(v[d]) and v[d] < 0.10): d += 1; continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(S) - 1) + 1) if np.isfinite(v[j]) and v[j] > 0.5), d + IBS_TOPE)
        if ventana_ok(S, p, p, d, e, atr):
            out.append(oper(s, fe[d], 1, (p[e] - p[d]) / atr[d], atr[d])); d = e + 1
        else:
            d += 1
    return out

def placebo_momento(ops, aux, s, reps=400, semilla=SEMILLA):
    """Misma regla en días sorteados del mismo mercado: misma cantidad y mismos lados. Devuelve media de x y p de cola."""
    val = aux['validos']
    if len(ops) < 5 or len(val) < 2 * len(ops): return None
    rng = np.random.default_rng(semilla); ent, sal, k = aux['ent'], aux['sal'], aux['k']
    lados = np.array([o['lado'] for o in ops], float); obs = np.mean([o['x'] for o in ops]); sims = []
    for _ in range(reps):
        dd = rng.choice(val, size=len(ops), replace=False); ll = rng.permutation(lados)
        sims.append(np.mean([ll[j] * (sal[d + k - 1] - ent[d]) / aux['atr'][d] - FRIC[s]['base'] / aux['atr'][d] for j, d in enumerate(dd)]))
    sims = np.array(sims)
    return dict(media=float(sims.mean()), p=float((sims >= obs).mean()))

def leer_celda(c, ops, meses, extra=None):
    out = dict(id=c['id'], tanda=c['tanda'], regla=c['regla'], mercado=c['mercado'], k=c['k'], eventos=len(ops), meses=len(meses))
    if len(ops) < 10:
        out.update(lectura='SIN_EVENTOS', p_boot=1.0); out['_ops'] = ops; out['_mensual'] = []; return out
    e = pd.DataFrame(ops)
    mes = lambda col: e.groupby(e['dia'] // 100)[col].sum().reindex(meses).fillna(0.0)
    m = mes('x'); sd = m.std(ddof=1); sh, ic = sharpe_ic90(m.to_numpy())
    out.update(eventos_mes=float(len(e) / len(meses)), bruto_op=float(e['bruto'].mean()), fric_op=float(e['fric'].mean()),
               x_op=float(e['x'].mean()), xa_op=float(e['xa'].mean()), invertido_op=float((-e['bruto'] - e['fric']).mean()),
               r_mes=float(m.mean()), r_mes_adverso=float(mes('xa').mean()), t=float(m.mean() / (sd / sqrt(len(m)))) if sd > 0 else 0.0,
               p_boot=boot_p(m.to_numpy()), meses_pos=float((m > 0).mean()), sharpe_anual=sh, ic90_sharpe=ic,
               mde80_mes=float((stats.norm.ppf(0.95) + stats.norm.ppf(0.8)) * sd / sqrt(len(m))))
    out['lectura'] = 'NO_GANA' if ic[1] < 0.30 else ('GANA' if ic[0] > 0.30 else 'NO_CONCLUYENTE')
    if extra: out.update(extra)
    out['_ops'] = ops; out['_mensual'] = [round(float(v), 5) for v in m]
    return out

def exceso(trat, ctrl):
    """Exceso del bruto tratado sobre la media del control (mismo lado, misma duración)."""
    if not trat or not ctrl: return None
    base = float(np.mean([o['bruto'] for o in ctrl]))
    xs = np.array([o['bruto'] - base for o in trat])
    return dict(control_n=len(ctrl), control_bruto_op=base, exceso_op=float(xs.mean()),
                exceso_t=float(xs.mean() / (xs.std(ddof=1) / sqrt(len(xs)))) if len(xs) > 2 and xs.std(ddof=1) > 0 else None)

def main():
    t0 = time.time(); desc = sesiones_desc(); print('sesiones DESC', len(desc), flush=True)
    res, cobertura = [], {}
    for s in MERCADOS:
        ps = glob.glob(os.path.join(ENTRADA, '**', f'{s}_M1_nonadj_utc.parquet'), recursive=True)
        if not ps: print('falta', s, flush=True); continue
        M = leer(ps[0], desc); saltos = CC.saltos_por_empalme(M, s, R); S = CC.resumen_sesiones(M, saltos)
        X = CC.condiciones_mercado(S); atr = atr_previo(S); geometria(S)
        cuenta = pd.Series(S.index // 100).value_counts()
        meses = sorted(int(m) for m, n in cuenta.items() if n >= 10)
        cobertura[s] = dict(sesiones=int(len(S)), empalmes=int(len(saltos)), meses=len(meses), primera=int(S.index.min()), ultima=int(S.index.max()))
        T = con_ibs(M, S) if any(c['mercado'] == s and c['regla'] == 'IBS' for c in CELDAS) else None
        del M
        for c in [c for c in CELDAS if c['mercado'] == s]:
            if c['regla'] in VENTANA:
                ops, aux = reglas_ventana(s, S, X, atr, c['regla'], c['k']); aux['atr'] = atr
                pl = placebo_momento(ops, aux, s)
                lados = np.array([o['lado'] for o in ops], float)
                extra = dict(placebo_momento=pl, pasivo_largo_op=float(aux['pasivo'].mean()) if len(aux['pasivo']) else None,
                             exposicion_equivalente_op=float((lados * aux['pasivo'].mean()).mean()) if len(ops) and len(aux['pasivo']) else None)
                if c['tanda'] == 'T1':
                    o1, _ = reglas_ventana(s, S, X, atr, c['regla'], 1)
                    extra['k1'] = dict(eventos=len(o1), r_mes=float(sum(o['x'] for o in o1) / len(meses)) if o1 else None)
            elif c['regla'] == 'TEMPORADA_RESULTADOS':
                ops, ctrl = temporada(s, S, atr); extra = dict(exceso=exceso(ops, ctrl))
            elif c['regla'] == 'ROLO_INDICES':
                ops, ctrl = rolo(s, S, atr); extra = dict(exceso=exceso(ops, ctrl))
            else:
                ops = ibs(s, S, T, atr); extra = None
            r = leer_celda(c, ops, meses, extra); res.append(r)
            print(c['id'], r['eventos'], r.get('x_op'), r.get('lectura'), round(time.time() - t0), 's', flush=True)
    ok = [r for r in res if r['lectura'] != 'SIN_EVENTOS']
    nom = bh([r['p_boot'] for r in ok]) if ok else []
    eventos = {r['id']: dict(dia=[o['dia'] for o in r['_ops']], x=[round(o['x'], 5) for o in r['_ops']],
                             xa=[round(o['xa'], 5) for o in r['_ops']], fric=[round(o['fric'], 5) for o in r['_ops']]) for r in res}
    mensual = {r['id']: r.pop('_mensual') for r in res}
    for r in res: r.pop('_ops')
    out = dict(lote='IDEAS_BARATAS_DESC_LOTE6', generado=dt.datetime.utcnow().isoformat(timespec='seconds') + 'Z', bloque='DESC',
               cobertura=cobertura, celdas=res, nominadas_bh=[r['id'] for r, n in zip(ok, nom) if n],
               media_x_igual_peso=float(np.mean([r['x_op'] for r in ok])) if ok else None, segundos=round(time.time() - t0))
    txt = json.dumps(out, ensure_ascii=False, default=float)
    with open(os.path.join(OUT, 'lote6_resultado.json'), 'w') as fh: fh.write(txt)
    with open(os.path.join(OUT, 'lote6_eventos.json'), 'w') as fh: fh.write(json.dumps(dict(eventos=eventos, mensual=mensual)))
    print('RES_INICIO'); print(txt); print('RES_FIN')

if __name__ == '__main__' and os.environ.get('LOTE_CORRER', '1') == '1':
    main()
'''


def ayudas() -> str:
    """bh, boot_p y sharpe_ic90 del lote múltiple (mismo texto, sin copiarlos al repo)."""
    src = _modulo_tool("kaggle_lote_multiple").CUERPO
    return src[src.index("def bh("):src.index("def eventos(")].rstrip()


def tramos_a5(bloque: str, desde: int = 20060101, hasta: int = 20260930) -> list:
    """Tramos contiguos de sesiones hábiles de un bloque de A5 (`edgelab.holdout.a5_bloque`), nunca desde la sesión terminal."""
    import datetime as dt
    from edgelab.holdout import HOLDOUT_PRIMERA_SESION_INT, a5_bloque
    assert bloque in ("DESC", "REP"), "sólo DESC o REP"
    out, d, fin = [], dt.date(desde // 10000, desde // 100 % 100, desde % 100), dt.date(hasta // 10000, hasta // 100 % 100, hasta % 100)
    while d <= fin:
        f = int(d.strftime("%Y%m%d"))
        if d.weekday() < 5:
            dentro = f < HOLDOUT_PRIMERA_SESION_INT and a5_bloque(f) == bloque
            if dentro and out and out[-1][2]: out[-1][1] = f
            elif dentro: out.append([f, f, True])
            elif out: out[-1][2] = False
        d += dt.timedelta(days=1)
    return [[a, b] for a, b, _ in out]


def armar(bloque: str = "DESC", cs: list | None = None, fric: dict | None = None) -> str:
    """Script del lote para Kaggle. `bloque` DESC es el lote 6; REP es el lote 7 (lectura única de REP, `LOTE7_REP.md`): mismo código,
    mismas celdas y misma semilla, sólo cambian los tramos que el lector deja pasar (y su huella) y los nombres de salida.
    `cs` y `fric` reemplazan las celdas NT8 y su fricción canónica (lote 8, DAX de Dukascopy: `kaggle_ideas_baratas_dax_desc_20261212.py`)."""
    cab = _modulo_tool("kaggle_catalogo_condiciones_20261212").armar()
    cab = cab[:cab.index("\ndef marcas():")]
    cab = cab.replace("# EdgeLab: catalogo de condiciones baratas para la ronda 2 (calibracion descriptiva del proceso, 2026-12-12).",
                      "# EdgeLab: lote 6 de la ronda 2, lectura DESC de ideas baratas T1/T2 sobre futuros NT8 (2026-12-12).", 1)
    # el lote no usa las marcas de calendario: se sacan (texto más corto para pegar en el puente) y su huella deja de chequearse
    i0 = cab.index("MARCAS_C = ("); i1 = cab.index("\nSRC_ROLL = ")
    cab = cab[:i0] + cab[i1 + 1:]
    cab = cab.replace("_h(MARCAS_C), ", "").replace("HUELLAS = ['795de1ad5b62f336', '470566e60573fc52', ", "HUELLAS = ['795de1ad5b62f336', ")
    assert "MARCAS_C" not in cab
    cs = celdas() if cs is None else cs
    fric = friccion(c["mercado"] for c in cs) if fric is None else fric
    cuerpo = (CUERPO.replace("__SEMILLA__", str(SEMILLA)).replace("__CELDAS__", json.dumps(cs, ensure_ascii=True))
              .replace("__FRIC__", json.dumps(fric)).replace("__VENTANA__", json.dumps(VENTANA))
              .replace("__MESES_ROLO__", json.dumps(MESES_ROLO)).replace("__IBS_TOPE__", str(IBS_TOPE)).replace("__AYUDAS__", ayudas()))
    txt = cab + "\n" + cuerpo
    if bloque == "REP":
        import hashlib
        h = lambda x: hashlib.sha256(x.encode()).hexdigest()[:16]
        viejo = json.dumps(tramos_a5("DESC"), separators=(",", ":")); nuevo = json.dumps(tramos_a5("REP"), separators=(",", ":"))
        assert f"TRAMOS = {viejo}" in txt and h(viejo) in txt, "los tramos DESC del catálogo cambiaron"
        txt = txt.replace(f"TRAMOS = {viejo}", f"TRAMOS = {nuevo}", 1).replace(h(viejo), h(nuevo), 1)
        for a, b in (("lectura DESC de ideas baratas", "lectura REP (única) de ideas baratas"), ("'sesiones DESC'", "'sesiones REP'"),
                     ("una vela fuera de DESC paso el filtro", "una vela fuera de REP paso el filtro"),
                     ("lote='IDEAS_BARATAS_DESC_LOTE6'", "lote='IDEAS_BARATAS_REP_LOTE7'"), ("bloque='DESC'", "bloque='REP'"),
                     ("'lote6_resultado.json'", "'lote7_resultado.json'"), ("'lote6_eventos.json'", "'lote7_eventos.json'")):
            assert a in txt, a
            txt = txt.replace(a, b)
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


def _candidata(i: dict):
    from edgelab.generador_prior import presupuesto as P
    c = i["calc"]
    return P.Candidata(i["id"], i["tipo"], c["beta"], i.get("origen", ""), bruto_evento=c["bruto"], costo_evento=c["costo"], nota=i.get("fuente", ""))


def _f(v, nd=3):
    return "—" if v is None else f"{v:+.{nd}f}".replace(".", ",")


CLASE = {"GC": "metales", "SI": "metales", "HG": "metales", "CL": "energía", "NG": "energía",
         "ES": "índices", "NQ": "índices", "YM": "índices", "RTY": "índices", "EMD": "índices",
         "6E": "monedas", "6B": "monedas", "ZN": "tasas", "ZB": "tasas"}


def _ideas() -> dict:
    ideas = {}
    for f in ("IDEAS_T1.json", "IDEAS_T2.json"):
        ideas.update({i["id"]: i for i in json.loads((DOCS / f).read_text(encoding="utf-8"))["ideas"]})
    return ideas


def _bloque(res: dict, ev: dict, ideas: dict, etiqueta: str) -> dict:
    """Lectura de una salida (DESC o REP): tabla por celda, medidas, clases de activo, diagnóstico de tenencias y refutaciones."""
    import numpy as np
    import pandas as pd
    from edgelab.generador_prior import cartera_debil_uso as U
    from edgelab.research.diagnostico_grilla import diagnostico
    cel = {c["id"]: c for c in res["celdas"]}
    medidas = [U.Medida(_candidata(ideas[k]), np.asarray(ev[k]["x"], float), np.asarray(ev[k]["dia"], np.int64),
                        float(np.mean(ev[k]["fric"])) if ev[k]["fric"] else 0.0) for k in cel if len(ev[k]["x"]) >= 10]
    ok = [c for c in cel.values() if c["lectura"] != "SIN_EVENTOS"]
    # T2: tenencias del mismo par regla × mercado (3, 5 de T1 y 10) — diagnóstico y comparación en R por mes
    pares, lineas_diag, k10_k3 = {}, [], []
    for c in ok:
        if c["regla"] in VENTANA:
            pares.setdefault((c["regla"], c["mercado"]), {})[c["k"]] = c
    for (regla, s), por_k in sorted(pares.items()):
        if len(por_k) < 2:
            continue
        filas = [dict(variante=f"{regla}|{k}", R=x, mes=d // 100) for k, c in por_k.items() for x, d in zip(ev[c["id"]]["x"], ev[c["id"]]["dia"])]
        dg = diagnostico(pd.DataFrame(filas), perillas={"tenencia": lambda v: v.split("|")[1]})
        lineas_diag.append(f"{regla} {s}: {len(por_k)} tenencias, número efectivo {dg['numero_efectivo']:.1f}")
        if 3 in por_k and 10 in por_k:
            k10_k3.append(por_k[10]["r_mes"] - por_k[3]["r_mes"])
    # Lectura por clase de activo (PR 218, banco de tenencia: la regla fija probada en todos los contratos de la clase confirma desde
    # 0,12-0,24 desvíos; en reversión se exigen las dos pruebas, neto y contra el azar del momento). Igual peso por contrato y mes.
    clases_l = []
    grupos = {}
    for c in ok:
        cl = CLASE.get(c["mercado"])
        if cl:
            grupos.setdefault((c["regla"], c["k"], cl), []).append(c)
    for (regla, k, cl), cs in sorted(grupos.items()):
        if len(cs) < 2:
            continue
        por_mes = {}
        for c in cs:
            m = pd.Series(ev[c["id"]]["x"], index=[d // 100 for d in ev[c["id"]]["dia"]]).groupby(level=0).sum()
            for mes, v in m.items():
                por_mes.setdefault(mes, []).append(v)
        serie = np.array([np.mean(v) for v in por_mes.values()])
        t_cl = float(serie.mean() / (serie.std(ddof=1) / np.sqrt(len(serie)))) if len(serie) > 2 and serie.std(ddof=1) > 0 else 0.0
        pls = [c["x_op"] - c["placebo_momento"]["media"] for c in cs if c.get("placebo_momento")]
        sobre = float(np.mean(pls)) if pls else None
        rev = regla.endswith("_REV")
        ambas = t_cl > 1.645 and (sobre is not None and sobre > 0) if rev else t_cl > 1.645
        clases_l.append(f"- {regla} K{k} {cl} ({', '.join(sorted(c['mercado'] for c in cs))}): {len(serie)} meses, R/mes {_f(float(serie.mean()))}, "
                        f"t {t_cl:.2f}, neto − placebo {_f(sobre)}; {'pasa' if ambas else 'no pasa'}"
                        f"{' (reversión: exige neto y placebo)' if rev else ''}")
    pl = [c for c in ok if c.get("placebo_momento")]
    gana_placebo = float(np.mean([c["x_op"] - c["placebo_momento"]["media"] for c in pl])) if pl else None
    xs = np.array([c["x_op"] for c in ok]) if ok else np.zeros(0)
    ic = (float(xs.mean() - 1.96 * xs.std(ddof=1) / np.sqrt(len(xs))), float(xs.mean() + 1.96 * xs.std(ddof=1) / np.sqrt(len(xs)))) if len(xs) > 2 else (None, None)
    n_lect = {k: sum(1 for c in cel.values() if c["lectura"] == k) for k in ("GANA", "NO_CONCLUYENTE", "NO_GANA", "SIN_EVENTOS")}
    ev_mes = sum(c.get("eventos_mes", 0.0) for c in ok)
    tabla = [f"Celdas medidas: {len(cel)} ({len(ok)} con 10 operaciones o más). Lecturas: GANA {n_lect['GANA']}, NO_CONCLUYENTE "
             f"{n_lect['NO_CONCLUYENTE']}, NO_GANA {n_lect['NO_GANA']}, sin eventos {n_lect['SIN_EVENTOS']}. BH q 0,10 (descriptiva): "
             f"{', '.join(res['nominadas_bh']) or 'ninguna'}.",
             f"Media igual peso de R neto por operación: {_f(float(xs.mean()) if len(xs) else None)} (IC 95 % {_f(ic[0])} a {_f(ic[1])}).", "",
             "| celda | ops | ops/mes | bruto R | fricción R | neto R/op | R/mes | t | IC90 Sharpe | lectura | placebo momento (media, p) | exceso |",
             "|" + "---|" * 12]
    for c in sorted(cel.values(), key=lambda c: (c["tanda"], c["id"])):
        if c["lectura"] == "SIN_EVENTOS":
            tabla.append(f"| {c['id']} | {c['eventos']} | — | — | — | — | — | — | — | SIN_EVENTOS | — | — |"); continue
        pm = c.get("placebo_momento"); ex = c.get("exceso")
        tabla.append(f"| {c['id']} | {c['eventos']} | {c['eventos_mes']:.2f} | {_f(c['bruto_op'])} | {_f(c['fric_op'])} | {_f(c['x_op'])} | "
                     f"{_f(c['r_mes'])} | {c['t']:.2f} | {_f(c['ic90_sharpe'][0], 2)} a {_f(c['ic90_sharpe'][1], 2)} | {c['lectura']} | "
                     f"{'—' if not pm else _f(pm['media']) + ', ' + f'{pm['p']:.2f}'} | {'—' if not ex else _f(ex['exceso_op'])} |")
    medio = ["", f"## Pregunta 2 y refutaciones del pre-registro (parte {etiqueta})", "",
             f"- Celdas con placebo de momento: {len(pl)}; media de (neto − placebo) = {_f(gana_placebo)} R por operación.",
             f"- T2, tenencia 10 contra 3 en R por mes (pares con las dos): {len(k10_k3)} pares, media {_f(float(np.mean(k10_k3)) if k10_k3 else None)}.",
             "", f"## Lectura por clase de activo (descriptiva, {etiqueta})", "",
             *(clases_l or ["- ninguna regla con dos contratos de la misma clase"]),
             "", "Diagnóstico de grilla: " + ("; ".join(lineas_diag) or "no aplica — ningún par con dos tenencias medidas") + "."]
    return dict(cel=cel, ok=ok, medidas=medidas, pl=pl, gana_placebo=gana_placebo, xs=xs, n_lect=n_lect, ev_mes=ev_mes,
                tabla=tabla, medio=medio)


def leer(res_json: Path, eventos_json: Path, salida: Path = DOCS, nombre: str = "RESULTADO_LOTE6_DESC",
         titulo: str = "Lote 6 de la ronda 2: ideas baratas T1/T2 sobre futuros NT8, lectura DESC (2026-12-12)",
         plan: str = "LOTE6_DESC.md", script: str = "tools/kaggle_ideas_baratas_desc_20261212.py") -> dict:
    """Lee la salida de Kaggle y escribe `<nombre>.md` y `<nombre>.json` (con las operaciones como `Medida` y la cartera débil
    provisional sólo con DESC: la definitiva usa DESC+REP)."""
    from edgelab.generador_prior import cartera_debil_uso as U
    res = json.loads(Path(res_json).read_text(encoding="utf-8"))
    ev = json.loads(Path(eventos_json).read_text(encoding="utf-8"))["eventos"]
    B = _bloque(res, ev, _ideas(), "DESC")
    cel, ok, medidas, n_lect = B["cel"], B["ok"], B["medidas"], B["n_lect"]
    cartera = U.armar_cartera(medidas)
    opera = [f for f in cartera if f["opera"]]
    L = [f"# {titulo}", "",
         "Estado: RESULTADO DESC (EF2). No agrega pruebas: las celdas ya están contadas en IDEAS_BARATAS_T1 e IDEAS_BARATAS_T2. REP no se leyó.",
         f"North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Plan: `{plan}`. Script: "
         f"`{script}`.", "", *B["tabla"], *B["medio"], "",
         "## Cartera débil provisional (sólo DESC)", "",
         f"`cartera_debil_uso.armar_cartera` con las {len(medidas)} medidas: {len(opera)} celdas operarían, suma de pesos "
         f"{sum(f['peso'] for f in opera):.3f}. Es provisional: la cartera que se congela para el forward usa DESC+REP.", ""]
    for f in sorted(opera, key=lambda f: -f["peso"]):
        L.append(f"- {f['id']}: π {f['pi']}, n {f['n']}, media {_f(f['media_muestra'])}, P(real) {f['p_real']:.2f}, peso {f['peso']:.3f}")
    L += ["", f"Frecuencia: {B['ev_mes']:.1f} operaciones por mes sumando las celdas con eventos; por celda entre "
          f"{min((c['eventos_mes'] for c in ok), default=0):.2f} y {max((c['eventos_mes'] for c in ok), default=0):.2f}.",
          f"Lectura en dos preguntas: ¿gana? {n_lect['GANA']} de {len(cel)} celdas con IC90 del Sharpe sobre 0,30 en DESC y {n_lect['NO_GANA']} "
          f"con el techo por debajo; ¿de dónde? neto menos placebo de momento {_f(B['gana_placebo'])} R por operación en la media. Decide la "
          "cartera débil con DESC+REP y el freno del forward, no esta lectura sola.", ""]
    salida = Path(salida)
    (salida / f"{nombre}.md").write_text("\n".join(L), encoding="utf-8")
    out = dict(res, cartera_provisional_desc=cartera, medidas={m.candidata.id: dict(dia=m.dia.tolist(), x=m.x.tolist(), fric=m.fric) for m in medidas})
    (salida / f"{nombre}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return dict(celdas=len(cel), opera=len(opera), lecturas=n_lect, gana_placebo=B["gana_placebo"])


def leer_rep(desc_res: Path, desc_ev: Path, rep_res: Path, rep_ev: Path, salida: Path = DOCS, nombre: str = "RESULTADO_LOTE7_REP") -> dict:
    """Lectura única de REP (lote 7) y cartera débil definitiva con DESC+REP, según `LOTE7_REP.md`. Escribe `<nombre>.md` y
    `<nombre>_cartera.json` (cartera, resumen por celda y signo DESC→REP; sin las operaciones)."""
    import numpy as np
    from edgelab.generador_prior import cartera_debil_uso as U
    ideas = _ideas()
    rd = json.loads(Path(desc_res).read_text(encoding="utf-8")); ed = json.loads(Path(desc_ev).read_text(encoding="utf-8"))["eventos"]
    rr = json.loads(Path(rep_res).read_text(encoding="utf-8")); er = json.loads(Path(rep_ev).read_text(encoding="utf-8"))["eventos"]
    D = _bloque(rd, ed, ideas, "DESC")
    R = _bloque(rr, er, ideas, "REP")
    ids = [k for k in D["cel"] if k in R["cel"]]
    juntas = {}
    for k in ids:
        x = list(ed[k]["x"]) + list(er[k]["x"]); dia = list(ed[k]["dia"]) + list(er[k]["dia"]); fr = list(ed[k]["fric"]) + list(er[k]["fric"])
        juntas[k] = (np.asarray(x, float), np.asarray(dia, np.int64), float(np.mean(fr)) if fr else 0.0)
    medidas = [U.Medida(_candidata(ideas[k]), x, d, f) for k, (x, d, f) in juntas.items() if len(x) >= 10]
    cartera = U.armar_cartera(medidas)
    opera = [f for f in cartera if f["opera"]]
    # Refutación 1: media igual peso por celda (DESC+REP, celdas con 10 operaciones o más) ≤ 0 con IC 95 % que excluye +0,02 R.
    mc = np.array([float(x.mean()) for x, _, _ in juntas.values() if len(x) >= 10])
    ic = (float(mc.mean() - 1.96 * mc.std(ddof=1) / np.sqrt(len(mc))), float(mc.mean() + 1.96 * mc.std(ddof=1) / np.sqrt(len(mc)))) if len(mc) > 2 else (None, None)
    refuta1 = bool(len(mc) and mc.mean() <= 0 and ic[1] is not None and ic[1] < 0.02)
    # Refutación 2: contra el placebo de momento, en las celdas que lo tienen (promedio de DESC y REP por celda).
    dif = [((D["cel"][k]["x_op"] - D["cel"][k]["placebo_momento"]["media"]) + (R["cel"][k]["x_op"] - R["cel"][k]["placebo_momento"]["media"])) / 2
           for k in ids if D["cel"][k].get("placebo_momento") and R["cel"][k].get("placebo_momento")]
    placebo = float(np.mean(dif)) if dif else None
    refuta2 = placebo is not None and placebo <= 0
    # Signo DESC → REP por celda (descriptivo): cuántas conservan el signo del neto por operación.
    con = [k for k in ids if D["cel"][k]["lectura"] != "SIN_EVENTOS" and R["cel"][k]["lectura"] != "SIN_EVENTOS"]
    mismo = [k for k in con if np.sign(D["cel"][k]["x_op"]) == np.sign(R["cel"][k]["x_op"])]
    prov = [k for k in con if D["cel"][k]["x_op"] > 0]
    prov_pos = [k for k in prov if R["cel"][k]["x_op"] > 0]
    n_lect = R["n_lect"]
    L = ["# Lote 7 de la ronda 2: lectura REP única de las ideas baratas T1/T2 y cartera débil con DESC+REP (2026-12-12)", "",
         "Estado: RESULTADO REP (EF3), lectura única. No agrega pruebas: las celdas ya están contadas en IDEAS_BARATAS_T1 e IDEAS_BARATAS_T2.",
         "North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Plan: `LOTE7_REP.md`. DESC: "
         "`RESULTADO_LOTE6_DESC.md`. Script: `tools/kaggle_ideas_baratas_desc_20261212.py --bloque REP`.", "",
         "## REP, celda por celda", "", *R["tabla"], *R["medio"], "",
         "## DESC contra REP", "",
         f"- Celdas con eventos en los dos bloques: {len(con)}; conservan el signo del neto por operación: {len(mismo)}.",
         f"- Celdas positivas en DESC: {len(prov)}; siguen positivas en REP: {len(prov_pos)} ({', '.join(sorted(prov_pos)) or 'ninguna'}).", "",
         "## Refutaciones del pre-registro, con DESC+REP", "",
         f"- Media igual peso por celda ({len(mc)} celdas): {_f(float(mc.mean()) if len(mc) else None)} R por operación, IC 95 % "
         f"{_f(ic[0])} a {_f(ic[1])}: {'REFUTA' if refuta1 else 'no refuta'} (refuta si es ≤ 0 con el IC por debajo de +0,02).",
         f"- Neto menos placebo de momento ({len(dif)} celdas, promedio de los dos bloques): {_f(placebo)} R por operación: "
         f"{'REFUTA' if refuta2 else 'no refuta'}.",
         f"- Celdas en la cartera: {len(opera)}: {'REFUTA' if not opera else 'no refuta'}.", "",
         "## Cartera débil con DESC+REP", "",
         f"`cartera_debil_uso.armar_cartera` con las {len(medidas)} medidas juntas: {len(opera)} celdas operarían, suma de pesos "
         f"{sum(f['peso'] for f in opera):.3f}. Es la cartera que va al forward cuando cada celda tenga su lector de operaciones del forward.", ""]
    for f in sorted(opera, key=lambda f: -f["peso"]):
        L.append(f"- {f['id']}: π {f['pi']}, n {f['n']}, media {_f(f['media_muestra'])}, P(real) {f['p_real']:.2f}, peso {f['peso']:.3f}")
    L += ["", f"Frecuencia: {R['ev_mes']:.1f} operaciones por mes sumando las celdas con eventos en REP; en la cartera, "
          f"{sum(R['cel'][f['id']].get('eventos_mes', 0.0) for f in opera):.1f}.",
          f"Lectura en dos preguntas: ¿gana? {n_lect['GANA']} de {len(R['cel'])} celdas con IC90 del Sharpe sobre 0,30 en REP y "
          f"{n_lect['NO_GANA']} con el techo por debajo; ¿de dónde? neto menos placebo de momento {_f(R['gana_placebo'])} R por operación en "
          "REP. Decide la cartera débil con DESC+REP y el freno del forward; ninguna celda se confirma (sin potencia por pre-registro).", ""]
    salida = Path(salida)
    (salida / f"{nombre}.md").write_text("\n".join(L), encoding="utf-8")
    resumen = {k: dict(desc=D["cel"][k]["x_op"] if D["cel"][k]["lectura"] != "SIN_EVENTOS" else None,
                       rep=R["cel"][k]["x_op"] if R["cel"][k]["lectura"] != "SIN_EVENTOS" else None,
                       n=int(len(juntas[k][0]))) for k in ids}
    out = dict(cartera_desc_rep=cartera, celdas=resumen, refuta=dict(media=refuta1, placebo=refuta2, vacia=not opera))
    (salida / f"{nombre}_cartera.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return dict(celdas=len(ids), opera=len(opera), refuta=out["refuta"], mismo_signo=len(mismo), con=len(con))

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "leer_rep":
        print(json.dumps(leer_rep(*(Path(a) for a in sys.argv[2:7])), ensure_ascii=False, default=float))
    elif len(sys.argv) > 1 and sys.argv[1] == "leer":
        print(json.dumps(leer(Path(sys.argv[2]), Path(sys.argv[3]), *(Path(a) for a in sys.argv[4:5])), ensure_ascii=False, default=float))
    else:
        sys.stdout.write(armar(sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--bloque" else "DESC"))
