# Sinapsis: la red que aprende sola de las corridas

Estado: EXPERIMENTAL, sólo DESC. Ordena qué probar; no confirma ni decide dinero.

`python -m edgelab sinapsis` (0,6 s si no hay nada nuevo, unos 40 s si tiene que aprender). `explorar` la llama sola al terminar y `inicio` muestra su estado.

## Qué hace
1. **Memoria.** Lee todas las operaciones intradía guardadas en `docs/research/`, ganadoras y perdedoras, en bruto por unidad de riesgo. Un lote nuevo de fichas entra solo.
2. **Neuronas.** 166 estados del mercado conocidos a las 18:00 de Nueva York, antes de operar: miedo, crédito, tasas y dólar, tendencias, el precio de la víspera y el calendario.
3. **Sinapsis.** Para cada estrategia y cada estado, cuánto mejora la estrategia cuando el estado dispara. Cada conexión toma prestado de sus vecinas: otras campañas, la misma clase de mercado, estados parecidos. Cuánto pesa cada vecindad lo aprende dentro de los años de entrenamiento.
4. **Examen propio.** Cada vez que aprende predice años que no vio y compara contra gemelos falsos (los mismos estados corridos en el calendario). Si no le gana al 95 %, se apaga y no muestra recomendaciones.

Edge Brain sigue siendo la memoria escrita (linaje, invalidaciones, texto). Sinapsis no guarda texto: guarda números y los recalcula.

## Qué aprobó y qué no (2026-12-26)
| Uso | Veredicto |
|---|---|
| Predecir cómo le irá a una estrategia en un estado, en años no vistos | **Aprueba:** correlación 0,130 contra 0,066 del mejor de 24 gemelos; con datos propios solos, 0,088 |
| Clima común de las estrategias de índices, en campañas y años no vistos | **Aprueba, modesto:** +0,093 desvíos por operación en el tercio bueno, +0,037 en el malo; le gana al 96 % de 48 gemelos |
| Elegir un filtro para cada estrategia | **No pasa:** +0,019 contra +0,027 que logra el azar |
| Cambiar el tamaño según el clima | **No sirve:** el Sharpe casi no cambia |
| Anticipar disparadores mecánicos sin una razón detrás | **No pasa:** correlación −0,005 en bruto sobre 811 reglas nuevas |
| Predecir estrategias por el texto de su nombre | **No pasa** por orden de fecha |
| Predecir el mercado día por día | **No pasa**, tres versiones |

## Cómo leerla
- **Siempre en bruto.** En neto parece adivinar cualquier regla nueva, pero sólo descubre que con rango amplio el mismo costo pesa menos.
- El clima sirve para decidir dónde buscar y cuándo exigirle más a una regla. No reemplaza a la regla.
- Muchas reglas de la memoria se eligieron mirando DESC. Eso infla el nivel de ganancia, y puede inflar algo las conexiones.
- Salidas: `docs/sinapsis/ESTADO.json`, `EJES.csv` (qué estados mueven a más estrategias) y `SUGERENCIAS.csv`, vacía mientras los filtros no pasen.
- Para sumar una campaña vieja: `config/sinapsis.json`, sólo si la fecha guardada es la del día en que se entra.
