# Lectura de los PR 241 y 242 desde la nube

Estado: LECTURA_HECHA
Fecha: 2026-12-26

Se leyeron los textos y las tablas. No se repitió ninguna corrida ni se fusionó nada.

## Sirve

- **Spread real de noche** (263 millones de ticks): 6J 1,07 ticks a la hora del fix de Tokio y 1,06 a la salida, unos 11 USD ida y vuelta (0,012 ATR contra 0,029 que usábamos).
- **Rupturas del Nasdaq, a mercado.** Las que una orden límite no llena son las que más corren. Coincide con `F-EJECUCION-LIMITE-PEGADA-NO`.
- **RUPTURA_PREVIA no pasa a otros mercados**: 12 de 13 quedan en cero o menos; RTY, +0,34 R por mes sin significancia (t 0,9).
- **Los datos de 6J de un minuto ya están en Kaggle**, y el kernel que arma el flujo por minuto terminó bien (estado `complete`). Falta publicar el dataset privado.

## Para corregir

1. **Oro de la reapertura (PR 241).** Compara medio spread real (1,72 ticks) contra el spread entero de antes (6,92). Ida y vuelta son 3,29 ticks contra 6,92: la mitad, no la cuarta parte. El PR 242 ya usa 3,29.
   Con eso el neto de 0,30 ATR queda cerca de +0,050 ATR, con t cerca de 0,9: no alcanza.
2. **Plata a 0,30 ATR.** Neto +0,127 (t 2,3) en 70 operaciones, pero −0,029 en años pares y +0,231 en impares. No está para usar.
3. **RUPTURA_PREVIA a las 09:35.** Desde 2020 gana menos por operación que la original (+0,256 contra +0,386 R). Lo que mejora es 2011–2019, que pasa de perder a cero porque el piso de fricción agranda el stop. Sale de 41 variantes
   y REP y HOLDOUT ya están gastados para esta regla: no se puede confirmar y no se cambia.
4. **Pistas de flujo de las 08:30.** 22 a 24 operaciones y 23 hipótesis: la mejor (p 0,005) no pasa al contar todas.
5. **P1 midió el rango sólo con tramos seguidos de DESC.** El guion del PR 242 usa el historial completo como pasado: vale ese.
6. **Operación de −7.680 USD en NT8 (PR 242).** 384 puntos en una operación: el stop no protegió. Esa versión no va a ninguna cuenta hasta corregirlo.

## Agregado: 6J y NKD
El M1 de 6J y NKD cambia de contrato a la 01:00 de Nueva York sin dejar pausa, y el detector no lo veía. Está corregido en `edgelab/sdk/datos.py`. Lo de 6J y NKD que cruce esa hora en las PR 241 y 242 hay que repetirlo con esa versión. Además, en todos los futuros, el 10 y 11 de septiembre y del 19 al 23 de octubre de 2020 tienen el reloj corrido: conviene reexportarlos desde NT8. Detalle: `docs/incidents/EMPALME_6J_NKD_SIN_PAUSA_2026-12-26.md`.
