# Kernel generado por tools/kaggle_ideas_baratas_variantes_desc_20261212.py kernel --write; no editar a mano.
# K68: excluye — el cuerpo del lote 6 no opera ninguna ventana con un empalme de contrato (saltos_por_empalme de roll_nt8).
# EdgeLab: lote 9 de la ronda 2, variantes operables de IBS y temporada de resultados, sólo DESC (2026-12-12).
# Generado por tools/kaggle_catalogo_condiciones_20261212.py; no editar a mano.
TRAMOS = [[20060103,20060629],[20060904,20060928],[20070202,20070329],[20070502,20070629],[20070801,20070831],[20071001,20071030],[20071204,20071231],[20080201,20080429],[20080702,20080731],[20080901,20081127],[20090303,20090430],[20090702,20090731],[20090901,20091231],[20100302,20100330],[20100504,20100528],[20100702,20100930],[20101101,20110428],[20110602,20110830],[20120102,20120131],[20120301,20120329],[20120502,20120731],[20121102,20121231],[20130304,20130329],[20130604,20131030],[20131203,20140131],[20140501,20140627],[20140902,20150226],[20150402,20150731],[20151102,20151127],[20160104,20160128],[20160302,20160331],[20160502,20160629],[20160802,20161028],[20170102,20170130],[20170403,20170830],[20171201,20180131],[20180301,20180329],[20180601,20180830],[20181002,20181030],[20181204,20181228],[20190204,20190429],[20190604,20190731],[20191002,20191129],[20200101,20200131],[20200302,20200330],[20200504,20200630],[20200803,20201029],[20210104,20210128],[20210302,20210331],[20210503,20210629],[20210803,20210930],[20211101,20211129],[20220104,20220330],[20220503,20220728],[20221101,20221129],[20230302,20230331],[20230501,20230530],[20230704,20231031],[20231201,20240229],[20240502,20240530],[20240702,20240731],[20241002,20241231],[20250203,20250430],[20250602,20250828],[20251104,20251127],[20260203,20260330],[20260504,20260529],[20260701,20260731]]
SRC_ROLL = r'''
from __future__ import annotations
import numpy as np
import pandas as pd
TRIMESTRAL = (3, 6, 9, 12)
CALENDARIO = {**{s: (TRIMESTRAL, (4, 18)) for s in ('ES', 'NQ', 'YM', 'RTY', 'EMD', '6E', '6B', '6J', '6A', 'NKD')}, **{s: ((2, 5, 8, 11), (18, 31)) for s in ('ZB', 'ZN', 'ZF', 'ZT')}, 'GC': ((1, 3, 5, 7, 9, 11), (18, 31)), **{s: ((2, 4, 6, 8, 11), (18, 31)) for s in ('SI', 'HG')}, 'CL': (tuple(range(1, 13)), (5, 25)), 'NG': (tuple(range(1, 13)), (18, 31))}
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
SRC_CATALOGO = r'''
from __future__ import annotations
import datetime as _dt
import numpy as np
import pandas as pd
VERSION = 'catalogo_condiciones_v1_20261212'
HUECO_MAX_DIAS = 5
VENTANA_ATR = 20
VENTANA_NIVEL = 10
VENTANA_PCTL = 250
MIN_PCTL = 120
MIN_SESIONES_MES = 15
CLASE = {**{s: 'Equity_US' for s in ('ES', 'NQ', 'YM', 'RTY', 'EMD')}, **{s: 'Rates' for s in ('ZN', 'ZB')}, **{s: 'FX' for s in ('6E', '6B')}, **{s: 'Metals' for s in ('GC', 'SI', 'HG')}, **{s: 'Energy' for s in ('CL', 'NG')}}

def _c(categoria, momento, mecanismo, justificacion, como_refutar, **parametros):
    return dict(categoria=categoria, momento=momento, mecanismo=mecanismo, justificacion_economica=justificacion, como_refutar=como_refutar, parametros=parametros)
