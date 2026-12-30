# Oro en los minutos fijos de Shanghái: el salto existe todos los días, pero no alcanza para ganar (2026-12-30)

Estado: CERRADA. Sólo DESC, futuros GC desde 2008. Planes en `IDEAS.md`, subidos antes de medir; tablas en `TABLA.csv` y `VECINAS.csv`.
Frecuencia: de 4 a 18,5 días por mes; ALMUERZO, 5,2.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** No, ninguna pasa. **Pregunta 2, ¿de dónde sale?** ALMUERZO tiene un bruto real a esa hora, pero no se repite en plata ni en cobre y vive de pocos días.

Variantes miradas: 6 reglas y 19 vecinas de ALMUERZO.

## A qué hora salta el volumen
Contra los 15 minutos previos, desde 2020 (hora de Argentina):

| Minuto | Qué pasa | Salto | Días con el doble o más |
|---|---|---|---|
| 02:30 (05:30 UTC) | Shanghái vuelve del almuerzo | 3,5 a 4 veces | 75 % |
| 22:00 (01:00 UTC) | abre Shanghái | 6 veces | 89 a 94 % |
| 14:29 en verano, 15:29 en invierno | liquidación de Nueva York | 6 a 7 veces | 95 % |

## Las seis reglas (rangos por operación)
| Regla | Ops | Bruto | t | Neto | Neto por operación desde 2020 |
|---|---|---|---|---|---|
| ALMUERZO | 564 | +0,044 | 3,1 | +0,009 | +24 USD |
| PRIMERA_MEDIA | 852 | +0,004 | 0,4 | −0,033 | −2 USD |
| ROMPE_ALMUERZO | 2.298 | +0,021 | 3,4 | −0,015 | +2 USD |
| COMPRA_CAIDAS | 523 | −0,005 | −0,3 | −0,040 | −9 USD |
| MINUTO_0230, todos los días | 2.129 | +0,005 | 0,8 | −0,030 | −1 USD |
| MINUTO_2200, todos los días | 2.270 | −0,007 | −1,0 | −0,045 | −4 USD |

El tope de la mejor de seis por azar es t 2,4. ROMPE_ALMUERZO lo pasa en bruto, pero no paga el costo y su control hace casi lo mismo (p 0,10; se había publicado 0,67 por el error K78, y la conclusión no cambia).

## Por qué no se sigue con ALMUERZO
- **A favor:** entre nueve medias horas, 05:30 UTC es la que más gana, y las vecinas bajan parejo. Desde 2020, neto +0,041 (t 1,8).
- **En contra:** la plata da +0,001 y el cobre +0,009 en bruto, indistinguible de cero, y los dos cierran al mismo almuerzo. Hasta 2019 perdía. Sin sus diez mejores días desde 2020 queda en −0,003. Con la mirada en 60, 90, 150 o 180 minutos pierde neto en toda la historia. Los umbrales más altos ganan, con 58 a 239 operaciones.
- El pedido de la cuenta es de 37 USD brutos por operación y dio 31.

Sigue: no afinar. El minuto sirve como dato de ejecución: a esa hora el oro se mueve de golpe, y conviene no tener ahí un stop ajustado. No se abre REP ni HOLDOUT.
