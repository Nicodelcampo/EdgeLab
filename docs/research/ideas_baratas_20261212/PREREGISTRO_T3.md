# Ideas baratas, tanda T3 en cripto — pre-registro (2026-12-12)

Estado: PRE-REGISTRO. 3 pruebas. Familia nueva `IDEAS_BARATAS_T3`. Etapa EF2 (DESC) y EF3 (REP).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
Fecha: 2026-12-12. Rama `claude/ideas-baratas-relectura-20261212` (PR 224), después de las tandas 1 (40) y 2 (72).
Pedido: Nico, 2026-12-12 — «Integralo y seguí iterando. Seguro hay materia prima o fuentes que si relees te sugiere que hacer». Las
decisiones de método son mías según el North Star (delegado por Nico el 2026-12-11). El cruce con cripto sale del ranking de
monetización (cuenta propia de cripto primero) y de que cripto casi no correlaciona con los futuros de las tandas 1 y 2.
Definición congelada: `edgelab/generador_prior/ideas_baratas_t3.py` (VERSION `ideas_baratas_t3_20261212`) y el cuaderno
`tools/kaggle_ideas_t3_cripto.py`, committeados con este pre-registro; la lista y las cuentas en `IDEAS_T3.json` y `SHORTLIST_T3.md`.

## Justificación económica
El frente cripto del libro es de sección cruzada (XSMOM, OFI, CM4, BAB, builders, combo CM4+XSMOM); faltan ideas de serie de tiempo,
calendario y eventos, que deberían correlacionar poco con ese frente y con los futuros. Se declararon 64 celdas en cuatro canastas
(mayores, 10 alts líquidas, par ETH/BTC y perpetuos recién listados) y se pasaron por la misma puerta de 2 × costo que las tandas 1 y 2,
con el costo de la campaña cripto (20 pb ida y vuelta más funding real) subido por canasta. Pasan 3:
- CME_HUECO_K3__MAYORES: el futuro de bitcoin de CME cierra el fin de semana y el precio de los perpetuos se mueve sin él; quien
  arbitra entre los dos rearma cobertura al reabrir y el hueco tiende a cerrarse. Es práctica de mesa sin fuente publicada verificada,
  así que va con prior de «regla» y origen plantilla de terceros (π 0,06), no como efecto publicado. Tenencia de 3 días.
- LISTADO_CORTO_K10/K20__NUEVOS: tras el listado entran desbloqueos y ventas de quienes recibieron la moneda gratis o en preventa, y la
  demanda del anuncio se agota (Benedetti y Kostovetsky 2021, Digital tulips? Returns to investors in initial coin offerings). Corto en
  la moneda nueva cubierto con BTC, 10 y 20 días.
Todo lo demás (lunes, fin de semana, cambio de mes, FOMC, BTC adelanta a las alts, vencimiento de opciones, sesión de Asia, funding
antes de liquidaciones y las 5 reglas de precio de la tanda 2 en las tres canastas líquidas) no paga 2 × costo y no se mide.

## Regla (fijada en `tools/kaggle_ideas_t3_cripto.py`)
- CME_HUECO_K3__MAYORES: BTCUSDT y ETHUSDT perpetuos, barras de 4 h (cierre = apertura + 4 h). Hueco = cierre del domingo 20:00 UTC
  contra cierre del viernes 20:00 UTC. Si |hueco| > 1,5 %, toma el lado contrario al cierre del domingo 20:00 UTC y sale a los 3 días.
  Pesos por inversa del desvío diario de los 30 días previos al viernes; un evento por domingo (los dos activos juntos). Neto = bruto −
  20 pb ida y vuelta + funding real de la tenencia.
- LISTADO_CORTO_K10/K20__NUEVOS: un perpetuo entra por primera vez al top-25 de `UNIVERSO_PIT.csv` (rango por volumen de los 30 días
  previos) habiéndose listado en los 31 días anteriores al inicio del mes. Se vende a las 00:00 UTC del día 2 de ese mes y se compra
  BTC por el mismo monto; sale a los 10 o 20 días. La fecha de listado es la primera fila del archivo y sólo vale si el día anterior
  también es de la fase (si no, no se sabe si se listó ese día y el evento se descarta). Neto = bruto − 50 pb ida y vuelta + funding
  real de las dos patas. Promedio por mes.
