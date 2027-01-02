# BTC a 15 min, DESC, laborables disponibles de 2026 hasta septiembre
Mecanismo: el favorito al minuto 5 anticipa el cierre. Comprar al minuto 6 y mantener. Comparar también liquidación simultánea entre plataformas para medir riesgo de base. Horas NY 10:00, 12:00, 15:45 agrupadas.
Placebo: comprar lado opuesto con idéntico retraso. K=2. Sin empates de señal.
Presupuesto_friccion: ask de cierre del minuto 6, taker redondeado por contrato y estrés de 1 centavo. Sin libro histórico sólo diagnóstico.
E0_previo: relevo y brief Kalshi Polymarket WTI, auditoría Gemini de spreads, sin prueba equivalente BTC.

Auditoría a0b57119. Reproducir ALL y S1 en DESC, sustituir round/last Binance por suma de pagos del intervalo vencido, normalizar demora de publicación menor a un minuto en ambas bolsas y contrastar con una vela de retraso. Sin optimización. M12 heredado únicamente para paridad.

## Tanda 54. ALL congelada, con demora 8h
Mecanismo: carry persistente por desequilibrio de financiación. Cantidad común fija y cada flujo valorado al mark BN o proxy HL de cierre de bloque.
Placebo: dirección inversa con idénticos tiempos y fricción.
Presupuesto_friccion: 4,5 y 5 bp por lado como supuestos taker HL y BN más barrido observado en ambos libros para 100, 1000 y 5000 USD. Sólo calibración puntual de costo, sin señales actuales. No imputar faltantes.
E0_previo: brief funding Hyperliquid Binance. Nuevo sensor de profundidad y nocional variable sobre ALL congelada, sin reoptimización.

## Tanda 55. ALL congelada con límite en HL y cobertura en Binance
Mecanismo: capturar medio spread HL en cada extremo. Sensor nuevo de cola y barrido. 100 USD por pata, ambas direcciones, 3 rondas sobre las 58 monedas sin selección posterior. Calibración de ejecución sin señales actuales.
Placebo: doble taker sobre las mismas capturas. Medir deterioro del precio de cobertura y selección por ejecución.
Presupuesto_friccion: HL maker 1,5 bp, taker 4,5 y BN 5 por lado supuestos. Agresiones observadas durante 30 s desde la foto más 1 s. Contrastar extremos pasivos con salida forzada.
E0_previo: brief funding Hyperliquid maker. El negativo 54 se reabre sólo como experimento de microestructura con sensor de llenado nuevo. Sin REP ni HOLDOUT.

## Tanda 56. Reloj de cobertura
Mecanismo: el agresor que atraviesa el límite puede haber consumido antes el precio de cobertura. Nuevo sensor WebSocket en ambas bolsas, 58 monedas, ventanas de 10 s, cotización pasiva fija y cruce estricto tras 1 s. Sólo calibrar costo de USD 100 sin señales actuales.
Placebo: cobertura al inicio, al cruce, +250 ms, +1 y +5 s. Comparar costo contra medio inicial y contra cobertura contraria. Para predicción usar sólo DESC, probar continuación del flujo agresor a cinco segundos en Binance como proxy frente a inversión.
Presupuesto_friccion: HL 1,5 y BN 5 bp por lado. Para proxy BN 10 bp ida y vuelta antes de spread.
E0_previo: brief maker, negativo 55. Cambia resolución a eventos sincronizados y se separa lo perdido antes de detectar el cruce.

Proxy 56 fijado antes de descarga. Primeras ocho monedas alfabéticas de febrero DESC 2025 con operaciones ALL, días 10 de julio 2025, febrero, marzo y julio 2026 DESC. Por minuto UTC primer agregado de Binance que cruza el precio anterior en dirección agresora. Comparar precios de transacción a +1 y +6 segundos, tolerancia de 1 s. Control inverso, sin ajustes posteriores.

