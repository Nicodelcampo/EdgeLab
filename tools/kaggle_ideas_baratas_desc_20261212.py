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
    with costos.estimados_permitidos(ideas_baratas_t1.MOTIVO_K33):
        return {s: {"base": round(costos.friccion_rt_puntos(s), 8), "adverso": round(costos.friccion_rt_puntos(s, "adverso"), 8)}
                for s in sorted(set(mercados))}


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


def armar() -> str:
    cab = _modulo_tool("kaggle_catalogo_condiciones_20261212").armar()
    cab = cab[:cab.index("\ndef marcas():")]
    cab = cab.replace("# EdgeLab: catalogo de condiciones baratas para la ronda 2 (calibracion descriptiva del proceso, 2026-12-12).",
                      "# EdgeLab: lote 6 de la ronda 2, lectura DESC de ideas baratas T1/T2 sobre futuros NT8 (2026-12-12).", 1)
    cs = celdas()
    cuerpo = (CUERPO.replace("__SEMILLA__", str(SEMILLA)).replace("__CELDAS__", json.dumps(cs, ensure_ascii=True))
              .replace("__FRIC__", json.dumps(friccion(c["mercado"] for c in cs))).replace("__VENTANA__", json.dumps(VENTANA))
              .replace("__MESES_ROLO__", json.dumps(MESES_ROLO)).replace("__IBS_TOPE__", str(IBS_TOPE)).replace("__AYUDAS__", ayudas()))
    txt = cab + "\n" + cuerpo
    malas = PALABRAS_VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


if __name__ == "__main__":
    sys.stdout.write(armar())
