# Nasdaq tras siete ruedas de presión

EdgeLab · Swing · Exploración 34 · 30 de diciembre de 2026 · Sólo DESC de enero de 2008 a septiembre de 2026

**Conservar como hipótesis para simulación.** Comprar el mínimo de siete cierres de Nasdaq cuando el retorno nocturno medio previo fue positivo y salir al recuperarse el cierre dentro del rango produjo USD 6.065,64 netos con un micro equivalente. El hallazgo surgió después de probar otras reglas. Hace 0,71 operaciones por mes y todavía no justifica gastar las reservas ni financiar una cuenta.

## Regla para seguir sin nuevos ajustes

1. Usar futuros NQ sin ajustar y horarios de Nueva York. A las 15:55, comparar el cierre de la vela de 15:54 con los seis cierres anteriores de esa hora. Debe ser el menor, admitiendo empate. Exigir siete ruedas consecutivas utilizables.
2. Exigir media positiva de los 60 retornos observados anteriores entre la apertura de las 18:30 de la sesión CME y las 09:30 del día de negociación. Excluir el retorno de hoy. Se divide por el desvío para ordenar activos, irrelevante para el signo. El historial se acumula sólo en DESC y puede abarcar meses discontinuos. Nunca se calcula un retorno entre bloques.
3. Comprar un MNQ equivalente al abrir la vela de 15:55. En cada rueda siguiente, calcular IBS como (cierre − mínimo) / (máximo − mínimo) entre 09:30 y 15:54. Vender a las 15:55 si supera 0,50 o al cumplir tres ruedas. Sin stop, sin piramidar ni reentrar el día de salida. Puede cruzar fines de semana.
4. Mantener el universo ES, NQ, YM y RTY con al menos tres disponibles y con historial, aunque sólo se compre NQ. Excluir del 4 al 18 de marzo, junio, septiembre y diciembre. Exigir calendario completo hasta la tercera salida posible. Reiniciar los siete cierres tras huecos. El corte de datos excluye sesiones cortas, anomalías y ruedas con menos de 380 de 385 velas regulares. El calendario es parte del experimento. Una prueba futura debe fijar cómo se llenará la historia continua.

## Qué explica el resultado

El mínimo propio adapta Double Seven de Carril 2. IBS mide recuperación y se usa para salir. De Primas se toma el criterio de exposición condicionada a rendimiento pasado positivo, aplicado aquí a la noche. Es una hipótesis nueva sobre índices, distinta de replicar la canasta oficial de ETF o IBS_US2. Una prima positiva podría distinguir una venta transitoria de un período en que también desaparece la demanda nocturna. Los datos no identifican quién opera.

| NQ con mínimo propio | Operaciones | USD netos por operación | Sin las cinco mejores | Sharpe mensual anualizado |
|---|---:|---:|---:|---:|
| Prima positiva e IBS | 92 | 65,93 | 30,96 | 1,00 |
| Cualquier prima e IBS | 124 | 10,38 | −22,56 | 0,49 |
| Prima no positiva e IBS | 39 | −128,97 | −242,41 | −0,34 |
| Prima positiva y salida a una rueda | 105 | 48,91 | 21,99 | 0,52 |
| Prima positiva y salida a tres ruedas | 79 | 113,25 | 52,50 | 0,35 |
| Cualquier prima y tres ruedas | 110 | 87,62 | 24,36 | 0,74 |

Cada fila opera por separado y bloquea señales mientras está invertida. No son particiones sumables. **La salida IBS aporta regularidad en esta muestra.** Mantener tres ruedas da más dólares y sin filtro de prima acumula USD 9.638. El filtro no mejora todas las métricas y su efecto depende de cómo se sale. Con 40 y 80 noches y excluyendo además los empalmes del historial, el Sharpe con IBS fue 0,96 y 0,85. Esos controles cambian dos condiciones.

## De dónde salió

La combinación inicial predefinida compraba otro índice cuando uno marcaba mínimo de siete ruedas. Se pedía IBS inferior a 0,30 y se elegía la mejor prima positiva. Los planes IDEAS, IDEAS_2 e IDEAS_3 registran los cambios sucesivos. El mínimo propio se examinó después de ver la concentración en Nasdaq.

| Recorrido inicial | N | USD por operación | Operaciones al mes |
|---|---:|---:|---:|
| Mínimo ajeno, prima e IBS de entrada | 115 | 18,45 | 0,88 |
| Sin prima, eligiendo el menor IBS | 137 | −8,99 | 1,05 |
| Sin exigir mínimo ajeno | 345 | 6,95 | 2,65 |
| IBS sólo de salida | 167 | 18,81 | 1,28 |
| IBS inferior a 0,10 como único disparador | 187 | 6,39 | 1,44 |
| Ampliación con noche alcista y venta diurna | 391 | 5,87 | 3,01 |

