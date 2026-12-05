# MOTOR_V4_PRIMAS: el motor V3-T con primas fechadas nuevas, medido como proceso contra placebo (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2 (exploratorio en DESC+REP; el HOLDOUT A5 de la línea del motor ya se usó el 29-nov). Familia nueva
`MOTOR_V4_PRIMAS` (padres `MOTOR_V3`, `META_SIMULADOR_EDGELAB_V2`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «pasame métricas del meta simu y llevá adelante tu propuesta». Es la propuesta §4.2 de
  `docs/research/paneo_conexion_20261205/PANEO.md`: darle al motor V3-T (el único generador con ventaja confirmada como proceso) más
  materia prima de prima conocida y fechada.
- Módulos, commiteados antes de correr:
  - `edgelab/metasimu/primas_v4.py`: las reglas nuevas;
  - `tools/motor_v4_primas_20261205.py`: la corrida.
- Reutiliza el universo V2 regenerado (`tools/metasimu_v2_m1_universo.py`), `backtest_single_v2`, `_null_signal_v2`,
  `motor_v3_20261130.seleccionar_con_topes` y la medida en exceso de caja de `metasimu_v2_holdout` (K66).
- Costos: los del motor V2 (`ETF_FRIC_RT_BPS_V2` en ETF; los costos de futuros del V2), sin cambios.

Cambio respecto a falla previa:
- F-METASIMU-FUTUROS-SIN-MATERIA-PRIMA, F-PROCESO-GENERADOR-V3-SIN-VENTAJA y F-MOTOR-MINI-BUILDER-MEJORAS-DESC midieron procesos con
  materia prima genérica (reglas H1 genéricas, sesión genérica) o con otro selector, y no tuvieron ventaja.
- Acá no cambia el selector (V3-T, el que confirmó): sólo se agrega materia prima de prima publicada, con su año de publicación.
- La semana de vencimiento de opciones queda afuera por F-FLUJOS-INST-20Y (NO_REPETIR).
- La deriva pre-FOMC (F-PRE-FOMC-LIMPIO-20Y, EN_SEGUIMIENTO, sin peso autónomo) entra sólo como una regla más que el motor puede elegir o
  no, con el calendario programado limpio de esa campaña.

Antecedentes:
- `python tools/antecedentes.py "víspera de feriado pre-FOMC halloween vencimiento opciones ciclo FOMC pendiente curva motor"`:
  - PRE_FOMC_LIMPIO_20Y (5 pruebas): Sharpe 0,39 en ES/NQ/YM tras limpiar el calendario.
  - GEN_SESION2: víspera de feriado +0,045 R neto en índices, p 0,082.
  - MOTOR_V3: V3-T 0,66 en exceso en DESC+REP.
  - F-METASIMU-V2-ORTOGONAL-PERO-CARRIL2-ADENTRO: el motor gana con primas conocidas aplicadas a otros activos.
- Literatura: Ariel 1990, Bouman y Jacobsen 2002, Lucca y Moench 2011/2015, Cieslak, Morse y Vissing-Jorgensen 2014/2019, Fama y Bliss 1987.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K68:
- K66: exceso de caja dentro de la medida.
- K60: sólo DESC+REP; las filas fuera de DESC+REP están en NaN en el caché.
- K58: reloj NY; todas las fechas de las reglas se conocen antes (feriados por regla de calendario de la NYSE, no por los huecos de los
  datos; FOMC programadas; tasas del día anterior).
- K55: diagnóstico de mecanismo abajo.
- Sesgo declarado: las primas se eligieron por estar publicadas, no mirando estos datos; aun así, varias se conocen desde antes del período
  y el motor ya miró DESC+REP de las demás reglas.

Potencia previa: 16 orígenes, 144 meses de DESC+REP. El efecto mínimo detectable del Sharpe con potencia 0,8 es ≈ 0,77. Una mejora de
0,1–0,3 sobre V3-T no se distingue como prueba absoluta. La prueba es contra 20 placebos del mismo proceso, con resolución 1/21, y
`tools/potencia_previa.py` no aplica a una comparación por rango. Un NO_CONCLUYENTE no refuta las primas: es falta de N.

Diagnóstico de mecanismo:
- Sin grilla: un solo juego de parámetros por regla, el de la fuente.
- Se publican:
  - las reglas nuevas que elige el motor en cada origen y la cartera del origen 2026;
  - el Sharpe en exceso por origen (los episodios);
  - los activos distintos y las entradas por mes;
  - el Sharpe en exceso de cada regla nueva sola por activo (mediana y cuántas positivas), descriptivo.

## Reglas nuevas (`edgelab/metasimu/primas_v4.py`)
Aplicadas a las 45 series D1 del universo (39 ETF y 6 futuros CME D1), en pares L/S simétricos:

| Regla | Mecanismo | Año habilitada (`fechas_publicacion`) |
|---|---|---|
| `PREHOL_L/S` | Sesión anterior a un feriado NYSE de día de semana (Ariel 1990) | 1990 |
| `PREFOMC_L/S` | Día de la reunión FOMC programada, comprado desde el cierre anterior (Lucca y Moench) | 2011 |
| `FOMCCYC_L/S` | Semanas pares del ciclo FOMC, 0/2/4/6 (Cieslak, Morse y Vissing-Jorgensen) | 2016 |
| `HALLOWEEN_LS` | Comprado de noviembre a abril, vendido de mayo a octubre (Bouman y Jacobsen 2002) | 2002 |
| `TERM_LS` (sólo TLT, IEF, IEI y TIP) | Largo duración si la pendiente 10a − 3m del día anterior supera su media de 252 días; corto si no (Fama y Bliss 1987, Campbell y Shiller 1991) | 1991 |

## Prueba (una)
- **BASE:** V3-T sobre el universo V2: K = 10, ≤ 2 por activo, ≤ 4 por arquetipo, t del retorno total, generador fechado simétrico,
  regenerar cada 12 meses, orígenes 2010…2025.
- **V4:** el mismo proceso sobre el universo V2 más las reglas nuevas.
- **Placebo:** el mismo proceso sobre el universo V2 más las reglas nuevas reemplazadas por su NULO_DIR (`_null_signal_v2` con 20 semillas):
  misma dirección, mismo ciclo de actividad y tenencia, entradas al azar.
- **Estadístico:** Sharpe mensual en exceso de caja de la cartera elegida fuera de muestra (144 meses).
  p = (1 + #placebos con Sharpe ≥ V4) / 21.
- **Veredicto:**
  - ADOPTA_V4 si p ≤ 0,10 y Sharpe(V4) ≥ Sharpe(BASE) − 0,05: el forward del motor pasa a V4 en paralelo con V3-T, no en reemplazo;
  - NO_CONCLUYENTE si Sharpe(V4) > Sharpe(BASE) pero p > 0,10;
  - NO_MEJORA en el resto.
- Ningún número de esta corrida es confirmación: la confirma el forward.

## Justificación económica
El motor gana eligiendo, con lo pasado, dónde rinden hoy primas conocidas. Primas de calendario y de curva con mecanismo documentado
amplían lo que puede elegir, y son poco correlacionadas con la reversión corta y la tendencia que ya tiene:
- flujos y liquidez antes de feriados;
- toma de riesgo alrededor de la Fed;
- estacionalidad de la prima de riesgo;
- prima de plazo.

Más materia prima con prima, más N efectivo para el mismo selector.

## Cómo podría refutarse
- V4 no supera a sus placebos (p > 0,10): las reglas nuevas no aportan dirección ni momento más allá de su exposición.
- V4 queda por debajo de BASE: la materia prima nueva diluye la selección.
- El motor no elige ninguna regla nueva en ningún origen: no aportan como materia prima, aunque alguna tenga ventaja sola.
