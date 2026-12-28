# Patas para los días en que T, R, Z y ORB_NQ pierden (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado. Plan subido antes de medir: `IDEAS.md`.

Frecuencia: módulo O, 7,6 noches por mes; segunda ruptura de la tarde, 4,7 días; quiebre fallido, 11 días entre cuatro índices.
Lectura en dos preguntas: Pregunta 1, de 1.785 series ya medidas una sola pasa la vara, el módulo O, apenas y sólo desde 2018; las dos reglas nuevas pierden. Pregunta 2, O gana por estar comprado de noche en NQ en tendencia calma, y antes de 2018 esas mismas noches rendían menos que las demás.

**Cuánto se miró:** 1.785 series (4 son las propias T, R, Z y ORB_NQ), 2 reglas nuevas, 9 armados de cuenta y 5 horas de entrada en 4 índices para O.

## Días libres casi no hay
Alguna de las cuatro opera el 93 % de los días desde 2018. Quedan 1,3 por mes, con poco recorrido. Lo que hay que cubrir es el 46 % de días en que las cuatro juntas pierden.

## Lo que ya teníamos
- **Módulo O: t 3,58 aparte del grupo.** El máximo por azar da 3,55 en el percentil 95 (p 0,048): pasa rozando. Correlación con el grupo −0,01; gana 21 USD por día en los días malos y 14 en los buenos.
- Las que siguen (t 2,4 a 3,1) son en su mayoría comprar de noche después de una caída o con miedo: una sola apuesta, que ya se leyó afuera varias veces, y ganan sobre todo en los días buenos del grupo.
- Lo elegido en años impares conserva 40 % de su t en los pares, y al revés 48 %. No es una prueba limpia: muchas de esas fichas se diseñaron mirando todos los años de DESC.

## Módulo O en detalle
Compra NQ a las 18:00 y vende a las 9:30, si el cierre está sobre su media de 20 días, la media sube y la volatilidad es baja. Sin stop.

| Neto por noche, rangos medios | Con señal | Sin señal | Diferencia | t |
|---|---:|---:|---:|---:|
| NQ desde 2018, entrando 18:05 | +0,052 | −0,006 | +0,058 | 2,8 |
| NQ antes, 18:05 | +0,011 | +0,039 | −0,028 | −1,3 |
| ES desde 2018, 18:05 | +0,041 | −0,012 | +0,053 | 2,4 |
| ES antes, 18:05 | −0,030 | +0,030 | −0,060 | −2,5 |

- **A favor:** los ocho años de DESC desde 2018 dan positivo; entrar 5, 30 o 60 minutos después da lo mismo, así que el spread de las 18:00 no lo rompe; aguanta el doble de costo (+0,048); sin las 10 mejores, +0,037.
- **En contra:** antes de 2018 la señal funcionaba al revés, en NQ, ES e YM. No hay un motivo que explique el cambio.

### En la cuenta (Lucid Flex 50K, 12 meses, un micro, DESC desde 2018)
| | Sharpe | Mitad de la ventaja: deja | Pierde | 30 %: deja | Pierde |
|---|---:|---:|---:|---:|---:|
| ORB_NQ | 1,72 | 489 | 46 % | 193 | 61 % |
| **ORB_NQ + O** | **2,30** | **790** | **34 %** | 251 | 54 % |
| T+R+Z | 2,43 | 1.455 | 36 % | 652 | 55 % |
| T+R+Z + O | 2,85 | 1.646 | 37 % | 604 | 60 % |
| O sola | 1,60 | 78 | 74 % | −43 | 84 % |

- Sirve al lado de ORB_NQ. A T+R+Z le suma poco y con 30 % de la ventaja la empeora.

## Las dos reglas nuevas
| | Bruto | Neto desde 2018 | t | Antes | t | Días malos del grupo |
|---|---:|---:|---:|---:|---:|---:|
| Segunda ruptura de la tarde, tras falla de la mañana | −0,028 | −0,032 | −2,1 | −0,009 | −0,6 | −0,080 |
| La misma, sin falla previa (control) | +0,025 | +0,021 | 1,6 | −0,015 | −1,5 | −0,038 |
| Quiebre fallido hacia abajo, compra | +0,006 | −0,004 | −0,3 | −0,000 | −0,0 | −0,036 |

- No pasan y no se probaron variantes. Cuando la mañana falla, la tarde también falla: lo contrario de la hipótesis. No se da vuelta la regla después de verlo.

**Qué sigue:** O, con su señal contra las noches sin señal, es lo único para confirmar. O entera ya se vio en REP y HOLDOUT dentro de estudios de cartera (`F-FUNDEDSYNC-SIN-HOLDOUT-A5-PARA-VARIANTES-B`); la separación entre noches no. Con unas 340 noches nuevas, a lápiz: 90 % de chances de verla ganar si se mantiene entera, cerca de 45 % si queda la mitad. Lo decide Nico.
