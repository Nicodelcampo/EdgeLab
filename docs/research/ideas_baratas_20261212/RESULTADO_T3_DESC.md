# Ideas baratas, tanda T3 cripto — resultado DESC (2026-12-12)

Estado: MEDIDO en DESC. Pre-registro: PREREGISTRO_T3.md. Nada de REP corrido.
Cómo: Kaggle, cuaderno privado `nicolasbuttaro/edgelab-ideas-t3-cripto-desc-20261212` (versiones 1 y 2; la 2 sólo agrega el embudo de
elegibilidad de los listados, conteos sin retornos), generado por `tools/kaggle_ideas_t3_cripto.py DESC`, dataset
`nicolasbuttaro/edgelab-cripto-pit-desarrollo`. Los días DESC se filtraron dentro de Kaggle antes de leer y el assert de frontera pasó;
a la nube de Duet sólo volvió el resumen de abajo.

## CME_HUECO_K3__MAYORES: no gana
- 46 domingos con |hueco| > 1,5 % en DESC (≈ 1,5 por mes, como se declaró).
- Bruto medio −0,69 % por evento (t −0,67, 54 % positivos); neto −0,86 % por evento (t −0,84, 50 % positivos), desvío 6,9 %.
- Va en contra de la regla, no a favor: con este signo y este desvío no hay lectura que la salve. Queda descartada para la cartera
  débil y no se gasta REP en ella (§4: sólo entra lo que da DESC > 0).

## LISTADO_CORTO_K10/K20__NUEVOS: no se puede medir con este universo
- 0 eventos. El embudo: 431 meses-símbolo del top-25 con datos, 191 con fecha de listado verificable dentro de la fase y 0 listados en
  los 31 días previos al mes en que entran al top-25.
- Causa probable: `UNIVERSO_PIT.csv` ordena por volumen de los 30 días previos, así que una moneda recién listada casi no puede entrar al
  top-25 en su primer mes. La regla congelada no se dispara por construcción. No se cambia la ventana después de ver esto: si se
  retoma, va como idea nueva con su propio pre-registro y su propio conteo.

Frecuencia: CME_HUECO_K3__MAYORES ≈ 1,5 ops/mes (46 eventos en los meses DESC), −0,86 % neto por op (t por evento −0,84). El t mensual y
el % de meses positivos no se midieron: de Kaggle sólo volvió el resumen por evento, no la serie mensual. LISTADO_CORTO: 0 ops/mes.
Unidad: % del precio por evento, no R.

Lectura en dos preguntas: CME_HUECO_K3__MAYORES → pregunta 1 NO_CONCLUYENTE (IC 90 % del Sharpe anual aproximado desde los eventos
−1,6/+0,5: el extremo superior pasa 0,30, así que no hay potencia para NO_GANA) + sin prior económico (el «relleno del hueco de CME» es
una heurística de foro, no un mecanismo que obligue a cerrarlo) → `decidir` = DESCARTAR. LISTADO_CORTO → SIN_DATOS (0 eventos), sin
lectura. Pregunta 2 no se corrió: no hay ganancia que explicar.

## Qué cambia
La tanda 3 queda sin celdas vivas. Las 3 pruebas siguen contadas en el registro (IDEAS_BARATAS_T3_20261212 = 3).