_REF_FREC = ''
CONDICIONES = {'cal_fomc': _c('evento_macro', 'calendario', 'día de decisión de tasas de la Fed', '', ''), 'cal_pre_fomc': _c('evento_macro', 'calendario', 'sesión hábil anterior a la decisión de la Fed', '', ''), 'cal_cpi': _c('evento_macro', 'calendario', 'día de publicación del IPC de EE.UU.', '', ''), 'cal_nfp': _c('evento_macro', 'calendario', 'día del informe de empleo (NFP)', '', ''), 'cal_tier1': _c('evento_macro', 'calendario', 'día con cualquier dato de primer nivel del calendario canónico', '', ''), 'cal_tier1_0830': _c('evento_macro', 'calendario', 'día con dato de primer nivel a las 08:30 NY', '', ''), 'cal_opex': _c('calendario', 'calendario', 'tercer viernes del mes (vencimiento mensual de opciones)', '', ''), 'cal_semana_opex': _c('calendario', 'calendario', 'lunes a viernes de la semana del vencimiento mensual', '', ''), 'cal_vto_trimestral': _c('calendario', 'calendario', 'semana del vencimiento trimestral (mar, jun, sep, dic)', '', ''), 'cal_fin_mes': _c('calendario', 'calendario', 'últimos 2 días hábiles del mes', '', ''), 'cal_inicio_mes': _c('calendario', 'calendario', 'primeros 2 días hábiles del mes', '', ''), 'cal_lunes': _c('calendario', 'calendario', 'lunes', '', ''), 'cal_viernes': _c('calendario', 'calendario', 'viernes', '', ''), 'vol_alta': _c('regimen_vol', 'cierre_previo', 'ATR20/precio sobre el percentil 80 de las 250 sesiones previas', '', '', ventana=VENTANA_ATR, pctl=80, historia=VENTANA_PCTL, minimo=MIN_PCTL), 'vol_baja': _c('regimen_vol', 'cierre_previo', 'ATR20/precio bajo el percentil 20 de las 250 sesiones previas', '', '', ventana=VENTANA_ATR, pctl=20, historia=VENTANA_PCTL, minimo=MIN_PCTL), 'vol_sube': _c('regimen_vol', 'cierre_previo', 'ATR5/ATR20 > 1,3', '', '', corta=5, larga=VENTANA_ATR, umbral=1.3), 'compresion_nr7': _c('regimen_vol', 'cierre_previo', 'rango de d-1 es el menor de las últimas 7 sesiones contiguas', '', '', ventana=7), 'expansion_rango': _c('regimen_vol', 'cierre_previo', 'rango de d-1 > 2 × ATR20 previo', '', '', multiplo=2.0), 'max_10': _c('posicion', 'cierre_previo', 'cierre de d-1 en máximo de 10 sesiones contiguas', '', '', ventana=VENTANA_NIVEL), 'min_10': _c('posicion', 'cierre_previo', 'cierre de d-1 en mínimo de 10 sesiones contiguas', '', '', ventana=VENTANA_NIVEL), 'racha_3': _c('posicion', 'cierre_previo', 'tres cierres seguidos en la misma dirección (d-3..d-1)', '', ''), 'lejos_media': _c('posicion', 'cierre_previo', '|cierre d-1 − media de 10| > 1,5 × ATR20', '', '', ventana=VENTANA_NIVEL, multiplo=1.5), 'cierre_extremo': _c('posicion', 'cierre_previo', 'cierre de d-1 en el 10 % superior o inferior de su rango', '', '', banda=0.1), 'gap_grande': _c('apertura_ny', 'apertura_ny', '|precio 09:30 − cierre 16:00 previo| > 0,5 × ATR20', '', '', multiplo=0.5), 'abre_fuera_rango': _c('apertura_ny', 'apertura_ny', 'precio 09:30 fuera del rango completo de d-1', '', ''), 'noche_estrecha': _c('apertura_ny', 'apertura_ny', 'rango nocturno (18:00–09:30)/ATR20 bajo el percentil 20 de 120 previas', '', '', pctl=20, historia=120, minimo=60), 'vix_alto': _c('regimen_vol', 'cierre_previo', 'VIX del cierre previo sobre el percentil 80 de los 252 días previos', '', '', pctl=80, historia=252, minimo=120), 'vix_invertido': _c('regimen_vol', 'cierre_previo', 'VIX9D > VIX en el cierre previo (curva invertida en el tramo corto)', '', '')}
COMUNES = tuple((k for k, v in CONDICIONES.items() if v['momento'] == 'calendario' or k.startswith('vix_')))
POR_MERCADO = tuple((k for k in CONDICIONES if k not in COMUNES))

def fecha_operativa(idx) -> np.ndarray:
    t = pd.DatetimeIndex(idx) + pd.Timedelta(hours=6)
    return (t.year * 10000 + t.month * 100 + t.day).to_numpy()

def _fecha(f: int) -> _dt.date:
    return _dt.date(f // 10000, f // 100 % 100, f % 100)

def resumen_sesiones(M: pd.DataFrame, saltos_empalme: dict | None=None) -> pd.DataFrame:
    if not len(M):
        return pd.DataFrame(columns=['o', 'h', 'l', 'c', 'p930', 'c16', 'noche_h', 'noche_l', 'c_crudo', 'contigua', 'empalme'])
    idx = pd.DatetimeIndex(M.index)
    f = fecha_operativa(idx)
    minuto = idx.hour * 60 + idx.minute
    D = pd.DataFrame(dict(f=f, o=M['o'].to_numpy(float), h=M['h'].to_numpy(float), l=M['l'].to_numpy(float), c=M['c'].to_numpy(float), m=np.asarray(minuto)))
    noche = (D['m'] >= 18 * 60) | (D['m'] <= 9 * 60 + 30)
    hasta16 = (D['m'] >= 18 * 60) | (D['m'] <= 16 * 60)
    g = D.groupby('f', sort=True)
    S = pd.DataFrame(dict(o=g['o'].first(), h=g['h'].max(), l=g['l'].min(), c=g['c'].last()))
    Dn = D[noche].groupby('f')
    S['p930'] = Dn['c'].last()
    S['noche_h'] = Dn['h'].max()
    S['noche_l'] = Dn['l'].min()
    S['c16'] = D[hasta16].groupby('f')['c'].last()
    rth = D[(D['m'] > 9 * 60 + 30) & (D['m'] <= 16 * 60)].groupby('f').size()
    S.loc[~S.index.isin(rth.index), ['p930', 'c16']] = np.nan
    S['c_crudo'] = S['c']
    S['empalme'] = False
    offs = np.zeros(len(S))
    if saltos_empalme:
        fechas = S.index.to_numpy()
        for fe, salto in saltos_empalme.items():
            j = np.searchsorted(fechas, int(fe))
            if j < len(fechas) and fechas[j] == int(fe):
                offs[:j] += float(salto)
                S.iloc[j, S.columns.get_loc('empalme')] = True
    for col in ('o', 'h', 'l', 'c', 'p930', 'c16', 'noche_h', 'noche_l'):
        S[col] = S[col].to_numpy(float) + offs
    dias = np.array([(_fecha(b) - _fecha(a)).days for a, b in zip(S.index[:-1], S.index[1:])])
    S['contigua'] = np.r_[False, dias <= HUECO_MAX_DIAS]
    S.index.name = 'fecha'
    return S

def saltos_por_empalme(M: pd.DataFrame, simbolo: str, R) -> dict:
    meses, (d0, d1) = R.CALENDARIO[simbolo]
    r = R.reaperturas(M)
    r = r[r['horas'] < 96]
    larga = r['tipo'] == 'larga'
    med = float(np.median(np.abs(r.loc[larga, 'salto']))) if larga.any() else 0.0
    v = r[r.index.month.isin(meses) & (r.index.day >= d0) & (r.index.day <= d1)]
    sosp = v[(v['tipo'] == 'anomala') | (v['tipo'] == 'larga') & (v['salto'].abs() >= R.K_MEDIANA * (med or 1e-12))]
    out = {}
    for t, s in zip(pd.DatetimeIndex(sosp.index), sosp['salto'].to_numpy(float)):
        fe = int(fecha_operativa(pd.DatetimeIndex([t]))[0])
        if abs(s) > abs(out.get(fe, 0.0)):
            out[fe] = s
    return out

def _pctl_previo(x: np.ndarray, ventana: int, minimo: int) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan)
    for k in range(n):
        if not np.isfinite(x[k]):
            continue
        h = x[max(0, k - ventana):k]
        h = h[np.isfinite(h)]
        if len(h) >= minimo:
            out[k] = 100.0 * (np.sum(h < x[k]) + 0.5 * np.sum(h == x[k])) / len(h)
    return out

