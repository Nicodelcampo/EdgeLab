# EdgeLab · Decisión para la próxima prueba

**Prioridad para cobrar en una prop intradía** · Congelar T original + R + Z sobre Nasdaq y comprobar su ejecución en simulación, con un MNQ por regla. En paralelo, llevar ORB_NQ con contexto en una cuenta simulada separada como alternativa propia. Aplazar la compra de evaluaciones y la optimización de parámetros. La recomendación depende de tener acceso legítimo a las tres reglas y reproducir la versión estudiada.

El objetivo para comparar alternativas es la proporción de caminos con al menos un retiro **y caja positiva después de todos los gastos a 90 ruedas**, con el mismo presupuesto. También importan la pérdida del presupuesto y el tiempo al primer cobro. El repositorio todavía no publica esa comparación homogénea para todas las candidatas. Este orden refleja la evidencia disponible, sin asignar una probabilidad real de éxito.

## Investigación de estrategias nuevas

[Tanda 45](../research/petroleo_45/EXPLORACION.md) · [Sanidad](../SANIDAD_DATOS.md) · [Relevo](../RELEVO.md). CL temprano y USDJPY Tokio en seguimiento. No volver a abrir M2.

[Tanda 44](../research/recuperacion_20261231/EXPLORACION.md) · ORB mejora a 252 ruedas pero queda frágil en estrés. De 42 rupturas sólo dos sostienen neto en ATR en ambos períodos con M1. El yen falla en las fechas comunes tras excluir posibles empalmes. Investigar el calendario del crudo.

[Tanda 43](../research/memoria_20261231/EXPLORACION.md) · [Inventario de efectos parciales](../research/PARCIALES.csv). Oro suma en días negativos del resto. ORB concentra riesgo. El pago variable y los faltantes pueden borrar la ventaja del yen. Sólo seguimiento en papel.

[Tanda 42](../research/patas_y_binarias_20261231/EXPLORACION42.md) · [Registro de pruebas y controles](../research/patas_y_binarias_20261231/REGISTRO42.csv). Oro con cierre programado de 15:54 NY y ORB suma en DESC. La simulación de 90 ruedas sigue sin cubrir la evaluación. Contrastar en demo el plazo de cinco minutos del yen.

[Tanda 41](../research/patas_y_binarias_20261231/EXPLORACION.md). Priorizar el aporte del oro en papel. Comparar en demo las liquidaciones de USD/JPY con el precio medio de referencia y separar OTC. Las binarias quedan fuera de la cuenta prop.

[Swing 40](../research/regimen_nocturno_20261230/SWING40.md). ORB mejora el neto y sube la caída. Ninguna escala probada paga en promedio a 90 ruedas bajo estrés.

[Swing 39](../research/regimen_nocturno_20261230/SWING39.md). RUPTURA_PREVIA reduce las caídas simuladas en dos referencias. La protección depende de poder neutralizar el largo.

[Swing 38](../research/regimen_nocturno_20261230/SWING38.md). Mejora histórica con compra limitada y espera selectiva, dependiente de cinco fechas.

[Swing 37](../research/regimen_nocturno_20261230/SWING37.md). Seguir en papel la salida de lunes a las 09:30. Mejora reciente, sin aporte antes de 2022.

[Swing 35](../research/regimen_nocturno_20261230/EXPLORACION.md). La prima no mejora todas las reversiones. Medir exposición simultánea y entradas desplazadas antes de sumar frecuencia.

[Swing 34](../research/swing_prima_relativa_20261230/EXPLORACION.md). Mínimo propio de Nasdaq con prima nocturna positiva e IBS de salida. Sólo simulación por concentración y baja frecuencia.

[Tandas 29–33](../research/payout_desc_20261227/FILTROS_DESC.md). No extender el veto de petróleo a toda la canasta. El oro aporta la mayor parte de la mejora del trío, concentrada en pocas ruedas. Sólo simulación.

[Tandas 24–28](../research/payout_desc_20261227/EXTERNOS_DESC.md). El filtro del petróleo aporta en MNQ desde 2020, pero las operaciones exclusivas frente a ES pierden. Descartar la suma de ambas y la confirmación de vacíos por presión M1 del índice vecino.

