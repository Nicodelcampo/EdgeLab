#!/usr/bin/env python3
"""Universo de estrategias y matriz de filtros para FILTROS_MASIVOS (2026-12-12). Sin datos de mercado ni resultados: sólo
metadatos declarados. Salidas en docs/research/filtros_masivos_20261212/: UNIVERSO.json, FILTROS.json, MATRIZ.csv, CONTEO.json.

  python tools/filtros_masivos_universo.py
"""
# K68: excluye — no lee precios; sólo nombra la ruta en los metadatos.
from __future__ import annotations
import csv, json, collections
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/research/filtros_masivos_20261212"
CAT = ROOT / "docs/research/catalogo_condiciones_20261212/CATALOGO_CONDICIONES.json"

# tipo: intradia (entra y sale en la sesión), diario (cierre a cierre o pocos días), mensual, cripto
# origen: libro (LIBRO_EVIDENCIA), debil (cartera débil), casi (PISTA_VIVA/SIN_POTENCIA), fuente (FACTORES)
E = lambda id, tipo, clase, mercados, origen, factor, nota="": dict(id=id, tipo=tipo, clase=clase, mercados=mercados, origen=origen,
                                                                     factor=factor, nota=nota)
ESTRATEGIAS = [
    E("CARRIL2", "diario", "Equity_US", ["ES", "NQ", "YM", "RTY"], "libro", "F-COMPRESION-VOL-CRECE"),
    E("PRE_FOMC", "intradia", "Equity_US", ["ES", "NQ", "YM"], "libro", "F-PRE-FOMC-HOLDOUT-A6", "8 eventos/año: sólo filtros no-calendario"),
    E("C2VZ_GLOBEX", "intradia", "Equity_US", ["NQ", "ES", "YM", "RTY"], "libro", "F-C2VZ-GLOBEX-HOLDOUT-A6"),
    E("NQ_TR_R_DIRECCION", "intradia", "Equity_US", ["NQ"], "libro", "NQ_TR", "pieza que viaja: dirección de R"),
    E("RQ5", "intradia", "Equity_US", ["ES", "NQ", "YM", "RTY"], "libro", "RQ5"),
    E("SOM_FRANKLIN", "intradia", "Equity_US", ["ES", "NQ"], "libro", "SOM_FRANKLIN"),
    E("TESOROS_FIN_MES", "mensual", "Rates", ["ZN", "ZF", "TLT", "IEF"], "libro", "TESOROS_FIN_MES_LARGO"),
    E("FXF3", "mensual", "Rates", ["TLT", "IEF"], "libro", "FXF3"),
    E("MACRO_RP", "mensual", "Multi", ["ETF"], "libro", "MACRO_RP"),
    E("MVC1", "mensual", "Multi", ["ETF_NO_EQ"], "libro", "F-MVC1-HOLDOUT-A6-INFORMATIVA"),
    E("PRIMAS_CANASTA", "mensual", "Multi", ["CME_D1", "ETF"], "libro", "F-PRIMAS-CANASTA-HOLDOUT-A6"),
    E("MOTOR_V3C", "mensual", "Multi", ["ETF"], "libro", "F-MOTOR-V3C-HOLDOUT-A6"),
    E("CRIPTO_COMBO", "cripto", "Cripto", ["BINANCE_PERP"], "libro", "F-CRIPTO-COMBO-AL-LIBRO"),
    E("OFI", "cripto", "Cripto", ["BINANCE_PERP"], "libro", "OFI"),
    E("IBS_INDICES", "diario", "Equity_US", ["ES", "YM", "RTY", "EMD"], "debil", "F-IBS-INDICES-TRANSFIERE-REP"),
    E("IBS_U20_YM", "diario", "Equity_US", ["YM"], "debil", "F-IBS-U20-YM-DESC"),
    E("IBS_NQ", "diario", "Equity_US", ["NQ"], "debil", "F-ATH-IBS-NQ-REPLICA-REV"),
    E("IBS_DAX", "diario", "Equity_EU", ["DEUIDXEUR"], "debil", "F-IBS-DAX-DESC"),
    E("TEMPORADA_RESULTADOS_RTY", "diario", "Equity_US", ["RTY"], "debil", "cartera_debil v2"),
    E("RB_DE40", "intradia", "Equity_EU", ["DEUIDXEUR"], "casi", "ATH_RB_DE40_DRB_20261211", "SIN_POTENCIA en REP"),
    E("RUPTURA3H_USDJPY", "intradia", "FX", ["USDJPY"], "casi", "F-USDJPY-RUPTURA-3H"),
    E("DONCHIAN_GC", "intradia", "Metales", ["GC"], "casi", "F-ATH-DONCHIAN-ORO-ACIERTO-REV"),
    E("GLOBAL_VOLCOMP", "diario", "Equity_Global", ["DAX", "ESTX50", "FTSE", "NIKKEI", "XAUUSD"], "casi", "F-GLOBAL-VOLCOMP-M1DK"),
    E("NQ_LARGOS_APERTURA", "intradia", "Equity_US", ["NQ"], "casi", "F-NQ-LARGOS-APERTURA-A5"),
    E("NYO_RUPTURA", "intradia", "Equity_US", ["ES", "YM", "NQ"], "casi", "F-NYO-RUPTURA-INFORMA-NO-PAGA", "informa, no paga: filtro puede destrabar"),
    E("IBS_DIA_COMPLETO", "diario", "Multi", ["NQ", "ES", "YM", "GC", "6E"], "casi", "F-IBS-DIA-COMPLETO-B"),
    E("FF1_LETF_CIERRE", "intradia", "Equity_US", ["NQ", "ES"], "casi", "F-FF1-LETF-CIERRE-B"),
    E("GEX_DIA_TENDENCIA", "intradia", "Equity_US", ["NQ", "ES", "YM", "RTY"], "casi", "F-GEX-DIA-TENDENCIA-REV"),
    E("PRE_FOMC_OTRAS_CLASES", "intradia", "Multi", ["ZN", "ZB", "6E", "6B", "SI", "HG", "CL", "NG"], "casi", "F-PRE-FOMC-TRANSFER-CLASES"),
    E("U1_CRUZADO", "intradia", "Equity_US", ["NQ"], "casi", "F-U1-CRUZADO-TRASLADO-20261208"),
    E("ZGAP_M15_NQ", "intradia", "Equity_US", ["NQ"], "casi", "F-ZGAP-MACRO-M15-NQ"),
    E("MINI_BUILDER_INDICES", "intradia", "Equity_US", ["NQ", "ES", "YM"], "casi", "F-MOTOR-MINI-BUILDER-INDICES-REP"),
    E("TT_NQ", "diario", "Equity_US", ["NQ"], "casi", "F-ATH-MESETAS-20261209-B"),
    E("FABRICA_FRECUENTE_V4", "intradia", "Equity_US", ["NQ", "ES", "YM", "RTY"], "casi", "F-FABRICA-FRECUENTE-PROP-V4"),
    E("CRIPTO_BUILDER_4H", "cripto", "Cripto", ["BINANCE_PERP"], "casi", "F-CRIPTO-BUILDER-4H"),
    E("A20_NQ", "intradia", "Equity_US", ["NQ"], "casi", "FUNDEDSYNC A20 (filtros_contexto_20261120)", "sólo corta: beta corto de NQ + alfa propia"),
]

