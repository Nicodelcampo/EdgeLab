# EdgeLab: mapa de potencia y N efectivo por clase (calibracion del proceso, 2026-12-11).
# Generado por tools/kaggle_mapa_potencia_20261211.py; no editar a mano.
_T=[20060103,20060629,20060904,20060928,20070202,20070329,20070502,20070629,20070801,20070831,20071001,20071030,20071204,20071231,20080201,20080429,20080702,20080731,20080901,20081127,20090303,20090430,20090702,20090731,20090901,20091231,20100302,20100330,20100504,20100528,20100702,20100930,20101101,20110428,20110602,20110830,20120102,20120131,20120301,20120329,20120502,20120731,20121102,20121231,20130304,20130329,20130604,20131030,20131203,20140131,20140501,20140627,20140902,20150226,20150402,20150731,20151102,20151127,20160104,20160128,20160302,20160331,20160502,20160629,20160802,20161028,20170102,20170130,20170403,20170830,20171201,20180131,20180301,20180329,20180601,20180830,20181002,20181030,20181204,20181228,20190204,20190429,20190604,20190731,20191002,20191129,20200101,20200131,20200302,20200330,20200504,20200630,20200803,20201029,20210104,20210128,20210302,20210331,20210503,20210629,20210803,20210930,20211101,20211129,20220104,20220330,20220503,20220728,20221101,20221129,20230302,20230331,20230501,20230530,20230704,20231031,20231201,20240229,20240502,20240530,20240702,20240731,20241002,20241231,20250203,20250430,20250602,20250828,20251104,20251127,20260203,20260330,20260504,20260529,20260701,20260731]
TRAMOS=[_T[i:i+2] for i in range(0,len(_T),2)]
CLASE = {"ES": "Equity_US", "NQ": "Equity_US", "YM": "Equity_US", "RTY": "Equity_US", "EMD": "Equity_US", "ZN": "Rates", "ZB": "Rates", "6E": "FX", "6B": "FX", "GC": "Metals", "SI": "Metals", "HG": "Metals", "CL": "Energy", "NG": "Energy"}
SRC_ROLL = r'''
from __future__ import annotations
import numpy as np
import pandas as pd
TRIMESTRAL = (3, 6, 9, 12)
CALENDARIO = {**{s: (TRIMESTRAL, (4, 18)) for s in ('ES', 'NQ', 'YM', 'RTY', 'EMD', '6E', '6B', '6J', '6A')}, **{s: ((2, 5, 8, 11), (18, 31)) for s in ('ZB', 'ZN', 'ZF', 'ZT')}, 'GC': ((1, 3, 5, 7, 9, 11), (18, 31)), **{s: ((2, 4, 6, 8, 11), (18, 31)) for s in ('SI', 'HG')}, 'CL': (tuple(range(1, 13)), (5, 25)), 'NG': (tuple(range(1, 13)), (18, 31))}
K_MEDIANA = 4.0

def reaperturas(D: pd.DataFrame, pausa_min: int=30) -> pd.DataFrame:
    t = D.index
    dt = np.diff(t.values)
    i = np.flatnonzero(dt >= np.timedelta64(pausa_min, 'm')) + 1
    horas = dt[i - 1] / np.timedelta64(1, 'h')
    salto = D['o'].to_numpy()[i] - D['c'].to_numpy()[i - 1]
    ti = pd.DatetimeIndex(t[i])
    minuto = ti.hour * 60 + ti.minute
    habitual = pd.Series(minuto[horas < 3]).groupby(ti.year[horas < 3]).agg(lambda x: x.mode().iloc[0])
    hab = habitual.reindex(ti.year).ffill().bfill().to_numpy()
    fuera_de_hora = np.abs((minuto - hab + 720) % 1440 - 720) >= 120
    tipo = np.where(horas < 3, 'corta', np.where(fuera_de_hora & (horas >= 4), 'anomala', np.where(horas >= 22, 'larga', 'otra')))
    return pd.DataFrame({'i': i, 'salto': salto, 'horas': horas, 'tipo': tipo}, index=t[i])
'''
import datetime as dt, glob, json, os, sys, types
from math import sqrt
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq
from scipy import stats

def _modulo(nombre, src):
    m = types.ModuleType(nombre)
    sys.modules[nombre] = m
    exec(compile(src, nombre, 'exec'), m.__dict__)
    return m
