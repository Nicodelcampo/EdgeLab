# Detrás de los picos hay algo más grande: mercado trabado y muchos mercados moviéndose a la vez

Estado: EXPLORACION, sólo días DESC, 2026-12-27. Cinco vueltas, cada una escrita antes de medir (`IDEAS.md`). Miradas: 44 medidas en 25 mercados y 2 tramos, 23 formas de «trabado», 162 celdas de la primera grilla, 18 tercios de amplitud, 48 combinaciones del sistema y 30 variantes de salida, hora y exigencia.
Frecuencia: 25 operaciones por mes en 13 futuros; con dos por día como máximo, 17.
Lectura en dos preguntas: ¿gana neto? Sí: +0,039 ATR por operación (0,079 R, 3.042 ops, t 2,9); con dos por día, 0,097 R (t 3,3). ¿De dónde sale? De seguir la noche cuando el mercado venía trabado y se mueven muchos a la vez: destrabado pierde (−0,061) y moviéndose solo también (−0,023).

## 1. El mecanismo
- **No son los stops.** Los picos de atrás ordenan lo que sigue igual que los de adelante (t 3,5 y 3,8 en los 14 futuros sin oro ni plata).
- **Es el mercado trabado:** de 10 a 20 sesiones con mucho recorrido y poco avance. Ordena en las tres familias con el mismo signo: futuros −3,6, oro y plata −3,0, divisas al contado −2,7 (rango de 15 sesiones sobre el rango medio). Con 5 sesiones o con 40 y más, casi nada.
- **Duelo:** sacándole «trabado», los picos bajan a t 0,4–2,0 en metales y divisas; «trabado» sobrevive a los picos en las tres (−1,9 a −2,9).
- **Y es un motivo común:** si se mueven muchos mercados esa noche, sigue; si se mueve uno solo, no.

| Bruto en ATR hasta las 16:30 | Trabado + muchos | Trabado + solo | Con tendencia + muchos |
|---|---|---|---|
| 14 futuros | **+0,061** (t 3,4) | +0,009 | −0,017 |
| Oro y plata | **+0,096** (t 2,9) | +0,068 | +0,010 |
| 9 divisas al contado | **+0,061** (t 2,5) | +0,026 | −0,009 |

En los tres grupos, años impares y pares van a favor.

## 2. La regla, operable en prop
A la primera hora en punto de 00:00 a 08:00 (Nueva York) en que se cumplen las tres: **trabado** (cuarto más bajo de su historia; promedio de rango y eficiencia de 10, 15 y 20 sesiones), **noche movida** (mitad más alta de ese activo a esa hora) y **amplitud** (tercio más alto). Se sigue la noche, stop 0,5 ATR, plana 16:30. Quedan los 13 futuros cuyo costo no pasa de 0,05 ATR; salen bonos y Nikkei.

| | Ops por mes | Neto ATR | t | Impares | Pares | Desde 2020 |
|---|---|---|---|---|---|---|
| Todas | 25 | +0,039 | 2,9 | +0,037 | +0,041 | +0,047 |
| **Dos por día** | 17 | **+0,048** | 3,3 | +0,056 | +0,042 | +0,045 |
| 5 minutos tarde | 25 | +0,037 | 2,7 | +0,039 | +0,036 | +0,045 |
| Destrabado | 30 | −0,061 | −3,7 | −0,088 | −0,040 | −0,038 |
| En contra | 25 | −0,082 | −6,6 | −0,093 | −0,073 | −0,065 |

- **Grilla:** gana el 98 % de las 48 en total y el 100 % en años pares. 14 de 18 años a favor.
- **Azar:** mezclando el estado «trabado» entre días y repitiendo toda la elección, p 0,0025.
- **Por activo:** 12 de 13 a favor. Mejores: Dow, Nasdaq, S&P y oro. El crudo no gana y el gas queda en cero.

## 3. Umbrales por activo
Hacía falta que cada activo se midiera contra sí mismo, pero no que eligiera su número. En años pares: umbral común en ATR +0,032, percentil propio +0,039, cada activo elige el suyo +0,035 (con más operaciones, 34 por mes). Queda el percentil propio, que no agrega elecciones.

## 4. ¿Más R?
**Más operaciones y más activos, sí; mucho más R por operación, no.** Ni stop corto, ni objetivo, ni seguir los giros mejora: el stop de 0,2 deja +0,013 y seguir giros cortos +0,002. Las noches de 19 a 23 y las entradas de 09 a 13 no ganan. Lo único que sube es quedarse con las dos primeras señales del día: de 0,079 a 0,097 R.

## 5. Riesgo en cuenta (dos por día)
Aciertos 49 %; ganancia media 1,04 R y pérdida media 0,81 R; +1,6 R por mes; 64 % de meses a favor; peor día −2,3 R; peor mes −12 R; mayor caída −37 R. Sharpe 1,04. La caída es grande: sola pide riesgo chico por operación y conviene como pata de una canasta. Correlación con ORO_MADRUGADA 0,15, con el doble pico 0,12 y con CANASTA, POSCIERRE, REZAGO, YEN_CHOQUE y YEN_VOL, cerca de 0.

## En contra
- Las tres piezas salieron de mirar estos mismos días. Los años pares ya se habían visto por tercios: no son una prueba limpia.
- El azar descuenta las 48 combinaciones, no haber encontrado «trabado» y «amplitud».
- El costo se come casi la mitad del bruto (+0,071).
- **El doble pico del oro no queda explicado del todo:** con doble pico gana igual trabado (+0,188) que destrabado (+0,228). Es otra pata.

## Controles
Rehecha con otro código: 3.040 de 3.042 operaciones iguales y resultado idéntico. Si además se dejan los días con pocos datos, la señal cambia un 6 % y el bruto baja de +0,071 a +0,066.
En las tablas de la vuelta 1 el t sale del promedio de cada día; desde la vuelta 3, de la suma del día, que es lo que cobra una cuenta.

## Qué sigue
Una lectura única en REP con la regla de dos por día, sin tocar. Abrirlo lo decide Nico.

Archivos: `panel.py`, `fenomeno.py`, `trabado.py`, `regla.py`, `grilla.py`, `amplitud.py`, `sistema.py`, `elegir.py`, `mejorar.py`, `azar.py`, `prop.py`, `cierre.py`, `verificar.py`; tablas `MEDIDAS.csv`, `VENTANAS.csv`, `GRILLA.csv`, `SISTEMA.csv`, `MEJORAS.csv`.
