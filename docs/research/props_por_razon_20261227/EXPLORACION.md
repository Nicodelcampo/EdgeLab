# Intradía para props: primero cuánto hace falta, después la corrida (2026-12-27)

Estado: EXPLORACION (sólo DESC; nada confirmado). Scripts: `medir.py`, `cuenta.py`; el repaso sale de `python -m edgelab en-cuenta`. Ideas escritas antes de medir en `IDEAS.md`.

Frecuencia: ORB_NQ 9,9 días por mes; las ideas nuevas, entre 2,9 y 11,1.
Lectura en dos preguntas: Pregunta 1, ninguna de las cuatro ideas nuevas mejora a ORB_NQ. Pregunta 2, la ganancia sigue estando en el Nasdaq y en seguir la ruptura con contexto; no en darse vuelta, ir en contra ni cubrirla.

**Variantes miradas:** 4 ideas (10 filas) nuevas y 1.853 filas ya medidas (ficha por mercado, 47 ideas), juzgadas otra vez.

## Las cuatro ideas (desde 2018, USD de hoy por operación con un micro)
| Regla | Operaciones | Bruto | Costo | Neto | Sharpe | Sirve |
|---|---:|---:|---:|---:|---:|---|
| ORB_NQ (referencia) | 748 | 55,2 | 4,0 | 51,2 | 1,72 | — |
| Darse vuelta cuando falla | 363 | −2,6 | 4,0 | −6,5 | −0,12 | no |
| Ir contra la ruptura sin contexto | 888 | −9,9 | 4,0 | −13,8 | −0,43 | no |
| Comprar MNQ y vender 1 MES | 748 | 25,8 | 9,7 | 16,1 | 1,01 | no |
| Señal del NQ operada con MES | 748 | 29,4 | 5,8 | 23,6 | 1,48 | no mejora |
| Señal del NQ operada con MYM | 744 | 17,1 | 3,7 | 13,4 | 1,20 | no mejora |

La ruptura sin contexto pierde a favor (−26,4) y también en contra: esos días no hay nada para cobrar de ningún lado.

**En la cuenta** (Lucid Flex 50K, 12 meses, ORB a 0,092 R por día): 1 MNQ da +626 USD y pierde plata el 42 % de las veces; 2 MNQ, +915 y 54 %; 2 MES, +500 y 48 %. Un micro del Nasdaq sigue siendo la mejor forma. A 0,021 R, todas pierden 71 % o más.

## Cuánto tiene que ganar una regla para servir (`EXIGENCIA.csv`)
- **Sola, con 4 días por mes o menos: en vano.** Harían falta Sharpe de 2,7 a 13,8 en DESC, y la mejor regla que aguantó tenía menos de 2. Sola sólo puede servir una ruptura, con 8 a 12 días por mes o más y de 200 a 600 USD de movimiento diario; en las demás familias hace falta 2,5 o más.
- **Al lado de ORB_NQ alcanza con mucho menos:** entre 0,3 y 1,6 si es una ruptura que opera 2 a 8 días por mes.
- **El descuento por familia sale de 28 lecturas ya gastadas** (`config/conservacion.json`): fuera de DESC queda en promedio 30 % de lo ganado. Rupturas 47 %, Fed 46 %, opciones 44 %, compras de caídas 23 %, metales 15 %, calendario 11 %. Antes se suponía 50 % para todas.

## Todo lo intradía ya medido, juzgado otra vez (`REPASO.csv`)
- **De 1.853 filas, ninguna sirve sola.** Al lado de ORB_NQ quedan 5, todas de la misma idea: comprar la noche previa a la Fed (PRE_FOMC). Ya gastó su HOLDOUT, opera 0,6 días por mes y en años impares casi no gana.
- 282 filas no se pudieron medir: faltan en esta máquina las opciones de QQQ y archivos de posiciones de la CFTC.
- Una regla movida y sin ventaja (t 0,7) mejora la cuenta en la simulación, porque la cuenta corta la pérdida y paga la suerte. Por eso el juicio pide además t de 2.

## Infraestructura
- `exige`: antes de correr dice si la idea es en vano. `explorar` agrega la columna «En la cuenta, hoy». `en-cuenta` repasa todo lo medido.
- `buscar`: de 32 a 4,5 segundos. Cargar cuatro mercados: de 22,8 a 13 (dos repeticiones). Un lote de ocho fichas casi no cambia: de 23 a entre 19 y 23. Mismas 40.096 filas que el código anterior.
- Si falta un archivo, esa ficha se saltea y queda nombrada; antes se caía el lote. Al confirmar sigue frenando todo.

## Verificación
Rehecho aparte desde las velas crudas: 1.636 entradas iguales al precio original; ORB 55,24, giro −2,57 y contra −9,89 USD.

**Límites.** El descuento por familia sale de pocas lecturas por familia (de 1 a 9) y varias se eligieron por ser las mejores. Es un filtro para no perder tiempo, no una prueba.

**Qué sigue:** rupturas en otros mercados con motivo propio que pasen `exige --familia rupturas`, o ideas con datos que todavía no se usaron. No más variantes de compras de caídas.