def _bloques(S: pd.DataFrame) -> np.ndarray:
    return np.cumsum(~S['contigua'].to_numpy(bool))

def _ventana_contigua(x: np.ndarray, bloque: np.ndarray, w: int, func) -> np.ndarray:
    n = len(x)
    out = np.full(n, np.nan)
    for k in range(w - 1, n):
        if bloque[k - w + 1] == bloque[k]:
            seg = x[k - w + 1:k + 1]
            if np.all(np.isfinite(seg)):
                out[k] = func(seg)
    return out

def _previo(x: np.ndarray) -> np.ndarray:
    return np.r_[np.nan, x[:-1]]

def _bool(cond, valido) -> np.ndarray:
    out = np.where(cond, 1.0, 0.0)
    out[~np.asarray(valido, bool)] = np.nan
    return out

def condiciones_mercado(S: pd.DataFrame) -> pd.DataFrame:
    n = len(S)
    o, h, l, c = (S[k].to_numpy(float) for k in ('o', 'h', 'l', 'c'))
    c_crudo = S['c_crudo'].to_numpy(float)
    contigua = S['contigua'].to_numpy(bool)
    bloque = _bloques(S)
    c_prev = _previo(c)
    rango = h - l
    tr = np.where(contigua & np.isfinite(c_prev), np.maximum(h, c_prev) - np.minimum(l, c_prev), rango)
    trs = pd.Series(tr)
    atr20_hasta = trs.rolling(VENTANA_ATR, min_periods=15).mean().to_numpy()
    atr5_hasta = trs.rolling(5, min_periods=5).mean().to_numpy()
    atr20 = _previo(atr20_hasta)
    atr5 = _previo(atr5_hasta)
    voln = atr20 / _previo(c_crudo)
    pv = _pctl_previo(voln, VENTANA_PCTL, MIN_PCTL)
    X = {}
    X['vol_alta'] = _bool(pv > 80, np.isfinite(pv))
    X['vol_baja'] = _bool(pv < 20, np.isfinite(pv))
    r = atr5 / atr20
    X['vol_sube'] = _bool(r > 1.3, np.isfinite(r))
    nr7 = _ventana_contigua(rango, bloque, 7, lambda s: float(s[-1] <= s.min()))
    X['compresion_nr7'] = _bool(_previo(nr7) == 1.0, np.isfinite(_previo(nr7)))
    atr20_d2 = _previo(atr20)
    rng_prev = _previo(rango)
    X['expansion_rango'] = _bool(rng_prev > 2.0 * atr20_d2, np.isfinite(rng_prev) & np.isfinite(atr20_d2))
    mx = _ventana_contigua(c, bloque, VENTANA_NIVEL, lambda s: float(s[-1] >= s.max()))
    mn = _ventana_contigua(c, bloque, VENTANA_NIVEL, lambda s: float(s[-1] <= s.min()))
    X['max_10'] = _bool(_previo(mx) == 1.0, np.isfinite(_previo(mx)))
    X['min_10'] = _bool(_previo(mn) == 1.0, np.isfinite(_previo(mn)))
    dif = np.r_[np.nan, np.diff(c)]
    dif[~contigua] = np.nan
    sg = np.sign(dif)
    rch = _ventana_contigua(sg, bloque, 3, lambda s: float(abs(s.sum()) == 3))
    X['racha_3'] = _bool(_previo(rch) == 1.0, np.isfinite(_previo(rch)))
    sma = _ventana_contigua(c, bloque, VENTANA_NIVEL, np.mean)
    lej = np.abs(c - sma) > 1.5 * atr20_hasta
    X['lejos_media'] = _bool(_previo(lej.astype(float)) == 1.0, _previo(np.isfinite(sma) & np.isfinite(atr20_hasta)) == 1.0)
    pos = np.where(rango > 0, (c - l) / np.where(rango > 0, rango, 1.0), np.nan)
    pp = _previo(pos)
    X['cierre_extremo'] = _bool((pp >= 0.9) | (pp <= 0.1), np.isfinite(pp))
    p930 = S['p930'].to_numpy(float)
    c16p = _previo(S['c16'].to_numpy(float))
    ok_gap = contigua & np.isfinite(p930) & np.isfinite(c16p) & np.isfinite(atr20)
    X['gap_grande'] = _bool(np.abs(p930 - c16p) > 0.5 * atr20, ok_gap)
    hp, lp = (_previo(h), _previo(l))
    ok_fr = contigua & np.isfinite(p930) & np.isfinite(hp)
    X['abre_fuera_rango'] = _bool((p930 > hp) | (p930 < lp), ok_fr)
    noche = (S['noche_h'].to_numpy(float) - S['noche_l'].to_numpy(float)) / atr20
    noche[~np.isfinite(p930)] = np.nan
    pn = _pctl_previo(noche, 120, 60)
    X['noche_estrecha'] = _bool(pn < 20, np.isfinite(pn))
    return pd.DataFrame(X, index=S.index)

