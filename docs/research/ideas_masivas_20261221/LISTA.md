# Ideas nuevas, rescates y combinaciones (2026-12-21)

Estado: EXPLORACION (lista de trabajo; ver «Avance»).

Ocho agentes: 5 de búsqueda, 2 de combinación y 1 crítico. 88 ideas, 20 aprobadas, 68 descartadas; 20 entradas intradía. Detalle completo en `IDEAS.json`.

## Avance

| Ideas | Resultado | Dónde |
|---|---|---|
| 32 | No paga. Su control (caída fuerte del ES) parecía bueno en DESC y no replicó en REP | `rebalanceo_60_40_20261221`, `caida_fuerte_rep_20261221` |
| 18, 34, 35 | No pagan en DESC | `calendario_miedo_20261221` |
| 10, 11 | 10 no cubre el costo en DESC; 11 dependía de la 10 y no se corrió | `cierre_forzado_20261221` |
| 41 | No se corre: dependía de que la 34 diera señal | — |
| 73 | No agrega sobre IBS10 solo (+0,003 R/op, Sh 0,05; 2018+ −0,27) | `carril2_neteada_20261221` |
| 60, 57, 50 | Selección adversa en límites: 60 y 57 empeoran; 50 rescata stop 1,0 pero no supera `09:30` sin stop | `limite_con_respaldo_20261221` |
| 33, 14, 12, 15 | 33 plana (baja confianza en prima NQ), 14 compuesto y cortos negativos (`z2` solo `2022+` +0,110 R), 12 no cubre costo, 15 Sharpe −1,48 | `bajistas_y_prima_cboe_20261221` |
| 81 | No cubre fricción diaria CME (`−0,070` a `−0,102 R`, Sh `−0,82`) | `descubrimiento_flujos_oro_volsurface_20261221` |
| 72, 86, 6, 66 | **Pendientes**, en ese orden | — |

## Aprobadas, en orden