# Paso 1 (2026-12-12): de dónde sale la serie por operación de cada estrategia. FUERA_V1 = cartera mensual o canasta sin
# operaciones con hora de entrada: un filtro diario no se aplica sin cambiar la estrategia (sale a mitad de mes).
SERIE = {
    "CARRIL2": ("tools/carril2.py", "SCRIPT"), "PRE_FOMC": ("tools/pre_fomc_limpio_20261127.py", "SCRIPT"),
    "C2VZ_GLOBEX": ("tools/c2vz_globex_20261130.py", "SCRIPT"), "NQ_TR_R_DIRECCION": ("edgelab/research/fundedsyncstack/modulos_r_z_e_q.py", "SCRIPT"),
    "RQ5": ("edgelab/research/rq5_regimen.py", "SCRIPT"), "SOM_FRANKLIN": ("edgelab/research/quantlab_mt5/session_open_momentum.py", "SCRIPT"),
    "TESOROS_FIN_MES": ("", "FUERA_V1"), "FXF3": ("tools/fx_macro_fix_20261127.py", "FUERA_V1"), "MACRO_RP": ("", "FUERA_V1"),
    "MVC1": ("tools/mvc1_holdout_a6.py", "FUERA_V1"), "PRIMAS_CANASTA": ("tools/primas_holdout_a6.py", "FUERA_V1"),
    "MOTOR_V3C": ("tools/motor_v3c_20261208.py", "FUERA_V1"), "CRIPTO_COMBO": ("edgelab/cripto_simulador.py", "FUERA_V1"),
    "OFI": ("", "FUERA_V1"), "IBS_INDICES": ("edgelab/generador_prior/ideas_baratas_t1.py", "SCRIPT"),
    "IBS_U20_YM": ("edgelab/generador_prior/forward_cartera_r2.py", "SCRIPT"), "IBS_NQ": ("edgelab/research/m1_intradia.py", "SCRIPT"),
    "IBS_DAX": ("edgelab/generador_prior/ideas_baratas_t1.py", "SCRIPT"), "TEMPORADA_RESULTADOS_RTY": ("edgelab/generador_prior/ideas_baratas_t1.py", "SCRIPT"),
    "RB_DE40": ("tools/ath_rb_usdjpy.py", "SCRIPT"), "RUPTURA3H_USDJPY": ("tools/ath_rb_usdjpy.py", "SCRIPT"),
    "DONCHIAN_GC": ("edgelab/research/m1_intradia.py", "SCRIPT"), "GLOBAL_VOLCOMP": ("tools/frentes_ortogonales_20261127.py", "VERIFICAR"),
    "NQ_LARGOS_APERTURA": ("tools/nq_largos_apertura_a5.py", "SCRIPT"), "NYO_RUPTURA": ("tools/nyo_ruptura_20261203.py", "SCRIPT"),
    "IBS_DIA_COMPLETO": ("edgelab/research/m1_intradia.py", "SCRIPT"), "FF1_LETF_CIERRE": ("tools/ff1_cierre_letf.py", "SCRIPT"),
    "GEX_DIA_TENDENCIA": ("tools/gex_tendencia.py", "SCRIPT"), "PRE_FOMC_OTRAS_CLASES": ("edgelab/generador_prior/transferir.py", "SCRIPT"),
    "U1_CRUZADO": ("edgelab/research/u1_cruzado.py", "SCRIPT"), "ZGAP_M15_NQ": ("tools/profundizar_zgap_macro_a5.py", "SCRIPT"),
    "MINI_BUILDER_INDICES": ("edgelab/discovery/banco_generadores.py", "VERIFICAR"), "TT_NQ": ("edgelab/research/m1_intradia.py", "SCRIPT"),
    "FABRICA_FRECUENTE_V4": ("edgelab/fabrica_frecuente_prop_v4.py", "SCRIPT"),
    "A20_NQ": ("tools/filtros_contexto.py", "VERIFICAR"), "CRIPTO_BUILDER_4H": ("edgelab/cripto_simulador.py", "FUERA_V1"),
}
for _e in ESTRATEGIAS:
    _e["serie_script"], _e["serie_estado"] = SERIE[_e["id"]]
    assert not _e["serie_script"] or (ROOT / _e["serie_script"]).exists(), _e["serie_script"]

