# Pedido al agente local de EdgeLab · Históricos de volatilidad
Estado: RESPONDIDO EN PARTE. Diarios entregados en `edgelab-cboe-vol-11-diario-20261228`. Los de un minuto sólo existen desde octubre de 2022.
Pedido original: preparar datos y documentar cobertura. Sin backtests ni apertura de REP, HOLDOUT o terminal.

Nico necesita los históricos más largos disponibles para estudiar estrategias de futuros intradía con al menos cuatro operaciones por mes. Priorizar cobertura diaria larga y fecha real de disponibilidad sobre resolución intradía. Entregar por partes si alguna fuente demora.

## 1. Primera entrega diaria

Buscar primero en los archivos locales habilitados y después en el [histórico oficial de Cboe](https://www.cboe.com/tradable_products/vix/vix_historical_data/). Solicitar desde el primer dato disponible, idealmente desde 2006 o antes, hasta 2026-09-30 inclusive. Informar el inicio real de cada serie y si existe historia recalculada anterior al lanzamiento.

| Prioridad | Serie | Referencia | Uso previsto |
|---|---|---|---|
| 1 | RVX | Russell 2000 | RTY y M2K |
| 1 | GVZ | Opciones sobre GLD | GC y MGC |
| 1 | OVX | Opciones sobre USO | CL y MCL |
| 1 | VIX y VXN | S&P 500 y Nasdaq 100 | Control común y NQ |
| 2 | VIX9D, VIX3M, VIX6M, VIX1Y | S&P 500 a distintos horizontes | Pendiente y tensión de corto plazo |
| 2 | VVIX y SKEW | Volatilidad del VIX y cola de SPX | Riesgo extremo |
| 2 | VXD | Dow Jones | YM y MYM, si sigue disponible |

Probar el patrón https://cdn.cboe.com/api/global/us_indices/daily_prices/RVX_History.csv sustituyendo RVX por el símbolo. Comprobar encabezado y contenido. Si falla, buscar en Cboe y después en FRED indicando la serie exacta y la fuente original. No empalmar proveedores ni tratar GLD o USO como futuros. Si existen índices CME CVOL de oro, petróleo y tasas con acceso autorizado y permiso de uso, inventariarlos aparte. No comprar ni distribuir datos restringidos.

Guardar formato largo Parquet, una fila por símbolo y fecha de mercado estadounidense. Columnas symbol, date, open, high, low, close, available_at_utc, source, underlying, tenor_days, unit, is_backfilled. Cierre obligatorio, demás campos desconocidos en nulo. Conservar unidad original, horario y zona de publicación, calendario, retrasos, revisiones y cambios metodológicos. Si se desconoce la hora, no inventarla. El análisis usará como mínimo el cierre de la rueda anterior y mayor demora si la publicación lo exige. No rellenar faltantes, normalizar, interpolar ni calcular señales.

## 2. Segunda entrega intradía, si está disponible

RVX, GVZ, OVX, VIX y VXN a un minuto o cinco minutos desde el primer dato disponible. Priorizar VIX anterior a octubre de 2022. Identificar inicio o fin de vela, UTC, horario original, DST, intervalos sin actualización, OHLC y volumen sólo si existe. Separar índice, CFD y futuro. Si hay VX o VXM, conservar cada vencimiento y especificar contrato. Mantener VOL.IDX/USD de Dukascopy aparte. No reconstruir índices faltantes usando proxies.

## 3. Control de calidad y entrega privada

- Excluir todo desde 2026-10-01 antes de exportar. No acceder a carpetas selladas. Usar la partición A5 del repo para exportar sólo DESC a investigación. Conservar originales autorizados localmente, sin cambios. No enviar datos reservados.
- Incluir manifiesto por serie con URL o proveedor, licencia, fecha de extracción, rango y cantidad de observaciones DESC, meses cubiertos, faltantes contra calendario, duplicados, valores anómalos y SHA-256. Contrastar fechas DESC de muestra con una segunda fuente si existe. Identificar expresamente qué falta y por qué.
- Entregar volatilidad_diaria_desc.parquet, intradia por símbolo si existe, MANIFIESTO.json y COBERTURA.csv en un dataset privado de Kaggle. Verificar lectura desde la cuenta de investigación nicobuttaro, que anteriormente recibió 403. Si no hay permiso de redistribución, dejar la serie local y reportar sólo metadatos permitidos.
- Responder con referencia, versión, archivos, permisos comprobados y limitaciones. En el repo público dejar sólo el informe de cobertura permitido. No incluir tokens, rutas privadas sensibles ni datos crudos. No esperar a completar la segunda entrega para informar la primera.
