#!/usr/bin/env python3
"""Lote 9 de la ronda 2 (2026-12-12): variantes operables de las dos reglas madre que replicaron en REP (IBS en índices y temporada de
resultados), leídas sólo en DESC de A5, en un notebook privado de Kaggle sobre los M1 de futuros NT8.

Nico (2026-12-12): «probá estrategias seleccionando la mejor materia prima … basate en lo que ya funciona bien». Las madres son
IBS__ES/YM/RTY/EMD (y NQ, de donde vino) y TEMPORADA_RESULTADOS__ES/RTY (lote 7, `RESULTADO_LOTE7_REP.md`). Cada variante cambia una
sola cosa (umbral, régimen, horario compatible con prop, stop, mercado hermano) y se cuenta como familia dependiente de su madre
(`LINAJES.jsonl`). Las madres se recalculan en la misma corrida sólo para la comparación pareada por mes; no son pruebas nuevas.

Reutiliza el cuerpo del lote 6 (`kaggle_ideas_baratas_desc_20261212.armar` con celdas y fricción propias): lector NT8 con ajuste de
roll (K68: ninguna ventana con empalme), ATR previo, `oper`, `leer_celda`, `temporada`, `exceso`, `bh`. Plan, celdas y regla de
decisión, fijados antes de correr: `docs/research/ideas_baratas_20261212/LOTE9_VARIANTES_DESC.md`.

  python tools/kaggle_ideas_baratas_variantes_desc_20261212.py kernel --write      # kernel commiteado en tools/kaggle_grilla/
  python tools/kaggle_ideas_baratas_variantes_desc_20261212.py cargador <commit>   # cuaderno corto que baja el kernel del commit
  python tools/kaggle_ideas_baratas_variantes_desc_20261212.py leer <lote9_resultado.json> <lote9_eventos.json> [salida]   # en Kaggle con tools/kaggle_leer_salida.py
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DOCS = ROOT / "docs" / "research" / "ideas_baratas_20261212"
KERNEL = ROOT / "tools" / "kaggle_grilla" / "ideas_baratas_lote9_variantes_main.py"
REPO_RAW = "https://raw.githubusercontent.com/Nicodelcampo/EdgeLab"

IBS_MERCADOS = ("ES", "NQ", "YM", "RTY", "EMD")
IBS_VARIANTES = ("IBS_U20", "IBS_VOLALTA", "IBS_SIN_VOLALTA", "IBS_GLOBEX", "IBS_STOP15")
TR_VARIANTES = (("TR_GLOBEX", ("ES", "RTY")), ("TR_RTH", ("ES", "RTY")), ("TR_STOP20", ("ES", "RTY")),
                ("TEMPORADA_RESULTADOS", ("NQ", "YM", "EMD")))
MADRES = [("IBS", s) for s in IBS_MERCADOS] + [("TEMPORADA_RESULTADOS", s) for s in ("ES", "RTY")]


def _modulo_tool(nombre: str):
    spec = importlib.util.spec_from_file_location(f"_{nombre}", Path(__file__).resolve().parent / f"{nombre}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


L6 = _modulo_tool("kaggle_ideas_baratas_desc_20261212")


def celdas() -> list[dict]:
    """34 variantes (las pruebas nuevas) y 7 madres (recalculadas, no se cuentan)."""
    out = [dict(id=f"{v}__{s}", tanda="L9", regla=v, mercado=s, k=1, madre=f"IBS__{s}", nueva=1)
           for v in IBS_VARIANTES for s in IBS_MERCADOS]
    for v, ms in TR_VARIANTES:
        for s in ms:
            cid = f"TR_HERMANO__{s}" if v == "TEMPORADA_RESULTADOS" else f"{v}__{s}"
            madre = "TEMPORADA_RESULTADOS__ES" if v == "TEMPORADA_RESULTADOS" else f"TEMPORADA_RESULTADOS__{s}"
            out.append(dict(id=cid, tanda="L9", regla=v, mercado=s, k=5, madre=madre, nueva=1))
    out += [dict(id=f"{r}__{s}", tanda="MADRE", regla=r, mercado=s, k=5 if r != "IBS" else 1, madre="", nueva=0) for r, s in MADRES]
    return out


VAR = r'''
IBS_U = {'IBS_U20': 0.20}
STOP = {'IBS_STOP15': 1.5, 'TR_STOP20': 2.0}

def con_extra(M, S):
    """con_ibs del lote 6 más los mínimos que necesita un stop: l_pre (18:00 previo a 15:55) y l_post (15:56 a 17:59) de cada sesión,
    con el mismo ajuste de empalme que S."""
    T = con_ibs(M, S)
    idx = pd.DatetimeIndex(M.index); f = CC.fecha_operativa(idx); mi = np.asarray(idx.hour * 60 + idx.minute)
    D = pd.DataFrame(dict(f=f, l=M['l'].to_numpy(float), m=mi))
    pre = (D['m'] >= 18 * 60) | (D['m'] <= 15 * 60 + 55)
    post = (D['m'] > 15 * 60 + 55) & (D['m'] < 18 * 60)
    E = pd.DataFrame(dict(l_pre=D[pre].groupby('f')['l'].min(), l_post=D[post].groupby('f')['l'].min())).reindex(S.index)
    off = (S['c'] - S['c_crudo']).to_numpy(float)
    for k in E.columns: T[k] = E[k].to_numpy(float) + off
    return T

def _ibs_valor(T):
    p = T['p1555'].to_numpy(float); rg = (T['rh'] - T['rl']).to_numpy(float)
    return p, np.where(rg > 0, (p - T['rl'].to_numpy(float)) / np.where(rg > 0, rg, 1.0), np.nan)

def _salida_stop(nivel, o, l_ent, l_dia, l_fin, d, e, sal):
    """Primer cruce del stop largo después de entrar en d: resto de d (l_ent), sesiones intermedias (apertura y mínimo del día) y
    la sesión e hasta la salida (l_fin). Un hueco por debajo del stop sale a la apertura."""
    if np.isfinite(l_ent[d]) and l_ent[d] <= nivel: return nivel
    for j in range(d + 1, e + 1):
        if o[j] <= nivel: return o[j]
        lj = l_fin[j] if j == e else l_dia[j]
        if np.isfinite(lj) and lj <= nivel: return nivel
    return sal

def ibs_var(s, S, T, atr, X, v):
    """Variantes de IBS (madre: compra 15:55 si IBS < 0,10, vende 15:55 del primer día con IBS > 0,5, tope IBS_TOPE sesiones)."""
    p, ib = _ibs_valor(T); o = S['o'].to_numpy(float); p930 = S['p930'].to_numpy(float)
    va = X['vol_alta'].to_numpy(float); fe = S.index.to_numpy(); u = IBS_U.get(v, 0.10)
    out, d = [], 0
    while d < len(S):
        ok = np.isfinite(ib[d]) and ib[d] < u
        if ok and v == 'IBS_VOLALTA': ok = va[d] == 1.0
        if ok and v == 'IBS_SIN_VOLALTA': ok = va[d] == 0.0
        if not ok: d += 1; continue
        if v == 'IBS_GLOBEX':
            e = d + 1
            if ventana_ok(S, p, o, d, e, atr) and np.isfinite(p930[e]):
                out.append(oper(s, fe[d], 1, (p930[e] - o[e]) / atr[d], atr[d])); d = e + 1
            else:
                d += 1
            continue
        e = next((j for j in range(d + 1, min(d + IBS_TOPE, len(S) - 1) + 1) if np.isfinite(ib[j]) and ib[j] > 0.5), d + IBS_TOPE)
        if not ventana_ok(S, p, p, d, e, atr): d += 1; continue
        sal = p[e]
        if v in STOP:
            sal = _salida_stop(p[d] - STOP[v] * atr[d], o, T['l_post'].to_numpy(float), S['l'].to_numpy(float),
                               T['l_pre'].to_numpy(float), d, e, sal)
        out.append(oper(s, fe[d], 1, (sal - p[d]) / atr[d], atr[d])); d = e + 1
    return out

def temporada_var(s, S, T, atr, v):
    """Variantes de temporada de resultados (madre: semana lunes apertura CME → viernes 16:00, lunes 10–45 días tras el trimestre).
    TR_GLOBEX: cada sesión de esas semanas, 18:00 → 09:30. TR_RTH: 09:30 → 16:00. Control: lo mismo en las demás semanas.
    TR_STOP20: la madre con stop a 2 ATR20 bajo la apertura del lunes."""
    o = S['o'].to_numpy(float); c16 = S['c16'].to_numpy(float); p930 = S['p930'].to_numpy(float); fe = S.index.to_numpy()
    emp = S['empalme'].to_numpy(bool); grupos = {}
    for i, f in enumerate(fe): grupos.setdefault(_semana(int(f)), []).append(i)
    trat, ctrl = [], []
    for lunes, ii in sorted(grupos.items()):
        en = 10 <= _dias_desde_trimestre(lunes) <= 45
        if v == 'TR_STOP20':
            if not en: continue
            a, b = ii[0], ii[-1]
            da, db = dt.date(fe[a] // 10000, fe[a] // 100 % 100, fe[a] % 100), dt.date(fe[b] // 10000, fe[b] // 100 % 100, fe[b] % 100)
            if da.weekday() > 1 or db.weekday() < 3 or not ventana_ok(S, o, c16, a, b, atr): continue
            nivel = o[a] - STOP[v] * atr[a]; sal = c16[b]; l16 = T['l16'].to_numpy(float); ld = S['l'].to_numpy(float)
            for j in range(a, b + 1):
                if j > a and o[j] <= nivel: sal = o[j]; break
                lj = l16[j] if j == b else ld[j]
                if np.isfinite(lj) and lj <= nivel: sal = nivel; break
            trat.append(oper(s, fe[a], 1, (sal - o[a]) / atr[a], atr[a]))
            continue
        for i in ii:
            ent, sal = (o[i], p930[i]) if v == 'TR_GLOBEX' else (p930[i], c16[i])
            if emp[i] or not (np.isfinite(ent) and np.isfinite(sal) and np.isfinite(atr[i]) and atr[i] > 0): continue
            if v == 'TR_GLOBEX' and (i == 0 or not S['contigua'].to_numpy(bool)[i]): continue
            (trat if en else ctrl).append(oper(s, fe[i], 1, (sal - ent) / atr[i], atr[i]))
    return trat, ctrl

def l16_sesion(M, S):
    idx = pd.DatetimeIndex(M.index); f = CC.fecha_operativa(idx); mi = np.asarray(idx.hour * 60 + idx.minute)
    D = pd.DataFrame(dict(f=f, l=M['l'].to_numpy(float), m=mi))
    x = D[(D['m'] >= 18 * 60) | (D['m'] <= 16 * 60)].groupby('f')['l'].min().reindex(S.index).to_numpy(float)
    return x + (S['c'] - S['c_crudo']).to_numpy(float)

def pareada(a, b):
    """Diferencia mensual variante − madre (mismos meses): media, t y IC 95 % normal."""
    if not a or not b or len(a) != len(b): return None
    d = np.asarray(a, float) - np.asarray(b, float); sd = d.std(ddof=1)
    if len(d) < 3 or sd == 0: return dict(media=float(d.mean()), t=None, ic95=None, n=len(d))
    se = sd / sqrt(len(d))
    return dict(media=float(d.mean()), t=float(d.mean() / se), ic95=[float(d.mean() - 1.96 * se), float(d.mean() + 1.96 * se)], n=len(d))

def main_var():
    t0 = time.time(); desc = sesiones_desc(); print('sesiones DESC', len(desc), flush=True)
    res, cobertura = [], {}
    for s in MERCADOS:
        ps = glob.glob(os.path.join(ENTRADA, '**', f'{s}_M1_nonadj_utc.parquet'), recursive=True)
        if not ps: print('falta', s, flush=True); continue
        M = leer(ps[0], desc); saltos = CC.saltos_por_empalme(M, s, R); S = CC.resumen_sesiones(M, saltos)
        X = CC.condiciones_mercado(S); atr = atr_previo(S); geometria(S); T = con_extra(M, S); T['l16'] = l16_sesion(M, S)
        cuenta = pd.Series(S.index // 100).value_counts()
        meses = sorted(int(m) for m, n in cuenta.items() if n >= 10)
        cobertura[s] = dict(sesiones=int(len(S)), empalmes=int(len(saltos)), meses=len(meses), primera=int(S.index.min()), ultima=int(S.index.max()),
                            vol_alta=float(np.nanmean(X['vol_alta'].to_numpy(float))))
        del M
        for c in [c for c in CELDAS if c['mercado'] == s]:
            extra = None
            if c['regla'] == 'IBS': ops = ibs(s, S, T, atr)
            elif c['regla'].startswith('IBS_'): ops = ibs_var(s, S, T, atr, X, c['regla'])
            elif c['regla'] == 'TEMPORADA_RESULTADOS':
                ops, ctrl = temporada(s, S, atr); extra = dict(exceso=exceso(ops, ctrl))
            else:
                ops, ctrl = temporada_var(s, S, T, atr, c['regla']); extra = dict(exceso=exceso(ops, ctrl)) if ctrl else None
            r = leer_celda(c, ops, meses, extra); r['madre'] = c['madre']; r['nueva'] = c['nueva']; res.append(r)
            print(c['id'], r['eventos'], r.get('x_op'), r.get('lectura'), round(time.time() - t0), 's', flush=True)
    por_id = {r['id']: r for r in res}
    for r in res:
        m = por_id.get(r['madre']) if r['madre'] else None
        r['vs_madre'] = pareada(r['_mensual'], m['_mensual']) if m and m['mercado'] == r['mercado'] else None
    nuevas = [r for r in res if r['nueva'] and r['lectura'] != 'SIN_EVENTOS']
    nom = bh([r['p_boot'] for r in nuevas]) if nuevas else []
    eventos = {r['id']: dict(dia=[o['dia'] for o in r['_ops']], x=[round(o['x'], 5) for o in r['_ops']],
                             xa=[round(o['xa'], 5) for o in r['_ops']], fric=[round(o['fric'], 5) for o in r['_ops']]) for r in res}
    mensual = {r['id']: r.pop('_mensual') for r in res}
    for r in res: r.pop('_ops')
    out = dict(lote='IDEAS_BARATAS_VARIANTES_LOTE9', generado=dt.datetime.utcnow().isoformat(timespec='seconds') + 'Z', bloque='DESC',
               cobertura=cobertura, celdas=res, nominadas_bh=[r['id'] for r, n in zip(nuevas, nom) if n], segundos=round(time.time() - t0))
    txt = json.dumps(out, ensure_ascii=False, default=float)
    with open(os.path.join(OUT, 'lote9_resultado.json'), 'w') as fh: fh.write(txt)
    with open(os.path.join(OUT, 'lote9_eventos.json'), 'w') as fh: fh.write(json.dumps(dict(eventos=eventos, mensual=mensual)))
    print('RES_INICIO'); print(txt); print('RES_FIN')

if __name__ == '__main__' and os.environ.get('LOTE_CORRER', '1') == '1':
    main_var()
'''


def armar() -> str:
    cs = [{k: c[k] for k in ("id", "tanda", "regla", "mercado", "k")} | {"madre": c["madre"], "nueva": c["nueva"]} for c in celdas()]
    txt = L6.armar("DESC", cs=cs, fric=L6.friccion(c["mercado"] for c in cs))
    fin = "if __name__ == '__main__' and os.environ.get('LOTE_CORRER', '1') == '1':\n    main()\n"
    assert txt.endswith(fin), "cambió el final del cuerpo del lote 6"
    txt = txt[:-len(fin)] + VAR
    viejo = "# EdgeLab: lote 6 de la ronda 2, lectura DESC de ideas baratas T1/T2 sobre futuros NT8 (2026-12-12)."
    assert txt.startswith(viejo)
    txt = txt.replace(viejo, "# EdgeLab: lote 9 de la ronda 2, variantes operables de IBS y temporada de resultados, sólo DESC (2026-12-12).", 1)
    malas = L6.PALABRAS_VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


def kernel() -> str:
    return "# Kernel generado por tools/kaggle_ideas_baratas_variantes_desc_20261212.py kernel --write; no editar a mano.\n" + "# K68: ajusta — empalmes detectados con roll_nt8 (catalogo_condiciones.saltos_por_empalme) y ajustados por suma a nivel sesión; ninguna ventana cruza un empalme\n" + armar()


def cargador(commit: str) -> str:
    """Cuaderno corto: baja el kernel del commit publicado, verifica su sha256 y lo corre."""
    h = hashlib.sha256(kernel().encode()).hexdigest()
    rel = KERNEL.relative_to(ROOT).as_posix()
    return (f"# EdgeLab lote 9 (DESC, variantes): corre el kernel {rel} del commit {commit}.\n"
            "import hashlib, urllib.request\n"
            f"src = urllib.request.urlopen('{REPO_RAW}/{commit}/{rel}', timeout=120).read()\n"
            f"assert hashlib.sha256(src).hexdigest() == '{h}', 'el kernel bajado no es el del commit'\n"
            "exec(compile(src, 'lote9_variantes', 'exec'), {'__name__': '__main__'})\n")


PRIORIDAD = {"IBS": ("IBS_GLOBEX", "IBS_STOP15", "IBS_U20", "IBS_VOLALTA"),
             "TEMPORADA_RESULTADOS": ("TR_GLOBEX", "TR_RTH", "TR_STOP20")}
COMPATIBLE_PROP = {"IBS_GLOBEX", "TR_GLOBEX", "TR_RTH"}


def decidir(celdas_res: list[dict], nominadas: list[str]) -> list[dict]:
    """Regla de `LOTE9_VARIANTES_DESC.md`: pasa a papel del forward una variante por madre y mercado, la primera del orden de
    PRIORIDAD (fijado antes de correr, no por resultado) que esté nominada por BH entre las 34, lea GANA y, si no es compatible con
    prop, mejore a la madre en la diferencia mensual pareada (IC 95 % sobre cero). TR_HERMANO entra por su mercado con la misma
    exigencia (BH y GANA). IBS_SIN_VOLALTA no se elige: con IBS_VOLALTA es la partición del régimen y sólo informa el peso."""
    por = {c["id"]: c for c in celdas_res}
    elegidas = []
    for c in celdas_res:
        if c.get("regla") == "TEMPORADA_RESULTADOS" and c.get("nueva") and c["id"] in nominadas and c.get("lectura") == "GANA":
            elegidas.append(dict(id=c["id"], madre=c["madre"], motivo="mercado hermano nominado y GANA"))
    for madre, orden in PRIORIDAD.items():
        for s in IBS_MERCADOS if madre == "IBS" else ("ES", "RTY"):
            for v in orden:
                c = por.get(f"{v}__{s}")
                if not c or c["id"] not in nominadas or c.get("lectura") != "GANA":
                    continue
                vm = c.get("vs_madre") or {}
                if v not in COMPATIBLE_PROP and not (vm.get("ic95") and vm["ic95"][0] > 0):
                    continue
                elegidas.append(dict(id=c["id"], madre=c["madre"], motivo="compatible con prop" if v in COMPATIBLE_PROP else "mejora a la madre"))
                break
    return elegidas


def _f(v, nd=3):
    return "—" if v is None else f"{v:+.{nd}f}".replace(".", ",")


def leer(res_json: Path, eventos_json: Path, salida: Path = DOCS, nombre: str = "RESULTADO_LOTE9_VARIANTES_DESC") -> dict:
    """Escribe `<nombre>.md` y `<nombre>.json` (resumen por celda, decisión y operaciones de las celdas elegidas)."""
    import numpy as np
    res = json.loads(Path(res_json).read_text(encoding="utf-8"))
    ev = json.loads(Path(eventos_json).read_text(encoding="utf-8"))["eventos"]
    cel = res["celdas"]; nom = res["nominadas_bh"]
    nuevas = [c for c in cel if c["nueva"]]; madres = [c for c in cel if not c["nueva"]]
    n_lect = {k: sum(1 for c in nuevas if c["lectura"] == k) for k in ("GANA", "NO_CONCLUYENTE", "NO_GANA", "SIN_EVENTOS")}
    eleg = decidir(cel, nom)

    def fila(c):
        if c["lectura"] == "SIN_EVENTOS":
            return f"| {c['id']} | {c['eventos']} | — | — | — | — | — | SIN_EVENTOS | — |"
        vm = c.get("vs_madre")
        vms = "—" if not vm else f"{_f(vm['media'])} ({'—' if not vm.get('ic95') else _f(vm['ic95'][0]) + ' a ' + _f(vm['ic95'][1])})"
        return (f"| {c['id']}{' (BH)' if c['id'] in nom else ''} | {c['eventos']} | {c['eventos_mes']:.2f} | {_f(c['x_op'])} | {_f(c['r_mes'])} | "
                f"{c['t']:.2f} | {_f(c['ic90_sharpe'][0], 2)} a {_f(c['ic90_sharpe'][1], 2)} | {c['lectura']} | {vms} |")
    cab = ["| celda | ops | ops/mes | neto R/op | R/mes | t | IC90 Sharpe | lectura | variante − madre, R/mes (IC 95 %) |", "|" + "---|" * 9]
    reg = {}
    for c in nuevas:
        if c["regla"] in ("IBS_VOLALTA", "IBS_SIN_VOLALTA") and c["lectura"] != "SIN_EVENTOS":
            reg.setdefault(c["mercado"], {})[c["regla"]] = c["x_op"]
    xs = np.array([c["x_op"] for c in nuevas if c["lectura"] != "SIN_EVENTOS"])
    ev_mes = sum(c.get("eventos_mes", 0.0) for c in nuevas if c["lectura"] != "SIN_EVENTOS")
    L = ["# Lote 9 de la ronda 2: variantes operables de IBS y temporada de resultados, lectura DESC (2026-12-12)", "",
         "Estado: RESULTADO DESC (EF2) de la familia `IDEAS_BARATAS_VARIANTES_L9` (34 pruebas, contadas en el registro global antes de correr). "
         "REP no se leyó.",
         "North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Plan: `LOTE9_VARIANTES_DESC.md`. Script: "
         "`tools/kaggle_ideas_baratas_variantes_desc_20261212.py`.", "",
         f"Variantes medidas: {len(nuevas)}. Lecturas: GANA {n_lect['GANA']}, NO_CONCLUYENTE {n_lect['NO_CONCLUYENTE']}, NO_GANA "
         f"{n_lect['NO_GANA']}, sin eventos {n_lect['SIN_EVENTOS']}. BH q 0,10 entre las 34: {', '.join(nom) or 'ninguna'}.",
         f"Media igual peso de R neto por operación de las variantes: {_f(float(xs.mean()) if len(xs) else None)}.", "",
         "## Variantes", "", *cab, *[fila(c) for c in sorted(nuevas, key=lambda c: (c["madre"], c["id"]))], "",
         "## Madres (recalculadas en la misma corrida, sólo para la comparación pareada; no son pruebas)", "", *cab,
         *[fila(c) for c in madres], "",
         "## Régimen de volatilidad (sólo informa el peso, no elige)", ""]
    for s, d in sorted(reg.items()):
        L.append(f"- {s}: neto R/op con volatilidad alta {_f(d.get('IBS_VOLALTA'))}, sin volatilidad alta {_f(d.get('IBS_SIN_VOLALTA'))}.")
    L += ["", "## Decisión (regla fijada en el plan)", ""]
    L += [f"- {e['id']} (madre {e['madre']}): {e['motivo']} → papel del forward." for e in eleg] or ["- Ninguna variante cumple: nada pasa al forward desde este lote."]
    L += ["", "Diagnóstico de grilla: no hay grilla elegida por resultado; cada variante cambia una sola cosa de su madre y el orden de "
          "prioridad se fijó antes de correr. La comparación con la madre es pareada por mes en el mismo mercado.", "",
          f"Frecuencia: {ev_mes:.1f} operaciones por mes sumando las variantes con eventos; por celda entre "
          f"{min((c['eventos_mes'] for c in nuevas if c['lectura'] != 'SIN_EVENTOS'), default=0):.2f} y "
          f"{max((c['eventos_mes'] for c in nuevas if c['lectura'] != 'SIN_EVENTOS'), default=0):.2f}.",
          f"Lectura en dos preguntas: ¿gana? {n_lect['GANA']} de {len(nuevas)} variantes con IC90 del Sharpe sobre 0,30 en DESC y "
          f"{n_lect['NO_GANA']} con el techo por debajo; ¿de dónde? la diferencia pareada con su madre dice si la variante agrega algo "
          "o sólo repite el mecanismo de la madre. Confirma el forward, no esta lectura.", ""]
    salida = Path(salida)
    (salida / f"{nombre}.md").write_text("\n".join(L), encoding="utf-8")
    out = dict(lote=res["lote"], cobertura=res["cobertura"], nominadas_bh=nom, elegidas=eleg,
               celdas=[{k: v for k, v in c.items()} for c in cel],
               operaciones_elegidas={e["id"]: ev[e["id"]] for e in eleg})
    (salida / f"{nombre}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    return dict(variantes=len(nuevas), lecturas=n_lect, nominadas=nom, elegidas=[e["id"] for e in eleg])


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "kernel":
        if "--write" in sys.argv:
            KERNEL.write_text(kernel(), encoding="utf-8")
        else:
            sys.exit(0 if KERNEL.exists() and KERNEL.read_text(encoding="utf-8") == kernel() else 1)
    elif len(sys.argv) > 2 and sys.argv[1] == "cargador":
        sys.stdout.write(cargador(sys.argv[2]))
    elif len(sys.argv) > 3 and sys.argv[1] == "leer":
        print(json.dumps(leer(Path(sys.argv[2]), Path(sys.argv[3]), *(Path(a) for a in sys.argv[4:5])), ensure_ascii=False, default=float))
    else:
        sys.stdout.write(armar())
