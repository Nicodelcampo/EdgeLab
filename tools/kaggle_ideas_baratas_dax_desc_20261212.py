#!/usr/bin/env python3
"""Lote 8 de la ronda 2 del generador (2026-12-12): lectura DESC de las 5 celdas DAX de la tanda T1 de «ideas baratas» (IBS en el
cierre de Xetra y las cuatro reglas de 5 sesiones del lote B), sobre el M1 de Dukascopy DEUIDXEUR, en un notebook privado de Kaggle
sobre `nicolasbuttaro/edgelab-dukascopy-deuidxeur`.

No agrega pruebas: las 5 celdas están contadas en `IDEAS_BARATAS_T1` (40) por `docs/research/ideas_baratas_20261212/PREREGISTRO.md`.
Sólo meses DESC de A5 (nunca REP, ni nada desde la sesión del 2026-10-01): el filtro por tramos va en pyarrow antes de pandas. Cómo se
implementa cada regla en el DAX, fijado antes de correr: `docs/research/ideas_baratas_20261212/LOTE8_DESC_DAX.md`.

Reutiliza todo el cuerpo del lote 6 (`kaggle_ideas_baratas_desc_20261212.armar` con `cs` y `fric` propios: mismas reglas, placebos y
lectura por celda); lo único nuevo es el lector de Dukascopy y la sesión de Xetra (09:00–17:30 Europe/Berlin), porque el lector del
lote 6 es de futuros NT8 con sesión CME.

  python tools/kaggle_ideas_baratas_dax_desc_20261212.py > /tmp/lote8.py
  python tools/kaggle_ideas_baratas_dax_desc_20261212.py leer <lote8_resultado.json> <lote8_eventos.json> [carpeta de salida]
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DOCS = ROOT / "docs" / "research" / "ideas_baratas_20261212"

IDS = ("IBS__DAX", "ESTIRADO_REV__DAX", "RACHA_REV__DAX", "EXTREMO10_TEND__DAX", "SHOCK_REV__DAX")
PRECIO_PLAN = 23000          # el mismo precio con el que `ideas_baratas_t1.SPOT_FRIC["DAX"]` declara 1,5 puntos ida y vuelta
ADVERSO = 2.0                # escenario adverso: el doble de la fricción declarada (fijado en LOTE8_DESC_DAX.md antes de correr)


def _modulo_tool(nombre: str):
    spec = importlib.util.spec_from_file_location(f"_{nombre}", Path(__file__).resolve().parent / f"{nombre}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m


L6 = _modulo_tool("kaggle_ideas_baratas_desc_20261212")


def celdas() -> list[dict]:
    """Las 5 celdas DAX de T1, todas elegibles por la puerta de costo, con su regla y tenencia (5 sesiones en el lote B)."""
    ideas = {i["id"]: i for i in json.loads((DOCS / "IDEAS_T1.json").read_text(encoding="utf-8"))["ideas"]}
    out = []
    for k in IDS:
        i = ideas[k]
        assert i["calc"]["decision"] != "COSTO_ALTO" and i["datos"] == "Dukascopy DEUIDXEUR M1" and not i["desc_ya_mirado"], k
        regla = k.split("__")[0]
        assert regla in L6.VENTANA or regla in L6.ESPECIALES, k
        out.append(dict(id=k, tanda="T1", regla=regla, mercado="DAX", k=5))
    return out


def friccion() -> dict:
    """Fricción ida y vuelta en puntos del DAX: la declarada en el pre-registro de T1 (K33) y el doble como escenario adverso."""
    from edgelab.generador_prior import ideas_baratas_t1 as T1
    base = round(T1.SPOT_FRIC["DAX"] * PRECIO_PLAN, 6)
    assert abs(base - 1.5) < 1e-9, base
    return {"DAX": {"base": base, "adverso": base * ADVERSO}}


DAX = r'''
# ---------------------------------------------------------------------- lote 8: DAX de Dukascopy con la sesión de Xetra
ZONA = 'Europe/Berlin'
APERTURA, CIERRE, MIN_IBS = 9 * 60, 17 * 60 + 30, 17 * 60 + 25   # minutos de apertura de vela: 09:00 a 17:29; IBS hasta la de 17:24
MIN_VELAS = 400            # de 510 velas de Xetra; una sesión con menos no es sesión (feriado o hueco del proveedor)

def _cols(names):
    """Nombre de la columna de tiempo y de bid/ask en el parquet (el de `tools/dukascopy_velas_m1.py` o el de la exportación)."""
    t = next(c for c in ('time_utc_ns', 't', 'time_utc', 'timestamp', 'datetime') if c in names)
    pares = [('bid_open', 'bid_high', 'bid_low', 'bid_close', 'ask_open', 'ask_high', 'ask_low', 'ask_close'),
             ('bo', 'bh', 'bl', 'bc', 'ao', 'ah', 'al', 'ac')]
    for p in pares:
        if all(c in names for c in p): return t, p
    p = ('open', 'high', 'low', 'close')
    assert all(c in names for c in p), names
    return t, p

def _corte_utc_ns(f, dias=0):
    """00:00 de Berlín del día f (más `dias`) en ns UTC."""
    return (pd.Timestamp(str(f)) + pd.Timedelta(days=dias)).tz_localize(ZONA).tz_convert('UTC').value

def leer_dax(path, desc):
    sch = pq.read_schema(path); col, precios = _cols(sch.names); typ = sch.field(col).type
    print('columnas', col, precios, str(typ), flush=True)
    escala = 10 ** 9 if col == 't' else 1
    campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini, fin = _corte_utc_ns(a), _corte_utc_ns(b, 1)
        if pa.types.is_timestamp(typ):
            ini = pa.scalar(ini, type=pa.timestamp('ns', tz=typ.tz)).cast(typ); fin = pa.scalar(fin, type=pa.timestamp('ns', tz=typ.tz)).cast(typ)
        else:
            ini = pa.scalar(ini // escala, type=typ); fin = pa.scalar(fin // escala, type=typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    D = pds.dataset(path, format='parquet').to_table(filter=expr, columns=[col, *precios]).to_pandas()
    v = D[col]
    t = pd.DatetimeIndex(v) if pa.types.is_timestamp(typ) else pd.to_datetime(v.to_numpy(np.int64) * escala, unit='ns')
    t = (t.tz_convert('UTC') if t.tz is not None else t.tz_localize('UTC')).tz_convert(ZONA).tz_localize(None)
    X = D[list(precios)].to_numpy(float)
    if len(precios) == 8:
        mid = (X[:, :4] + X[:, 4:]) / 2.0; sp = X[:, 7] - X[:, 3]
    else:
        mid = X; sp = np.full(len(X), np.nan)
    M = pd.DataFrame(dict(o=mid[:, 0], h=mid[:, 1], l=mid[:, 2], c=mid[:, 3], sp=sp), index=t).sort_index()
    M = M[~M.index.duplicated(keep='last')]
    f = (M.index.year * 10000 + M.index.month * 100 + M.index.day).to_numpy()
    m = (M.index.hour * 60 + M.index.minute).to_numpy()
    keep = np.isin(f, np.fromiter(desc, int)) & (m >= APERTURA) & (m < CIERRE)
    M = M[keep]; M['f'] = f[keep]; M['m'] = m[keep]
    assert set(np.unique(M['f'])) <= desc, 'una vela fuera de DESC paso el filtro'
    assert int(M['f'].max()) < 20261001
    return M

def sesiones_dax(M):
    """S con las columnas que esperan las reglas del lote 6: o (09:00), h, l, c (17:30); p930 y c16 son la apertura y el cierre de Xetra."""
    g = M.groupby('f', sort=True)
    n, m0, m1 = g.size(), g['m'].min(), g['m'].max()
    ok = (n >= MIN_VELAS) & (m0 <= APERTURA + 5) & (m1 >= CIERRE - 5)
    S = pd.DataFrame(dict(o=g['o'].first(), h=g['h'].max(), l=g['l'].min(), c=g['c'].last()))[ok]
    S['p930'] = S['o']; S['c16'] = S['c']; S['noche_h'] = np.nan; S['noche_l'] = np.nan
    S['c_crudo'] = S['c']; S['empalme'] = False
    dias = np.array([(CC._fecha(b) - CC._fecha(a)).days for a, b in zip(S.index[:-1], S.index[1:])])
    S['contigua'] = np.r_[False, dias <= CC.HUECO_MAX_DIAS]
    S.index.name = 'fecha'
    return S, dict(dias_con_velas=int(len(n)), sesiones=int(ok.sum()), descartadas=int((~ok).sum()))

def con_ibs_dax(M, S):
    """p1555 es acá el precio de las 17:25 (cierre de la vela de 17:24); rango de 09:00 a 17:25."""
    D = M[M['m'] < MIN_IBS]; g = D.groupby('f')
    T = pd.DataFrame(dict(p1555=g['c'].last(), rh=g['h'].max(), rl=g['l'].min(), ult=g['m'].max())).reindex(S.index)
    T.loc[T['ult'] != MIN_IBS - 1, 'p1555'] = np.nan
    return T.drop(columns='ult')

def spread_dax(M):
    """Spread ask − bid (puntos) en las velas donde se opera: descriptivo, contra los 1,5 puntos ida y vuelta declarados."""
    out = {}
    for nombre, mm in (('apertura_0900', APERTURA), ('ibs_1724', MIN_IBS - 1), ('cierre_1729', CIERRE - 1)):
        s = M.loc[M['m'] == mm, 'sp'].to_numpy(float); s = s[np.isfinite(s)]
        out[nombre] = None if not len(s) else dict(n=int(len(s)), mediana=float(np.median(s)), p90=float(np.quantile(s, 0.9)))
    return out

def main_dax():
    t0 = time.time(); desc = sesiones_desc(); print('sesiones DESC', len(desc), flush=True)
    ps = glob.glob(os.path.join(ENTRADA, '**', 'DEUIDXEUR_m1.parquet'), recursive=True)
    assert ps, 'falta DEUIDXEUR_m1.parquet'
    M = leer_dax(ps[0], desc); S, cob = sesiones_dax(M)
    X = CC.condiciones_mercado(S); atr = atr_previo(S); geometria(S); T = con_ibs_dax(M, S)
    cuenta = pd.Series(S.index // 100).value_counts()
    meses = sorted(int(m) for m, n in cuenta.items() if n >= 10)
    cob.update(velas=int(len(M)), meses=len(meses), primera=int(S.index.min()), ultima=int(S.index.max()), spread=spread_dax(M),
               atr_mediana=float(np.nanmedian(atr)))
    print('DAX', cob, round(time.time() - t0), 's', flush=True)
    del M
    res, s = [], 'DAX'
    for c in CELDAS:
        if c['regla'] in VENTANA:
            ops, aux = reglas_ventana(s, S, X, atr, c['regla'], c['k']); aux['atr'] = atr
            pl = placebo_momento(ops, aux, s)
            lados = np.array([o['lado'] for o in ops], float)
            extra = dict(placebo_momento=pl, pasivo_largo_op=float(aux['pasivo'].mean()) if len(aux['pasivo']) else None,
                         exposicion_equivalente_op=float((lados * aux['pasivo'].mean()).mean()) if len(ops) and len(aux['pasivo']) else None)
            o1, _ = reglas_ventana(s, S, X, atr, c['regla'], 1)
            extra['k1'] = dict(eventos=len(o1), r_mes=float(sum(o['x'] for o in o1) / len(meses)) if o1 else None)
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
    out = dict(lote='IDEAS_BARATAS_DESC_LOTE8_DAX', generado=dt.datetime.utcnow().isoformat(timespec='seconds') + 'Z', bloque='DESC',
               cobertura={s: cob}, celdas=res, nominadas_bh=[r['id'] for r, n in zip(ok, nom) if n],
               media_x_igual_peso=float(np.mean([r['x_op'] for r in ok])) if ok else None, segundos=round(time.time() - t0))
    txt = json.dumps(out, ensure_ascii=False, default=float)
    with open(os.path.join(OUT, 'lote8_resultado.json'), 'w') as fh: fh.write(txt)
    with open(os.path.join(OUT, 'lote8_eventos.json'), 'w') as fh: fh.write(json.dumps(dict(eventos=eventos, mensual=mensual)))
    print('RES_INICIO'); print(txt); print('RES_FIN')

if __name__ == '__main__' and os.environ.get('LOTE_CORRER', '1') == '1':
    main_dax()
'''


def armar() -> str:
    txt = L6.armar("DESC", cs=celdas(), fric=friccion())
    fin = "if __name__ == '__main__' and os.environ.get('LOTE_CORRER', '1') == '1':\n    main()\n"
    assert txt.endswith(fin), "cambió el final del cuerpo del lote 6"
    txt = txt[:-len(fin)] + DAX
    viejo = "# EdgeLab: lote 6 de la ronda 2, lectura DESC de ideas baratas T1/T2 sobre futuros NT8 (2026-12-12)."
    assert txt.startswith(viejo)
    txt = txt.replace(viejo, "# EdgeLab: lote 8 de la ronda 2, lectura DESC de las celdas DAX de ideas baratas T1 (Dukascopy, 2026-12-12).", 1)
    malas = L6.PALABRAS_VEDADAS.findall(txt)
    if malas:
        raise SystemExit(f"el script menciona palabras que el puente rechaza: {sorted(set(malas))}")
    return txt


KERNEL = Path(__file__).resolve().parent / "kaggle_grilla" / "ideas_baratas_lote8_dax_main.py"
REPO_RAW = "https://raw.githubusercontent.com/Nicodelcampo/EdgeLab"


def kernel() -> str:
    """El script con la cabecera de kernel generado: se commitea y el cuaderno lo baja del commit (no se pega a mano)."""
    return ("# Kernel generado por tools/kaggle_ideas_baratas_dax_desc_20261212.py kernel --write; no editar a mano.\n"
            "# K68: excluye — el cuerpo del lote 6 no opera ninguna ventana con un empalme de contrato (saltos_por_empalme de roll_nt8); el DAX de Dukascopy es un índice continuo, sin contratos.\n" + L6.sin_scipy(armar()))


def cargador(commit: str) -> str:
    """Cuaderno de pocas líneas: baja el kernel del commit publicado, verifica su sha256 y lo corre."""
    import hashlib
    h = hashlib.sha256(kernel().encode()).hexdigest()
    rel = KERNEL.relative_to(KERNEL.parents[2]).as_posix()
    return (f"# EdgeLab lote 8 (DESC, DAX): corre el kernel {rel} del commit {commit}.\n"
            "import hashlib, urllib.request\n"
            f"src = urllib.request.urlopen('{REPO_RAW}/{commit}/{rel}', timeout=120).read()\n"
            f"assert hashlib.sha256(src).hexdigest() == '{h}', 'el kernel bajado no es el del commit'\n"
            "exec(compile(src, 'lote8_dax', 'exec'), {'__name__': '__main__'})\n")


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "kernel":
        if "--write" in sys.argv:
            KERNEL.write_text(kernel(), encoding="utf-8")
        else:
            sys.exit(0 if KERNEL.exists() and KERNEL.read_text(encoding="utf-8") == kernel() else 1)
    elif len(sys.argv) > 2 and sys.argv[1] == "cargador":
        sys.stdout.write(cargador(sys.argv[2]))
    elif len(sys.argv) > 1 and sys.argv[1] == "leer":
        print(json.dumps(L6.leer(Path(sys.argv[2]), Path(sys.argv[3]), *(Path(a) for a in sys.argv[4:5]), nombre="RESULTADO_LOTE8_DESC_DAX",
                                 titulo="Lote 8 de la ronda 2: celdas DAX de ideas baratas T1 (Dukascopy), lectura DESC (2026-12-12)",
                                 plan="LOTE8_DESC_DAX.md", script="tools/kaggle_ideas_baratas_dax_desc_20261212.py"), ensure_ascii=False, default=float))
    else:
        sys.stdout.write(armar())