[Actualización de las tandas 20–23](../research/payout_desc_20261227/ENERGIA_DESC.md). El veto energético condicional en ES cubrió costos desde 2020 y falló antes. Mantener en simulación. La caja media a 90 ruedas es negativa a mitad de ventaja.

[Resultados de las tandas 17 a 19](../research/payout_desc_20261227/SENSORES_DESC.md). Entre las ideas nuevas, priorizar el contraste entre presión de petróleo y calendario de fin de mes en ES. La combinación elevó el neto por entrada en DESC, redujo el total frente al petróleo solo en los años activos y no alcanza la frecuencia exigida. Ninguna incorporación a cartera.

## Qué cambia la decisión

[Estudio de la canasta](../research/canasta_intradia_t_20261228/RESULTADO.md) · [Regla fijada y exposición previa](../research/canasta_intradia_t_20261228/PREREGISTRO.md) · [Motor de cuenta](../../edgelab/sdk/en_cuenta.py)

| Variante | Neto histórico USD/mes | Sharpe | Caída máxima USD | Caja media 12 meses USD | Caja negativa |
|---|---:|---:|---:|---:|---:|
| T original + R + Z | 1.214 | 2,24 | 5.749 | +1.374 | 32,6 % |
| T original | 755 | 1,72 | 3.903 | +605 | 42,2 % |
| T con causas + R + Z | 1.603 | 2,27 | 6.756 | +1.544 | 43,6 % |
| ORB_NQ | 755 | 1,91 | 2.711 | +572 | 45,1 % |
| Ruptura previa | 573 | 1,61 | 4.432 | +641 | 53,3 % |
| Ocho reglas | 3.563 | 2,11 | 13.765 | −254 | 93,9 % |

Las tres primeras columnas numéricas corresponden a resultados publicados de REP y HOLDOUT desde 2020, normalizados al precio de referencia del estudio. Las dos últimas son una simulación Lucid Flex 50K a 252 ruedas, con 2.000 caminos en bloques de diez días, presupuesto de USD 500 y reducción a la mitad del bruto medio positivo por pata antes de costos. La pérdida equivale a terminar con caja negativa. Su complemento incluye los empates. No estima la probabilidad de cobrar ni la de que la estrategia tenga ventaja.

- **Diversificación que sí se ve.** Frente a T sola, sumar R y Z mejora la caja media en USD 769 y reduce 9,6 puntos la frecuencia de pérdida. Aumenta la caída histórica en USD 1.846. R y Z solas dan caja media negativa. La canasta hace 23 operaciones mensuales y en el 22 % de los días activos coinciden varias patas. Todas dependen del Nasdaq.
- **Resistencia y selección.** El promedio baja de USD 1.840 en descubrimiento (DESC) a 1.169 en REP y 1.244 en HOLDOUT. Sin los cinco mejores días quedan 967 mensuales en conjunto. Se probaron 383 combinaciones, las patas ya habían pasado por esos meses y los autores [declararon exposición previa a curvas posteriores](../research/canasta_intradia_t_20261228/IDEAS.md). Hay riesgo de selección aun con preinscripción. La caída histórica supera el límite de USD 2.000 de una evaluación. La simulación permite recompras.
- **Tamaño.** Aumentar T con siete causas suma USD 170 esperados pero eleva 11 puntos el riesgo de pérdida, por encima del máximo predefinido de cinco. El [efecto incremental de las causas](../research/t_siete_causas_20261228/RESULTADO.md) es incierto (p = 0,062). Mantener T original.
- **Presupuesto.** El [estudio de rotación en DESC](../research/canon_props_intradia_20261225/EXPLORACION.md) muestra por qué la media engaña. Con USD 200 de reserva obtiene una media de +760 y una mediana de −195, con 66 % de pérdida. Con USD 500 da +1.164 y mediana +407, con 39 % de pérdida. En el peor decil se agota la reserva. El resultado depende del presupuesto real y de las recompras.
- **Horizonte.** En [otra simulación, sólo DESC](../research/canasta_trz_complementos_20261228/EXPLORACION.md), TRZ alcanza 26 % de primeros retiros a 63 ruedas y 76 % a 252. Oro y Russell juntos dejan ambos porcentajes iguales al redondear. No interpolar a 90 ruedas.

