# Reversión del golpe en horas flacas, fuera de los metales de la reapertura: lectura previa

Estado: EXPLORACION, sólo días DESC. Escrito el 2026-12-25 ANTES de medir. REP y HOLDOUT sin leer.

**Mecanismo.** Con poco volumen, una orden apurada mueve el precio sin traer información; quien la absorbe cobra cuando vuelve la gente. Si es cierto: (a) devuelve más cuanto más flaca es la hora; (b) devuelve más cuanto menos volumen acompaña al golpe; (c) en hora cargada, cero.

## No se repite
Divisas principales a la reapertura; hueco del domingo en 6E, 6B y GC; índices de noche tras cierre vendedor; cripto de madrugada; 6E/6B contra la sesión asiática (03:05 a 09:30); reversiones de sesión en índices; reversión del tramo de 3 horas contra 5 días; límite al mediodía en 6E, 6B, GC, SI y HG con salida 14:00 (acá aparece otra vez sólo dentro de su clase y se cuenta). Metales a la reapertura: es la regla base; entra como referencia, no como hallazgo.

## Datos y partición
- **Elección:** futuros `data/m1nt8`, días DESC de años IMPARES. CL, NG (energía); ZN, ZB (bonos); ES, NQ, YM, RTY (índices); GC, SI, HG (metales); 6E, 6B (divisas).
- **Prueba 1:** los mismos futuros, años PARES. Una vez, tres reglas como máximo, congeladas al final de este archivo.
- **Prueba 2:** mercados OANDA nunca mirados con esto (Brent, azúcar, y si la regla es de divisas USDNOK, USDSEK, USDZAR, USDMXN, USDSGD), todos los años DESC. Bruto; el costo, con caso malo explícito.
- Se descarta la sesión con empalme de contrato.

## Regla general
Referencia: apertura del minuto R. Si hasta R+T el precio atraviesa K por arriba o por abajo (si toca los dos en el mismo minuto, nada), entrar en contra en la apertura del minuto SIGUIENTE a la vela que atravesó. Salir a hora fija. Sin stop. ATR = rango medio de las 20 sesiones previas.

| Franja | R | Golpe hasta | Salidas |
|---|---|---|---|
| REAP | 18:05 | 20:00 | 02:00; vuelta del volumen |
| ASIA_LON (entre Asia y Londres) | 23:00 | 01:30 | 03:30; vuelta del volumen |
| MEDIO | 12:00 | 13:30 | 14:00; 15:55 |
| POST (tras el cierre de cada mercado) | metales 13:35, energía 14:35, bonos 15:05, índices 16:02 | +75 min, índices +15 | 16:35; mitad de camino |
| DOMINGO | REAP sólo la noche del domingo | | 02:00 |
| FERIADO | 08:00 en feriado de EE.UU. con sesión corta | 11:00 | 12:55 |

«Vuelta del volumen»: primera media hora posterior al tope cuyo volumen mediano en las 20 sesiones previas alcanza el promedio de la sesión.
K: 0,1; 0,2; 0,3; 0,5 ATR; 1 y 2 veces el movimiento medio de esa franja en las 20 sesiones previas.
Tabla: 5 clases x franja x 6 K x 2 salidas, menos REAP en divisas; DOMINGO y FERIADO con una salida. Cerca de 270 filas.

## Prueba del mecanismo (no elige regla)
Para cada mercado y cada R de media en media hora (18:30 a 14:00), golpe de 0,2 ATR en 90 minutos y salida 3 horas después de R. Regresión de lo devuelto en bruto contra el logaritmo del volumen relativo esperado de la franja (20 sesiones previas), con error agrupado por día; y por tercios del volumen que acompañó al golpe hasta el minuto de entrada.

## Placebo
La misma regla, la misma clase, el mismo K y la misma duración con R = 09:35 (hora de más volumen). Además, el máximo de N filas con el lado sorteado por día.

## Cómo se elige (impares)
Neto > 0 con t neto > 1,5; bruto le gana al placebo; vecinos de K positivos en neto; no depende de un solo mercado. Se nominan hasta tres. **Vara para pista:** neto > 0 en elección y prueba, gana al placebo en las dos, aguanta sin los 10 mejores días y un minuto tarde.

## Costos
`edgelab/costos.py` (micro cuando está medido: MGC, SIL, MHG, MCL, MES, MNQ, MYM, M2K; si no, contrato entero: NG, ZN, ZB, 6E, 6B), con el spread reemplazado por el medido a la hora de entrar y de salir. SIL, MHG, MCL y M2K sí están medidos por hora en `spread_no_equity_20261217/RESULTADO_LOTE2.json` (corrige lo que se creía): se usan esos, y ×1,5 como caso malo. Son ticks de 2025-26: al pasado lo cargan de más.

## Nominadas (se completa antes de abrir la prueba)
Escrito tras ver sólo impares (274 filas de franjas + 96 de la regla general + la tabla del mecanismo). Las mejores filas eran metales a la reapertura, que no son hallazgo. Quedan dos:

- **N1, golpe grande en cualquier hora flaca.** Los 13 mercados. Cada media hora R de 18:30 a 14:00 cuyo volumen esperado (mediana de 20 sesiones previas, promedio de las medias horas de la ventana) es menor a 0,4 del promedio de la sesión. Si en 90 minutos el precio se aparta más de 0,5 ATR del de R, entrar en contra al minuto siguiente; una por mercado y sesión, la primera; salir en la primera media hora, después de R+90, con volumen esperado mayor o igual al promedio (tope 15:30). Impares: neto +0,046, t 2,3 (395 días). **Lo que importa acá es la misma regla SIN metales:** neto +0,034, t 1,5.
- **N2, índices entre Asia y Londres.** ES, NQ, YM, RTY; R 23:00, hasta 01:30, 0,2 ATR, salida a la vuelta del volumen. Impares: neto +0,052, t 1,7 (179 días).

Ninguna otra pasa el filtro: petróleo tras el cierre (0,5 ATR) tiene 15 casos y vive sólo de CL; euro y libra al mediodía (0,5 ATR) da t 1,4. No se nominan.
Prueba 2 para N1: Brent, azúcar, USDSEK, USDNOK, USDMXN, USDZAR, USDSGD (OANDA, sin mirar). Platino y paladio van aparte: ya se les vio la reapertura con 0,2 ATR.

## Agregado después de abrir la prueba: error en el rango medio
Los días DESC vienen en tramos separados por meses. El rango medio y el volumen esperado «de las 20 sesiones previas» cruzaban esos huecos y mezclaban épocas. Se corrigió en `base.py` y se releyeron las mismas N2 y regla base (`T10`), sin variantes nuevas. La elección no se rehízo con el rango corregido: se cortó antes de terminar.
