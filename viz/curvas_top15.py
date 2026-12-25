#!/usr/bin/env python3
"""Curvas de las 15 mejores estrategias, a igual riesgo (10 % de volatilidad anual), con series ya publicadas en el repo.

  python viz/curvas_top15.py     # -> docs/research/curvas_top15_20261224/{curvas_top15.html,TABLA.csv}

Sólo DESC y REP de A5: los días de HOLDOUT se descartan al cargar y TERMINAL no se lee. El Sharpe de HOLDOUT de la tabla es el ya publicado."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "docs/research"; DIR = R / "curvas_top15_20261224"
sys.path.insert(0, str(ROOT))
from edgelab.holdout import a5_bloque  # noqa: E402


def lee(f: str, col: str | list[str], fecha: str | None = None, q: str | None = None, factor: float = 1.0) -> pd.Series:
    """Resultado neto por fecha (AAAAMMDD), sólo DESC y REP."""
    d = pd.read_csv(R / f); d = d.query(q) if q else d; c = [col] if isinstance(col, str) else col
    k = d[fecha or d.columns[0]].astype(str).str[:10].str.replace("-", "", regex=False); k = k.where(k.str.len() == 8, k + "15").astype(int)
    s = (d[c].fillna(0.0).sum(axis=1) * factor).groupby(k.to_numpy()).sum().sort_index(); b = np.array([a5_bloque(int(x)) for x in s.index])
    return s[(b == "DESC") | (b == "REP")]


def ibs_diaria(sym: str, bloques: tuple[str, ...] = ("DESC", "REP"), sesion_completa: bool = False) -> pd.DataFrame:
    """Resultado neto diario en ATR de la regla de IBS que pasó HOLDOUT (tools/evaluar_holdout_a6_ibs_donch.py): IBS de 09:30 a 15:55 menor que 0,10,
    compra y vende a las 15:55, sale con IBS mayor que 0,50 o a las 10 sesiones. `sesion_completa` usa el rango de 18:00 al cierre, como la boleta."""
    from edgelab import costos
    from edgelab.sdk.datos import sesiones_y_velas_nt8
    s, v = sesiones_y_velas_nt8(sym, bloques); q = v[(v.m > 570) & (v.m <= 955)].groupby("f"); T = pd.DataFrame(dict(c=q.c.last(), h=q.h.max(), l=q.l.min())).reindex(s.index)
    if sesion_completa: T = pd.DataFrame(dict(c=s.c_crudo, h=s.h - s.c + s.c_crudo, l=s.l - s.c + s.c_crudo))
    ibs = ((T.c - T.l) / (T.h - T.l)).to_numpy(); p = (T.c + s.c - s.c_crudo).to_numpy(float); atr, emp, bid = s.atr.to_numpy(float), s.empalme.to_numpy(bool), s.bid.to_numpy(); f = costos.friccion_rt_puntos(sym, "base"); r, ab, n, d = np.zeros(len(s)), np.zeros(len(s), bool), 0, 0
    while d < len(s) - 1:
        if ibs[d] < 0.10 and atr[d] > 0:
            e = next((j for j in range(d + 1, min(d + 10, len(s) - 1) + 1) if ibs[j] > 0.50), d + 10)
            if e < len(s) and bid[e] == bid[d] and not emp[d:e + 1].any() and np.isfinite(p[d:e + 1]).all():
                r[d + 1:e + 1] += np.diff(p[d:e + 1]) / atr[d]; r[e] -= f / atr[d]; ab[d + 1:e + 1] = True; n += 1; d = e + 1; continue
        d += 1
    return pd.DataFrame(dict(r=r, abierta=ab, ops=n), index=s.index.astype(int))


def ibs_us2() -> pd.Series:
    return pd.concat([ibs_diaria(k).r for k in ("YM", "RTY")], axis=1).fillna(0.0).mean(axis=1)


def primas() -> pd.Series:
    P = [("fabrica_primas_prop_20261206", "FAM_CALENDARIO_FLUJOS"), ("fabrica_primas_prop_v2_20261206", "FAM_ESTAC_METALES_ENERGIA"), ("fabrica_primas_prop_v2_20261206", "FAM_CREDITO_FTQ_ROTACION"),
         ("fabrica_primas_prop_v2_20261206", "FAM_GLOBAL_DUAL_MOM"), ("fabrica_frecuente_prop_v4_20261206", "FAM_BONOS_METALES_MOM_ACTIVO")]
    return pd.concat([lee(f"{d}/SERIES_DESC_REP.csv.gz", c) for d, c in P], axis=1).fillna(0.0).mean(axis=1)


# nombre, qué hace, estado, serie, Sharpe esperado en vivo (EDGES_PROBABLES), Sharpe de HOLDOUT publicado
E = [
    ("CRIPTO_COMBO", "Canasta de 25 criptos, compra unas y vende otras", "Confirmada", lambda: lee("cripto_builder_v3_20261206/SERIES_DESC_REP.csv.gz", "V2_COMBO_1D_4H_taker"), 0.95, 1.47),
    ("TEMPORADA_INTL4", "4 índices de afuera en temporada de balances", "Confirmada", lambda: lee("curvas_top15_20261224/TEMPORADA_INTL4_DESC_REP.csv", ["GER40", "FRA40", "JP225", "AUS200"], q="fecha >= 20160101"), 0.59, 1.75),
    ("IBS_US2", "Dow y Russell: compra cierres muy bajos", "Confirmada", ibs_us2, 0.56, 1.10),
    ("PRIMAS_CANASTA", "5 primas: calendario, metales, crédito, bonos", "Probable", primas, 0.49, 1.02),
    ("OFI", "Cripto: flujo de compradores entre monedas", "Probable", lambda: lee("cripto_ofi_20261127/SERIES_CRIPTO_OFI_DR.csv.gz", "OFI_Canasta_InvVol"), 0.49, 1.13),
    ("CARRIL2", "Reversión corta y calendario en índices de EE. UU.", "Probable", lambda: lee("canasta_amplia_20261127/SERIE_CANONICA_CARRIL2.csv.gz", "Carril2_Sell16_Canonica"), 0.47, 1.06),
    ("MOTOR_V3C", "Cartera que se regenera sola una vez por año", "Probable", lambda: lee("motor_v3c_20261208/SERIES_MENSUALES.csv", "V3-C"), 0.42, 1.10),
    ("PRE_FOMC", "Índices en las horas previas a la Fed", "Probable", lambda: lee("censo_prop_swing_intradia_20261206/SERIES_UNIFICADAS_DR.csv.gz", "MRV3_PreFOMC"), 0.30, 0.79),
    ("MACRO_RP", "Bonos, oro, materias primas y crédito", "Probable", lambda: lee("macro_risk_premia_20261127/SERIES_MACRO_RP_DR.csv.gz", "RP_Canasta_InvVol"), 0.30, 0.29),
    ("MVC1", "Tendencia larga fuera de acciones", "Probable", lambda: lee("macro_cta_vrp_20261127/SERIES_DESC_REP.csv.gz", "MVC1_CTA_NonEq_MultiHorizon"), 0.24, 0.55),
    ("IBS_11ETF", "Lo mismo que IBS_US2 en 11 ETF de sectores", "Pista", lambda: lee("ibs_ejecucion_real_20261215/OPS_ETF11.csv.gz", "ci_exc", "fecha"), None, 1.44),
    ("T + R + Z", "Nasdaq intradía, reglas de FundedSync", "Pista", lambda: lee("canasta_correlacion_20261120/SERIES_DIARIAS_R.csv.gz", ["T", "R", "ZB"]), 0.66, None),
    ("SOM + FRANKLIN", "Nasdaq intradía, largos de la apertura", "Pista", lambda: lee("auditoria_cartera_20261126/SERIES_AUDITORIA_DIARIAS.csv.gz", "SOMSF_NQ"), 0.27, 1.00),
    ("RUPTURA_NY", "BTC y ETH: subas fuertes desde la apertura de NY", "Pista", lambda: lee("opus_nuevo_cripto_20261222/SERIE_RUPTURA_NY_DESC.csv", "neto"), None, None),
    ("FC84", "Cripto: compra las fuertes sin financiación cara", "Pista", lambda: lee("opus_cripto_20261222/SERIE_FC84_DESC.csv", "neto_20pb_1x"), None, None),
]


def calcular() -> tuple[pd.DataFrame, list[dict]]:
    filas, curvas = [], []
    for n, (nom, que, est, f, esp, ho) in enumerate(E, 1):
        s = f(); mes = pd.Index(s.index // 100); m = s.groupby(mes).sum(); vol = m.std() * 12 ** 0.5; x = s * 10.0 / vol; ac = x.cumsum(); m = m * 10.0 / vol
        b = [a5_bloque(int(k)) for k in s.index]; sh = lambda z: float(z.mean() / z.std() * 12 ** 0.5)
        por = {k: x[[y == k for y in b]] for k in ("DESC", "REP")}; por = {k: v.groupby(v.index // 100).sum() for k, v in por.items()}
        filas.append(dict(n=n, estrategia=nom, que=que, estado=est, desde=int(s.index[0] // 100), hasta=int(s.index[-1] // 100), meses=len(m), sharpe=round(sh(m), 2), sharpe_desc=round(sh(por["DESC"]), 2),
                          sharpe_rep=round(sh(por["REP"]), 2) if len(por["REP"]) >= 6 else None, sharpe_holdout_publicado=ho, sharpe_esperado=esp, caida_max=round(float((ac - ac.cummax().clip(lower=0)).min()), 1), meses_positivos=round(float((m > 0).mean() * 100)),
                          correlacion_ibs_us2=None))
        ac0 = ac.groupby(mes).last(); bl = pd.Series(b, mes).groupby(level=0).agg(lambda z: z.value_counts().index[0]); curvas.append(dict(m=[int(k) for k in ac0.index], v=[round(float(v), 2) for v in ac0], r=[int(z == "REP") for z in bl])); filas[-1]["_m"] = m
    ibs = filas[2]["_m"]
    for r in filas:
        j = pd.concat([ibs, r.pop("_m")], axis=1).dropna(); r["correlacion_ibs_us2"] = round(float(j.corr().iloc[0, 1]), 2)
    return pd.DataFrame(filas), curvas


HTML = r"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Las 15 mejores estrategias de EdgeLab</title><style>
:root{--bg:#fcfcfb;--tx:#0b0b0b;--t2:#52514e;--gr:#e4e3df;--d:#2a78d6;--r:#eb6834;--h:#b8b6b0}
body{margin:0;padding:28px;background:var(--bg);color:var(--tx);font:14px/1.45 system-ui,sans-serif;max-width:1240px}h1{font-size:24px;margin:0 0 6px}p{margin:0 0 8px;color:var(--t2);max-width:900px}
.ley{display:flex;gap:22px;margin:14px 0;color:var(--t2)}.ley i{display:inline-block;width:22px;height:0;border-top:3px solid;vertical-align:middle;margin-right:7px}
#g{display:grid;grid-template-columns:repeat(3,1fr);gap:22px 26px}@media(max-width:900px){#g{grid-template-columns:1fr}}
.c h2{font-size:15px;margin:0}.c small{color:var(--t2);display:block;font-size:12.5px}.c b{font-weight:600;color:var(--tx)}svg{display:block;width:100%;height:auto;margin-top:4px}svg text{font-size:11px;fill:var(--t2)}
#t{position:fixed;pointer-events:none;background:#fff;border:1px solid var(--gr);border-radius:6px;padding:5px 9px;font-size:12.5px;display:none;box-shadow:0 2px 8px #0002}
.w{overflow-x:auto;margin-top:26px}table{border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:13px;width:100%}th,td{padding:5px 9px;border-bottom:1px solid var(--gr);text-align:right;white-space:nowrap}th{color:var(--t2);font-weight:600}td:nth-child(-n+3),th:nth-child(-n+3){text-align:left}</style>
<h1>Las 15 mejores estrategias de EdgeLab</h1><p>Ganancia acumulada neta de costos, sin reinvertir. Todas están llevadas al mismo riesgo (10 % de volatilidad anual) para poder compararlas. Cada cuadro tiene su propia escala vertical.</p>
<div class="ley"><span><i style="border-color:var(--d)"></i>Datos con los que se armó</span><span><i style="border-color:var(--r)"></i>Datos de control</span><span><i style="border-color:var(--h);border-top-style:dotted"></i>Meses reservados o sin operaciones: la curva queda quieta</span></div><div id="g"></div>
<div class="w"><table id="tb"></table></div><p style="margin-top:14px">«Reserva» es el Sharpe ya publicado de la lectura registrada de los datos apartados. «Esperado» es la estimación prudente en vivo de EDGES_PROBABLES. Guion: no hay dato. La caída salta los tramos reservados. TEMPORADA_INTL4 lleva el costo nocturno de un CFD de FTMO; sin ese costo su Sharpe es 0,57 en vez de 0,25. T + R + Z sale del mismo período que mostró el vendedor.</p><div id="t"></div><script>
const D=__D__,F=__F__,g=document.getElementById('g'),t=document.getElementById('t'),W=380,H=190,L=36,B=20,f=(x,d=2)=>x==null?'–':x.toFixed(d).replace('.',','),am=m=>String(m).slice(4)+'/'+String(m).slice(0,4);
D.forEach((c,k)=>{const r=F[k],X=c.m.map(m=>Math.floor(m/100)+(m%100-1)/12),a=X[0]-.05,b=X.at(-1)+.13,lo=Math.min(0,...c.v),hi=Math.max(...c.v),x=v=>L+(v-a)/(b-a)*(W-L-6),y=v=>8+(hi-v)/(hi-lo||1)*(H-B-12);
let s='',p=[1,2,5,10,20,50,100].find(q=>(hi-lo)/q<=5)||200;for(let v=Math.ceil(lo/p)*p;v<=hi;v+=p)s+=`<line x1="${L}" x2="${W-6}" y1="${y(v)}" y2="${y(v)}" stroke="${v?'#e4e3df':'#8f8d87'}"/><text x="${L-5}" y="${y(v)+4}" text-anchor="end">${v}%</text>`;
const pa=b-a>14?5:b-a>7?2:1;for(let q=Math.ceil(a/pa)*pa;q<=b;q+=pa)s+=`<text x="${x(q)}" y="${H-3}" text-anchor="middle">${q}</text>`;
for(let i=0;i<X.length;i++){const v0=i?c.v[i-1]:0,z=(x1,y1,x2,y2,q)=>s+=`<line x1="${x(x1)}" y1="${y(y1)}" x2="${x(x2)}" y2="${y(y2)}" stroke-linecap="round" ${q}/>`;if(i&&X[i]-X[i-1]>.1)z(X[i-1]+1/12,v0,X[i],v0,'stroke="#b8b6b0" stroke-width="1.5" stroke-dasharray="1 4"');z(X[i],v0,X[i]+1/12,c.v[i],`stroke="${c.r[i]?'#eb6834':'#2a78d6'}" stroke-width="2"`)}
const e=document.createElement('div');e.className='c';e.innerHTML=`<h2>${r.n}. ${r.estrategia}</h2><small>${r.que}</small><small><b>${r.estado}</b> · Sharpe <b>${f(r.sharpe)}</b> · peor caída <b>${f(r.caida_max,0)} %</b></small><svg viewBox="0 0 ${W} ${H}">${s}<line class="k" y1="8" y2="${H-B}" stroke="#52514e" visibility="hidden"/></svg>`;g.append(e);
const v=e.querySelector('svg'),l=e.querySelector('.k');v.onmousemove=o=>{const q=v.getBoundingClientRect(),w=(o.clientX-q.left)/q.width*W;let i=0;X.forEach((z,j)=>{if(Math.abs(x(z)-w)<Math.abs(x(X[i])-w))i=j});l.setAttribute('x1',x(X[i]));l.setAttribute('x2',x(X[i]));l.setAttribute('visibility','visible');t.style.display='block';t.style.left=Math.min(o.clientX+14,innerWidth-190)+'px';t.style.top=o.clientY+14+'px';t.textContent=`${am(c.m[i])}: ${f(c.v[i],1)} % acumulado`};v.onmouseleave=()=>{t.style.display='none';l.setAttribute('visibility','hidden')}});
document.getElementById('tb').innerHTML='<tr><th>#</th><th>Estrategia</th><th>Estado</th><th>Período</th><th>Meses</th><th>Armado</th><th>Control</th><th>Reserva</th><th>Esperado</th><th>Peor caída</th><th>Meses +</th><th>Parecido a IBS_US2</th></tr>'+F.map(r=>`<tr><td>${r.n}</td><td>${r.estrategia}</td><td>${r.estado}</td><td>${am(r.desde)} a ${am(r.hasta)}</td><td>${r.meses}</td><td>${f(r.sharpe_desc)}</td><td>${f(r.sharpe_rep)}</td><td>${f(r.sharpe_holdout_publicado)}</td><td>${f(r.sharpe_esperado)}</td><td>${f(r.caida_max,1)} %</td><td>${r.meses_positivos} %</td><td>${f(r.correlacion_ibs_us2)}</td></tr>`).join('');
</script></html>"""

if __name__ == "__main__":
    T, C = calcular(); T.to_csv(DIR / "TABLA.csv", index=False); print(T.drop(columns=["que"]).to_string(index=False))
    (DIR / "curvas_top15.html").write_text(HTML.replace("__D__", json.dumps(C)).replace("__F__", json.dumps(json.loads(T.to_json(orient="records")), ensure_ascii=False)), encoding="utf-8")
