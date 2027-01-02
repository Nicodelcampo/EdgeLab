# Mejorar el módulo O: no se deja mejorar (2026-12-28)

Estado: EXPLORACION, sólo DESC. Nada confirmado. Plan subido antes de medir: `IDEAS.md`.

Frecuencia: 7,6 noches por mes en NQ, igual que antes; un filtro como VENDIERON la bajaría a menos de 4.
Lectura en dos preguntas: Pregunta 1, ninguna de las siete causas ni el puntaje pasa, y la mejor salida pierde en el año no usado. Pregunta 2, lo que gana O es sobre todo estar comprado en NQ de noche desde 2018: en los cuatro índices juntos la señal no se distingue de las otras noches.

**Cuánto se miró:** 9 combinaciones de condiciones, 7 causas y un puntaje (en cuatro índices, en NQ y las causas también fuera de la señal), 60 salidas, 3 horas de entrada, 288 juegos de parámetros sin elegir ninguno y 19 armados de cuenta.

## 1. La señal entera, en los cuatro índices
| Neto por noche, 18:05 a 9:30 | Con señal | Sin señal | Diferencia | t | p al azar |
|---|---:|---:|---:|---:|---:|
| Desde 2018 | +0,025 | +0,006 | +0,019 | 1,1 | 0,24 |
| Antes | −0,021 | +0,032 | −0,054 | −2,6 | 1,00 |

Sacar cualquiera de las condiciones cambia poco: ninguna trabaja sola y ninguna arregla los años anteriores.

## 2. Siete causas, sobre las noches con señal, cuatro índices
| Causa | Diferencia desde 2018 | t | p | Antes |
|---|---:|---:|---:|---:|
| VIX_BAJA | +0,045 | 1,4 | 0,009 | −0,003 |
| TODOS | +0,034 | 1,2 | 0,088 | +0,004 |
| VENDIERON | +0,018 | 0,8 | 0,135 | +0,019 |
| CIERRE_VENDEDOR | +0,000 | 0,0 | 0,453 | +0,020 |
| NO_ESTIRADO | −0,003 | −0,2 | 0,305 | −0,057 |
| DIA_CALMO | −0,009 | −0,4 | 0,743 | −0,004 |
| TENDENCIA_LARGA | −0,050 | −1,4 | 0,970 | +0,017 |
| 4 causas o más | +0,016 | 0,6 | 0,261 | −0,032 |

- Se pedía t de 2, el mismo signo antes de 2018 y p menor que 0,007. **No pasa ninguna.** VENDIERON tiene el signo esperado en las dos épocas, pero es chica.

## 3. Salidas y entrada, en NQ
- La mejor de 60 (stop 0,8, objetivo 0,5) mejora en los años que la eligieron y **pierde en los no usados** (t −2,3). No se cambia.
- Un stop de 0,6 o 0,8 no le saca nada (+0,056 y +0,058 contra +0,054). Uno de 0,25 le saca casi la mitad.
- Salir 8:25 rinde parecido (+0,049). Entrar hasta una hora después, también (+0,046).

## 4. Los parámetros de fábrica tuvieron suerte
En NQ los 72 juegos vecinos (media de 10 a 60 días, tres pendientes, cuatro formas de medir la calma) ganan todos desde 2018, pero en promedio **+0,034 y no +0,053**. En ES dan +0,020, en RTY +0,015 y en YM +0,006.
La primera reconstrucción coincidía en 92 % de las noches porque medía la calma con el horario regular y el módulo usa la sesión entera; corregido, 97 %. Las tablas son de la versión corregida y la conclusión es la misma con las dos.

## 5. En la cuenta (Lucid Flex 50K, 12 meses, un micro, mitad de la ventaja)
| | Deja (USD) | Pierde |
|---|---:|---:|
| ORB_NQ | 489 | 46 % |
| ORB_NQ + O | 792 | 34 % |
| ORB_NQ + O con stop 0,6 | 802 | 33 % |
| ORB_NQ + O con stop 0,4 | 821 | 32 % |

- Se midió aunque ninguna versión pasó, para saber cuánto cuesta ponerle stop: nada. Las diferencias entre stops son ruido; no es una mejora de la ventaja.
- Con +0,034 en vez de +0,053, la cuenta real está más cerca de la fila de ORB_NQ sola que lo que muestra la tabla.

**Qué sigue:** no gastar la lectura. Con +0,034 y unas 340 noches, la chance de verla ganar con claridad es de 60 % si se mantiene entera y de 25 % si queda la mitad, a lápiz. O queda como pista; si alguna vez se opera, con stop de 0,6 por seguridad.
