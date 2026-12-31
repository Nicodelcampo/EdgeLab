# USD/JPY en plataformas de binarias

Consulta pública de esta tanda. Dukascopy sólo aporta ticks de referencia. No se ingresó en cuentas de plataformas ni se verificaron precios, admisión por país, disponibilidad en demo o liquidaciones reales. Un porcentaje visto en otra hora o para otra duración no sirve como pago histórico. Las etiquetas «regular» y «OTC» corresponden a lo que muestra cada plataforma, sin presuponer que comparten feed.

## Compatibilidad con 00:55 UTC

El objetivo es observar USD/JPY PUT a 300 segundos en días de pago japoneses. Vencimiento relativo desde aceptación y vencimiento al minuto fijo son contratos distintos. Con un segundo de demora el primero vence a 01:00:01 UTC y el segundo podría hacerlo a 01:00:00. Como referencia, 00:55 UTC equivale a 09:55 Tokio y 21:55 de la víspera en Buenos Aires.

| Plataforma | Activo, horario y plazo publicados | Pago y qué falta comprobar |
|---|---|---|
| Pocket Option | En la [tabla de activos](https://pocketoption.com/en/assets/) se vio USD/JPY regular de 02:00 a 22:45 UTC+2, equivalente a 00:00–20:45 UTC para esa tabla. La hora cae dentro. Una [guía oficial](https://pocketoption.com/blog/en/knowledge-base/markets/how-to-trade-eurtry/) restringe 5 s a OTC. | La captura textual de la tabla indicaba 70 % para USD/JPY, sin garantía para el instante objetivo. Confirmar si admite 300 s relativos. El [contrato](https://pocketoption.com/en/public-offer) indica 0–4 s de procesamiento típico y devolución por igualdad. |
| Olymptrade | Las fichas públicas indexadas mostraban [USD/JPY](https://plus.olymptrade.com/en/assets/usdjpy) de 1 min a 23 h y [USD/JPY OTC](https://plus.olymptrade.com/en/assets/usdjpy_otc) de 5 s a 23 h. Se vio 06:00–18:00 para algunas fechas del regular, sin zona inequívoca. | No se pudo verificar el pago ni la disponibilidad a 00:55 UTC. El rango [general de Fixed Time](https://olymptrade.com/pages/trading/fixed-time-trades/) depende del activo. |
| IQ Option | [Blitz](https://blog.iqoption.com/en/iq-option-12th-anniversary-updates/) anuncia 5–60 s. Queda fuera el plazo principal. La [oferta OTC](https://blog.iqoption.com/en/what-is-otc-trading-a-guide-for-weekend-and-off-hours-traders/) tiene horarios propios. | Hasta 95 % en Blitz. Sin confirmar USD/JPY regular a esa hora para 5 s o un producto diferente a 300 s. |
| Quotex | Las [reglas de negociación](https://qxbroker.com/documents/en/Rules_of_Trading_operations_QTX.pdf#page=6) distinguen el gráfico de la ejecución en servidor. | Pago fijado al contratar. No pude documentar una tabla pública fiable para USD/JPY a esa hora y esos plazos. |

Si corresponde Argentina, comprobar la entidad legal exacta en el [registro de la CNV](https://www.cnv.gov.ar/sitioWeb/RegistrosPublicos/Agentes). Que se pueda abrir una web no acredita autorización. Una demo tampoco demuestra ejecución en real ni posibilidad de retiro.

## Prueba sin dinero

1. Usar una copia de DEMO41.csv por plataforma y tipo de mercado. Las fechas son una proyección del calendario japonés del repo para 2027. Revisar feriados extraordinarios. Trabajar con filas ya observadas. Marcar mercado como regular u OTC y estado como no_ofrece, rechazada o liquidada. Registrar también las ausencias para medir cobertura.
2. Para las liquidadas anotar pago neto en puntos porcentuales (90), aceptación y vencimiento UTC ISO con milisegundos, apertura, cierre y resultado real (gana, pierde, devuelta). Guardar evidencia del ticket, sin credenciales. En ref_apertura y ref_cierre consignar el precio medio de referencia al mismo par de instantes, nunca un tick posterior. Si no hay referencia, dejar pendiente la comparación.
3. Correr `python demo41.py observadas.csv`. Separa mercados, plataformas y plazos. Compara pago observado contra referencia al 90 % por unidad, cuenta los cambios de signo y muestra la cobertura. Un cambio de signo puede venir del feed o del redondeo. Las operaciones de 5 y 300 segundos del mismo día son dependientes. No sumar ambas muestras como independientes ni completar datos faltantes con ceros.
4. Con empate devuelto, el acierto de equilibrio sobre decisiones es 58,82 % al 70 %, 55,56 % al 80 % y 52,63 % al 90 %. Con empate perdido se calcula sobre el total. Si el pago varía, sumar el pago de cada acierto y restar cada pérdida. No multiplicar el acierto por la media de todos los pagos.

### Observación adicional de Antigravity

La [auditoría de Deriv del 31 de diciembre](https://github.com/Nicodelcampo/EdgeLab/blob/b373510b512ea6b1f9b4435ff33671860e69c893/docs/research/binarias_eventos_y_brokers_20261230/EXPLORACION.md) consultó contratos a las 03:00 UTC. En esa consulta USDJPY, EURJPY, GBPJPY, AUDJPY, EURUSD y GBPUSD tenían mínimo de 15 minutos. El PUT de 15 minutos ofrecía 76,2 % en USDJPY y 74,9 % en EURJPY, con empate perdido. No son cotizaciones de las 00:55 UTC. Registrar la hora, el sentido y el vencimiento exactos antes de comparar pagos.