# Filtros extra al catálogo. momento: calendario | cierre_previo | apertura_ny | entrada (hora de la operación)
F = lambda id, familia, momento, mecanismo, fuente, aplica: dict(id=id, familia=familia, momento=momento, mecanismo=mecanismo,
                                                                  fuente=fuente, aplica=aplica)
HORAS = [F(f"hora_{h:02d}", "horario", "entrada", f"entrada entre {h:02d}:00 y {h:02d}:59 NY", "F2 horario", ["intradia"])
         for h in list(range(0, 17)) + [18, 19, 20, 21, 22, 23]]
SESIONES = [F("ses_asia", "horario", "entrada", "18:00–02:59 NY", "F2", ["intradia"]),
            F("ses_europa", "horario", "entrada", "03:00–09:29 NY", "F2", ["intradia"]),
            F("ses_ny_apertura", "horario", "entrada", "09:30–11:29 NY", "F2", ["intradia"]),
            F("ses_ny_almuerzo", "horario", "entrada", "11:30–13:59 NY", "F2", ["intradia"]),
            F("ses_ny_cierre", "horario", "entrada", "14:00–16:59 NY", "F2", ["intradia"])]
EXTRAIDOS = [
    F("ibs_bajo", "extraido", "cierre_previo", "IBS de d-1 < 0,2", "IBS (cartera débil)", ["intradia", "diario"]),
    F("ibs_alto", "extraido", "cierre_previo", "IBS de d-1 > 0,8", "IBS", ["intradia", "diario"]),
    F("sobre_sma20", "extraido", "cierre_previo", "cierre d-1 > SMA20 de sesiones contiguas (SMA200 no definible bajo A5)", "tendencia (MVC1/T)", ["intradia", "diario"]),
    F("mom20_pos", "extraido", "cierre_previo", "suma de retornos de 20 sesiones contiguas > 0", "tendencia", ["intradia", "diario"]),
    F("vix_bajo_REQ", "extraido", "cierre_previo", "VIX d-1 < percentil 20 previo", "C2_VZ", ["intradia", "diario", "mensual"]),
    F("vix_cae", "extraido", "cierre_previo", "VIX d-1 < VIX d-2 (C2_VZ)", "C2VZ_GLOBEX", ["intradia", "diario"]),
    F("gap_arriba", "extraido", "apertura_ny", "apertura NY > cierre d-1 + 0,25 ATR", "ZGAP", ["intradia"]),
    F("gap_abajo", "extraido", "apertura_ny", "apertura NY < cierre d-1 − 0,25 ATR", "ZGAP", ["intradia"]),
    F("noche_sube", "extraido", "apertura_ny", "Globex 18:00→09:30 positivo", "C2VZ / overnight", ["intradia"]),
    F("rango_ib_chico", "extraido", "apertura_ny", "rango 09:30–10:30 < percentil 30 previo", "ORB / NYO", ["intradia"]),
    F("gex_negativo", "extraido", "cierre_previo", "GEX d-1 < 0 (SqueezeMetrics)", "GEX_DIA_TENDENCIA", ["intradia", "diario"]),
    F("dix_alto", "extraido", "cierre_previo", "DIX d-1 > percentil 80", "GEX/DIX", ["intradia", "diario"]),
    F("cripto_funding_alto", "extraido", "cierre_previo", "funding medio > percentil 80", "cripto", ["cripto"]),
    F("cripto_btc_sobre_sma50", "extraido", "cierre_previo", "BTC > SMA50 diaria", "cripto", ["cripto"]),
]
LITERATURA = [
    F("pre_feriado", "literatura", "calendario", "sesión previa a feriado de NYSE", "Ariel 1990; Lakonishok-Smidt 1988", ["intradia", "diario"]),
    F("turn_of_month_4", "literatura", "calendario", "último día + 3 primeros del mes", "Lakonishok-Smidt; McConnell-Xu 2008", ["intradia", "diario"]),
    F("mitad_mes", "literatura", "calendario", "días 10–15 hábiles", "Ariel 1987 (control del TOM)", ["intradia", "diario"]),
    F("semana_post_opex", "literatura", "calendario", "semana posterior al vencimiento mensual", "Stivers-Sun (opex)", ["intradia", "diario"]),
    F("enero", "literatura", "calendario", "enero", "efecto enero", ["diario", "mensual"]),
    F("sell_in_may", "literatura", "calendario", "mayo–octubre", "Bouman-Jacobsen 2002", ["diario", "mensual"]),
    F("fin_trimestre", "literatura", "calendario", "últimos 5 días hábiles del trimestre", "window dressing / rebalanceo", ["intradia", "diario", "mensual"]),
    F("momentum_12m_pos", "literatura", "cierre_previo", "retorno 12 meses del subyacente > 0", "Moskowitz-Ooi-Pedersen 2012", ["diario", "mensual"]),
    F("carry_contango", "literatura", "cierre_previo", "futuro siguiente > frente (contango)", "Koijen et al. 2018", ["diario", "mensual"]),
    F("drawdown_mercado_10", "literatura", "cierre_previo", "índice > 10 % bajo su máximo de 252 días", "regímenes de estrés", ["intradia", "diario", "mensual"]),
    F("luna_nueva", "literatura", "calendario", "±3 días de luna nueva (control placebo publicado)", "Yuan-Zheng-Zhu 2006", ["diario"]),
    F("semana_eleccion_us", "literatura", "calendario", "semana de elecciones de EE.UU.", "ciclo presidencial", ["diario", "mensual"]),
]