## Tanda 57. Cancelar antes del cruce
Mecanismo: en la primera actualización recibida de Binance que encarece cubrir 100 USD en al menos el medio spread HL inicial, cancelar una vez o desplazar el límite alejándolo por el deterioro redondeado hacia afuera. Medir además cola visible consumida e imbalance BN al disparo. Sin seleccionar monedas.
Placebo: dejar quieta la orden en los mismos intentos de 10 s, cruce estricto desde +1 s. Demoras de cancelación 100, 500 (principal) y 1000 ms. Confirmar dirección con una segunda captura. No inferir rentabilidad.
Presupuesto_friccion: HL maker 1,5 bp, BN taker 5 bp más VWAP a recepción. Medir costo y cruces sacrificados juntos. Sensibilidad con reemplazo tras otra demora igual.
E0_previo: brief maker negativo 56. Nuevo sensor de volumen de agresiones y simulación con reloj local de mensajes. Sólo calibración de costos, sin señales ni operaciones actuales.

## Tanda 58. Asignación de ejecución por ventaja
Mecanismo: si el diferencial de funding reciente es fuerte, perder la entrada puede costar más que cruzar. Sobre ALL demorada, predecir bruto con media histórica de operaciones terminadas estrictamente antes de entrar, separando 3 a menos de 6 y 6 o más bp por bloque (doble umbral), contracción de 20 observaciones hacia media global. Arranque tras 40 cierres. K=1.
Placebo: taker siempre, recotizar siempre, abstenerse y mismo selector sin distinguir fuerza. Comparar por oportunidad, sin eliminar ceros.
Presupuesto_friccion: ambos extremos taker con foto 54 a 100 USD. Alternativa entrada pasiva HL con recotización 500 ms, 10 s, cobertura BN, salida taker. Calibrar probabilidad y costo agrupados con captura 0 de 57, evaluar con captura 1 agrupada y sensibilidad por moneda y dirección. Sin reintentos. Estresar 2 bp extra por extremo.
E0_previo: brief ALL funding maker. Nueva decisión por valor esperado, sin volver a elegir parámetros de la señal ni consultar REP o HOLDOUT. Costos de otra fecha son escenarios, no backtest ejecutable.

## Tanda 59. Funding relativo, dirección y extremos
Mecanismo: el sesgo de posiciones en HL respecto de Binance puede anticipar reversión si el precio de 24 h ya gira, o continuación si sostiene la presión. Nuevo sensor entre bolsas, no repetir carry simple ni cobro justo antes del pago. Diferencial absoluto de 3 bp por 8 h, extremo 12 bp, retraso de 8 h, compra o venta direccional BN por 8 h. Grupos excluyentes giro (retorno previo opuesto al diferencial) y persistencia. K=4 celdas con inversos. Sin optimizar cortes.
Placebo: contrapartida inversa misma fecha y activo. Diagnóstico de mercado con retorno transversal contemporáneo. En extremos evaluar también spread cubierto de 8 h entre HL y BN. Bybit frente a BN en las 8 monedas prefijadas en 56, todos los diferenciales desde 3 bp, 8 h. K total 6 más controles.
Presupuesto_friccion: tarifas taker supuestas HL 4,5 BN 5 Bybit 5,5 bp por lado, barrido BN y HL foto 54 de 100 USD. Bybit 2 bp por lado extra supuestos. Contar flujos de cada bolsa, marcar a precios de referencia. Estrés +5 bp por pata ida y vuelta.
E0_previo: brief funding direccional Bybit. Usar sólo DESC, universo heredado 58 con sesgo de supervivencia. Sin promociones.

## Tanda 60. Contexto de los extremos 59
Mecanismo: si las posiciones se reducen y el volumen agresor ya acompaña la dirección del diferencial, el giro previo podría revertir por cierre de posiciones. Fijar interés abierto en contratos entre t−65 y t−5 min y volumen comprador agresor mayor a mitad en largos, menor en cortos, durante esa hora. K=1 filtro conjunto, desglosar los cuatro estados sin optimizar.
Placebo: mismas reglas en los 110 extremos sin giro y contraste con dirección inversa. Excluir tres mejores, VVV y PUMP como sensibilidad. Tratar caídas de interés abierto como indicio, no prueba de liquidación.
Presupuesto_friccion: mismo neto BN inverso de 59, estrés +5 bp RT y contraste M1 a 1 y 5 minutos para los 40 giros.
E0_previo: brief funding liquidaciones agresor. Nuevo sensor de OI y flujo antes de entrada. Sólo DESC, sin abrir validaciones.