| # | Idea | Lote | Vehículo | Prob. estimada | Corrección del crítico |
|---:|---|---|---|---:|---|
| 1 | REBAL_UMBRAL_60_40 (id 32) | REBALANCEO_60_40 | PROP_INTRADIA | 0.25 | Prueba primaria: los 4 índices como una canasta; ZN/ZB aparte, porque su costo medido en el motor es 0,12-0,13 ATR. S se toma con el desvío ANTES de reiniciar, retornos hasta 15:59 y roll ajustado. Controles: signo del retorno de 1 y 5 días de ES-ZN, y excluir días con IBS<0,10. Informar compras y ventas por separado, 2022-2026 aparte, y el corte T-4 a T con rebote (reemplaza a la 2). |
| 2 | Tercer viernes: salto hacia la liquidación AM y devolución (id 18) | CALENDARIO_PRIMAS | PROP_INTRADIA | 0.2 | Son 12 fechas por año con índices muy correlacionados, no 8 pruebas al mes: agrupar por fecha. Dos pruebas separadas (noche comprada, mañana vendida). Sólo ES, NQ, YM, RTY. Leer 2022-2026 aparte, porque el paper termina en 2021. Trimestrales con el contrato ya rolado y sin sesión de empalme. Pata de canasta por frecuencia. |
| 3 | SORPRESA_DE_MIEDO (residuo de volatilidad implícita) (id 34) | MIEDO_OPCIONES | PROP_INTRADIA | 0.2 | El VIX cierra 16:15: medir el retorno del futuro hasta 16:14, no 15:59, o el residuo es sólo desfase horario. Regresión con sesiones previas continuas, no sólo días DESC. Primaria: canasta de 4 índices; GC aparte. Control: días con igual retorno y residuo normal, y repetir sin IBS<0,10. La franja IBS 0,10-0,30 queda como corte descriptivo. |
| 4 | PRIMA_DE_INCERTIDUMBRE_PREDATO (id 35) | CALENDARIO_PRIMAS | PROP_INTRADIA | 0.18 | Frecuencia real: 1,5-2 noches por mes, no 8 operaciones independientes. Empezar con empleo e ISM (el PIB exige fechas de BEA); CPI fuera de la primaria. Horas históricas. Placebo principal: noches sin dato con el VIX igualmente subido. Excluir vísperas de FOMC para no recontar esa pata. Agrupar por noche. |
| 5 | CARRIL2_NETEADA_POR_SESIONES (la canasta swing hecha apta para prop) (id 73) | CANASTAS_CONGELADAS | PROP_INTRADIA | 0.3 | Medir primero cuánto agrega sobre IBS por sesión solo: ésa es la pregunta. Cambio de mes por sesión ya dio +0,006 R. Control de igual exposición, mostrar 2018-2026 aparte porque varias reglas se apagaron, y costo por cada sesión reabierta. Excluir empalmes. Tope de 1 R diario entre índices. |
| 6 | CINCO_PRIMAS_DOS_CLASES (unión con presupuesto por clase) (id 72) | CANASTAS_CONGELADAS | PROP_INTRADIA | 0.3 | Vara: superar 0,74 en los mismos meses, no cero. Los bonos entran sólo si la 60 baja su costo: su sesión ya dio +0,024 R neto con 0,13 de costo. Usar calendario FOMC corregido (K73) y pesos iguales sin optimizar. Informar desde 2022, donde IBS deja +0,025 R. |
| 7 | PRIMA_PROPIA_CBOE_POR_MERCADO (id 33) | MIEDO_OPCIONES | PROP_INTRADIA | 0.13 | Declararla reintento del control flojo, no idea nueva. Único cambio: varianza de 20 sesiones y percentil sobre serie diaria continua. Primaria: VXN sobre NQ y ES. Leer 2008-2010 aparte, como prueba de la prima QQQ. GC con GVZ separado. Si vuelve a salir plano, bajar la confianza de F-PRIMA-NASDAQ-SESION. |
| 8 | TESOROS_FIN_DE_MES_CON_CONCESION_DE_LA_MANANA (id 60) | LIMITE_CON_RESPALDO | PROP_INTRADIA | 0.2 | Simplificar a tres variantes: mercado 18:05 (base ya medida), todo límite sin respaldo, y límite con respaldo 13:00. Al límite cobrarle comisión sin spread ni deslizamiento, llenado sólo si atraviesa. Costo de la pata a mercado: 0,12-0,13 ATR, no 0,085. Son 2 días por mes: pata de canasta; confirma sólo hacia adelante. |
| 9 | C2VZ_LIMITE_HASTA_LONDRES (id 57) | LIMITE_CON_RESPALDO | PROP_INTRADIA | 0.16 | Salida principal 16:35: la sesión entera rinde +0,038 R y es la mejor base; 09:25 queda secundaria. Aplicar la misma orden a los días de prima QQQ (reemplaza a la 55). Comparar por día con señal, contando los días sin llenado, contra 18:05 a mercado. Roll ajustado de noche. |
| 10 | SWING_ACCIONES_BONOS_METALES (id 86) | CANASTAS_CONGELADAS | PROP_SWING | 0.33 | Sacar el bloque de Tesoros a fin de mes: no está confirmado y duplica ZN/ZB. Dos bloques a riesgo igual, sin tope de 45 %, que con dos no cierra. La familia de bonos-metales se eligió entre varias de la V4: descontar esa selección. Futuros o ETF, no CFD por la financiación nocturna. |
| 11 | CIERRE_LETF_SOLO_DIAS_EXTREMOS (id 10) | CIERRE_FORZADO | PROP_INTRADIA | 0.14 | Sólo vale si suma potencia: 4 índices, cola extrema y toda la historia DESC con fricción relativa actual constante, además de 2022-2026. Agrupar por día. Medir spread real de 15:30-16:00. Una sola primaria (quintil alto, stop 0,35 ATR). Si el bruto 2022-2026 queda bajo 2 veces el costo, cerrar la familia. |
| 12 | CIERRE_CON_GAMMA_CORTA (id 11) | CIERRE_FORZADO | PROP_INTRADIA | 0.12 | Correr sólo si la 10 conserva bruto positivo. Usar el mismo umbral de día grande que la 10, no 0,5 ATR nuevo. La prueba es la diferencia entre GEX negativo y positivo con igual tamaño de movimiento. Interés abierto de la foto D-1 y strikes múltiplos de 0,5. En vivo requiere cadena diaria. |
| 13 | Cash-and-carry de funding en cripto (spot largo, perpetuo corto) (id 6) | CRIPTO_CAPITAL_PROPIO | CAPITAL_PROPIO | 0.35 | Contar primero, sin P&L, qué fracción del tiempo 2024-2026 el funding superó T-bill+5 puntos; si es menos de 15 %, no seguir. Medir exceso sobre T-bill del capital total, incluido margen inmovilizado. Sólo BTC y ETH. Agregar base contado-perpetuo al entrar y salir, y escenario de liquidación de la pata corta. |
| 14 | JAPON_NOCTURNO_COMPUESTO_REGIMEN_ACTUAL (id 14) | SEÑALES_NOCTURNAS | PROP_INTRADIA | 0.14 | Son datos ya mirados: sirve para decidir seguimiento, no como evidencia nueva. Medir S contra z2 sola y z1 sola; aprobar el compuesto sólo si gana sin sus 3 mejores meses. Resultado principal 2022-2026. Stop 0,75 ATR y exigir ganancia también en el lado vendido. |
| 15 | RUPTURA_24H_APERTURA_NY_PLANA_R_DIARIO (id 12) | PRECIO_CON_DEFECTO_CORREGIDO | PROP_INTRADIA | 0.12 | El riesgo es que sea comprar índices cuando suben: exigir ganancia neta y también exceso sobre la compra a la misma hora con igual retorno previo. Informar la venta simétrica. Comprobar que el bruto en puntos sobreviva al recorte a 15:55; si cae, cerrar. |
| 16 | GAP_DOMINGO_TODOS_LOS_FUTUROS (id 15) | PRECIO_CON_DEFECTO_CORREGIDO | PROP_INTRADIA | 0.1 | Costo por hora, no el diurno: en CL el spread de la reapertura fue 3,45 ticks contra 1,46. Ampliar la medición a los demás o entrar 18:30. Los 13 mercados nuevos son la prueba; 6E, 6B y GC ya se vieron. Agrupar por fin de semana, no por operación. |
| 17 | IBS_LIMITE_025U_CON_RESPALDO_MEDIODIA (id 50) | LIMITE_CON_RESPALDO | PROP_INTRADIA | 0.2 | Separar las dos preguntas: (a) stop de 1 ATR sobre la regla congelada; (b) respaldo de las 12:00. Decidir por R al mes y peor día, no por operación. El 62 % citado es del mismo día de la señal; en la sesión siguiente mediodía y tarde solos dan neto casi nulo. |
| 18 | CRIPTO_COMBO_ENTRADA_EN_RETROCESO_15M (id 66) | CRIPTO_CAPITAL_PROPIO | CAPITAL_PROPIO | 0.22 | Comparar contra el re-peg pasivo de 15 minutos existente, no sólo contra mercado. Medir en pb por ajuste con las tarifas del lugar donde se opera, separando llenados y respaldos. Una sola distancia (1 desvío) y un solo plazo; sin grilla. Incluir el desbalance transitorio entre patas. |
| 19 | NIKKEI_CME_TEMPORADA_MAS_COMPRESION (id 81) | SEÑALES_NOCTURNAS | PROP_INTRADIA | 0.15 | Partir en dos: primaria sólo TEMPORADA sobre NKD; compresión aparte. Antes contar velas de NKD y spread a las 18:05; verificar que la cuenta prop admita NKD. Un mercado y pocas semanas al año: medir como pata. No usar la carpeta con holdout para ajustar nada. |
| 20 | SKEW_QQQ_CARO_SIN_CAIDA (id 41) | MIEDO_OPCIONES | PROP_INTRADIA | 0.1 | Correr sólo si la 34 da señal o si la correlación entre ambos residuos es menor a 0,5. Deltas y volatilidades de la foto 16:00, strikes estándar, exigir cotizaciones válidas en ambos lados. Primaria NQ y ES. Termina en 2025: definir antes un sustituto público diario para seguirla. |