La ampliación desplazó 49 entradas que habían sumado USD 2.638. Sin las cinco mejores operaciones la ampliación perdió USD 1,28 por operación. Con IBS sólo de salida, NQ aportó USD 3.112 de 3.141. En las mismas 167 fechas completas, NQ habría generado 23,53 puntos básicos frente a 13,79 al rotar. Este contraste permite superposición hipotética en NQ. Al operar NQ por separado, exigir mínimo ajeno dio USD 29,64 por operación, exigir ambos mínimos dio 62,89 y exigir sólo el propio sin condicionar al resto dio 65,93. Con mínimo propio, prima e IBS los Sharpe de ES, YM y RTY fueron 0,15, 0,39 y 0,08. No hay transferencia clara.

## Riesgo y evidencia pendiente

| Época en DESC | N | USD por operación | Sin las cinco mejores de la época |
|---|---:|---:|---:|
| 2008–2017 | 64 | 30,55 | 18,25 |
| 2018–2021 | 9 | 118,99 | −90,58 |
| 2022 en adelante | 19 | 159,97 | −10,63 |

- Con 64,1 % de aciertos y 1,51 noches de media, el bruto fue USD 69,89 y el costo modelado USD 3,955 por operación. Con fricción adversa quedaron 64,93 y entrando un minuto tarde 63,23. Se usan precios del futuro grande y equivalencia monetaria de un micro, incluso antes de su lanzamiento. No modela fills reales de MNQ, margen, cuotas de prop ni swap de CFD.
- La caída máxima al cerrar operaciones fue USD 549,91. La peor pérdida abierta estimada con mínimos M1 fue USD 1.340,96. No equivale al drawdown intradía de una cuenta. Ninguna de las dos cifras limita una pérdida futura.
- En CRUCE la regla dio 42,34 puntos básicos netos de nominal por operación. Superó en 55,93 al promedio de fechas elegibles del mismo mercado y mes, y en 12,93 al promedio de índices disponibles ese día con igual política de salida. Los controles incluyen la fecha o instrumento elegido. El valor p unilateral nominal de 0,0013 al invertir signos de meses no corrige por búsqueda ni dependencia. Se exploraron decenas de variantes. El Sharpe suma puntos básicos por mes de entrada, incluyendo ceros en los 130 meses DESC. No es una curva diaria de capital.
- La primera fase exigía disponibilidad futura de datos. Desde CONTROL se usa el calendario conocido para generar señales y se marcan aparte los horizontes incompletos, que igualmente ocupan lugar. De 94 señales NQ, se excluyeron dos del promedio. El 24/01/2014 faltan precios posteriores y el 17/07/2024 hay cobertura insuficiente aunque el cálculo parcial indica −86,46. No se imputaron. Antes de validar, reconciliar ambas con otra fuente.
- Se proyectan unas 27 operaciones en 38 meses de REP frente a 100 de referencia y 4 mensuales requeridas. La muestra reciente depende de ganadoras grandes. Medir en papel el incremento sobre IBS_US2 y Carril 2 a riesgo común, con especial atención a pérdidas simultáneas. No contar este rebote como fuente independiente todavía. REP, HOLDOUT y terminal permanecieron cerrados.

## Reproducción y antecedentes

Desde esta carpeta en EdgeLab, con el entorno del repo, ejecutar en orden python medir.py, python relevo.py, python control.py, python coincidencia.py y python robustez.py. El panel DESC ya está incluido. Para reconstruirlo usar M1_DIR y python panel.py. METRICAS usa controles de igual duración realizada, potencialmente sesgados. RELEVO y CRUCE aplican la salida de cada alternativa. En ROBUSTEZ_OPS filtrar regla 60_ibs y completo verdadero. Las filas incompletas sólo sirven para auditoría.

Fuentes del repo bajo docs/research, además de config/necesidades.json y docs/cartera/EDGES_PROBABLES.md:

- carril2_20261119/RESULTADO_LOTE1.md y carril2_neteada_20261221/EXPLORACION.md. Double Seven era una pista individual y netear las 16 señales no mejoró IBS.
- opus_ibs_20261222 y ibs_miedo_noche_arriba_20261226. La noche previa y la liquidación diurna ya fueron investigadas. Aquí cambia la persistencia y el horario.
- opus_primas_canasta_20261222 y [corrección de Primas con DBC](https://github.com/Nicodelcampo/EdgeLab/blob/67969b279a9ac610c57ff331d40ba7e019e6808e/docs/research/primas_holdout_corregida_20261230/RESULTADO.md). El Sharpe publicado corregido de 1,013 pertenece a otra cartera y muestra. No se usó como referencia de validación.