for p in ('edgelab', 'edgelab.metasimu'):
    sys.modules.setdefault(p, types.ModuleType(p))
R = _modulo('edgelab.metasimu.roll_nt8', SRC_ROLL)
SEMILLA = 20261211
OUT = os.environ.get('SALIDA', '/kaggle/working')
ENTRADA = os.environ.get('ENTRADA', '/kaggle/input')
REPS = int(os.environ.get('REPS', '1000'))

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100)
        h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5:
                out.add(int(d.strftime('%Y%m%d')))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)

def fecha_operativa(idx):
    t = idx + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy()

def leer(path, desc):
    sch = pq.read_schema(path)
    meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else idx[0] if idx else None
    typ = sch.field(col).type
    campo = pds.field(col)
    expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ)
        fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin)
        expr = e if expr is None else expr | e
    D = pds.dataset(path, format='parquet').to_table(filter=expr, columns=[c for c in (col, 'open', 'high', 'low', 'close') if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None:
        t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = M[np.isin(fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    assert set(np.unique(fecha_operativa(M.index))) <= desc, 'una vela fuera de DESC paso el filtro'
    return M

def sesiones_con_roll(M, s):
    meses, (d0, d1) = R.CALENDARIO[s]
    r = R.reaperturas(M)
    r = r[r['horas'] < 96]
    med = float(np.median(np.abs(r.loc[r['tipo'] == 'larga', 'salto']))) if (r['tipo'] == 'larga').any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v['tipo'] == 'anomala') | (v['tipo'] == 'larga') & (v['salto'].abs() >= R.K_MEDIANA * (med or 1e-12))]
    return set(fecha_operativa(pd.DatetimeIndex(sosp.index)).tolist())

def siguiente_desc(desc):
    orden = sorted(desc)
    prev = {}
    for a, b in zip(orden[:-1], orden[1:]):
        da = dt.date(a // 10000, a // 100 % 100, a % 100)
        db = dt.date(b // 10000, b // 100 % 100, b % 100)
        habiles = sum((1 for k in range(1, (db - da).days) if (da + dt.timedelta(days=k)).weekday() < 5))
        if habiles <= 1 and (db - da).days < 6:
            prev[b] = a
    return prev

def z_diario(M, s, desc, prev):
    f = fecha_operativa(M.index)
    c = pd.Series(M['c'].to_numpy(), index=f).groupby(level=0).last()
    roll = sesiones_con_roll(M, s)
    r = {}
    for b, v in c.items():
        a = prev.get(b)
        if a is None or a not in c.index or b in roll:
            continue
        r[b] = v / c[a] - 1.0
    r = pd.Series(r).sort_index()
    vol = r.rolling(20, min_periods=15).std().shift(1)
    return ((r / vol).replace([np.inf, -np.inf], np.nan).dropna(), r)

def n_efectivo(C):
    C = np.asarray(C, float)
    C = np.nan_to_num(C)
    lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum()) if (lam ** 2).sum() > 0 else float('nan')

def canasta_info(Z, cols):
    X = Z[cols]
    C = X.corr(min_periods=250).to_numpy()
    comp = X.dropna()
    g = float(comp.var(ddof=1).mean() / comp.mean(axis=1).var(ddof=1)) if len(comp) > 30 else float('nan')
    rho = C[np.triu_indices(len(cols), 1)] if len(cols) > 1 else np.array([])
    return dict(mercados=cols, n_efectivo=n_efectivo(C) if len(cols) > 1 else 1.0, ganancia_varianza=g if len(cols) > 1 else 1.0, rho_media=float(np.nanmean(rho)) if len(rho) else None, dias_completos=int(len(comp)))

def potencia(Z, cols_canasta, cols_efecto, frec_mes, d, meses, rng, reps):
    fechas = Z.index.to_numpy()
    mes_de = fechas // 100
    por_mes = {m: fechas[mes_de == m] for m in meses}
    det = 0
    sh = []
    for _ in range(reps):
        ev = []
        for m in meses:
            pool = por_mes[m]
            if not len(pool):
                continue
            k = rng.poisson(frec_mes)
            if k:
                ev.extend(rng.choice(pool, size=min(k, len(pool)), replace=False))
        if len(ev) < 6:
            continue
        ev = np.array(sorted(ev))
        X = Z.loc[ev, cols_canasta].to_numpy(copy=True)
        signo = rng.choice((-1.0, 1.0), len(ev))[:, None]
        X = X * signo
        if cols_efecto:
            mask = np.isin(np.array(cols_canasta), np.array(cols_efecto))
            X[:, mask] += d
        b = np.nanmean(X, axis=1)
        ok = np.isfinite(b)
        s = pd.Series(b[ok], index=ev[ok] // 100).groupby(level=0).sum().reindex(meses, fill_value=0.0).to_numpy()
        sd = s.std(ddof=1)
        if sd <= 0:
            continue
        t = s.mean() / sd * sqrt(len(s))
        det += t > stats.t.ppf(0.95, len(s) - 1)
        sh.append(s.mean() / sd * sqrt(12))
    return dict(potencia=det / reps, sharpe_anual_mediano=float(np.median(sh)) if sh else None)

def main():
    t0 = dt.datetime.now(dt.timezone.utc)
    arch = glob.glob(ENTRADA + '/**/*_M1_nonadj_utc.parquet', recursive=True)
    if not arch:
        raise SystemExit('no encuentro los parquet M1 en ' + ENTRADA)
    base = os.path.dirname(arch[0])
    desc = sesiones_desc()
    prev = siguiente_desc(desc)
    print('sesiones DESC', len(desc), flush=True)
    Zs, Rs = ({}, {})
    for s in CLASE:
        p = os.path.join(base, f'{s}_M1_nonadj_utc.parquet')
        if not os.path.exists(p):
            print('falta', s, flush=True)
            continue
        M = leer(p, desc)
        z, r = z_diario(M, s, desc, prev)
        Zs[s] = z
        Rs[s] = r
        print(s, len(M), 'velas,', len(z), 'dias', flush=True)
        del M
    Z = pd.DataFrame(Zs).sort_index()
    Z = Z[Z.index >= 20080101]
    assert set(Z.index) <= desc
    Z = Z.clip(-8, 8)
    clases = sorted(set((CLASE[s] for s in Z.columns)))
    canastas = {f'clase:{c}': [s for s in Z.columns if CLASE[s] == c] for c in clases}
    canastas['todas'] = list(Z.columns)
    canastas['una_por_clase'] = [next((s for s in Z.columns if CLASE[s] == c)) for c in clases]
    info = {k: canasta_info(Z, v) for k, v in canastas.items()}
    corr = Z.corr(min_periods=250).round(3)
    meses = sorted({f // 100 for f in Z.index})
    rng = np.random.default_rng(SEMILLA)
    pot = []
    escenarios = []
    for frec in (0.4, 1.0, 4.0, 20.0):
        for d in (0.05, 0.1, 0.2):
            for s in ('NQ', '6E', 'CL', 'GC', 'ZN'):
                escenarios.append(('un_mercado:' + s, [s], [s], frec, d))
            for c in clases:
                cols = canastas[f'clase:{c}']
                if len(cols) > 1:
                    escenarios.append((f'misma_clase:{c}', cols, cols, frec, d))
            escenarios.append(('todas_efecto_en_todas', canastas['todas'], canastas['todas'], frec, d))
            escenarios.append(('todas_efecto_solo_Equity', canastas['todas'], canastas['clase:Equity_US'], frec, d))
            escenarios.append(('todas_efecto_solo_FX', canastas['todas'], canastas['clase:FX'], frec, d))
            escenarios.append(('nulo_todas', canastas['todas'], [], frec, d))
    for nombre, cols, efc, frec, d in escenarios:
        r = potencia(Z, cols, efc, frec, d, meses, rng, REPS if frec < 10 else REPS // 2)
        pot.append(dict(escenario=nombre, eventos_por_mes=frec, efecto_desvios=d, **r))
        print(nombre, frec, d, r, flush=True)
    out = dict(sesiones_desc=len(desc), dias=int(len(Z)), meses=len(meses), desde=int(Z.index.min()), hasta=int(Z.index.max()), canastas=info, correlacion=corr.to_dict(), potencia=pot, reps=REPS, segundos=(dt.datetime.now(dt.timezone.utc) - t0).total_seconds())
    txt = json.dumps(out, indent=1, ensure_ascii=False, default=float)
    open(os.path.join(OUT, 'MAPA_POTENCIA.json'), 'w', encoding='utf-8').write(txt)
    print('MAPA_JSON_INICIO')
    print(txt)
    print('MAPA_JSON_FIN')
if __name__ == '__main__':
    main()
