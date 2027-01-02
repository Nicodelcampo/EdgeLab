# ¿Puede aprender mejor la regla del oro de las 03:01? (2026-12-30)

Estado: PISTA VIVA. Reaprender y olvidar más rápido empeora; tres cambios que bajan el ruido mejoran las horas vecinas, pero no cumplen la condición escrita a las 03:01. Sólo DESC. Dos rondas en `IDEAS.md`, la segunda escrita después de ver la primera.
Frecuencia: unas 10 operaciones por mes.
Lectura en dos preguntas: **Pregunta 1, ¿gana neto?** Desde 2020 sí: LAS TRES JUNTAS +0,084 rangos por operación a las 03:01 (t 2,8) y +0,083 de promedio en las ocho horas vecinas. **Pregunta 2, ¿de dónde sale?** De lo mismo que antes (plata, cobre, acciones, monedas y el propio oro), con menos ruido: no de haberse adaptado más al presente.

Se miraron 42 maneras de aprender con tres formas de combinarlas y tres agregados (puerta, un tercio, stop) en nueve horas, y después 4 variantes por nueve horas.

## Primera ronda: adaptarse más rápido empeora
| A las 03:01 | Neto desde 2020 | Sharpe |
|---|---|---|
| LA FIJA (la de antes) | **+0,079** | **1,59** |
| APRENDE (cada mes pesa las 42 maneras por su acierto) | +0,042 | 0,87 |

APRENDE pierde en siete de nueve horas. Olvidar lo viejo empeora casi todos los grupos: con unas 250 noches por año, al modelo le falta pasado, no le sobra. Los grupos que más sirven son plata y cobre, y todos juntos; energía, monedas y bonos solos, poco.

## Segunda ronda: menos ruido
ACUMULADA promedia el pronóstico de esa hora con los cuatro anteriores. TAMAÑO POR FUERZA arriesga entre 0,5 y 2 según la fuerza. El stop pasa de 0,5 a 0,75 rangos.

| Ocho horas vecinas, promedio | Neto desde 2020 | Por riesgo | Sharpe desde 2020 | Sharpe desde 2022 | Todo el período |
|---|---|---|---|---|---|
| LA FIJA | +0,048 | 0,095 | 0,96 | 1,11 | +0,007 |
| Stop 0,75 | +0,062 | 0,083 | 1,19 | 1,34 | +0,019 |
| **LAS TRES JUNTAS** | **+0,083** | **0,110** | **1,50** | **1,61** | **+0,037** |

LAS TRES mejora en 7 de 8 horas desde 2020 y en 6 de 8 desde 2022. Pares +0,099, impares +0,063, y sin sus diez mejores días +0,036.

| A las 03:01, desde 2020 | Neto | Por riesgo | Sharpe | t | USD por micro |
|---|---|---|---|---|---|
| LA FIJA | +0,079 | 0,158 | 1,59 | 3,0 | 43 |
| Stop 0,75 solo | +0,097 | 0,129 | 1,85 | 3,5 | 49 |
| LAS TRES JUNTAS | +0,084 | 0,112 | 1,48 | 2,8 | 47 |

A las 03:01 LAS TRES tiene los siete años desde 2020 a favor (de +0,034 a +0,188) y de 2016 a 2019 queda casi en cero (LA FIJA perdía entre −0,036 y −0,079). Pero su Sharpe es menor que el de LA FIJA y gana menos por unidad de riesgo: **no cumple la condición escrita, «y también a las 03:01»**.

**Contra el azar** (100 corridas de toda la receta con el resultado corrido, sin stop): LA FIJA y LAS TRES, p 0,01 en las vecinas y a las 03:01. La mejora de LAS TRES sobre LA FIJA en las vecinas, p 0,05: justa.

## Qué se saca
- LA FIJA a las 03:01 se eligió por ser la mejor hora, y su ventaja sobre las vecinas es en parte suerte. LAS TRES es más pareja entre horas y años; por eso es la más creíble, aunque no la de mejor número a las 03:01.
- La mejor hora de LAS TRES es 04:01 (+0,115), vista después: no se propone cambiar la hora.
- Con unas 370 operaciones en REP y HOLDOUT, la chance de verlo es 83 % si gana lo que muestra acá. Si la ventaja real es la mitad, baja mucho.
- No repetir: memorias cortas, elegir la manera del mes, y pesos por grupo en esta regla.

Sigue: Nico decide si se pre-registra LAS TRES JUNTAS a las 03:01 y se leen REP y HOLDOUT una vez.
