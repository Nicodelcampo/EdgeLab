"""Lote 8: estrategias operables armadas sobre lo que ya funciona (2026-12-12).

Estado: experimental. Declara, ANTES de medir, diez estrategias concretas (mercado, señal, entrada, salida, stop, horario, costo)
que salen de las reglas ya replicadas y de la materia prima que mejor las alimenta. No usa retornos nuevos: los números de la madre
son los ya leídos (lotes 6 y 7, PR 211/221; re-evaluación del PR 225). Pre-registro:
docs/research/ideas_baratas_20261212/PREREGISTRO_LOTE8.md.

Pedido de Nico (2026-12-12 03:40): «en vez de seguir con el motor probá estrategias seleccionando la mejor materia prima» y «basate en
lo que ya funciona bien». Por eso el pozo es chico y anclado en las madres vivas: IBS en índices (familia de Carril 2, la que explica
el 80 % del R/mes de la cartera débil), la temporada de resultados en RTY, el gotobi del yen, U1-CRUZADO y el pre-FOMC.

Puntaje de cada candidata = π × neto_R × operaciones_mes × aporte_nuevo, donde
- π = P(real) de la madre × supervivencia de la transferencia (dentro de la clase 5/12, PR 205) × ajustes declarados;
- neto_R = bruto esperado si es real (bruto de la madre medido en nuestro DESC, achicado) − costo propio del mercado, en R = ATR20;
- aporte_nuevo = 1 − ρ con la madre (lo que agrega a la cartera que ya la tiene).
Una candidata con neto_R ≤ 0 no entra aunque tenga buen π: no pagaría el costo ni siendo real.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass

VERSION = "lote8_estrategias_20261212"
TRANSFER_CLASE = 5 / 12          # supervivencia de la transferencia dentro de la clase (PR 205)

# Madres ya medidas (sólo lo leído; fuentes en el pre-registro).
IBS_US = dict(p_real=0.963, neto_r=0.095, bruto_sobre_costo=8.0, ops_mes_contrato=1.5)   # familia ES/YM/RTY/EMD, DESC+REP
TEMPORADA_RTY = dict(p_real=0.533, neto_r_si_real=0.039 / 0.533, ops_mes=1.6)
GOTOBI_USDJPY = dict(p_real=0.60, bruto_sobre_costo=1.8, costo_frac=0.6e-4)               # 1,8× a px 150: no pasa 2× costo


@dataclass
class Estrategia:
    id: str
    madre: str
    mercado: str
    senal: str
    entrada: str
    salida: str
    stop: str
    horario: str
    costo: str
    datos: str
    pi: float
    neto_r: float
    ops_mes: float
    rho_madre: float
    pruebas_nuevas: int          # celdas que suma al registro global (0 si ya estaba contada)
    lectura: str                 # qué se mide en el lote 8 y qué no
    puntaje: float = 0.0
    elegida: bool = False
    motivo_fuera: str = ""


def _ibs_fuera(mercado, ejecucion, cierre, apertura, costo_r, costo_txt, datos):
    # Fuera de EE. UU. Carril 2 transfiere pero achica después de 2009 (F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO-B): π × 0,6 y bruto ½.
    bruto = IBS_US["neto_r"] * (1 + 1 / IBS_US["bruto_sobre_costo"]) * 0.5
    return Estrategia(
        id=f"IBS__{mercado}", madre="IBS (F-ATH-IBS-NQ-REPLICA, familia ES/YM/RTY/EMD)", mercado=f"{mercado} (ejecución {ejecucion})",
        senal=f"IBS = (cierre − mínimo)/(máximo − mínimo) de las velas M1 {apertura}–{cierre} − 5 min, hora local; dispara si IBS < 0,10",
        entrada=f"compra a mercado 5 min antes del cierre de la sesión de contado ({cierre} local)",
        salida="vende 5 min antes del cierre del primer día con IBS > 0,5 (misma cuenta)",
        stop="sin stop de precio (la madre no lo tiene); se reporta aparte un stop de catástrofe de 3 R sólo como descripción",
        horario=f"sesión de contado local; tenencia típica 1–5 sesiones (no apta para Lucid: queda overnight)",
        costo=costo_txt, datos=datos, pi=round(IBS_US["p_real"] * TRANSFER_CLASE * 0.6, 3), neto_r=round(bruto - costo_r, 4),
        ops_mes=IBS_US["ops_mes_contrato"], rho_madre=0.4, pruebas_nuevas=0 if mercado == "DAX" else 1,
        lectura="DESC sola, como pata de la familia IBS fuera de EE. UU. (una decisión para la canasta; cada mercado se reporta)")


def pozo() -> list[Estrategia]:
    E = [
        _ibs_fuera("DAX", "FDXM micro DAX de Eurex, 1 €/punto", "17:30", "09:00", 1.5 / (0.012 * 23000 * 1.25),
                   "1,5 puntos ida y vuelta (spread + comisión del micro) ≈ 0,004 R", "Dukascopy DEUIDXEUR M1 (dataset ya en Kaggle)"),
        _ibs_fuera("CAC40", "FCE de Euronext o CFD FRA40", "17:30", "09:00", 1.0 / (0.011 * 7500 * 1.25),
                   "1 punto ida y vuelta ≈ 0,010 R", "Dukascopy FRAIDXEUR M1 (salida del cuaderno edgelab-m1-indice-fra, PR 214)"),
        _ibs_fuera("HSI", "MHI mini Hang Seng de HKEX", "16:00", "09:30", 2.0 / (0.015 * 25000 * 1.25),
                   "2 puntos ida y vuelta ≈ 0,004 R", "Dukascopy HKGIDXHKD M1 (cuaderno edgelab-m1-indice-hkg en la segunda cuenta)"),
        _ibs_fuera("ASX200", "SPI 200 de ASX", "16:00", "10:00", 1.5 / (0.009 * 8500 * 1.25),
                   "1,5 puntos ida y vuelta ≈ 0,016 R", "Dukascopy AUSIDXAUD M1 (cuaderno edgelab-m1-indice-aus en la segunda cuenta)"),
        Estrategia(
            id="IBS_US__VOL_ALTA", madre="IBS familia ES/YM/RTY/EMD", mercado="ES, YM, RTY y EMD (micros MES, MYM, M2K, EMD)",
            senal="la misma IBS < 0,10 de 09:30–15:55 NY, sólo si el régimen del cierre es vol_alta (rango de 5 días / rango de 60 "
                  "en su tercil alto, `catalogo_condiciones` v1, PR 216)",
            entrada="compra 15:55 NY", salida="vende 15:55 NY del primer día con IBS > 0,5",
            stop="sin stop de precio (madre); catástrofe 3 R descriptiva", horario="cierre de contado NY; 1–5 sesiones",
            costo="costo canónico de cada micro (≈ 0,014 R por operación en ES)", datos="NT8 M1 (edgelab-nt8-m1-futuros)",
            pi=round(IBS_US["p_real"] * 0.35, 3), neto_r=round(IBS_US["neto_r"] * 1.5, 4), ops_mes=6 * 0.35, rho_madre=0.59,
            pruebas_nuevas=1,
            lectura="DESC sola contra cero y contra su complemento (IBS sin vol_alta); si gana, entra al forward como peso extra de la "
                    "familia en vol_alta. Nunca REP propia: la REP de RTY y EMD es del lote 7"),
        Estrategia(
            id="IBS_US__TENDENCIA", madre="IBS familia ES/YM/RTY/EMD", mercado="ES, YM, RTY y EMD (micros)",
            senal="IBS < 0,10 sólo si el cierre de contado previo está sobre su media de 200 sesiones (filtro de Connors)",
            entrada="compra 15:55 NY", salida="vende 15:55 NY del primer día con IBS > 0,5",
            stop="sin stop de precio (madre); catástrofe 3 R descriptiva", horario="cierre de contado NY; 1–5 sesiones",
            costo="costo canónico de cada micro", datos="NT8 M1",
            pi=round(IBS_US["p_real"] * 0.30, 3), neto_r=round(IBS_US["neto_r"] * 1.3, 4), ops_mes=6 * 0.6, rho_madre=0.77,
            pruebas_nuevas=1,
            lectura="DESC sola contra cero y contra su complemento; compite con VOL_ALTA (son hipótesis opuestas: si ganan las dos, "
                    "el filtro no aporta)"),
        Estrategia(
            id="IBS_US__SALIDA_APERTURA", madre="IBS familia ES/YM/RTY/EMD", mercado="ES, YM, RTY y EMD (micros)",
            senal="la misma IBS < 0,10 de 09:30–15:55 NY", entrada="compra 15:55 NY",
            salida="vende a las 09:45 NY de la sesión siguiente, siempre (sólo la noche y la apertura)",
            stop="sin stop de precio; catástrofe 3 R descriptiva", horario="15:55 → 09:45 NY, una noche",
            costo="costo canónico de cada micro", datos="NT8 M1",
            pi=round(IBS_US["p_real"] * 0.5, 3), neto_r=round(IBS_US["neto_r"] * 0.55, 4), ops_mes=6, rho_madre=0.7,
            pruebas_nuevas=1,
            lectura="DESC sola: dice si la reversión vive en la noche; con menos exposición, mejor para cuentas con tope diario"),
        Estrategia(
            id="TEMPORADA_RESULTADOS__EMD", madre="TEMPORADA_RESULTADOS__RTY (lotes 6–7)", mercado="EMD (S&P 400 E-mini)",
            senal="semana (lunes apertura CME → viernes 16:00 NY) cuyo lunes cae entre el día 10 y el 45 corridos tras el cierre de "
                  "trimestre", entrada="compra a la apertura CME del lunes (domingo 18:00 NY)", salida="vende viernes 16:00 NY",
            stop="sin stop de precio (madre); catástrofe 3 R descriptiva", horario="semana completa",
            costo="costo canónico de EMD", datos="NT8 M1",
            pi=round(TEMPORADA_RTY["p_real"] * 0.6, 3), neto_r=round(TEMPORADA_RTY["neto_r_si_real"], 4), ops_mes=1.6,
            rho_madre=0.8, pruebas_nuevas=1,
            lectura="DESC sola, exceso sobre la deriva semanal de las demás semanas (igual que RTY); se decide junto a RTY como familia"),
        Estrategia(
            id="PRE_FOMC_FUERA__BRUTO", madre="pre-FOMC (papel en índices; F-PRE-FOMC-TRANSFER-CLASES)",
            mercado="ZN, ZB, 6E, 6B, SI, HG, CL, NG (canasta, igual riesgo)",
            senal="día de comunicado FOMC (calendario de la Fed)", entrada="24 h antes del comunicado, en la dirección congelada de cada "
            "futuro", salida="5 min antes del comunicado", stop="sin stop de precio (regla congelada)", horario="24 h previas al comunicado",
            costo="costo canónico de cada futuro", datos="NT8 M1",
            pi=0.45, neto_r=0.06, ops_mes=0.67, rho_madre=0.3, pruebas_nuevas=0,
            lectura="sin prueba nueva: separa el bruto del neto ya leído (+6 pb) por futuro para pasar la puerta de 2× costo antes de "
                    "gastar REP (re-evaluación del PR 225, punto 4)"),
        Estrategia(
            id="IBS_US__CFD_SWAP", madre="IBS NQ y familia", mercado="US100, US500, US30, US2000 en CFD (cuenta tipo Axi Select)",
            senal="la misma IBS < 0,10", entrada="compra 15:55 NY", salida="primer día con IBS > 0,5",
            stop="sin stop de precio", horario="1–5 sesiones",
            costo="spread del CFD + financiación nocturna declarada (tasa de referencia + 2,5 % anual / 360 por noche sobre el nominal)",
            datos="las operaciones DESC ya leídas de la familia; sin señal nueva",
            pi=IBS_US["p_real"], neto_r=round(IBS_US["neto_r"] - 0.035, 4), ops_mes=6, rho_madre=1.0, pruebas_nuevas=0,
            lectura="sin prueba nueva: re-costea las operaciones ya leídas con el swap; decide si IBS es operable en CFD de prop o sólo "
                    "en futuros (F-SWAP-CFD-COME-CARRIL2)"),
    ]
    # Candidatas del pozo que no entran, con el número que las deja afuera.
    cruces_costo = GOTOBI_USDJPY["costo_frac"] * GOTOBI_USDJPY["bruto_sobre_costo"]
    E += [
        Estrategia(id="GOTOBI__CRUCES_YEN", madre="GOTOBI__USDJPY", mercado="EURJPY, GBPJPY, AUDJPY, CHFJPY",
                   senal="gotobi lun–jue", entrada="03:00 JST", salida="09:55 JST", stop="0,5·ATR20", horario="03:00–09:55 JST",
                   costo="1,2–2,0 pb ida y vuelta (2–3× USDJPY)", datos="copia HF de Dukascopy, 39 meses", pi=round(0.6 * TRANSFER_CLASE, 3),
                   neto_r=round((cruces_costo - 1.2e-4) / 0.0075, 4), ops_mes=2.8 * 4, rho_madre=0.7, pruebas_nuevas=0,
                   lectura="no se mide",
                   motivo_fuera="el bruto del gotobi en USDJPY es ≈ 1,1 pb y los cruces cuestan 1,2–2,0 pb: neto negativo aun siendo real"),
        Estrategia(id="GOTOBI_REVERSO__USDJPY", madre="GOTOBI__USDJPY", mercado="USDJPY", senal="gotobi", entrada="venta 10:00 JST",
                   salida="15:00 JST", stop="0,5·ATR20", horario="10:00–15:00 JST", costo="0,6 pb", datos="Dukascopy",
                   pi=0.0, neto_r=0.0, ops_mes=2.8, rho_madre=0.3, pruebas_nuevas=0, lectura="no se mide",
                   motivo_fuera="ya medida como J02 de la fábrica SQX (tanda 5): t −0,07; no se repite"),
        Estrategia(id="U1_CRUZADO__ES", madre="U1-CRUZADO", mercado="señal en USA500 CFD, ejecución en ES",
                   senal="área LUX-IMB de ≥ 3 zonas, alejamiento 8× y regreso 75 %", entrada="tick siguiente", salida="borde lejano",
                   stop="tope 3× la distancia", horario="24 h", costo="ES canónico", datos="ticks USA500 (sin almacén de zonas)",
                   pi=0.05, neto_r=0.089, ops_mes=26, rho_madre=0.6, pruebas_nuevas=1, lectura="no se mide",
                   motivo_fuera="U1 sólo funcionó desde 2025 (OOS 2023–2025 ≈ 0) y el traslado del 08-12 ya mostró fragilidad: el DESC "
                                "anterior a 2025 no informa y armar las zonas de USA500 es caro; U1 sigue en forward con su e-proceso"),
        Estrategia(id="TT__DE40", madre="TT-NQ (Turnaround Tuesday)", mercado="DAX", senal="lunes bajista", entrada="lunes cierre",
                   salida="SMA9", stop="no", horario="semanal", costo="1,5 pt", datos="DEUIDXEUR", pi=0.08, neto_r=0.03, ops_mes=1.1,
                   rho_madre=0.5, pruebas_nuevas=1, lectura="no se mide",
                   motivo_fuera="TT-NQ en REP fue LADO (exposición larga, no el lunes) y TT-YM no replicó; ≈ 130 operaciones en DESC"),
    ]
    for e in E:
        e.puntaje = round(max(e.pi * e.neto_r * e.ops_mes * (1 - e.rho_madre), 0.0), 5) if not e.motivo_fuera else 0.0
    return E


def seleccion(n: int = 10) -> list[Estrategia]:
    """Las n mejores con neto > 0 y sin motivo de exclusión (el CFD entra siempre: decide operabilidad, no edge)."""
    E = pozo()
    vivas = [e for e in E if not e.motivo_fuera and e.neto_r > 0]
    vivas.sort(key=lambda e: (e.id != "IBS_US__CFD_SWAP", -e.puntaje))
    vivas = sorted(vivas[:n], key=lambda e: -e.puntaje)
    for e in vivas:
        e.elegida = True
    return vivas


def pruebas_nuevas() -> int:
    return sum(e.pruebas_nuevas for e in seleccion())


MESES_DESC = {"NT8": 146, "Dukascopy": 100}   # DESC de NT8 (PR 216); Dukascopy M1 de índices desde 2012 aprox.
MESES_REP = 42


def potencia(e: Estrategia) -> tuple[float, int]:
    """β previa de la candidata con `presupuesto.potencia_lapiz` (efecto ya achicado: publicado=None) y n en DESC."""
    from edgelab.generador_prior import presupuesto as P
    if e.pruebas_nuevas == 0 or e.neto_r <= 0:
        return 0.0, 0
    meses = MESES_DESC["Dukascopy"] if "Dukascopy" in e.datos else MESES_DESC["NT8"]
    n_desc, n_rep = int(e.ops_mes * meses), int(e.ops_mes * MESES_REP)
    beta, _ = P.potencia_lapiz(n_desc, max(n_rep, 1), e.neto_r, 1.0, competidoras=1, publicado=None, mde_max=None)
    return round(float(beta), 3), n_desc


def volcar() -> dict:
    E = pozo()
    sel = {e.id for e in seleccion()}
    for e in E:
        e.elegida = e.id in sel
    pot = {e.id: potencia(e) for e in E if e.id in sel}
    return dict(potencia={k: dict(beta=b, n_desc=n) for k, (b, n) in pot.items()},version=VERSION, fecha="2026-12-12", pruebas_nuevas=pruebas_nuevas(),
                elegidas=[asdict(e) for e in sorted([e for e in E if e.elegida], key=lambda e: -e.puntaje)],
                fuera=[asdict(e) for e in E if not e.elegida])
