# Las vecinas casi no prueban nada (2026-12-30)

Estado: EXPLORADO, sólo DESC. Lo de afuera sale de lecturas ya publicadas; no se leyó nada nuevo.
Frecuencia: no aplica, es una medida del método. De las cuatro pistas: BCE 0,6 días por mes, Fed 0,7, ID08 cerca de 1, noche del Nasdaq 20.
Lectura en dos preguntas: Pregunta 1, de cuatro pistas sin leer ninguna queda lista para pedir REP. Pregunta 2, que ganen todas las vecinas sale de que comparten los mismos días, no de una ventaja.

23 reglas y 241 variantes (más las de `cabos.py`), cambiando un número por vez.

## 1. Cuánto valen las vecinas
- En las 20 reglas ya leídas, las vecinas (entre 2 y 18 por regla) equivalen a **1,1 pruebas** en la mediana. En 18 de 20 ganaban todas.
- Una regla **sin** ventaja, con ese parecido, las tiene a todas a favor en **30 %** de los casos.
- 15 de las 20 aguantaron algo afuera (más de 0,02) y 5 no. El porcentaje de vecinas ganadoras no las separa (orden 0,18; p 0,22).

## 2. Qué anticipó lo de afuera

| Medida en DESC | Orden con lo de afuera | p | Sin las rupturas ni noche arriba (16) |
|---|---|---|---|
| Cuánto gana neto la regla | **0,64** | 0,001 | 0,37 |
| Vecinas contra la regla | 0,53 | 0,011 | 0,24 |
| p de la familia | 0,52 | 0,009 | 0,24 |
| t | 0,47 | 0,019 | 0,04 |
| Vecinas que ganan | 0,18 | 0,22 | |

- Las 8 que ganaban 0,15 rangos netos o más dejaron 0,113 afuera en promedio, 7 de 8 con más de 0,02. Las 12 que ganaban menos, 0,025.
- Con cinco medidas probadas a la vez sólo el neto queda holgado. La última columna se miró después: casi todo sale de cuatro reglas, dos de ruptura y dos de noche arriba. Es una guía para elegir qué mirar primero, no una vara nueva. Tampoco es del todo parejo: las que cruzan días ganan más rangos por operación.

## 3. Las pistas sin leer

| Pista | Días | Neto | Vecinas | p de la familia | Vecinas desde 2020 | Queda |
|---|---|---|---|---|---|---|
| BCE_SIGUE | 81 | +0,239 | 10 de 10 | 0,018 | +0,324 | pasa esta vara, pero ya estaba en seguimiento: no se repitió en otras cuatro divisas |
| Fed, vender 14:45 a 15:55 | 59 | +0,139 | 6 de 6 | 0,053 | +0,170 | pasa a seguimiento: no llega al corte y se eligió mirando la compra |
| ID08 (VIX9D baja del VIX) | 113 | +0,058 | 13 de 13 | 0,137 | −0,050 | pasa a seguimiento |
| Comprar el Nasdaq todas las noches | 2.769 | −0,007 | 0 de 8 | 0,99 | +0,009 | pasa a seguimiento |

- **ID08** era una «meseta perfecta, 33 de 33»: acá 13 de 13 y con p 0,14. Por operación da +0,040 y no los +0,121 publicados; aquella corrida se hizo en Kaggle con otro motor y no rastreé la diferencia.
- **La noche del Nasdaq** da distinto de lo publicado (+0,014) por el costo, no por los precios: el bruto es el mismo, 0,019. El estudio original achicaba el costo según el precio de cada época; las fichas cobran el de hoy todos los años, y en 2006 a 2012 eso pesa 0,07 rangos. La tabla usa el contrato grande; con el chico da −0,014, y con el costo por hora del plan, −0,022. Desde 2020 gana entre 0,006 y 0,009, demasiado poco para una cuenta.

## Desvíos del plan
- La Fed y el costo de la noche se midieron en `cabos.py`: la señal que había puesto en el plan sólo admite salir antes del anuncio y daba cero operaciones.
- Antes de ver resultados se sacaron tres vecinas mal armadas: correr la entrada de una ruptura (el rango quedaba vacío), cambiar su rango y cambiar un día del calendario.

## Qué queda en el repo
`python -m edgelab vecinas ID` (o un lote con `--ficha`): arma las vecinas y dice cuánto prueban, en segundos.
