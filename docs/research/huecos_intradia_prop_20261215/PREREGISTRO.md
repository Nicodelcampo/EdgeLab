# Pre-registro: huecos_intradia_prop_20261215 (`HUECOS_INTRADIA_PROP_20261215`, `4` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-15
Pedido: Nico, 2026-12-15 — revisar qué no se probó y podría sumar estrategias decorrelacionadas, idealmente intradía y aptas para props.
Etapa del embudo: EF2 (H2 y H3, ideas nuevas) y EF3 (H1, ejecución nueva de una regla ya congelada). HOLDOUT A5 y `TERMINAL >= 2026-10-01` no se leen.
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5, §3 costos, §4 y #11 lectura en dos preguntas).
Antecedentes: «IBS por sesión CME», «fin de mes cobertura cambiaria fix» y «gap domingo apertura Globex» con `tools/antecedentes.py`: ninguna de las tres está medida. Cercanos: `F-IBS-EJECUCION-REAL` (IBS durmiendo posición), `F-CARRIL2-CIERRE-SIN-DIFERENCIA` (entrar 18:00 o 15:56 da igual), `F-C2VZ-GLOBEX-SESION-CME` (otra señal, stop 0,5 ATR: la fricción se llevó 3/4), `F-FX-MACRO-FIX-20Y` (reloj FX diario, sin condicionar a fin de mes), `F-GAP-Y-RUPTURA-PREVIO-M1` (gap de apertura diario en índices, NO_REPETIR).
Cambio respecto a falla previa: C2VZ falló por fricción sobre un stop corto; H1 no usa stop y mide en ATR20. GAP-Y-RUPTURA era el gap de las 09:30 en índices; H3 es el de reapertura del domingo en divisas y oro. FXF1 operaba todos los días; H2 opera un día por mes y el signo lo da el mes de la bolsa.
Potencia previa: H1 ~186 meses y ~1.490 señales; con Sharpe 0,6 t ~2,4. H2 ~144 días de evento en DESC: sólo detecta efectos >= 0,09 ATR por evento (poca potencia). H3 ~250 eventos por mercado antes del filtro.

## Pruebas
1. `H1_IBS_SESION_NETO` (DESC+REP): ES, NQ, YM y RTY. Señal IBS 09:30–16:00 NY <= 0,20; salida al primer IBS > 0,50 o a las 5 sesiones; sin solape; sin stop. Ejecución: en cada sesión CME desde la siguiente a la señal hasta la de salida, compra a las 18:05 NY y vende a las 16:00. Nunca hay posición entre las 16:00 y las 18:05. Cada tramo paga fricción canónica base completa. Canasta mensual (media de los 4), R = puntos / ATR20 previo.
2. `H1_IBS_SESION_EXCESO` (DESC+REP): lo mismo menos el control de exposición: media de todas las ventanas del mismo índice, año y duración con la misma ejecución por tramos y el mismo costo.
3. `H2_FIX_FIN_DE_MES` (DESC): última sesión del mes, 6E y 6B (se saltean los meses cuyo último día está en embargo o es feriado). Signo = retorno de ES desde las 16:00 de la primera sesión del mes hasta las 16:00 de la anteúltima: ES sube → compra de 6E y 6B; ES baja → venta. Entra 3 h antes del fixing de las 16:00 de Londres y sale en el fixing (hora de Londres real, con sus cambios de horario). Media de los dos, neta de fricción, en ATR20.
4. `H3_GAP_DOMINGO` (DESC): 6E, 6B y GC. Gap = primera vela del domingo contra el último precio del viernes. Si |gap| >= 0,15 ATR20, opera contra el gap a las 18:15 del domingo y sale el lunes a las 16:00. Sin stop. Canasta mensual neta.

## Decisión
- BH q 0,10 sobre las 4. H1 queda CANDIDATA_PROP si pasan las dos y la suma neta sigue positiva con fricción adversa. Si sólo pasa la 1, la ganancia es exposición: no se usa.
- H2 y H3: si pasan BH en DESC se lee REP una sola vez con la misma regla, sin tocar nada; si no, REP queda sin leer.
- No se cambian horas, umbrales ni mercados después de ver el resultado.

Se publica además, sin decidir: H1 por índice, por bloque y con fricción adversa; peor tramo y pérdida máxima dentro del tramo en ATR; correlación diaria de H1 con T, R, Z, RQ5 y Franklin (`auditoria_cartera_20261126/SERIES_AUDITORIA_DIARIAS.csv.gz`, traducción propia en NQ).

Justificación económica: H1, provisión de liquidez a quien vende al cierre, ya medida; se pregunta si sobrevive a las reglas de cuentas que no dejan dormir posición. H2, fondos extranjeros que cubren acciones de EE. UU. deben vender dólares al fixing de fin de mes cuando la bolsa subió (Melvin y Prins 2015). H3, poca liquidez en la reapertura del domingo exagera el precio.
Cómo podría refutarse: H1 si pagar un viaje por sesión deja el neto o el exceso en cero; H2 y H3 si la media neta no supera cero en DESC.
Población: H1, sesiones con IBS <= 0,20 no solapadas; H2, último día hábil de cada mes; H3, reaperturas de domingo con gap grande. Alternativas no elegidas: continuación del gap, otras horas del fixing, estado continuo, mercados con spread sólo estimado (SI, HG, CL, NG, ZN, ZB).

K68: excluye — se descarta toda ventana con empalme (`CC.saltos_por_empalme`). En H3 el criterio puede descartar algún gap real grande en semanas de roll; se conoce antes de entrar.
Diagnóstico de mecanismo: no aplica — reglas fijas, sin grilla.
Pregunta 1: R neto mensual de cada prueba contra cero.
Pregunta 2: H1 contra el control de exposición; H2 y H3 contra la dirección opuesta y, en H2, la misma regla en sesiones que no son fin de mes (descriptivo).
Frecuencia: ~8 señales por mes en H1, 2 operaciones por mes en H2 y hasta ~6 en H3; se reporta.
