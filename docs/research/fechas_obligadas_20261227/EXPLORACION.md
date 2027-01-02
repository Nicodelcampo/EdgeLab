# Cambio de contrato y otras fechas obligadas: ninguna mueve el precio de forma aprovechable

Estado: EXPLORACION, sólo días DESC. No abre REP ni HOLDOUT.
Frecuencia: de 4 días por año (rebalanceos) a unos 5 por mes (cambio de contrato de los índices de materias primas).
Lectura en dos preguntas: (1) ¿gana neto? Ninguna con firmeza. (2) ¿De dónde sale lo que se ve? No se distingue del azar: 3 celdas de 84 con t mayor que 2, y corriendo el calendario al azar salen 4.

Protocolo escrito antes: `IDEAS.md`. 14 fechas × 6 formas = **84 celdas** (`CELDAS.csv`, `POR_MERCADO.csv`). En ATR de 20 sesiones, contra los otros días del mismo mercado y año.

| Fecha | Qué se esperaba | Rueda, exceso | t | Noche, exceso | t |
|---|---|---|---|---|---|
| Cambio de contrato de índices de materias primas | baja | −0,018 | −1,5 | +0,021 | 1,7 |
| Antes del primer aviso de entrega | baja | +0,029 | 1,3 | −0,036 | −1,5 |
| Rebalanceo trimestral, el viernes | sin lado | −0,124 | −1,9 | +0,081 | 1,2 |
| Rebalanceo trimestral, el lunes | sin lado | +0,135 | 1,9 | | |

- **La mejor de las 84 da t 2,1**; hace falta 3,5 para ganarle al azar (p 0,93).
- **Cambio de contrato: el motivo se explica solo.** El fondo que pasa de un contrato al otro vende uno y compra el otro a la vez: eso mueve la diferencia entre los dos, no el precio. Para cobrarlo hay que operar los dos contratos juntos, y no tenemos esa serie.
- **Lo menos flojo:** comprar índices el lunes posterior al rebalanceo trimestral, +0,24 ATR bruto con 0,03 de costo, en 43 días. Pero casi todo sale de los años impares (+0,34 contra +0,08), son 4 días por año y es la tercera de 84. No se sigue.
- Impuestos, Russell, MSCI, vencimiento del VIX, el fondo que renueva opciones al fin del trimestre, el cierre fiscal japonés y las opciones de metales: nada.

## Controles y límites
- El retorno de la rueda se rehízo desde el archivo crudo en CL, ES y GC: 8.058 de 8.058 iguales (`verificar.py`).
- Las fechas son reglas de calendario; algunas pueden correrse un día en meses con feriados.

## Pendiente: subas de margen
El CME publica el historial de márgenes desde 2020 por producto, pero bloquea los pedidos automáticos desde este servidor. No se esquivó. Si Nico baja los PDF desde el navegador, se mide.

## Qué sigue
No repetir estas fechas sobre el precio de un solo contrato.
