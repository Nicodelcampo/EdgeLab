# Filtros para «trabado con amplitud»: 38 factores del repo

Estado: EXPLORACION, sólo DESC. REP y HOLDOUT sin leer. Nada confirmado.
Frecuencia: la regla sin filtro hace 17 operaciones por mes con dos por día; con 3 o 4 condiciones, unas 7.
Lectura en dos preguntas: ¿gana neto? La regla sin filtros, sí (+0,048 ATR, t 3,3); con filtros gana más por operación en futuros, pero lo mismo por mes. ¿De dónde sale? De estar trabado y de que se muevan muchos mercados; lo que agregan los filtros no se repite en las divisas al contado.

**En una línea:** en futuros las cuatro condiciones suben la ganancia por operación y bajan la caída, pero en nueve divisas que no las eligieron dan al revés. **La regla queda como estaba**; las condiciones se anotan como dato secundario.

## 1. Los 38 factores
Salen de revisar los 797 registrados. El signo se escribió antes de medir (`IDEAS.md`).

| | Muestra amplia (6.129 ops) | Base (3.042 ops) |
|---|---|---|
| Pasan / esperable por azar | 8 / 1,8 (p 0,003) | 8 / 1,9 (p 0,005) |
| Mejor t contra el azar de mirar todos | 2,95 (p 0,07) | 3,22 (p 0,05) |
| Van para el lado escrito | 59 % | 51 % |
| Elegidos en una mitad de los años, medidos en la otra: mitad buena / mala | +0,029 / +0,001 (p 0,04) | +0,049 / +0,030 (p 0,23) |

Pasan en la amplia: el VIX no subió ayer (t 2,95), se mueve más que los demás (2,7), más allá del medio y fuera del rango de ayer (2,5 y 2,4), noche eficiente (2,3), especuladores sin cargar para ese lado (2,3), cerca del extremo de 15 sesiones (1,9) y 3 horas a favor (1,9).
**No sirven acá:** nivel del VIX, VIX9D sobre VIX, sesgo, gamma, índice débil, volumen de la noche, volatilidad propia, ayer de ida y vuelta, día con dato de EE. UU., rumbo de la familia, zona operada. Tabla completa en `FACTORES.csv`.

## 2. Juntos: cuatro condiciones
Sale del rango, empuje propio, sin miedo nuevo y lugar para entrar.

| Condiciones | Futuros, amplia: neto | Futuros, base: neto | **Divisas al contado, amplia: bruto** |
|---|---:|---:|---:|
| 0 a 2 | −0,005 | −0,001 | **+0,028** |
| 3 o 4 | +0,045 (t 2,5) | +0,090 (t 3,2) | **−0,014 (t −0,4)** |
| Pendiente por condición | t 3,1 | t 2,9 | **t −0,6** |

- La prueba que decidía era la de divisas, y **no pasó**. Tenía 1.261 operaciones: la diferencia dio −0,04 y en futuros es +0,05, así que no es sólo falta de datos.
- En futuros vale para índices y metales; en energía da al revés.
- La fila de futuros está mirada con los mismos datos que eligieron las condiciones: es optimista.

En la cuenta, dos por día (sobre las 2.002 operaciones con historia suficiente para calcular las condiciones):

| Filtro | Ops por mes | R por operación | R por mes | Peor mes | Caída |
|---|---:|---:|---:|---:|---:|
| ninguno | 16,3 | 0,068 | 1,12 | −10,9 | −27,8 |
| el VIX no subió ayer | 8,7 | 0,129 | 1,13 | −8,3 | −19,9 |
| 3 o 4 condiciones | 6,8 | 0,154 | 1,05 | −5,9 | −10,6 |

Si fuera real, valdría por la caída y no por ganar más. Por eso conviene mirarlo una vez como dato secundario, sin que decida.

## 3. Diseño
Ninguno supera a la base (+0,039 por operación, 25 por mes):
- **Salir antes:** 10:00 +0,019; 11:00 +0,035; 12:00 +0,028; 13:30 +0,030; 15:00 +0,037.
- **Volver a entrar después del stop:** la segunda entrada pierde siempre (−0,014 a −0,033).
- **Esperar un retroceso:** 0,1 ATR da +0,065 por operación, pero deja 6 de 25 al mes: gana menos en total.
- **Cortar a las 08:25, 09:35 o 10:30 si va perdiendo:** +0,027, +0,034 y +0,038.

## 4. La base, otra vez en divisas al contado
Con los cortes exactos de la regla y una entrada por día: 981 operaciones, bruto +0,051 (t 2,2; impares +0,057, pares +0,044); destrabado, +0,007. **La regla se sostiene donde el filtro no.** Es apoyo, no confirmación: comparten días con 6E, 6B y 6J, y la idea ya se había mirado ahí.

## Controles
- 20 factores de precio, 6 entradas por mercado: ensuciando todo lo posterior a la entrada cambian 0 de 1.560 valores; tocando el día anterior cambian 18 a 20 de 120. Los de panel ya se habían verificado en `picos_mecanismo_20261227`.
- VIX y opciones: cierre de la víspera. COT: desde el lunes siguiente al informe. La prueba de divisas sobre la base (268 operaciones) quedó chica por la historia que piden las condiciones: no se usa.
- **Variantes miradas:** unas 130 (38 factores en dos muestras, condiciones, 19 diseños y siete cuentas).

## Qué sigue
Una lectura única en REP de la regla **sin filtros**, dos por día, con las cuatro condiciones anotadas de antemano como dato secundario. La decide Nico.
