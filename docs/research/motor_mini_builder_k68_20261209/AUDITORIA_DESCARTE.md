# ¿Está bien descartado el Mini-Builder? Auditoría del descarte K68

Estado: AUDITORÍA (2026-12-09, pedido de Nico: «revisá bien si verdaderamente está bien descartado»). Descriptiva: no agrega pruebas al
contador ni toca el HOLDOUT.

## La pregunta

La re-medición con el roll ajustado (`RESULTADO.md`) dio Fisher 0,25 → REFUTADA. Pero entre v2 y K68 cambiaron dos cosas a la vez:

1. los precios de las operaciones de REP (el salto del roll dentro de las operaciones), y
2. la selección en DESC (con datos ajustados el motor eligió otras firmas: 7 de 30 en ES).

Si la caída viene de (1), v2 era artefacto y el descarte está bien. Si viene de (2), las firmas de v2 no eran artefacto, y lo inestable es
el procedimiento de selección.

## Cruce (las dos selecciones × los dos REP)

Mediana de R por operación en REP; entre paréntesis, operaciones.

| Índice | firmas v2, REP sin ajuste | firmas v2, REP ajustado | firmas K68, REP sin ajuste | firmas K68, REP ajustado |
|---|---|---|---|---|
| ES | +0,089 (2.402) | **+0,098** (2.384) | −0,072 (3.365) | −0,061 (3.333) |
| NQ | +0,066 (7.791) | +0,068 (7.781) | +0,067 (7.820) | +0,069 (7.810) |
| YM | +0,008 (3.129) | +0,015 (3.112) | −0,019 (4.172) | −0,027 (4.155) |

## Qué dice

- **El roll dentro de las operaciones no explica la caída.** Con el REP ajustado, las firmas de v2 quedan igual o mejor (ES +0,089 → +0,098).
- **La caída viene de la selección.** Las firmas que el motor eligió sobre DESC ajustado pierden en REP con cualquiera de los dos datos.
- Por lo tanto el descarte vale para el **procedimiento**: re-elegir con un cambio chico de datos cambia el 23 % de las firmas y el resultado
  de ES pasa de +0,09 a −0,06. Eso es fragilidad de la selección (firmas casi empatadas en DESC), no un edge del motor.
- **No vale para el conjunto congelado de firmas v2.** Ese conjunto sigue ganando en REP limpio en ES y NQ. Es una pista viva, con dos
  salvedades: su REP ya fue mirado (no es réplica nueva), y fue elegido sobre DESC con el artefacto.

## Alcance exacto

- REFUTADO: «el motor Mini-Builder, re-corrido, elige firmas que replican» (Fisher 0,25).
- VIVO (pista, no confirmado): «el conjunto de firmas v2, congelado tal como se publicó» — ES y NQ positivos en REP ajustado.
- Cómo se decide: su HOLDOUT A5 está **sin abrir**. Una apertura única del conjunto congelado v2 con el lector ajustado (pre-registro, plan
  de potencia, una vez por familia) lo confirma o lo refuta. Es la siguiente medición, no esta.

Diagnóstico de grilla: el número efectivo de variantes no se re-calcula acá (no hay selección nueva); la inestabilidad es 7/30 firmas.
Episodios: no aplica (auditoría descriptiva).
