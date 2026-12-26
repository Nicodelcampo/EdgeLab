# Perfil de volumen de 5 y 20 días como filtro

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Escrito antes de medir.** Pregunta: el perfil de ayer fue el filtro que mejor se sostuvo. ¿Uno de 5 o 20 sesiones filtra mejor, y es el volumen lo que filtra o sólo la posición del precio?
Se usan las mismas 218.000 operaciones de `filtros_indicadores_20261226`. En cada una: distancia al precio más operado, al borde del área del 70 % y si está afuera, con 1, 5 y 20 sesiones previas;
además precios más operados que no se volvieron a tocar, volumen en el precio actual y adelante, dirección en que se corre el más operado, y el perfil de hoy hasta la vela anterior.

**Controles.** Las mismas medidas sin volumen: con el tiempo en cada precio, y con el centro y los cuartos del rango de la misma ventana.

**Sirve el horizonte largo** si, elegido en una mitad de los años, su t medio en la otra supera al de ayer y al de los controles sin volumen. **Un filtro pasa a pista** sólo si supera al azar de
mirar todos, tiene t mayor que 1,5 en las dos mitades, les gana a sus controles y sigue positivo desde 2020. Si no, se cierra.

---

## Resultado: 5 y 20 días no mejoran al de ayer, y el volumen casi no agrega

186.251 operaciones con los tres horizontes, 40 grupos, 52 rasgos, 2.052 celdas; 21 superan al azar. «t en la otra mitad»: elegido en una mitad de los años con t mayor que 1,5.

| Ventana | Con volumen | Con tiempo | Centro del rango, sin volumen |
|---|---:|---:|---:|
| Ayer | **1,17** | 0,99 | 0,78 |
| 5 sesiones | 1,04 | 0,87 | **1,23** |
| 20 sesiones | 0,97 | 0,82 | 1,03 |

- 5 días menos ayer: −0,12 (entre −0,65 y +0,56 sorteando reglas). 20 menos ayer: −0,20 (−0,60 a +0,29). Los controles sin volumen los igualan o superan. **No pasa la vara declarada.**
- En las reglas de noche, sin repetir (5.195 operaciones), el más operado de ayer da t −4,4 y el simple centro del rango −4,3. Lo que filtra es la posición del precio.
- Precios más operados sin volver a tocar, nodos de volumen y dirección en que se corre el más operado: entre −0,1 y 0,5 en la otra mitad. Nada.

## Pista: señales de opciones, sólo con el precio bajo la mitad del rango de ayer

PRIMA_QQQ y SKEW25 no miran el precio. Compra de índices de EE. UU. a la noche y venta 16:35. Neto por noche, en rangos medios de sesión:

| | Precio bajo la mitad | Precio arriba |
|---|---:|---:|
| **PRIMA_QQQ avisa** | **+0,200** (182 noches, t 3,6) | −0,005 (161) |
| No avisa | −0,053 (449) | −0,028 (741) |
| **SKEW25 avisa** | **+0,228** (126 noches, t 3,0) | −0,025 (111) |
| No avisa | −0,023 (543) | −0,026 (855) |

(`control_noches.py`: salida 15:55 y sin stop, para que las noches con y sin aviso se midan igual. Lo que sigue usa las operaciones registradas de cada regla.)

- Hacen falta las dos cosas: comprar cualquier noche baja pierde. Desde 2020 se mantiene: +0,177 y +0,248.
- El corte es una meseta: de −0,25 a +0,1 del rango da entre +0,14 y +0,21. Sin las cinco mejores, +0,13 en cada una.
- Juntas: 304 noches, +0,161, t 3,7; desde 2020 +0,134, t 2,3; desde 2022 +0,091. 2017, 2023 y 2024 dieron negativo. Peor noche −2,26.
- **En contra:** 133 de las 304 noches también las compra una regla de miedo ya conocida (PANICO, IBS_CON_MIEDO, NOCHE_ARRIBA). En las otras 171 queda +0,115 (t 2,2), y desde 2020 sólo +0,051 (t 0,7).
  Es en buena parte la misma ventaja vista con otro indicador, no una fuente nueva. Además se encontró mirando 2.052 celdas en los mismos años.

## Pista menor: oro de madrugada después de un día quieto

ORO_MADRUGADA gana +0,126 si el rango de ayer fue menor que 0,6 del normal (185 noches, t 2,9; desde 2020 +0,177) y −0,021 si no. No es un corte suelto: mejora en todos los
umbrales. Seguir el movimiento previo tras un día quieto también da bruto positivo entre las 23:00 y las 03:00 en oro y en plata, y nada de 05:00 a 08:00. Son ventanas que se pisan y
mercados parecidos, así que no son diez confirmaciones. Falta medirlo neto y con regla propia.

## Un error propio, encontrado y corregido

`edgelab/sdk/filtros.py` comparaba con el precio de ayer aun el día del cambio de contrato, cuando ayer es otro contrato, y la media de 20 sesiones cruzaba el escalón. Ahora esa sesión queda vacía
y la media usa el salto que ya calcula el repo. Mi primer arreglo suponía que el contrato nuevo abre a las 18:00; en unos dos tercios de los casos arranca más tarde y no lo ajustaba. Lo
detectó el control de `medir.py --control`, antes de mirar resultados. La prueba nueva falla con la versión vieja. El estudio anterior se repitió entero: 8.094 celdas, el t que más cambió
se movió 0,34 y ninguna conclusión varió.

El mismo control cambia el futuro 28 veces en datos reales de NQ: los 52 rasgos no se mueven.

Frecuencia: PRIMA_QQQ o SKEW25 bajo la mitad, 304 noches en unas 1.600 sesiones con dato: cerca de 4 por mes.

Lectura en dos preguntas: (1) ¿gana neto? En DESC sí, con t 3,7 y elegido en los mismos datos. (2) ¿De dónde sale? De comprar miedo después de una caída; casi la mitad ya la capturan otras reglas.

**Sigue:** no abrir REP para esto solo. Lo razonable es probar una única regla de miedo que junte PÁNICO, prima y skew con el precio bajo la mitad, y ver si gana potencia.

Archivos: `medir.py`, `analizar.py`, `ataque.py`, `dos_pistas.py`, `control_noches.py`, `solape.py`; `celdas.csv.gz`, `horizontes.csv`, `cara_a_cara.csv`. Se miraron además 14 cortes, 14 reglas y 20 horas.