def _tercer_viernes(y: int, m: int) -> _dt.date:
    d = _dt.date(y, m, 1)
    return d + _dt.timedelta(days=(4 - d.weekday()) % 7 + 14)

def _habiles_del_mes(y: int, m: int) -> list:
    d = _dt.date(y, m, 1)
    out = []
    while d.month == m:
        if d.weekday() < 5:
            out.append(d)
        d += _dt.timedelta(days=1)
    return out

def _fecha_ny(t_utc_s: int) -> int:
    t = _dt.datetime(1970, 1, 1) + _dt.timedelta(seconds=int(t_utc_s))
    y = t.year
    ini = _dt.datetime(y, 3, 8) + _dt.timedelta(days=(6 - _dt.date(y, 3, 8).weekday()) % 7, hours=7)
    fin = _dt.datetime(y, 11, 1) + _dt.timedelta(days=(6 - _dt.date(y, 11, 1).weekday()) % 7, hours=6)
    off = -4 if ini <= t < fin else -5
    tl = t + _dt.timedelta(hours=off)
    return (tl.year * 10000 + tl.month * 100 + tl.day, tl.hour * 60 + tl.minute)
FOMC, IPC, NFP, TIER1, TIER1_0830 = (1, 2, 4, 8, 16)

def marcas_por_dia(eventos, tier1=()) -> dict:
    out: dict = {}
    for t, k, _ in eventos:
        fe, mi = _fecha_ny(t)
        m = (FOMC if k == 'FOMC_DECISION' else 0) | (IPC if k == 'CPI' else 0) | (NFP if k == 'NFP_EMPLOYMENT_SITUATION' else 0)
        if k in tier1:
            m |= TIER1 | (TIER1_0830 if mi == 8 * 60 + 30 else 0)
        if m:
            out[fe] = out.get(fe, 0) | m
    return out

def condiciones_calendario(fechas, eventos=(), tier1=(), marcas: dict | None=None) -> pd.DataFrame:
    fechas = np.asarray(sorted(set((int(f) for f in fechas))), np.int64)
    if marcas is None:
        marcas = marcas_por_dia(eventos, tier1)
    pre_fomc = set()
    for fe in (f for f, m in marcas.items() if m & FOMC):
        d = _fecha(fe) - _dt.timedelta(days=1)
        while d.weekday() >= 5:
            d -= _dt.timedelta(days=1)
        pre_fomc.add(d.year * 10000 + d.month * 100 + d.day)
    X = {k: np.zeros(len(fechas)) for k in COMUNES if not k.startswith('vix_')}
    for i, fe in enumerate(fechas):
        d = _fecha(int(fe))
        m = marcas.get(int(fe), 0)
        X['cal_fomc'][i] = bool(m & FOMC)
        X['cal_pre_fomc'][i] = fe in pre_fomc
        X['cal_cpi'][i] = bool(m & IPC)
        X['cal_nfp'][i] = bool(m & NFP)
        X['cal_tier1'][i] = bool(m & TIER1)
        X['cal_tier1_0830'][i] = bool(m & TIER1_0830)
        tv = _tercer_viernes(d.year, d.month)
        X['cal_opex'][i] = d == tv
        lunes = tv - _dt.timedelta(days=4)
        X['cal_semana_opex'][i] = lunes <= d <= tv
        X['cal_vto_trimestral'][i] = lunes <= d <= tv and d.month in (3, 6, 9, 12)
        hab = _habiles_del_mes(d.year, d.month)
        X['cal_fin_mes'][i] = d in hab[-2:]
        X['cal_inicio_mes'][i] = d in hab[:2]
        X['cal_lunes'][i] = d.weekday() == 0
        X['cal_viernes'][i] = d.weekday() == 4
    return pd.DataFrame(X, index=pd.Index(fechas, name='fecha'))

def condiciones_vix(V: pd.DataFrame) -> pd.DataFrame:
    V = V.sort_index()
    v = V['vix_prev_close'].to_numpy(float)
    pv = _pctl_previo(v, 252, 120)
    X = {'vix_alto': _bool(pv > 80, np.isfinite(pv))}
    if 'vix9d_prev_close' in V.columns:
        v9 = V['vix9d_prev_close'].to_numpy(float)
        X['vix_invertido'] = _bool(v9 > v, np.isfinite(v9) & np.isfinite(v))
    else:
        X['vix_invertido'] = np.full(len(V), np.nan)
    return pd.DataFrame(X, index=V.index)