## Huecos señalados

- Costo a las 18:05: casi todas las aprobadas entran en la reapertura y el spread canónico que revisé se midió en horario diurno (08:30-15:00 CT). En CL la hora de reapertura costó 3,45 ticks contra 1,46. Medirlo en ES, NQ, YM, RTY, ZN, ZB, GC y NKD antes de creer cualquier neto.
- Costo por época: el motor de fichas usa una fricción fija en puntos para todos los años, lo que castiga a los años de precio bajo y tapa ventajas actuales. Conviene agregar una vez, en el motor, la columna con fricción relativa actual en lugar de discutirlo idea por idea.
- Concentración: 34, 33, 41, 35, 72 y 73 compran los mismos índices en la misma sesión. Falta un control común (días en que ya hay IBS, C2_VZ o prima) y contar días nuevos y correlación, no operaciones. Cuatro índices no son cuatro pruebas.
- Pocas ideas ganan cuando los índices caen: de las aprobadas sólo 32, 18 (pata de día), 10, 11, 14 y 15 pueden vender. Es el hueco más grande de la cartera.
- Bonos cortos: el efecto de fin de mes fue más nítido en SHY (t 3,1) que en IEF y TLT, y nadie propuso ZT o ZF. No están entre los datos y habría que conseguirlos y medir su costo.
- Flujos con fecha conocida que nadie propuso: reconstitución del Russell, rebalanceos trimestrales del S&P y especiales del Nasdaq 100, y ventana de roll de los índices de materias primas (días hábiles 5 a 9). Son pocos eventos: sólo como canasta única de calendario.
- Series diarias de Cboe que faltan en la PC (VVIX, VIX3M, VIX6M, OVX): permitirían volver a medir ID10 (Tesoros por estrés de volatilidad, 2 de 2 bonos a favor) y llevar la 34 al petróleo. Verificar fuente y descarga gratuita.
- Multiplicidad: estas 20 salen de 88 ideas y se suman a cientos de variantes ya miradas en el mismo DESC. Fijar una sola prueba primaria por idea y registrar las 20 como una tanda, para no elegir la mejor celda.
- Potencia: con el DESC de 2022-2026 casi ninguna idea de 2 a 4 días por mes puede probarse sola. Decidir antes qué patas se confirmarán juntas como canasta y con qué pesos fijos.

