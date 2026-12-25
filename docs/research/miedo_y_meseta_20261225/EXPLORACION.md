# El miedo como módulo y la meseta del Nasdaq desde 2020

Estado: pista de DESC. No se leyó REP ni HOLDOUT; nada confirmado.

**Qué se miró:** 16 reglas auditadas partidas por el VIX; DEVUELVE en 40 combinaciones de umbral y corte, más 9 lecturas; 139 variantes de ruptura y de salto rechazado en cuatro índices (556 series); 5 repartos de cuentas.

## 1. Nasdaq desde 2020: es meseta
Se mide la familia entera a la vez, con el mismo peso y sin elegir variante. R por operación, costo de micro.

| Familia en NQ | Antes de 2020: bruto | neto | Desde 2020: bruto | neto | Variantes que ganan | 2020-22 / 2023-26 |
|---|---:|---:|---:|---:|---:|---:|
| Ruptura con contexto (56) | +0,030 (t 2,7) | −0,015 | +0,053 (t 3,3) | **+0,046 (t 2,9)** | 100 % | +0,034 / +0,056 |
| Ruptura sin contexto (56) | +0,015 (t 2,0) | −0,033 | +0,033 (t 3,0) | +0,026 (t 2,3) | 100 % | +0,024 / +0,028 |
| Salto rechazado (27) | +0,028 (t 1,3) | −0,020 | +0,086 (t 2,5) | +0,079 (t 2,3) | 100 % | +0,060 / +0,092 |

- **No es un pico:** ningún inicio de rango, duración, vela o stop se separa del resto. Las variantes se parecen entre sí: que ganen todas no son 56 pruebas independientes.
- **Haber elegido el año no lo explica:** repitiendo la elección del mejor arranque con los meses al azar, p = 0,014 (contexto), 0,03 (sin contexto) y 0,02 (salto). Falta descontar que NQ es el mejor de cuatro índices.
- **Por qué 2020:** el costo. Medido contra el rango del día bajó de 0,048 a 0,007, porque el Nasdaq vale mucho más y el costo en puntos es casi fijo (el contrato grande cuesta parecido en puntos). En bruto la ruptura con contexto ya ganaba antes, y el salto bruto de 2020 no se distingue del azar (p 0,28). Se usó el costo de hoy en todos los años.
- **Los otros índices:** ES tiene la misma forma, más débil (contexto +0,013, t 0,9; salto +0,058, t 1,4). YM y RTY, casi cero.
- **Flojo:** elegir la mejor variante en una mitad y leerla en la otra da +0,035 y +0,028 (t 1,7 y 0,9), menos que lo elegido: se planea con el promedio de la familia (0,046), no con la mejor (0,070). Los 10 mejores días hacen el 58 % de la ganancia; en el salto, el 96 %. 2026 va en contra en las rupturas.

## 2. El miedo (VIX del último cierre arriba de 22)

| Regla | Con miedo | Sin miedo | t de la diferencia |
|---|---:|---:|---:|
| REVERSION_DE_DIA | +0,31 (t 3,3) | +0,05 | 2,1 |
| DEVUELVE | +0,16 (t 2,8) | +0,01 (t 0,3) | 2,1 |
| PRIMA_QQQ | +0,21 (t 2,2) | +0,05 | 1,4 |
| PRE_FOMC (18 días) | +0,25 (t 1,8) | −0,02 | 1,8 |
| PANICO | +0,16 | +0,28 | −1,0 |
| ORB_NQ y RUPTURA_PREVIA | +0,07 | +0,08 y +0,06 | −0,3 y 0,1 |

- **No es una llave general:** sirve en las reversiones de día. PANICO ya trae el miedo adentro y a las rupturas les da igual. En las demás la diferencia no llega a t 1.
- **En DEVUELVE es meseta:** las 40 combinaciones de umbral (0,08 a 0,22) y corte (sin corte a 30) ganan, y cuanto más alto el VIX, más paga. Con 22 gana antes y después de junio de 2019 (+0,12 y +0,23), en los cuatro índices, entrando cinco minutos tarde, y le gana a las mismas rachas de miedo puestas en otras fechas (p 0,01).
- **Las compras hacen casi todo:** +0,23 (t 3,2) contra +0,05 (t 0,5) de las ventas. Se vio después de medir: es pista, la regla no se cambió.
- **En cuentas no suma plata** (dos Lucid Flex 50K, 12 meses, mitad de la ventaja, tres sorteos; media y veces que pierde):

| Reparto | Media USD | Pierde |
|---|---:|---:|
| Como estaba, sin filtro | 1.989 a 2.178 | 31 a 33 % |
| Reversiones sólo con miedo | 1.808 a 2.043 | 32 a 34 % |
| Sólo con miedo y doble tamaño | 1.066 a 1.262 | 48 a 52 % |

El filtro saca operaciones que ganaban poco pero no restaban. Duplicar choca con la pérdida máxima de 2.000 USD, porque con VIX alto cada operación ya mueve más plata.

## Lo que queda armado
- Señal `MIEDO` (`desde`, `hasta`) y campo `filtro` en cualquier ficha: `python -m edgelab armar x --senal DEVUELVE --ventana 09:31-15:55 --filtro no MIEDO !MIEDO --correr`. Cualquier señal conocida antes de entrar sirve de filtro.
- Estrategia `DEVUELVE_CON_MIEDO`: 4 operaciones por mes entre cuatro índices, +0,140, sana. En `docs/estrategias/`.

## Sigue
Papel con las cuentas como estaban, anotando el VIX de cada reversión. Usar el módulo solo donde haya pocos lugares para operar. No duplicar tamaño.

Reproducir: `nq.py <nq.pkl>`, `meseta.py <nq.pkl>`, `miedo.py`, `modulo.py`, con `PYTHONPATH=.`. La cuenta de los repartos usa módulos locales y no se sube.