def frecuencia(x: pd.Series) -> dict:
    x = x.dropna()
    if not len(x):
        return dict(n_sesiones=0, n_eventos=0, tasa_base=None, eventos_mes_media=None, eventos_mes_mediana=None, meses_con_evento=None, n_meses=0, cv_anual=None, n_episodios=0, episodios_mes_media=None, persistencia=None)
    mes = x.index.to_numpy() // 100
    v = x.to_numpy(float)
    inicio = pd.Series((v == 1) & (np.r_[0.0, v[:-1]] != 1), index=x.index).astype(float)
    g = x.groupby(mes)
    cnt, tam = (g.sum(), g.size())
    epi = inicio.groupby(mes).sum()[tam >= MIN_SESIONES_MES]
    cnt = cnt[tam >= MIN_SESIONES_MES]
    anual = x.groupby(x.index.to_numpy() // 10000).mean()
    anual = anual[x.groupby(x.index.to_numpy() // 10000).size() >= 60]
    cv = float(anual.std(ddof=1) / anual.mean()) if len(anual) >= 3 and anual.mean() > 0 else None
    return dict(n_sesiones=int(len(x)), n_eventos=int(x.sum()), tasa_base=float(x.mean()), eventos_mes_media=float(cnt.mean()) if len(cnt) else None, eventos_mes_mediana=float(cnt.median()) if len(cnt) else None, meses_con_evento=float((cnt > 0).mean()) if len(cnt) else None, n_meses=int(len(cnt)), cv_anual=cv, n_episodios=int(inicio.sum()), episodios_mes_media=float(epi.mean()) if len(epi) else None, persistencia=float(x.autocorr(1)) if len(x) > 30 and x.std() > 0 else None)

def phi(a: pd.Series, b: pd.Series, minimo: int=250) -> float:
    j = pd.concat([a, b], axis=1, join='inner').dropna()
    if len(j) < minimo:
        return float('nan')
    x, y = (j.iloc[:, 0].to_numpy(float), j.iloc[:, 1].to_numpy(float))
    if x.std() == 0 or y.std() == 0:
        return float('nan')
    return float(np.corrcoef(x, y)[0, 1])

def n_efectivo(C) -> float:
    C = np.nan_to_num(np.asarray(C, float))
    if C.size == 1:
        return 1.0
    lam = np.clip(np.linalg.eigvalsh(C), 0, None)
    return float(lam.sum() ** 2 / (lam ** 2).sum()) if (lam ** 2).sum() > 0 else float('nan')

def matriz_phi(series: dict, minimo: int=250) -> pd.DataFrame:
    ks = list(series)
    C = pd.DataFrame(np.eye(len(ks)), index=ks, columns=ks)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            C.loc[a, b] = C.loc[b, a] = phi(series[a], series[b], minimo)
    return C

def entre_mercados(series: dict) -> dict:
    C = matriz_phi(series)
    ks = list(series)
    dentro, entre = ([], [])
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            v = C.loc[a, b]
            if np.isfinite(v):
                (dentro if CLASE.get(a) == CLASE.get(b) else entre).append(v)
    clases = {}
    for cl in sorted({CLASE.get(k, k) for k in ks}):
        m = [k for k in ks if CLASE.get(k, k) == cl]
        clases[cl] = dict(mercados=m, n_efectivo=n_efectivo(C.loc[m, m].to_numpy()))
    todos = list(C.to_numpy()[np.triu_indices(len(ks), 1)])
    return dict(rho_media=float(np.nanmean(todos)) if todos else None, rho_dentro_clase=float(np.mean(dentro)) if dentro else None, rho_entre_clases=float(np.mean(entre)) if entre else None, n_efectivo=n_efectivo(C.to_numpy()), clases=clases)

def apto(eventos_efectivos_mes) -> str:
    if eventos_efectivos_mes is None or not np.isfinite(eventos_efectivos_mes):
        return 'sin_dato'
    if eventos_efectivos_mes >= 4:
        return 'apto'
    if eventos_efectivos_mes >= 1:
        return 'solo_canasta_amplia'
    return 'raro'
CONDICIONES_PERFIL_RVOL = {'vm_dir_neg': _c('perfil_volumen', 'cierre_previo', 'sesión previa con 70% Value Area migrando abajo (vm_dir == -1)', '', ''), 'vm_dir_pos': _c('perfil_volumen', 'cierre_previo', 'sesión previa con 70% Value Area migrando arriba (vm_dir == +1)', '', ''), 'shape_b': _c('perfil_volumen', 'cierre_previo', 'perfil RTH previo en forma b (POC en 40% inferior, volumen concentrado abajo)', '', ''), 'shape_P': _c('perfil_volumen', 'cierre_previo', 'perfil RTH previo en forma P (POC en 40% superior, volumen concentrado arriba)', '', ''), 'shape_I': _c('perfil_volumen', 'cierre_previo', 'perfil RTH previo delgado tipo I (VA <= 35% del rango y rango >= media 10d)', '', ''), 'tod_rvol_pico_prev': _c('volumen_horario', 'cierre_previo', 'sesión previa presentó barra M15 con RVOL estacional >= 2,0x su hora reloj', '', '')}

def condiciones_perfil_y_rvol(M: pd.DataFrame, tick_size: float=0.25, row_ticks: int=4, saltos_empalme: dict | None=None) -> pd.DataFrame:
    from edgelab.research.indicadores_agt_lite import calcular_tod_rvol, perfil_rth_diario
    cols = list(CONDICIONES_PERFIL_RVOL)
    if M.empty:
        return pd.DataFrame(columns=cols)
    idx = pd.DatetimeIndex(M.index)
    fe = fecha_operativa(idx)
    adj = M.copy()
    adj['fecha'] = fe
    if saltos_empalme:
        u_fe = np.unique(fe)
        offs = np.zeros(len(u_fe), dtype=float)
        for f_s, salto in saltos_empalme.items():
            j = np.searchsorted(u_fe, int(f_s))
            if j < len(u_fe) and u_fe[j] == int(f_s):
                offs[:j] += float(salto)
        fmap = dict(zip(u_fe.tolist(), offs.tolist()))
        arr_o = np.array([fmap[int(f)] for f in fe], dtype=float)
    else:
        arr_o = np.zeros(len(adj), dtype=float)
    for k in ('o', 'h', 'l', 'c'):
        adj[f'{k}_adj'] = adj[k].to_numpy(float) + arr_o
    prof = perfil_rth_diario(adj, tick_size=float(tick_size), row_ticks=int(row_ticks), corte_min=959, col_precios=('o_adj', 'h_adj', 'l_adj', 'c_adj'))
    tod = calcular_tod_rvol(adj, tf_min=15, sesiones=10, min_muestras=5, high_x=2.0, col_precios=('o_adj', 'h_adj', 'l_adj', 'c_adj'))
    u_all = np.unique(fe)
    out = pd.DataFrame(np.nan, index=pd.Index(u_all, name='fecha'), columns=cols, dtype=float)
    if not prof.empty:
        p = prof.set_index('fecha').reindex(u_all)
        vm = p['vm_dir'].shift(1)
        sh = p['shape'].shift(1)
        ok_vm = vm.notna()
        ok_sh = sh.isin(['I', 'P', 'b', 'D', '?'])
        out['vm_dir_neg'] = np.where(ok_vm, (vm == -1).astype(float), np.nan)
        out['vm_dir_pos'] = np.where(ok_vm, (vm == 1).astype(float), np.nan)
        out['shape_b'] = np.where(ok_sh, (sh == 'b').astype(float), np.nan)
        out['shape_P'] = np.where(ok_sh, (sh == 'P').astype(float), np.nan)
        out['shape_I'] = np.where(ok_sh, (sh == 'I').astype(float), np.nan)
    if not tod.empty:
        rth_tod = tod[(tod['slot'] >= 570) & (tod['slot'] <= 955)]
        pico_d = rth_tod.groupby('fecha')['sig_high'].any().reindex(u_all).shift(1)
        out['tod_rvol_pico_prev'] = np.where(pico_d.notna(), pico_d.astype(bool).astype(float), np.nan)
    return out
'''
HUELLAS = ['795de1ad5b62f336', '20ee0af5d73afa1e', '92e38779618c2321']

import datetime as dt, glob, json, os, sys, time, types
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.dataset as pds, pyarrow.parquet as pq

def _modulo(nombre, src):
    m = types.ModuleType(nombre); sys.modules[nombre] = m; exec(compile(src, nombre, 'exec'), m.__dict__); return m
for p in ('edgelab', 'edgelab.metasimu', 'edgelab.research'): sys.modules.setdefault(p, types.ModuleType(p))
R = _modulo('edgelab.metasimu.roll_nt8', SRC_ROLL)
CC = _modulo('edgelab.research.catalogo_condiciones', SRC_CATALOGO)
import hashlib                                                                   # el texto se pega a mano en el puente:
_h = lambda x: hashlib.sha256(x.encode()).hexdigest()[:16]                       # si algo se copió mal, se corta acá
assert [_h(json.dumps(TRAMOS, separators=(',', ':'))), _h(SRC_ROLL), _h(SRC_CATALOGO)] == HUELLAS, 'texto alterado'

OUT = os.environ.get('SALIDA', '/kaggle/working'); ENTRADA = os.environ.get('ENTRADA', '/kaggle/input')
MERCADOS = ['ES', 'NQ', 'YM', 'RTY', 'EMD', 'ZN', 'ZB', '6E', '6B', 'GC', 'SI', 'HG', 'CL', 'NG']

def sesiones_desc():
    out = set()
    for a, b in TRAMOS:
        d = dt.date(a // 10000, a // 100 % 100, a % 100); h = dt.date(b // 10000, b // 100 % 100, b % 100)
        while d <= h:
            if d.weekday() < 5: out.add(int(d.strftime('%Y%m%d')))
            d += dt.timedelta(days=1)
    return out

def _utc(f, hh):
    d = pd.Timestamp(str(f)) + pd.Timedelta(hours=hh)
    return d.tz_localize('America/New_York').tz_convert('UTC').tz_localize(None)

def leer(path, desc):
    sch = pq.read_schema(path); meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = 'datetime' if 'datetime' in sch.names else (idx[0] if idx else None)
    typ = sch.field(col).type; campo = pds.field(col); expr = None
    for a, b in TRAMOS:
        ini = pa.scalar(_utc(a, -6).value, type=pa.timestamp('ns')).cast(typ); fin = pa.scalar(_utc(b, 18).value, type=pa.timestamp('ns')).cast(typ)
        e = (campo >= ini) & (campo < fin); expr = e if expr is None else (expr | e)
    D = pds.dataset(path, format='parquet').to_table(filter=expr, columns=[c for c in (col, 'open', 'high', 'low', 'close') if c in sch.names]).to_pandas()
    t = pd.DatetimeIndex(D[col] if col in D.columns else D.index)
    if t.tz is not None: t = t.tz_convert('UTC').tz_localize(None)
    ny = t.astype('datetime64[ns]').tz_localize('UTC').tz_convert('America/New_York').tz_localize(None)
    M = pd.DataFrame(dict(o=D.open.to_numpy(float), h=D.high.to_numpy(float), l=D.low.to_numpy(float), c=D.close.to_numpy(float)), index=ny)
    M = M[np.isin(CC.fecha_operativa(M.index), np.fromiter(desc, int))].sort_index()
    M = M[~M.index.duplicated(keep='last')]
    assert set(np.unique(CC.fecha_operativa(M.index))) <= desc, 'una vela fuera de DESC paso el filtro'
    return M

def leer_vix(desc):
    ps = glob.glob(os.path.join(ENTRADA, '**', 'cboe_volatility_daily.parquet'), recursive=True)
    if not ps: return None
    sch = pq.read_schema(ps[0]); meta = json.loads((sch.metadata or {}).get(b'pandas', b'{}') or b'{}')
    idx = [c for c in meta.get('index_columns', []) if isinstance(c, str)]
    col = next((c for c in ('date', 'fecha', 'trade_date') if c in sch.names), idx[0] if idx else None)
    fe = pq.read_table(ps[0], columns=[col]).column(0).to_pandas()
    fe = pd.to_datetime(fe).dt.strftime('%Y%m%d').astype(int).to_numpy()
    filas = np.flatnonzero(np.isin(fe, np.fromiter(desc, int)))                  # recorte a DESC antes de leer valores
    cols = [c for c in ('vix_prev_close', 'vix9d_prev_close') if c in sch.names]
    T = pq.read_table(ps[0], columns=cols).take(pa.array(filas)).to_pandas()
    T.index = fe[filas]
    assert set(T.index) <= desc
    return T.sort_index()


from math import sqrt
from statistics import NormalDist
SEMILLA = 20261212
CELDAS = [{"id": "IBS_U20__ES", "tanda": "L9", "regla": "IBS_U20", "mercado": "ES", "k": 1, "madre": "IBS__ES", "nueva": 1}, {"id": "IBS_U20__NQ", "tanda": "L9", "regla": "IBS_U20", "mercado": "NQ", "k": 1, "madre": "IBS__NQ", "nueva": 1}, {"id": "IBS_U20__YM", "tanda": "L9", "regla": "IBS_U20", "mercado": "YM", "k": 1, "madre": "IBS__YM", "nueva": 1}, {"id": "IBS_U20__RTY", "tanda": "L9", "regla": "IBS_U20", "mercado": "RTY", "k": 1, "madre": "IBS__RTY", "nueva": 1}, {"id": "IBS_U20__EMD", "tanda": "L9", "regla": "IBS_U20", "mercado": "EMD", "k": 1, "madre": "IBS__EMD", "nueva": 1}, {"id": "IBS_VOLALTA__ES", "tanda": "L9", "regla": "IBS_VOLALTA", "mercado": "ES", "k": 1, "madre": "IBS__ES", "nueva": 1}, {"id": "IBS_VOLALTA__NQ", "tanda": "L9", "regla": "IBS_VOLALTA", "mercado": "NQ", "k": 1, "madre": "IBS__NQ", "nueva": 1}, {"id": "IBS_VOLALTA__YM", "tanda": "L9", "regla": "IBS_VOLALTA", "mercado": "YM", "k": 1, "madre": "IBS__YM", "nueva": 1}, {"id": "IBS_VOLALTA__RTY", "tanda": "L9", "regla": "IBS_VOLALTA", "mercado": "RTY", "k": 1, "madre": "IBS__RTY", "nueva": 1}, {"id": "IBS_VOLALTA__EMD", "tanda": "L9", "regla": "IBS_VOLALTA", "mercado": "EMD", "k": 1, "madre": "IBS__EMD", "nueva": 1}, {"id": "IBS_SIN_VOLALTA__ES", "tanda": "L9", "regla": "IBS_SIN_VOLALTA", "mercado": "ES", "k": 1, "madre": "IBS__ES", "nueva": 1}, {"id": "IBS_SIN_VOLALTA__NQ", "tanda": "L9", "regla": "IBS_SIN_VOLALTA", "mercado": "NQ", "k": 1, "madre": "IBS__NQ", "nueva": 1}, {"id": "IBS_SIN_VOLALTA__YM", "tanda": "L9", "regla": "IBS_SIN_VOLALTA", "mercado": "YM", "k": 1, "madre": "IBS__YM", "nueva": 1}, {"id": "IBS_SIN_VOLALTA__RTY", "tanda": "L9", "regla": "IBS_SIN_VOLALTA", "mercado": "RTY", "k": 1, "madre": "IBS__RTY", "nueva": 1}, {"id": "IBS_SIN_VOLALTA__EMD", "tanda": "L9", "regla": "IBS_SIN_VOLALTA", "mercado": "EMD", "k": 1, "madre": "IBS__EMD", "nueva": 1}, {"id": "IBS_GLOBEX__ES", "tanda": "L9", "regla": "IBS_GLOBEX", "mercado": "ES", "k": 1, "madre": "IBS__ES", "nueva": 1}, {"id": "IBS_GLOBEX__NQ", "tanda": "L9", "regla": "IBS_GLOBEX", "mercado": "NQ", "k": 1, "madre": "IBS__NQ", "nueva": 1}, {"id": "IBS_GLOBEX__YM", "tanda": "L9", "regla": "IBS_GLOBEX", "mercado": "YM", "k": 1, "madre": "IBS__YM", "nueva": 1}, {"id": "IBS_GLOBEX__RTY", "tanda": "L9", "regla": "IBS_GLOBEX", "mercado": "RTY", "k": 1, "madre": "IBS__RTY", "nueva": 1}, {"id": "IBS_GLOBEX__EMD", "tanda": "L9", "regla": "IBS_GLOBEX", "mercado": "EMD", "k": 1, "madre": "IBS__EMD", "nueva": 1}, {"id": "IBS_STOP15__ES", "tanda": "L9", "regla": "IBS_STOP15", "mercado": "ES", "k": 1, "madre": "IBS__ES", "nueva": 1}, {"id": "IBS_STOP15__NQ", "tanda": "L9", "regla": "IBS_STOP15", "mercado": "NQ", "k": 1, "madre": "IBS__NQ", "nueva": 1}, {"id": "IBS_STOP15__YM", "tanda": "L9", "regla": "IBS_STOP15", "mercado": "YM", "k": 1, "madre": "IBS__YM", "nueva": 1}, {"id": "IBS_STOP15__RTY", "tanda": "L9", "regla": "IBS_STOP15", "mercado": "RTY", "k": 1, "madre": "IBS__RTY", "nueva": 1}, {"id": "IBS_STOP15__EMD", "tanda": "L9", "regla": "IBS_STOP15", "mercado": "EMD", "k": 1, "madre": "IBS__EMD", "nueva": 1}, {"id": "TR_GLOBEX__ES", "tanda": "L9", "regla": "TR_GLOBEX", "mercado": "ES", "k": 5, "madre": "TEMPORADA_RESULTADOS__ES", "nueva": 1}, {"id": "TR_GLOBEX__RTY", "tanda": "L9", "regla": "TR_GLOBEX", "mercado": "RTY", "k": 5, "madre": "TEMPORADA_RESULTADOS__RTY", "nueva": 1}, {"id": "TR_RTH__ES", "tanda": "L9", "regla": "TR_RTH", "mercado": "ES", "k": 5, "madre": "TEMPORADA_RESULTADOS__ES", "nueva": 1}, {"id": "TR_RTH__RTY", "tanda": "L9", "regla": "TR_RTH", "mercado": "RTY", "k": 5, "madre": "TEMPORADA_RESULTADOS__RTY", "nueva": 1}, {"id": "TR_STOP20__ES", "tanda": "L9", "regla": "TR_STOP20", "mercado": "ES", "k": 5, "madre": "TEMPORADA_RESULTADOS__ES", "nueva": 1}, {"id": "TR_STOP20__RTY", "tanda": "L9", "regla": "TR_STOP20", "mercado": "RTY", "k": 5, "madre": "TEMPORADA_RESULTADOS__RTY", "nueva": 1}, {"id": "TR_HERMANO__NQ", "tanda": "L9", "regla": "TEMPORADA_RESULTADOS", "mercado": "NQ", "k": 5, "madre": "TEMPORADA_RESULTADOS__ES", "nueva": 1}, {"id": "TR_HERMANO__YM", "tanda": "L9", "regla": "TEMPORADA_RESULTADOS", "mercado": "YM", "k": 5, "madre": "TEMPORADA_RESULTADOS__ES", "nueva": 1}, {"id": "TR_HERMANO__EMD", "tanda": "L9", "regla": "TEMPORADA_RESULTADOS", "mercado": "EMD", "k": 5, "madre": "TEMPORADA_RESULTADOS__ES", "nueva": 1}, {"id": "IBS__ES", "tanda": "MADRE", "regla": "IBS", "mercado": "ES", "k": 1, "madre": "", "nueva": 0}, {"id": "IBS__NQ", "tanda": "MADRE", "regla": "IBS", "mercado": "NQ", "k": 1, "madre": "", "nueva": 0}, {"id": "IBS__YM", "tanda": "MADRE", "regla": "IBS", "mercado": "YM", "k": 1, "madre": "", "nueva": 0}, {"id": "IBS__RTY", "tanda": "MADRE", "regla": "IBS", "mercado": "RTY", "k": 1, "madre": "", "nueva": 0}, {"id": "IBS__EMD", "tanda": "MADRE", "regla": "IBS", "mercado": "EMD", "k": 1, "madre": "", "nueva": 0}, {"id": "TEMPORADA_RESULTADOS__ES", "tanda": "MADRE", "regla": "TEMPORADA_RESULTADOS", "mercado": "ES", "k": 5, "madre": "", "nueva": 0}, {"id": "TEMPORADA_RESULTADOS__RTY", "tanda": "MADRE", "regla": "TEMPORADA_RESULTADOS", "mercado": "RTY", "k": 5, "madre": "", "nueva": 0}]
FRIC = {"EMD": {"base": 0.4378, "adverso": 0.6378}, "ES": {"base": 0.8877, "adverso": 1.3877}, "NQ": {"base": 1.5455, "adverso": 2.0455}, "RTY": {"base": 0.4436, "adverso": 0.6436}, "YM": {"base": 5.052, "adverso": 7.052}}
VENTANA = {"ESTIRADO_REV": "o", "RACHA_REV": "o", "EXTREMO10_TEND": "o", "SHOCK_REV": "o", "CIERRE_EXTREMO_CONT": "o", "GAP_CONT": "p930", "FUERA_RANGO_CONT": "p930"}
MESES_ROLO = {"CL": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "NG": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12], "GC": [1, 3, 5, 7, 11], "SI": [2, 4, 6, 8, 11], "HG": [2, 4, 6, 8, 11]}
IBS_TOPE = 10
MERCADOS = sorted(set(c['mercado'] for c in CELDAS))

def bh(ps, q=0.10):
    ps = np.asarray(ps, float); n = len(ps); o = np.argsort(ps); ok = np.zeros(n, bool)
    lim = ps[o] <= q * np.arange(1, n + 1) / n
    if lim.any(): ok[o[:np.max(np.flatnonzero(lim)) + 1]] = True
    return ok

def boot_p(m, reps=10000, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m)
    b = rng.choice(m - m.mean(), size=(reps, n)).mean(1)
    return float((b >= m.mean()).mean())

def sharpe_ic90(m, reps=2000, bloque=3, semilla=SEMILLA):
    rng = np.random.default_rng(semilla); m = np.asarray(m, float); n = len(m); sh = []
    if m.std(ddof=1) == 0: return 0.0, [0.0, 0.0]
    for _ in range(reps):
        idx = []; i = rng.integers(n)
        while len(idx) < n:
            idx.append(i); i = rng.integers(n) if rng.random() < 1 / bloque else (i + 1) % n
        x = m[idx]; sd = x.std(ddof=1); sh.append(0.0 if sd == 0 else x.mean() / sd * sqrt(12))
    return float(m.mean() / m.std(ddof=1) * sqrt(12)), [float(np.quantile(sh, 0.05)), float(np.quantile(sh, 0.95))]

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
               mde80_mes=float((NormalDist().inv_cdf(0.95) + NormalDist().inv_cdf(0.8)) * sd / sqrt(len(m))))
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
