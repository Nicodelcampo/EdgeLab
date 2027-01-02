# Lista cerrada, escrita antes de medir (2026-12-25)

Estado: EXPLORACION (sólo DESC). Metales afuera: los estudia el agente principal.

Todas entran a mercado y salen por hora, sin stop. Unidad: rango medio de las 20 sesiones previas. Micro donde hay costo medido (MES, MNQ, MYM, M2K, MCL); en NG, ZN, ZB, 6E, 6B y 6J, el contrato entero.
«Miedo de ayer» = PANICO o IBS_CON_MIEDO activas al cierre de la víspera. «Vista» = la idea salió de mirar la anatomía o una tabla vieja: su número está inflado.

| # | Regla | Hueco | Quién está obligado | Centro | Vecinas |
|---|---|---|---|---|---|
| 1 | TARDE_MIEDO (vista) | d | quien se cubrió ayer cierra coberturas y cortos antes del cierre | miedo de ayer, compra 14:00 a 15:30 | entrada 13:00, 14:30; salida 15:55 |
| 2 | NOCHE_MIEDO (vista) | e | los intermediarios que absorbieron la venta la devuelven en Globex | miedo de ayer, compra 18:05 a 03:00 | entrada 18:30, 20:00; salida 09:25 |
| 3 | TARDE_CAIDA_HOY | d | cierre de cortos y cobro de puts en día de caída con miedo | 09:30 a 14:00 cae > 0,4 y VIX de ayer > 1,1 su media de 10; compra 14:01 a 15:55 | 0,25 y 0,55; VIX 1,0 |
| 4 | SUBA_EN_BAJISTA, corto | a | fondos de tendencia y de volatilidad venden los rebotes | VIX > 20, cierre de ayer bajo su media de 10, abre > 0,15 arriba; vende 09:31 a 15:55 | 0,05 y 0,25; salida 12:00; VIX 25 |
| 5 | HUECO_RECHAZADO, índices | a, c | quien entró con el salto queda atrapado y corta | salto > 0,2 y a las 10:30 el precio pasó la apertura > 0,1 en contra; se sigue ese lado de 10:31 a 15:55 | salto 0,1 y 0,35; 10:00 y 11:00 |
| 6 | HUECO_RECHAZADO, CL NG ZN ZB 6E 6B 6J | f | lo mismo, en su propia apertura (CL y NG 09:00, resto 08:20), una hora después, hasta su liquidación (14:25 y 14:55) | 0,2 y 0,1 | salto 0,1 y 0,35; 30 y 90 minutos |
| 7 | INVENTARIO_NOCHE | c, a | la noche entera de un lado del cierre previo deja a todos con la misma posición; se corrige al abrir | la noche nunca volvió al cierre de 16:00 y abre a > 0,15; en contra 09:31 a 10:30 | 0,3 y 0,05; salida 12:00 |
| 8 | COMPLACENCIA, corto | a | sin protección comprada, cualquier baja obliga a cubrir | puts sobre calls en su 20 % más bajo y VIX bajo su media de 10; vende 09:31 a 15:55 | 10 %, 30 %; salida 12:00; 18:05 |
| 9 | VENDER_REFUGIO, corto en 6J, ZN, ZB (vista: idea 58 al revés) | f | quien compró refugio por miedo lo suelta | VIX subió > 8 % ayer; vende 18:30 a 15:55 | 5 %, 15 %; 09:31 |
| 10 | DEVUELVE_LIQUIDACION, CL NG ZN ZB 6E 6B 6J | f | fondos que deben operar al precio de liquidación empujan y al otro día vuelve | los 20 minutos previos a la liquidación (14:30 y 15:00) movieron > 0,1; al revés, de la apertura propia a la liquidación siguiente | 0,06 y 0,15; 30 minutos |
| 11 | MAÑANA_CON_MIEDO | c | con volatilidad cara los que dan liquidez cobran más y el golpe vuelve | VIX de ayer > 1,1 su media de 10 y 09:30 a 10:00 movió > 0,2; en contra 10:01 a 15:55 | 0,1 y 0,3; VIX 1,0; salida 12:00 |
| 12 | PRIMERA_HORA_DE_ENERGÍA (CL, NG) | f, a | el productor y el fondo operan en la rueda: si la noche y la primera hora coinciden, siguen | noche y 09:00 a 10:00 del mismo lado, cada una > 0,15; a favor 10:01 a 14:25 | 0,1 y 0,25 |

Elección cruzada: la mejor variante por t en años pares se lee en impares, y al revés.
Azar: 500 corridas de fechas comunes a todas las variantes; p corregido = máximo t entre todas.
Pasa si: neto > 0 en las dos épocas y en pares e impares, t > 2, supera a la señal corrida y a comprar siempre, y la meseta es positiva.

**Agregado después de correr:** 6J no se midió, porque `6J_M1_nonadj_utc.parquet` no está en esta máquina. Las reglas 6, 9 y 10 quedaron sin el yen. Nada más cambió.