# Estado de construcción de cada filtro (revisión de sesgos 2026-12-12; ver PROPUESTA §6)
REQUIERE = {   # fuente encontrada 2026-12-12 (LOCAL = ya está en la PC; DESCARGA = pública, falta el OK de Nico para bajarla)
    "vix_bajo_REQ": "LOCAL: data/m1nt8/cboe_volatility_daily.parquet (VIX, VXN, RVX, VXD, GVZ, VIX9D, VIX1D, 2006–2026)",
    "vix_cae": "LOCAL: cboe_volatility_daily.parquet",
    "gex_negativo": "DESCARGA: SqueezeMetrics DIX.csv (público, 2011+; ya usado en tools/gex1_run.py)",
    "dix_alto": "DESCARGA: SqueezeMetrics DIX.csv",
    "rango_ib_chico": "LOCAL: M1 NT8 (precio de las 10:30), data/m1nt8/*_M1_nonadj_utc.parquet",
    "cripto_funding_alto": "LOCAL: data/crypto_binance_pit_1d/*_1d_funding.parquet (estrategias cripto FUERA_V1)",
    "cripto_btc_sobre_sma50": "LOCAL: data/crypto_binance_pit_1d (estrategias cripto FUERA_V1)",
    "carry_contango": "SUSTITUTO: signo del salto en el último roll (as-of) con roll_nt8.detectar_rolls; en índices el carry es tasa − dividendo y no informa",
}
NO_DEFINIBLE_A5 = {}   # HOLDOUT-A7 (2026-12-12): momentum_12m_pos y drawdown_mercado_10 se miden en DESC 2007–2015 con calentamiento
SUBPERIODO = {"momentum_12m_pos": "DESC 2007–2015 (HOLDOUT-A7)", "drawdown_mercado_10": "DESC 2007–2015 (HOLDOUT-A7)"}
CONSTRUIDO = set()  # se llena en main con los que tienen constructor en edgelab/research/filtros_masivos.py o el catálogo


