"""Lote 9: estrategias intradía que no son IBS, sobre lo que ya tiene bruto medido (2026-12-12).

Estado: experimental. Declara, ANTES de medir, ocho estrategias intradía concretas (mercado, señal, entrada, salida, stop, horario, costo).
Pre-registro: docs/research/ideas_baratas_20261212/PREREGISTRO_LOTE9.md. No usa retornos nuevos: los números de cada madre son los ya
leídos en FACTORES.jsonl (T, R y Z de FundedSync, Franklin, pre-FOMC, C2VZ en sesión CME). Lo que ya funciona en intradía
es la canasta T + R + Z-banda en NQ (F-CANASTA-T-R-ZBANDA-PROP); el lote la lleva a ES y YM, donde el bruto ya se vio, y agrega dos
una salida y un stop que la propia evidencia pide.

Pedido de Nico (2026-12-12 03:56): «También otras que no sean ibs, intradia en lo posible». En intradía el costo pesa más, así que la
puerta es la de la enmienda del PR 224: una estrategia sigue sólo si su propio bruto medido en DESC es ≥ 2 × su costo. Las que ya se sabe
que no llegan (bruto medido ≈ costo) quedan fuera acá mismo, con el número.

Puntaje = π × neto esperado en R × operaciones por mes × (1 − ρ con la madre). Mismo objeto que el lote 8. Una primera lista
(momentum de cierre, Z en RTY, Franklin con ATR alto, ORB tras NR7, Franklin en Europa, fade de LUX-IMB con stop ancho) se descartó al releer FACTORES: cada una choca
con un NO_REPETIR, y queda en `pozo()` con su motivo.
"""
from __future__ import annotations

from dataclasses import asdict

from edgelab.generador_prior.lote8_estrategias import MESES_REP, Estrategia

VERSION = "lote9_intradia_20261212"
MESES_DESC_NT8 = 146


