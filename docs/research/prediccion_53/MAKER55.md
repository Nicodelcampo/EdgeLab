# ALL con liquidez pasiva en Hyperliquid
Estado: EXPLORACION. Fase 55. Calibración puntual del 2 de enero de 2027 UTC. Sin órdenes ni lectura adicional de REP o HOLDOUT.

## Método y restricciones
Mantener las 352 operaciones DESC y la demora de la tanda 54. A USD 100 por pata, estimar el costo de la orden pasiva en HL al mejor precio inicial contra un barrido de Binance. [Tarifas HL](https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees) modeladas a 1,5 bp maker y 4,5 taker, Binance 5 taker. Consultas públicas [HL](https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint) y [Binance](https://developers.binance.com/docs/derivatives/usds-margined-futures/market-data/rest-api/Order-Book). Sin descuentos por cuenta.

Tres rondas de 58 monedas y dos sentidos. Se acepta una pareja de libros con desfase máximo de 2 s al inicio y al cierre y cinta que cubra el comienzo. Se omiten errores y faltantes. Tras 1 s, contar agresiones de los siguientes 30 s que atraviesan el límite o agotan la cola visible inicial más la orden. No se conoce la prioridad efectiva, reposición, cancelación o rechazo post-only. Si el libro cambia antes de enviar, la oportunidad puede ser ficticia. No se modelan parciales.

Cada escenario asigna a la entrada una ronda y a la salida la siguiente, cíclicamente, con dirección inversa. Son escenarios de costo repetidos sobre los mismos retornos, sin sumar operaciones independientes. La salida real ocurre siete días después. Para la cobertura al final de la ventana se carga el desplazamiento del medio BN desde la foto inicial y el nuevo medio costo de barrido. Es sensibilidad a la espera, no latencia medida al llenado. En el escenario mixto la salida sin cruce usa taker de referencia sin penalización por espera adicional. Se ignoran cantidades mínimas. El emparejamiento por moneda y sentido no identifica la distribución de ejecución en fechas de señal.

## Reproducción
Desde la raíz, PYTHONPATH=. y maker55.py sobre cola.csv, flujos.csv y lados.csv. lados55.py reconstruye la dirección desde el zip privado de la tanda 53. cola55.py escribe cola_nueva.csv si se quiere repetir el sondeo. En escenarios55.csv, tt es doble taker, mm es HL pasiva en ambos extremos, mt sólo en la entrada, mt_wait añade espera de cobertura y mixed intenta también la salida pasiva. Para mt_wait y mixed filtrar fill verdadero. Binance siempre taker.

## Resultado y decisión
262 de 348 observaciones direccionales válidas, 52 monedas. Las dos direcciones comparten libro. 71 potenciales llenados (27,1%), 70 por cruce estricto. El medio spread promedio de esos 71 fue 2,25 bp y el precio de cobertura se deterioró 6,52 bp al final de ventana, frente a una mejora de 2,42 bp sin llenado. Esta asimetría aconseja medir cobertura inmediatamente después del cruce.

603 asignaciones con entrada y salida observables para 257 de 352 operaciones y 46 monedas. Promediando primero por operación, tt -7,99 bp y mm ideal +11,58 bp. Sólo 108 asignaciones tienen entrada plausible, representan 88 operaciones históricas únicas en 24 monedas. De esas 108 sólo 31 tienen también salida pasiva plausible. No anualizar ni extrapolar frecuencia.

En esas 108 asignaciones con igual peso, tt -5,81 bp, mt +3,96, mt_wait +7,02 y mixed +11,82. Mixed usando sólo entradas con cruce estricto +11,81. El signo de la espera difiere del sondeo general por reutilizar pocas capturas con pesos de la muestra histórica. No atribuirle ventaja. Sensibilidad exploratoria posterior adverso descarta movimientos favorables de cobertura y conserva los desfavorables en cada extremo. Cae a -2,80 bp (+2,87 en 2025 y -9,88 en 2026).

Mixed mediana -0,64 bp, media equiponderando monedas -4,77, sin TURBO +1,67. En 2026 mixed +0,83 y sin TURBO -10,46. Retirar una moneda por vez deja medias entre +1,67 y +17,38. TURBO se identificó después de medir. No usarlo como filtro. Los resultados no validan rentabilidad. Antes de optimizar, medir profundidad y cobertura por evento con reloj común y datos de días independientes.