def main() -> int:
    cat = json.loads(CAT.read_text(encoding="utf-8"))["condiciones"]
    catalogo = [F(k, "catalogo", v["momento"], v["mecanismo"], "catalogo_condiciones_v1_20261212",
                  ["intradia", "diario"] + (["mensual"] if v["momento"] == "calendario" else []))
                for k, v in cat.items()]
    from edgelab.research import filtros_masivos as FM
    filtros = catalogo + HORAS + SESIONES + EXTRAIDOS + LITERATURA
    hechos = set(cat) | set(FM.MOMENTO_EXTRA) | set(FM.SESIONES_HORA) | {f["id"] for f in HORAS}
    for f in filtros:
        f["estado"] = ("NO_DEFINIBLE_A5" if f["id"] in NO_DEFINIBLE_A5 else "REQUIERE_DATO" if f["id"] in REQUIERE
                       else "CONSTRUIDO" if f["id"] in hechos else "FALTA_CONSTRUIR")
        f["nota_estado"] = NO_DEFINIBLE_A5.get(f["id"]) or REQUIERE.get(f["id"]) or SUBPERIODO.get(f["id"]) or ""
        if f["id"] in SUBPERIODO: f["estado"] = "FALTA_CONSTRUIR"; f["subperiodo"] = SUBPERIODO[f["id"]]
        if f["id"] in FM.MOMENTO_EXTRA: f["momento"] = FM.MOMENTO_EXTRA[f["id"]]
    ids = [f["id"] for f in filtros]; assert len(ids) == len(set(ids)), "id de filtro repetido"
    filas, cnt = [], collections.Counter()
    for e in ESTRATEGIAS:
        for f in filtros:
            ok = e["tipo"] in f["aplica"] and f["estado"] != "NO_DEFINIBLE_A5" and e.get("serie_estado") != "FUERA_V1"
            if e["id"].startswith("PRE_FOMC") and f["momento"] == "calendario": ok = False   # ya es un evento de calendario
            if e["tipo"] == "mensual" and f["momento"] in ("apertura_ny", "entrada"): ok = False
            for lado in ("con", "sin"):
                filas.append(dict(estrategia=e["id"], filtro=f["id"], familia=f["familia"], lado=lado, aplica=int(ok)))
                if ok: cnt[(e["origen"], f["familia"])] += 1
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "UNIVERSO.json").write_text(json.dumps(dict(version="filtros_masivos_universo_v1_20261212", estrategias=ESTRATEGIAS),
                                                  indent=1, ensure_ascii=False), encoding="utf-8")
    (OUT / "FILTROS.json").write_text(json.dumps(dict(version="filtros_masivos_filtros_v1_20261212", filtros=filtros),
                                                 indent=1, ensure_ascii=False), encoding="utf-8")
    with (OUT / "MATRIZ.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0])); w.writeheader(); w.writerows(filas)
    n = sum(r["aplica"] for r in filas)
    conteo = dict(estrategias=len(ESTRATEGIAS), filtros=len(filtros),
                  estrategias_por_serie=dict(collections.Counter(e["serie_estado"] for e in ESTRATEGIAS)),
                  filtros_por_estado=dict(collections.Counter(f["estado"] for f in filtros)),
                  filtros_por_familia=dict(collections.Counter(f["familia"] for f in filtros)),
                  celdas_aplicables=n, por_origen_y_familia={f"{a}|{b}": c for (a, b), c in sorted(cnt.items())},
                  nota="celda = estrategia × filtro × lado (con/sin). Antes de correr: asignador (κ, β, π) y mínimo de operaciones.")
    (OUT / "CONTEO.json").write_text(json.dumps(conteo, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: v for k, v in conteo.items() if k != "por_origen_y_familia"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
