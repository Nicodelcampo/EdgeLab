# ALL a siete días, prueba de costos
Estado: EXPLORACION. 2027-01-02. DESC, 352 operaciones en 58 monedas y 11 meses. Conservar selladas las validaciones.

La señal conserva carry bruto. La implementación taker en ambas bolsas pierde incluso al menor tamaño ensayado. En 2026 queda sólo 1,25 bp tras comisiones, antes del spread (2025 +8,06). Para priorizar otra ejecución exigir capturas repetidas sincronizadas, colas, llenados parciales y cobertura de la pata pendiente. No atribuir a un maker los mismos fills.

|USD por pata|n cubiertas|bruto bp|costo total|neto|inverso neto|neto 2025 / 2026|
|---|---:|---:|---:|---:|---:|---:|
|100|352|24,56|32,68|-8,12|-57,24|-4,97 / -13,51|
|1000|342|24,04|40,99|-16,95|-65,03|-12,67 / -24,49|
|5000|340|24,07|59,28|-35,21|-83,35|-30,47 / -43,67|

La demora de 8h de la tanda 53 conserva los filtros de cobertura futura y fin de mes. Cantidad común fija, denominador nocional inicial medio de una pata. Cada pago se contabiliza en (entrada, salida]. Binance aporta 13.095 markPrice y HL 59.136 tasas con cierre de bloque como aproximación del oráculo. Las valoraciones del funding usan el cierre únicamente para contabilidad posterior. Se verifica paridad del funding sin ponderar. El bruto pasa de 23,47 a 24,56 bp (14,32 BN + 9,29 HL + 0,95 de precio). Reemplazar el cierre HL por extremos favorables o adversos de cada vela para cada pago da entre -12,34 y -4,32 netos a 100 USD. Es sensibilidad, sin garantía de contener al oráculo real.

Tarifas supuestas HL 4,5 y Binance 5 bp por lado sobre nocionales variables. Comisiones medias 19,02 bp. A 100 USD el costo adicional máximo de equilibrio es 5,54 bp y el estimado 13,66. Dos de once meses positivos. Falta modelar mínimos, redondeos, margen, ADL y riesgo de desfase.

Calibración puntual de costos del 2 de enero de 2027 UTC con una captura por moneda de [HL l2Book](https://api.hyperliquid.xyz/info) y [Binance depth](https://fapi.binance.com/fapi/v1/depth), desfase máximo 1723 ms. Se caminan ambos lados contra el medio al tamaño indicado y se aplica la mitad del costo conjunto a cada extremo, escalado por nocional. Sin precios históricos ejecutables sincronizados. Esta extrapolación de una foto de fin de semana puede sobrestimar o subestimar los costos históricos. Las 10 y 12 operaciones sin profundidad suficiente se excluyen sin imputar.

Reproducción desde raíz con PYTHONPATH=. ejecutar flujos54.py con el zip privado indicado en EXPLORACION.md. libros.csv conserva costos y tiempos originales. libros54.py toma otra foto y sobrescribe ese CSV. flujos.csv y balance.csv detallan los cálculos. Ninguna orden enviada.