def pozo() -> list[Estrategia]:
    E = [
        Estrategia(
            id="T__ES_YM", madre="T (FundedSync FtmEngine: ORB 15 min + KNN; F-FUNDEDSYNC-T-KNN, F-T-REVISADO-EN-R)",
            mercado="ES, YM (micros MES, MYM)",
            senal="la fábrica de T sin tocar: rango 09:30–09:45 NY, ruptura admitida por el KNN sobre operaciones sombra (prefijo causal)",
            entrada="la de la fábrica (ruptura del rango de 15 min)", salida="la de la fábrica (cierre de sesión o objetivo)",
            stop="riesgo inicial = clip(rango 09:30–09:45 × 1,25, 2, 100) puntos, como la fábrica", horario="09:45–16:00 NY; apta para Lucid",
            costo="fricción canónica de MES y MYM en R del riesgo inicial", datos="NT8 M1, meses DESC desde 2021-02 (régimen de T)",
            pi=0.45, neto_r=0.06, ops_mes=2 * 19 * 0.5, rho_madre=0.6, pruebas_nuevas=1,
            lectura="DESC: bruto ya visto ES +0,10 y YM +0,11 R desde 2020; acá se decide en neto por mes como canasta de dos"),
        Estrategia(
            id="R_ATRPHASE__ES_YM", madre="R (AtrPhase de FundedSync en R; F-R-ATRPHASE-EN-R: NQ +0,269 neto, ES +0,15)",
            mercado="ES, YM (micros)", senal="la fábrica de R (EMA 21, umbral 100, VWAP 2,5 ATR, entrada hasta 11:00 NY)",
            entrada="la de la fábrica", salida="la de la fábrica", stop="catástrofe 0,25 × ATR20 de la sesión previa, aplicado con el MAE",
            horario="09:30–16:00 NY; apta para Lucid", costo="fricción canónica de cada micro", datos="NT8 M1",
            pi=0.4, neto_r=0.10, ops_mes=2 * 3.1, rho_madre=0.6, pruebas_nuevas=1,
            lectura="DESC: ES ya medido (+0,15) entra como dato; YM nunca medido decide; canasta de dos en neto por mes"),
        Estrategia(
            id="Z_BANDA__ES", madre="Z-banda (F-Z-SEVERIDAD-DOSIS-RESPUESTA: ES +0,09; NQ 2018+ +0,32)", mercado="ES (MES)",
            senal="el centro de la banda de 9 configuraciones de Z (la fábrica Z_15_20_45): día de tendencia severo → continuación",
            entrada="la de la fábrica de Z", salida="la de la fábrica", stop="0,25 × ATR20 de la sesión previa con el MAE",
            horario="sesión de NY; apta para Lucid", costo="fricción canónica de MES", datos="NT8 M1, meses DESC desde 2018",
            pi=0.25, neto_r=0.05, ops_mes=2.0, rho_madre=0.5, pruebas_nuevas=1,
            lectura="DESC en neto; en RTY la misma regla colapsó en REP (F-Z-RTY-REP-COLAPSA), por eso π baja a 0,25"),
        Estrategia(
            id="FRANKLIN_T__SALIDA_CON_EL_DIA", madre="F-EOD-MOM-M1-FRICCION (siguiente) + F-FF1-LETF-CIERRE-B: la última media hora "
            "continúa el día (≈ +0,01 R) pero el viaje cuesta ≈ 0,05 R; como salida no hay viaje",
            mercado="NQ, ES (Franklin) y NQ (T)",
            senal="a las 15:30 NY, para cada posición abierta de Franklin o T: r1 = retorno del cierre previo (16:00) a 15:29",
            entrada="ninguna nueva (es una regla de salida sobre operaciones que ya están abiertas)",
            salida="si la posición va con el signo de r1, se mantiene hasta su salida de fábrica (16:00); si va en contra, se cierra a 15:30",
            stop="el de cada regla madre", horario="15:30–16:00 NY", costo="cero adicional: la salida ya se pagaba",
            datos="NT8 M1, operaciones DESC de Franklin y T", pi=0.3, neto_r=0.01, ops_mes=12 + 19, rho_madre=0.9, pruebas_nuevas=1,
            lectura="DESC: diferencia pareada por operación (salida nueva − salida de fábrica) en las que siguen abiertas a las 15:30"),
        Estrategia(
            id="PRE_FOMC_INTRADIA", madre="MRV3 pre-FOMC M1 (F-M1-RELVAL-EVENTOS-20Y: DESC Sh 0,73, t 2,40)",
            mercado="ES, NQ, YM, GC (micros)", senal="día de comunicado FOMC programado (calendario canónico, sin reuniones de emergencia)",
            entrada="compra 09:30 NY del día del comunicado", salida="13:55 NY (5 min antes del comunicado)",
            stop="sin stop de precio (como la madre)", horario="09:30–13:55 NY; apta para Lucid", costo="fricción canónica de cada micro",
            datos="NT8 M1", pi=0.45, neto_r=0.08, ops_mes=8 / 12 * 4, rho_madre=0.7, pruebas_nuevas=1,
            lectura="DESC: qué parte de la deriva de 24 h queda en la mañana del día; compara contra la madre de 24 h en R neto por mes"),
        Estrategia(
            id="C2VZ_GLOBEX__STOP_ANCHO", madre="C2VZ dentro de la sesión CME (F-C2VZ-GLOBEX-HOLDOUT-A6: bruto +0,068, neto +0,018; "
            "la fricción se come 3/4 con stop 0,5 ATR)", mercado="ES, NQ, YM, RTY (micros)",
            senal="compresión de VXN/VIX y VIX9D al cierre (la señal congelada de C2_VZ)", entrada="compra 18:00 ET",
            salida="09:30 ET", stop="1,0 × ATR20 (antes 0,5)", horario="18:00–09:30 ET dentro de la misma sesión CME; apta para el plano "
            "diario de las props", costo="fricción canónica de cada micro (la mitad en R que con 0,5 ATR)",
            datos="forward en papel (los datos históricos de la regla ya están gastados)", pi=0.3, neto_r=0.04, ops_mes=16,
            rho_madre=0.6, pruebas_nuevas=1,
            lectura="sólo forward con e-proceso, como pide F-C2VZ-GLOBEX-HOLDOUT-A6: un stop nuevo es regla nueva en datos no usados"),
        Estrategia(
            id="FRANKLIN__EMD_COSTO_REAL", madre="Franklin (F-FRANKLIN-OTROS-INDICES: EMD +0,123 R bruto en las tres épocas)",
            mercado="EMD", senal="la regla de Franklin sin cambios", entrada="10:00 NY", salida="16:00 NY o 2R",
            stop="mínimo o máximo de 09:30–10:00 NY", horario="10:00–16:00 NY; apta para Lucid", costo="fricción canónica de EMD medida "
            "con su spread de NT8, no estimada", datos="las operaciones ya leídas de Franklin en EMD", pi=0.4, neto_r=0.05, ops_mes=12,
            rho_madre=0.42, pruebas_nuevas=0,
            lectura="sin prueba nueva: re-costea con la fricción real de EMD para decidir si entra al forward junto a NQ"),
    ]
    E += [
        Estrategia(id="MOMENTUM_ULTIMA_MEDIA_HORA", madre="Gao y otros 2018", mercado="índices EE. UU. y fuera", senal="r1",
                   entrada="15:30", salida="16:00", stop="—", horario="NY", costo="micros", datos="NT8", pi=0.0, neto_r=-0.04,
                   ops_mes=20, rho_madre=0.0, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-EOD-MOM-M1-FRICCION (NO_REPETIR): neto −0,018 a −0,062 R en 12/12 celdas; el mecanismo (≈ 0,01 R) "
                                "vive como salida (FRANKLIN_T__SALIDA_CON_EL_DIA), no como entrada"),
        Estrategia(id="Z__RTY_REP", madre="Z", mercado="RTY", senal="Z", entrada="—", salida="—", stop="—", horario="NY",
                   costo="RTY", datos="NT8", pi=0.0, neto_r=-0.06, ops_mes=1, rho_madre=0.0, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-Z-RTY-REP-COLAPSA (NO_REPETIR): DESC +0,190 pero REP 2018–25 −0,058 y 2020–25 −0,341"),
        Estrategia(id="FRANKLIN__VOL_ALTA", madre="Franklin", mercado="YM, EMD, RTY", senal="ATR20 alto", entrada="10:00",
                   salida="16:00", stop="rango", horario="NY", costo="micros", datos="NT8", pi=0.0, neto_r=0.0, ops_mes=4,
                   rho_madre=0.9, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-FRANKLIN-FILTRO-ATR-NO-SIRVE-POR-MES (NO_REPETIR): por mes el filtro recorta operaciones sin "
                                "mejorar cada una (+0,24 vs +0,65 R por mes)"),
        Estrategia(id="ORB30_TRAS_NR7", madre="ORB + NR7", mercado="índices EE. UU.", senal="NR7", entrada="ruptura",
                   salida="15:55", stop="rango", horario="NY", costo="micros", datos="NT8", pi=0.0, neto_r=0.0, ops_mes=10,
                   rho_madre=0.5, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-MOTOR-PROP-RETIROS (NO_REPETIR: ORB30 y NR7 STOP en 6 futuros no confirman) y "
                                "F-DIA-TENDENCIA-CLASES-NUEVAS-NULAS (NR7 no anticipa el día de tendencia, AUC 0,49–0,53)"),
        Estrategia(id="INTRADIA_EUROPA_ASIA", madre="Franklin, T, R y SOM en otras aperturas", mercado="DAX, CAC, HSI, ASX",
                   senal="apertura local", entrada="—", salida="—", stop="—", horario="local", costo="Dukascopy", datos="Dukascopy",
                   pi=0.0, neto_r=0.0, ops_mes=20, rho_madre=0.3, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-TR-NO-TRANSFIERE-EUROPA (A y B, NO_REPETIR: bruto de T y R ≈ 0 en DAX, CAC y FTSE desde 2020) y "
                                "F-SOM-TRANSFER-NO; para Hong Kong y Australia no hay ninguna regla intradía con bruto medido"),
        Estrategia(id="RQ5_RQ6__CONTRATO_FIJO", madre="Roboquant RQ5/RQ6", mercado="ES, NQ", senal="banda de ruido / VWAP",
                   entrada="—", salida="—", stop="—", horario="NY", costo="micros", datos="NT8", pi=0.0, neto_r=0.0, ops_mes=20,
                   rho_madre=0.5, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="la mejora con contrato fijo era sesgo de nivel de precio (TAMANO-K52 en F-VENTAJA-EN-PUNTOS-NO-ESCALA); "
                                "neto en R negativo"),
        Estrategia(id="LUXIMB_FADE__STOP_AMPLIO", madre="fade de LUX-IMB", mercado="NQ", senal="impulso D3_20", entrada="a mercado",
                   salida="A", stop="ancho", horario="NY", costo="MNQ", datos="NT8", pi=0.0, neto_r=0.0, ops_mes=8, rho_madre=0.2,
                   pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-LUXIMB-EJECUCION-TIMING (NO_REPETIR): con stop de 0,5 a 2 D el bruto cae a la par de la fricción "
                                "(+0,043 → ≈ 0); neto negativo en 44/44 celdas. La señal es de timing, no de stop"),
        Estrategia(id="ORO__NOCHE_LARGA", madre="FXF2 (pierna nocturna larga del oro, t 5,04)", mercado="GC", senal="todos los días",
                   entrada="18:05 NY", salida="08:15 NY", stop="no", horario="noche CME", costo="GC", datos="NT8", pi=0.0, neto_r=0.0,
                   ops_mes=21, rho_madre=0.0, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-FLUJOS-INST-20Y (NO_REPETIR): el exceso nocturno del oro sobre comprar y mantener es negativo "
                                "(t −1,51): es exposición, no momento"),
        Estrategia(id="ORO__CORTO_0415", madre="EdgeReplica / oro 04:15", mercado="GC", senal="04:15 NY", entrada="04:15", salida="—",
                   stop="—", horario="Londres", costo="GC", datos="NT8", pi=0.0, neto_r=-4.4, ops_mes=21, rho_madre=0.0,
                   pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="bruto +1,6 ticks contra neto −4,4 ticks (F-AUDITORIA-UNIDADES-Y-VIEJAS): no llega ni a 1 × costo"),
        Estrategia(id="SOM__EMD_RTY", madre="SOM", mercado="EMD, RTY", senal="09:35 NY vs EMA12 M5", entrada="09:35", salida="cierre",
                   stop="8 × ATR14 M5", horario="NY", costo="micros", datos="NT8", pi=0.3, neto_r=0.0, ops_mes=40, rho_madre=0.5,
                   pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="bruto +0,030 R con neto ≈ 0 en EMD+RTY (F-SENALES-ESTABLES-SOM-FRANKLIN): bruto < 2 × costo"),
        Estrategia(id="REBOTE_NIVEL_SESION", madre="control de clusters HFT", mercado="NQ, RTY, YM", senal="regreso a nivel de la "
                   "sesión", entrada="toque", salida="±X", stop="X", horario="NY", costo="X = fricción / 0,08", datos="NT8", pi=0.3,
                   neto_r=0.0, ops_mes=30, rho_madre=0.3, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="bruto +0,07–0,10 R con la carrera fijada para que la fricción sea 0,08 R: ≈ 1 × costo"),
        Estrategia(id="NYO_RUPTURA", madre="ruptura de Londres a la apertura de NY", mercado="ES, YM", senal="ruptura H1",
                   entrada="H1", salida="24 barras", stop="1,5 × ATR20", horario="NY", costo="micros", datos="NT8", pi=0.3, neto_r=0.0,
                   ops_mes=10, rho_madre=0.8, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="neto ES −0,019, YM +0,055 (t 1,0) (F-NYO-RUPTURA-INFORMA-NO-PAGA); como filtro de Franklin es casi la "
                                "misma condición (Franklin ya exige romper Londres)"),
        Estrategia(id="TEMPORADA__INTRADIA", madre="TEMPORADA_RESULTADOS__RTY", mercado="RTY", senal="semanas de temporada",
                   entrada="09:30", salida="15:55", stop="no", horario="NY", costo="RTY ≈ 0,014 R", datos="NT8", pi=0.5,
                   neto_r=0.039 / 5 - 0.014, ops_mes=8, rho_madre=0.8, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="la madre gana ≈ 0,039 R por semana: ≈ 0,008 R por día, menos que el costo de 0,014 R por operación"),
        Estrategia(id="ORB_GAP__VIX", madre="ORB5 + filtro VIX", mercado="ES, NQ", senal="gap y VIX", entrada="ORB5", salida="cierre",
                   stop="rango", horario="NY", costo="micros", datos="NT8", pi=0.0, neto_r=0.0, ops_mes=10, rho_madre=0.5,
                   pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="F-ORB5-BRUTO-ESTABLE y F-FILTROS-CONTEXTO-SIN-FILTRO (NO_REPETIR): el ORB de 5 min no paga y el VIX "
                                "como filtro de reglas de apertura ya se refutó; queda el ORB de 30 min tras NR7, que cambia la fricción"),
        Estrategia(id="CIERRE_EXTREMO__REVERSION", madre="catálogo v1", mercado="índices", senal="cierre_extremo", entrada="apertura",
                   salida="cierre", stop="—", horario="NY", costo="micros", datos="NT8", pi=0.0, neto_r=0.0, ops_mes=20, rho_madre=0.9,
                   pruebas_nuevas=0, lectura="no se mide", motivo_fuera="es IBS con otro nombre (cierre en el 10 % del rango)"),
    ]
    for e in E:
        e.puntaje = 0.0 if e.motivo_fuera else round(max(e.pi * e.neto_r * e.ops_mes * (1 - e.rho_madre), 0.0), 5)
    return E


def seleccion() -> list[Estrategia]:
    vivas = sorted([e for e in pozo() if not e.motivo_fuera and e.neto_r > 0], key=lambda e: -e.puntaje)
    for e in vivas:
        e.elegida = True
    return vivas


def pruebas_nuevas() -> int:
    return sum(e.pruebas_nuevas for e in seleccion())


def potencia(e: Estrategia) -> tuple[float, int]:
    from edgelab.generador_prior import presupuesto as P
    if e.pruebas_nuevas == 0 or e.neto_r <= 0 or e.datos.startswith("forward"):
        return 0.0, 0
    meses = MESES_DESC_NT8
    n_desc, n_rep = int(e.ops_mes * meses), int(e.ops_mes * MESES_REP)
    if "desde 2021" in e.datos:
        n_desc = int(e.ops_mes * MESES_DESC_NT8 * 55 / 240)
    elif "desde 2018" in e.datos:
        n_desc = int(e.ops_mes * MESES_DESC_NT8 * 90 / 240)
    beta, _ = P.potencia_lapiz(n_desc, max(n_rep, 1), e.neto_r, 1.0, competidoras=1, publicado=None, mde_max=None)
    return round(float(beta), 3), n_desc


def volcar() -> dict:
    E = pozo()
    sel = {e.id for e in seleccion()}
    for e in E:
        e.elegida = e.id in sel
    return dict(version=VERSION, fecha="2026-12-12", pruebas_nuevas=pruebas_nuevas(),
                potencia={e.id: dict(zip(("beta", "n_desc"), potencia(e))) for e in E if e.elegida},
                elegidas=[asdict(e) for e in sorted([e for e in E if e.elegida], key=lambda e: -e.puntaje)],
                fuera=[asdict(e) for e in E if not e.elegida])