## Descartadas

- Rebalanceo 60/40 por umbral (señal diaria ES contra ZN) (id 0): Equivalente a la 32, que usa más mercados y la sesión entera.
- FF1 cierre de ETF apalancados con costo a precios actuales (id 1): FF1 con costo actual ya figura cerrado por falta de potencia. Reemplaza 10, con más mercados y cola extrema.
- Rebalanceo de fin de mes proporcional con rebote del día 1 (id 2): INST1 y fin de trimestre no pasaron. Queda como corte de fin de mes dentro de la 32.
- Momentum de la última media hora en 14 futuros (cobertura gamma) (id 3): Costo 0,05-0,085 ATR con stop 0,25: 0,20-0,34 R por viaje, muy sobre el bruto esperable. Reemplaza 10.
- DeltaSweep NQ dos disparos en la mañana, congelado hacia adelante (id 4): Regla congelada: sólo falta acumular sesiones nuevas. Seguimiento, no una medición; un mercado y sin historia.
- Reversión desde la banda 3 del VWAP en futuros CME (id 5): Stop 0,2 ATR cuesta unos 0,17 R y el bruto medido fue 0,16 R. Además, negativa 2020-2023.
- Dual Thrust de 4 sesiones con costo actual (id 7): El bruto era mayor en 2006-2011, no ahora; mecanismo ya cubierto por RQ5 y NQ_TR.
- IB aceptado: continuación, con costo actual (id 8): No pasó su umbral, neto cero, e ID53 casi igual también falló.
- TESOROS_FIN_DE_MES_SESION_PROP (id 9): Ya medida en el mapa de tramos: sesión +0,024 R neto, Sharpe 0,11, placebo 0,037. Reemplaza 60, que ataca el costo.
- VIX9D_NORMALIZACION_POR_SESIONES (id 13): DESCOMPRESION_VIX9D por sesión ya medida: +0,073 R, p 0,15, un día por mes. Las 11 operaciones son irreales.
- FIX_FIN_DE_MES_TRES_DIVISAS (id 16): Un evento por mes con divisas correlacionadas: agregar 6J no resuelve la potencia.
- GAUSSIAN_H4_STOP_DIARIO_NO_INDICES (id 17): Decae desde 2015 y ensanchar R no crea ventaja si el bruto en puntos es constante.
- Adelantarse al rebalanceo por umbral de fondos 60/40 (id 19): Equivalente a la 32: misma señal, mismos fondos, menos mercados.
- Reversión nocturna de la última media hora (id 20): Pariente de la deriva nocturna tras cierre débil, con bruto negativo 2022-2026; en bonos y crudo el costo pesa más.
- Fin de mes dosificado por presión de caja y ciclo de liquidación (id 21): Cambio de mes por sesión dio +0,006 R; la dosis coincide con días de IBS bajo.
- Momentum cruzado acciones-bonos mensual (id 22): Rebalanceo mensual: su mejora sobre momentum simple no se detecta con esta muestra; MVC1 ya ocupa ese lugar.
- Deriva pre-FOMC del Tesoro desde Tokio del día -2 (id 23): Unos 6 pb brutos en ZN contra 4-5 de costo, 8 fechas al año.
- Asimetría de retornos transversal en futuros (id 24): Efecto de 27 materias primas llevado a 16 futuros con sólo 5; mensual, sin potencia.
- Prima de volatilidad propia por mercado con presión de cobertura (id 25): Prima propia cubierta por la 33; sumar COT la complica sin respaldo intradía.
- Deriva posterior a la conferencia del BCE (id 26): Ocho fechas al año, tres índices casi idénticos, CFD con financiación; post-FOMC equivalente no pagó.
- Estacionalidad del mismo mes, transversal (id 27): Primera señal en 2013, cuatro activos por lado y rotación mensual: sin potencia posible.
- Reversión transversal noche a día en futuros (id 28): Noche contra día ya dio negativo (MRV2); los autores advierten efecto débil en futuros y cifras sin costos.
- Momentum resto del día a última media hora fuera de acciones (id 29): Fuera de índices el costo es 0,14-0,24 R con ese stop. La parte de índices queda en 11.
- Seguir la deriva previa a datos de las 10:00 (id 30): Filtración documentada hasta 2014, ventana de 20 minutos y deslizamiento alto: el costo la consume.
- Subasta del Tesoro: V invertida dentro del día con MOVE alto (id 31): Movimiento 0,3-0,9 pb de tasa contra dos viajes caros; subastas ya refutadas e ID28 igual.
- MIEDO_RELATIVO_POR_INDICE (id 36): INST4 ya comparó la prima implícita entre los mismos índices y falló. Reemplaza 34.
- VIX1D_EVENTO_PRECIADO (id 37): VIX1D desde 2022 deja unos dos años DESC: sin potencia. Seguir en papel si la 34 funciona.
- MOMENTUM_FINAL_CON_GAMMA_NEGATIVA (id 38): Equivalente a la 11, con menos mercados y menos eventos.
- VENTA_FORZADA_DE_REFUGIOS (dash for cash) (id 39): Episodios raros y agrupados en crisis; señal sólo de precio, bonos con costo 0,13 ATR.
- LIQUIDACION_DE_POSICION_ATESTADA (COT + golpe) (id 40): COT por clase no cubrió costo; el golpe diario agrega sólo precio, pocos eventos y FX/bonos caros.
- PANICO_DE_PUTS_CORTOS (id 42): Volumen sin lado comprador o vendedor no identifica el mecanismo; la 41 usa mejor los mismos datos.
- CHARM_SEMANA_DE_VENCIMIENTO (id 43): Dos días por mes, signo de la posición de dealers supuesto, y vencimiento a la tarde ya falló.
- FLUJO_DE_FONDOS_DE_VOLATILIDAD_OBJETIVO (id 44): Función del precio pasado sin dato externo; equivale a comprar tras calma o reversión corta.
- PREVIA_DE_RESULTADOS_MEGACAP (id 45): Tres días por mes en un mercado, agrupados en temporada; sería casi sólo exposición a NQ.
- NOCHE_CON_POCO_VOLUMEN_SE_DEVUELVE (id 46): Gap, desarme nocturno (ID02) y volumen anormal ya fallaron; combinarlos no agrega información externa.
- EMPUJON_DE_CIERRE_SE_REVIERTE_DE_NOCHE (id 47): Equivalente a la 20, también descartada; en futuros la dislocación es menor que el costo.
- BITCOIN_DE_FIN_DE_SEMANA_A_INDICES (id 48): Un evento por mes; el hueco dominical absorbe la noticia. Reversión del hueco ya dio en contra en cripto.
- IBS_ESCALERA_CME_TRES_TRAMOS (id 49): Promedia dos entradas de IBS ya medidas, y la fija rindió más en REP. Reemplaza 50.
- BANDA3_VWAP_COMO_SEGUNDO_DISPARO (id 51): Muy pocos disparos en días habilitados y banda 3 inestable por época. Primero medir entradas del lote de límites.
- IBS_COMPRA_DE_IMPULSOS_BAJISTAS_TRES_DISPAROS (id 52): Hasta tres viajes a 0,06 R en dos días por mes; esperar reclamo empeoró IBS. Reemplaza 50.
- STOP_MEDIO_CON_UNA_REENTRADA_POR_FALLO (id 53): Con stop 1 ATR el Sharpe ya baja de 0,72 a 0,59; reentrar paga otro costo. Reemplaza 50.
- INDICE_MAS_REZAGADO_CON_SENAL_COMUN (id 54): ID26 operó la pata rezagada y falló; elegir índice entre cuatro muy correlacionados agrega poco.
- PRIMA_VXN_CON_REFUERZO_EN_GAP_BAJISTA (id 55): Reemplaza 57, corregida para probar la misma orden límite también en días de prima.
- VIX9D_NORMALIZA_BARRIDA_ASIA_LONDRES (id 56): Señal de un día por mes, además filtrada por barrida: sin muestra.
- COMPRESION_ASIATICA_ENTRADA_LONDRES_STOP_NATURAL (id 58): C2_VZ en Londres da neto negativo; el stop corto sube el costo a 0,08-0,10 R. Reemplaza 57.
- PRE_FOMC_MITAD_FIJA_MITAD_RETROCESO_NOCTURNO (id 59): Ocho reuniones al año y corte rojo/verde ya visto en REP. FOMC queda en la 72.
- REBALANCEO_60_40_CONFIRMADO_POR_VWAP (id 61): Primero saber si la señal paga: reemplaza 32. El cruce de VWAP es entrada de tendencia sobre reversión.
- DOUBLE7_Y_MARTES_LIMITE_BAJO_MINIMO_PREVIO (id 62): Señales base apagadas desde 2018 y límites con selección adversa. Reemplaza 73.
- PRIMA_GVZ_ORO_ENTRADA_ANTES_DEL_FIX (id 63): Oro con GVZ se mide simple dentro de la 33; la entrada del fix sería después.
- TENDENCIA_DIARIA_METALES_RUPTURA_DE_ASIA_COMPRIMIDA (id 64): Donchian y ruptura de Londres fallaron fuera del oro; lado diario casi sin señales.
- TEMPORADA_INTL4_ENTRADA_ESCALONADA_DOS_SESIONES (id 65): Pocas ventanas por año: repartir la compra no se distingue del ruido y paga igual costo.
- LADO_R_SEGUNDO_DISPARO_TRAS_PAUSA (id 67): R da unas 2,5 señales por mes en un mercado; el segundo disparo queda sin muestra.
- CIERRE_APALANCADO_COMO_AGREGADO_Y_SALIDA (id 68): Agregar tamaño gana 3-4 pb en pocos días por mes; primero debe pagar la 10.
- COT_LIQUIDEZ_CON_FALLO_DE_EXTREMO_SEMANAL (id 69): Fallo semanal sobre COT extremo deja poquísimos eventos; la señal madre no cubrió costo por sesión.
- MIEDO_PREVIO_AL_DATO_BARRIDA_POSTERIOR (id 70): Barrida pre-rango ya falló y quedan pocos días. Reemplaza 35, que sale antes del dato.
- PRIMA_VXN_CON_CONFIRMACION_FRANKLIN (id 71): Ninguna pieza de Franklin carga; combinarla con prima reduce días a menos de dos por mes.
- RELEVO_NOCHE_DIA (primas de noche, tendencia NQ de día) (id 74): C2_VZ junto a la cartera intradía ya se midió; noche neta sólo +0,02 a +0,03 R. Reemplaza 72.
- REBALANCEO_COMO_LADO_CORTO_Y_FRENO (id 75): Combina una señal sin medir con tres conocidas. Reabrir sólo si la 32 pasa.
- RELEVO_DE_FIN_DE_MES (bonos y después índices rezagados) (id 76): Bonos cubiertos por 60; compra de índices tras cambio de mes por sesión dio casi cero.
- TESOROS_TRES_FLUJOS (fin de mes, FOMC y rebalanceo) (id 77): Pre-FOMC en ZN dio bruto +0,1 pb; fin de mes va en 60 y rebalanceo en 32.
- IBS_AMPLIADO_POR_MIEDO_RESIDUAL (id 78): Variante de IBS que depende del residuo: queda como corte descriptivo de la 34.
- DOS_DE_TRES_LECTURAS_DE_OPCIONES (id 79): Votar exige que existan los votos: medir antes 33, 34 y 41 por separado.
- PRIMA_DE_EVENTO_UNIFICADA (cuatro anuncios, una regla) (id 80): Equivalente a la 35; FOMC ya está medido y entra por la 72.
- CIERRE_TRES_PRESIONES (id 82): Equivalente a la 11 con un tercer filtro que quita muestra.
- SALIDA_ANTICIPADA_POR_FLUJO_DE_CIERRE (id 83): Ahorra 3-4 pb en dos o tres días por mes: indetectable. Salida con el día ya fue nula.
- YEN_Y_NIKKEI_COMO_FRENO_DE_LAS_PRIMAS (id 84): La señal japonesa no confirmó; como freno recorta rebotes de IBS. Reemplaza 14.
- DOMINGO_CON_INFORMACION_O_SIN_ELLA (id 85): Veto de BTC sólo desde 2019 y con umbrales supuestos. Reemplaza 15.
- CRIPTO_TRES_ESTADOS (neutral, carry y caja) (id 87): Tres estados con dos sin confirmar. Medir antes la 6; la dispersión de funding ya es pista (ID44).