## Qué probar antes de pagar

1. **Fijar identidad y permisos.** [El estudio](../research/canasta_intradia_t_20261228/patas_trz.py) clasifica T, R y Z como licenciadas. [Las implementaciones NT8](../cartera/IDENTIDAD_TRZ.md) difieren en stops, Z40/Z45, horarios y cantidades. Registrar versión, parámetros, huso y fuente de volumen. Comparar señal por señal en DESC, incluidos empalmes, horario de verano y el desplazamiento de un minuto de las marcas de TRZ. Toda discrepancia sin explicación bloquea la equivalencia. Si falta licencia o paridad, priorizar ORB_NQ.
2. **Recalcular las condiciones del producto.** El motor usa USD 97,60 y 50 % de consistencia. [LucidFlex](https://support.lucidtrading.com/en/articles/12945790-lucidflex-evaluation-account) publica 40 % estándar y 50 % con adicional. [Permite automatización bajo sus reglas](https://support.lucidtrading.com/en/articles/11404728-other-trading-activities). Verificar tarifa final, elegibilidad, límites y condiciones de retiro. Medir ambos planes con sus precios efectivos. Mantener FTMO pendiente de [paridad MT5 y costos de CFD](../cartera/CUENTAS_Y_ROTACION.md).
3. **Medir ejecución prospectiva en paralelo.** Propuesta de control operativo de 30 sesiones nuevas de demo, sin consultar el histórico reservado. Registrar órdenes omitidas, latencia, comisiones, deslizamiento y peor pérdida intradía conjunta. Verificar cierre antes de 16:40 NY. Si R o Z apenas operan, prolongar la prueba. Treinta sesiones sirven para auditar la ejecución y no bastan para demostrar rentabilidad.
4. **Comparar sin volver a seleccionar meses.** Usar el motor existente sobre DESC y costes de demo para TRZ, T y ORB en los mismos caminos. Publicar a 90 y 252 ruedas mediana, media, probabilidad de agotar USD 500 y de cobrar con caja positiva. Incluir cero ventaja, mitad de ventaja, costos adversos y un placebo de igual exposición. Si la caja media a 90 ruedas con mitad de ventaja y costos adversos es negativa, o no supera al placebo, aplazar el gasto. No cambiar parámetros para salvar la prueba. Dinero real a decisión de Nico.

## Otras vías y motivos para esperar

- [ORB_NQ con contexto](../research/orb_contexto_nq_holdout_20261226/RESULTADO.md) ofrece unas 12,5 operaciones mensuales. HOLDOUT da +0,1885 R por día operado y REP +0,0634 (p = 0,1401). [La ejecución con ticks](../research/orb_ejecucion_cuenta_20261227/EXPLORACION.md) agrega unos USD 3 por operación. Con el rendimiento reciente fuera de DESC, la cuenta queda cerca de cero. La [confirmación de VIX M1](../research/vix_minuto_y_flujo60s_20261227/EXPLORACION.md) comparte señal con ORB (correlación +0,61). Evaluarla como filtro aparte.
- [Ruptura previa](../research/ruptura_previa_nq_rep_20261226/RESULTADO.md) depende del HOLDOUT ya conocido. [Cierre filtrado y trío de Codex](../research/payout_desc_20261227/PRESION_DESC.md) alcanzan 20,06 % de cobro a 90 ruedas, con caja media de −USD 12,34. Es otra base de estrategias y sólo DESC. Mantener como investigación.
- Para **capital propio**, [el núcleo 3P](../cartera/EDGES_PROBABLES.md) reúne CRIPTO_COMBO, TEMPORADA_INTL4 e IBS_US2. [CRIPTO_COMBO](../research/cripto_combo_holdout_a5_20261205/RESULTADO.md) registra Sharpe 1,47 en HOLDOUT para Binance taker. En HyroTrader el [ensayo inicial](../research/cripto_prop_hyro_20261215/RESULTADO.md) falló por demora y el [estudio posterior](../research/canon_swing_20261225/EXPLORACION.md) cambia el horizonte y la rotación. Antes de trasladarlo, conciliar las excursiones intrahora de la estrategia exacta. El ensayo alternativo de la rama de descubrimientos usa una aproximación.
- **Vacíos de volumen.** La [aproximación M1](../research/payout_desc_20261227/PERFIL_DESC.md) encontró 7,34 puntos porcentuales adicionales de cruce al volver al precio más negociado después de una mañana direccional sin aceleración de volumen. El efecto depende del reparto de volumen. En [otro diseño](../research/movimiento_con_o_sin_volumen_20261228/EXPLORACION.md) perdieron 475 de 488 celdas y ninguna superó el control estadístico. La probabilidad de atravesar un nivel y el beneficio de operar ese recorrido son preguntas distintas.
- Para **descubrir otra ventaja**, priorizar un flujo obligado independiente de la apertura del Nasdaq. Hipótesis siguiente en DESC, sujeta a revisar antecedentes, volumen relativo y cruce de zonas de bajo volumen M1 en días de rebalanceo al cierre frente a días comparables sin rebalanceo. Construir el perfil sólo con barras cerradas, controlar por hora, tendencia y volatilidad previa y usar ticks para verificar fills. Estudiar primero el mecanismo y su aporte marginal. Un evento raro necesita una familia coherente para alcanzar frecuencia.

## Por qué frenar la búsqueda masiva

[3.555 ajustes](../research/optimizar_intradia_20261228/EXPLORACION.md) dejaron +62,8 rangos en selección y +15,9 en años excluidos (t = 1). [Diez finalistas](../research/diez_mejores_rep_holdout_20261229/RESULTADO.md) conservaron 34 % del efecto, p = 0,0747. [Otras treinta](../research/treinta_mejores_rep_holdout_20261229/RESULTADO.md) dieron −0,0028 desvíos por operación en 11.746 operaciones. Son pruebas distintas y no se suman como ensayos independientes.

En [446 reglas](../research/tasa_de_descubrimiento_20261226/EXPLORACION.md), probar primero una variante cuyo bruto cubra el costo elevó la supervivencia del 16 % al 35 % y conservó 78 % de las que sobrevivían. Fue un análisis retrospectivo dentro de DESC con umbral t > 1. Aplicar [requisitos](../../config/necesidades.json) de 4 operaciones mensuales y 100 proyectadas en REP o potencia de al menos 0,50, además de costos, placebo, estabilidad y aporte marginal. Mantener REP, HOLDOUT y terminal reservados.

## Cómo mantener una sola memoria

Corte documental inicial de 174 ramas, 3.055 rutas y 3.477 pares ruta y contenido en cinco áreas. 184 rutas tenían más de una versión. El inventario cubre Markdown y FACTORES.jsonl en research, cartera, estrategias, incidents y transferencias. Se revisaron en detalle las pruebas que deciden la comparación y los motores pertinentes. El relevamiento de metadatos no implica una revisión línea por línea del repositorio ni una auditoría de los datos subyacentes.

- [Vigente](vigente.csv) identifica por ruta y hash de Git lo que existe en esta rama. [Procedencia](procedencia.csv) enlaza un commit por versión observada, aunque la rama luego avance. [Ramas](ramas.json) guarda el último corte por nombre. Para una ruta en conflicto, leer el estudio y su preinscripción, enlazar la corrección y explicar la diferencia antes de cambiar una decisión. Evitar contar dos versiones como dos confirmaciones.
- Se tomó como base de investigación `42323286`. Se integraron la campaña y el pedido de `23a02fa4`, los informes de transferencia y cinco factores ausentes de `8af83c86`. También se recuperó la proyección de frecuencia por calendario que requerían los scripts de Codex y se registró la hipótesis del cierre. Durante la revisión, el control detectó una actualización y se integraron [doce reglas de sorpresas](../research/sorpresas_del_dia_20261229/EXPLORACION.md) de `3f60098a`. Once pierden y la restante da t = 0,4. El catálogo pasó a 3.480 versiones de 3.056 rutas. Quedaron 2.871 rutas locales y 185 sólo en otras ramas. Los demás antecedentes siguen vinculados, incluidos resultados incompatibles. La etiqueta de referencia institucional sigue siendo la indicada en AGENTS.md. Los índices documentales no fusionan código ni modifican reservas.
- Al empezar, correr `python tools/evidencia.py --remoto`. Si hay versiones nuevas, revisar las rutas indicadas y ejecutar `python tools/evidencia.py --sincronizar`. Esto registra las fuentes. Para adoptar cambios, comparar las reglas, incorporar los archivos compatibles y añadir sólo factores nuevos en [el registro](../research/FACTORES.jsonl). Conservar fallos y documentar discrepancias aquí. Ante cambios de decisión guardar campaña, versión, tramo, costos, comparador, frecuencia, evidencia contraria y próximo criterio de descarte.
- Al cerrar, ejecutar `python tools/cierre.py`, añadir los cambios con `git add`, correr `python tools/evidencia.py --write` y añadir los índices de docs/evidencia. Verificar con `python tools/evidencia.py`. El control en push y PR contrasta el índice con Git. La revisión remota manual y diaria requiere el workflow en la rama correspondiente y, para el calendario, en la predeterminada. Las ramas borradas permanecen en el historial. El catálogo registra puntas observadas, no versiones intermedias entre revisiones.

## Verificar el conteo de una canasta swing

Desde la raíz, con Python 3.12 y el entorno activo, se puede comprobar una cartera publicada sin descargar barras ni consultar Kaggle.

```sh
python -m pip install --require-hashes -r requirements/core-bridge-dev.lock
python -m pip install --require-hashes -r requirements/calendarios-swing.txt
python -m pip check
python -m edgelab encaje --cuenta swing_prop --periodo-a5 2008-01 2026-09 --ops-desc docs/research/regimen_nocturno_20261230/LIMITES_OPS.csv.gz --filtro regla=union --filtro tope=4
```

Se esperan 734 operaciones completas en 405 fechas y 20 incompletas. La proyección usa 130 meses DESC, incluso los vacíos, y 38 meses REP **sólo de calendario**. El resultado ENCAJA verifica mínimos de diseño. No acredita potencia efectiva, rentabilidad ni tolerancia al drawdown. Para contrastar, cambiar a `regla=pareja` da 511 completas y 3,93 por mes, por debajo del mínimo.

- Usar únicamente exportaciones DESC en CSV o CSV.gz. Cada fila representa una posición por mercado. Se requieren `sesion` y `salida` en AAAAMMDD, `mercado` y `completo` (True/False o 1/0). La salida debe ser posterior. Los días de semana intermedios también deben pertenecer a DESC. El control no comprueba feriados de cada bolsa ni la calidad de las velas.
- Los filtros exactos admiten `regla`, `regimen`, `modo`, `tope`, `variante` y `estrategia`. El comando rechaza mezclar valores de esos campos, duplicar una entrada o reabrir el mismo mercado hasta la fecha de salida inclusive. Una posición incompleta ocupa capacidad aunque no sume frecuencia. La marca de completitud viene del estudio.
- Salida 0 si alcanza los mínimos, 1 si queda por debajo y 2 para entradas inválidas. El flujo de GitHub Actions «Reproducibilidad swing DESC» comprueba las 12 combinaciones de la tanda 35 y la referencia de la 34. En local, `python tools/cierre.py --rapido` incluye las pruebas de los estudios con cambios en Python desde la base de la rama.

Para ejecutar además el cierre general en Linux x86_64 con Python 3.12, instalar el complemento del validador de esquemas que usa el CI. En una copia parcial, comprobar que estén presentes ambos árboles de esquemas y las rutas citadas en el registro de factores. La prueba de integridad exige que existan en disco.

```sh
python -m pip install --no-deps --require-hashes -r requirements/jsonschema-ci.lock
python -m pip check
python tools/cierre.py
```
