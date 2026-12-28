# Optimizar las intradía: ideas y método, escritos antes de medir (2026-12-28)

Pedido de Nico: seguir mejorando el resto de las intradía, cambiando reglas o parámetros, a fondo; y en R y Z, probar stop, otras entradas o más entradas.

**Sólo DESC.** REP y HOLDOUT de estas reglas ya se gastaron: acá no se leen. Lo que salga es una pista.

## Lo que ya se sabía
- Mover una perilla casi nunca mejoró a T ni a Som (`F-AJUSTE-FINO-NO-PAGA`). Escalar el tope de 100 puntos de T la empeora. Sostener, cortar a la hora y achicar la pérdida, de a uno, no suman (`mejorar_todas_20261227`). Llevar R y Z a otros índices no se sostuvo fuera de DESC.
- Lo que falta: probar stop, objetivo y reloj **juntos**, cambiar la entrada, reentrar, mover los parámetros de todas las reglas, y sobre todo saber si *elegir* paga en años que no eligieron.

## Tres familias
- **A. Salida** encima de cada regla: stop (el propio, 0,15, 0,25, 0,40, 0,60 rangos) × objetivo (ninguno, 0,25, 0,50, 0,75, 1,00) × reloj (el propio, 60, 120, 240 minutos, sostener hasta 15:55 aunque la regla quiera salir; esto último sólo con stop puesto).
- **B. Entrada:** 5, 15 o 30 minutos más tarde; sólo si el precio confirma (0,03, 0,06, 0,10 o 0,15 rangos a favor en la hora siguiente); y **más entradas**: volver a entrar cuando la regla cerró perdiendo antes de las 14:30 y el precio vuelve a pasar la entrada (0, 0,05 o 0,10 más allá), con stop 0,25, hasta 15:55.
- **C. Parámetros de la señal**, de a uno y con vecinos a los dos lados. La lista está en `parametros.py`.

## Cómo se decide (fijo antes de ver)
1. Resultado neto por operación en rangos medios de 20 días; estadístico t de la suma por día.
2. Se elige con **dejar un año afuera** desde 2018: para cada año, la variante con mejor promedio de t entre ella y sus vecinas de grilla usando los otros años; si no le gana a la original por 0,5 de t, queda la original. El resultado del año afuera es el que cuenta.
3. Se informa la mejora en los años usados y en el año afuera. La diferencia entre las dos es el sobreajuste.
4. Control adicional: la variante elegida con todos los años desde 2018, medida **antes de 2018**, contra la original.
5. Una regla queda «mejorada» si la mejora del año afuera es positiva con t ≥ 2, gana en más de la mitad de los años y antes de 2018 no empeora. Con unas 20 reglas y 3 familias son 60 juicios: por azar se espera uno o dos con t ≥ 2, así que también se mira el conjunto y se aplica Benjamini-Hochberg al 10 %.
6. Aparte, para R y Z: aunque el stop no mejore la media, se informa cuánto cuesta y cuánto achica el peor día, porque en una cuenta prop eso puede valer.