- Frontera: sólo días DESC (y después REP) de `edgelab.holdout.a5_bloque`, filtrados dentro de Kaggle con pyarrow antes de pasar a
  pandas, con una verificación (`assert`) de que ninguna fila quedó fuera; el universo mensual sólo usa meses enteros dentro de la fase
  (19 en DESC y 8 en REP entre 2020-09 y 2026-09). Toda ventana de tenencia y de desvío previo tiene que ser contigua dentro de la fase.
  Nunca HOLDOUT, EMBARGO ni el bloque final; el dataset sellado de cripto no se toca, ni se baja nada con meses reservados a la nube de
  Duet. El dataset es `nicolasbuttaro/edgelab-cripto-pit-desarrollo` (1D con funding, 4H y el universo) y se lee sólo dentro de Kaggle.
- Orden: DESC primero. REP se corre sólo si DESC se reporta, con el mismo cuaderno (`python tools/kaggle_ideas_t3_cripto.py REP`).

## Cómo podría refutarse
- Si el neto medio por evento de CME_HUECO_K3__MAYORES es ≤ 0 en DESC+REP con IC 95 % que excluye +0,5 % por evento.
- Si el neto medio por mes de LISTADO_CORTO es ≤ 0 en DESC+REP con IC 95 % que excluye +1 % por mes, o si la de 20 días no supera a la
  de 10 (el supuesto de que la presión vendedora dura semanas es falso).
- Si el hueco de CME no se cierra más que un movimiento de igual tamaño en fechas sorteadas del mismo activo (placebo de momento).

Antecedentes: `python tools/antecedentes.py "hueco CME fin de semana bitcoin reversión"`, «listado nuevo cripto venta corta perpetuo
nuevo» y «funding liquidación cripto». Resultado: ninguna familia mide el hueco de CME ni el corto de listados; lo parecido es de
sección cruzada (CRIPTO_BUILDER_FLUJO y V2 PISTA_VIVA, CRIPTO_OFI_PRE_2017_2020 EN_SEGUIMIENTO, CRIPTO_COMBO_HOLDOUT_A5 PISTA_VIVA),
F-CRIPTO-OI-POSICIONAMIENTO-SIN-VENTAJA (SIN_FACTOR), F-C2VZ-VENTAJA-NOCTURNA (NO_REPETIR, futuros de índices, otra sesión) y
F-CRIPTO-FUNDING-CARRY-PIT (NO_REPETIR).
Cambio respecto a falla previa: F-CRIPTO-FUNDING-CARRY-PIT midió el carry puro de funding y la reversión de un shock de funding de 8 h;
la celda FUNDING_PRE_LIQ__MAYORES de esta tanda era otra regla (funding extremo antes de una cascada de liquidaciones) pero no pasa la
puerta de costo y no se mide, así que no se repropone nada de esa familia. Las 3 celdas medidas son de calendario y evento, no de
funding ni de sección cruzada, y el funding entra sólo como costo real.
Potencia previa: `presupuesto.potencia_lapiz(n_desc, n_rep, bruto_achicado, sd=1, competidoras=2, mde_max=None)` por celda (en
`IDEAS_T3.json`): β 0,105 para el hueco de CME y 0,045 para los listados; ninguna confirmable → SOLO_VALOR_ESPERADO (MDE-A1).
Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — §2 (sólo DESC y REP, filtro dentro de Kaggle), §3 (fricción de la campaña cripto más
funding real; 40 pb de sensibilidad en el hueco), §4 (valor esperado sin confirmación: cartera débil), §10 (frecuencia por mes),
§11 (dos preguntas).
K68: no aplica — son perpetuos sin vencimiento; no hay empalme de contrato.
Diagnóstico de mecanismo: la única perilla es la tenencia del corto de listados (10 o 20 días), fijada antes de medir y contada entera
(las 2 compiten); el umbral del hueco (1,5 %) y la tenencia de 3 días están fijos. Se lee con `edgelab.research.diagnostico_grilla`
por celda: eventos por mes, ρ entre las dos tenencias y si el resultado depende de uno o dos meses.
Frecuencia: hueco de CME ≈ 1,5 eventos por mes (domingos con |hueco| > 1,5 %); listados ≈ 0,7 meses con evento de cada 1, sobre 19
meses enteros en DESC. No más porque con una sola salida de calendario por semana el costo de 20 a 50 pb se come cualquier efecto de un
día; se compara en neto por mes contra la misma regla con la tenencia más corta que pasa la puerta.
Pregunta 1: ¿gana? neto por evento y por mes de cada celda en DESC y en REP por separado, contra cero; familia IDEAS_BARATAS_T3 de 3 con
BH q 0,10 descriptiva (la decisión es la cartera débil, con el forward como meses no usados).
Pregunta 2: ¿de dónde? placebo de dirección (signo invertido), placebo de momento (mismo tamaño de movimiento en fechas sorteadas del
mismo activo) y exposición equivalente (corto pasivo en el mismo universo para los listados). Reportado por celda; no mata.
