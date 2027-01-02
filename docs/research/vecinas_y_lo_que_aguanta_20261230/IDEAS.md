# ¿Las vecinas predicen qué aguanta afuera? (escrito antes de medir, 2026-12-30)

Pedido de Nico: revisar las pistas vivas que se apoyan en horas o variantes vecinas. Motivo: las nueve horas del oro ganaban todas en DESC y afuera la regla dio cero.

## Qué se mide, sólo DESC
Para cada regla con ficha, `edgelab.sdk.vecinas` cambia un número por vez (entrada más tarde, salida antes, stop, umbrales por 0,8 y 1,25) y da: cuántas vecinas ganan, a cuántas pruebas distintas equivalen, qué tan seguido el azar hace ganar a todas, y tres p (la regla, la familia entera, la mejor).

1. **Las 20 ya leídas en REP y HOLDOUT que tienen ficha.** Lo de afuera sale de `config/conservacion.json`, ya publicado: no se vuelve a leer nada. ¿Cuál de estas medidas ordena mejor lo que quedó afuera: el neto de DESC, el t, el porcentaje de vecinas que ganan, el promedio de vecinas contra la regla, o la p de la familia? Correlación de rangos, y azar repartiendo los resultados de afuera.
2. **Las que siguen sin leer y se pueden rehacer con ficha:** `BCE_SIGUE`, `FED_1445` (vender índices 14:45 a 15:55 el día de la Fed), `ID08` (VIX9D baja del VIX: comprar 18:30 a 15:55, stop 1 rango) y `NOCHE_NQ` (comprar el Nasdaq todas las noches, 18:05 a 03:00).

## Criterio
- **Sigue como pista viva** si la familia tiene p <= 0,05 en todo DESC y el promedio de las vecinas gana neto desde 2020. Si no, pasa a seguimiento: no se pide REP.
- Que las vecinas «sirvan para predecir» exige p <= 0,05 contra el azar en el punto 1. Con 20 reglas, varias parientes entre sí, sólo se ve algo grande: si no sale, se dice que no se sabe.
- No se elige ninguna vecina mejor que la regla.

## Lo que no entra
- `V` y las demás de FundedSync, ORB de Codex con energía y RQ5: sin ficha. RQ5 ya tenía la cuenta hecha: 310 de 310 celdas ganaban y equivalían a 1,5.
- Hermanas de reglas ya leídas (DEVUELVE, METALES_02, oro tras día quieto): valen lo que valió la hermana.
