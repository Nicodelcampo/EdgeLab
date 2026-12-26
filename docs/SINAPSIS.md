# Sinapsis: la red que aprende sola de las corridas

Estado: EXPERIMENTAL, sólo DESC. Ordena qué probar; no confirma ni decide dinero.

`python -m edgelab sinapsis` (0,6 s si no hay nada nuevo, menos de un minuto si tiene que aprender). `explorar` la llama sola al terminar y `inicio` muestra su estado.

## Qué hace
1. **Memoria.** Lee todas las operaciones intradía guardadas en `docs/research/`, ganadoras y perdedoras, en bruto por unidad de riesgo. Un lote nuevo de fichas entra solo.
2. **Neuronas.** 166 estados del mercado conocidos a las 18:00 de Nueva York, antes de operar: miedo, crédito, tasas y dólar, tendencias, el precio de la víspera y el calendario.
3. **Sinapsis.** Para cada estrategia y cada estado, cuánto mejora la estrategia cuando el estado dispara. Cada conexión toma prestado de sus vecinas: otras campañas, la misma clase de mercado, estados parecidos. Cuánto pesa cada vecindad lo aprende dentro de los años de entrenamiento.
4. **Pocos ejes.** Resume todas las conexiones en unos pocos ejes comunes, cuántos lo elige sin mirar los años de prueba.
5. **Examen propio.** Cada vez que aprende predice años que no vio y compara contra gemelos falsos (los mismos estados corridos en el calendario). Si no le gana al 95 %, se apaga y no muestra recomendaciones.

Edge Brain sigue siendo la memoria escrita (linaje, invalidaciones, texto). Sinapsis no guarda texto: guarda números y los recalcula.

## Qué aprobó y qué no (2026-12-26)
Cifras rehechas el mismo día al sacar de la memoria 19 filas separadas por motivo de cierre, que elegían con el resultado en la mano. Los veredictos no cambian.

| Uso | Veredicto |
|---|---|
| Predecir cómo le irá a una estrategia en un estado, en años no vistos | **Aprueba:** correlación 0,134 contra 0,086 del mejor de 24 gemelos; con datos propios solos, 0,086 |
| Lo mismo en 57 filas auditadas, examinadas aparte | **Aprueba, menos holgado:** 0,103 contra 0,082 |
| De qué sabe | Miedo 0,23, tendencia 0,21, crédito 0,12, tasas y dólar 0,11. Sin prueba en calendario ni precio de la víspera |
| Clima común de las estrategias de índices, en campañas y años no vistos | **Aprueba, modesto:** +0,070 desvíos por operación en el tercio bueno, +0,027 en el malo; le gana al 96 % de 48 gemelos |
| Elegir un filtro para cada estrategia | **No pasa:** −0,002 contra +0,022 que logra el azar. Un filtro común a una familia parecía funcionar y salió en contra fuera de DESC: `docs/research/rupturas_indice_debil_rep_holdout_20261226/RESULTADO.md` |
| Apagar los días de clima malo, en neto y en una cuenta prop | **No sirve:** no le gana al azar y se cobra menos |
| Cambiar el tamaño según el clima | **No sirve:** el Sharpe casi no cambia |
| Anticipar disparadores mecánicos sin una razón detrás | **No pasa:** correlación −0,005 en bruto sobre 811 reglas nuevas |
| Sumarle posiciones de operadores (COT, 40 estados) | **No agrega:** 0,128 contra 0,130 sin ellas; solas, −0,006 |
| Predecir estrategias por el texto de su nombre | **No pasa** por orden de fecha |
| Predecir el mercado día por día | **No pasa**, tres versiones |

## Cómo leerla
- **Siempre en bruto.** En neto parece adivinar cualquier regla nueva, pero sólo descubre que con rango amplio el mismo costo pesa menos.
- El clima orienta dónde buscar. No sirve para prender, apagar ni agrandar una estrategia.
- Muchas reglas de la memoria se eligieron mirando DESC. Eso infla el nivel de ganancia, y puede inflar algo las conexiones.
- Salidas: `docs/sinapsis/ESTADO.json`, `EJES.csv` (qué estados mueven a más estrategias) y `SUGERENCIAS.csv`, vacía mientras los filtros no pasen.
- Para sumar una campaña vieja: `config/sinapsis.json`, sólo si la fecha guardada es la del día en que se entra.
