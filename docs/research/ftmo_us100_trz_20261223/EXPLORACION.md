# T+R+Z sobre el US100 con reglas de FTMO, y Europa con señal de EE. UU.

Estado: EXPLORACION (DESC 2018-2026, 60 meses; REP de T, R y Z ya visto antes; nada confirmado). Unas 25 variantes de regla, 6 canastas por 3 planes por 7 riesgos, y 60 celdas de Europa.

## 1. T, R y Z sobre el precio propio del US100

Dukascopy, barras bid (como MT5), con el spread real del minuto. Mismo código que en NQ.

| Módulo | Coincide con NQ | Sharpe NQ | Sharpe US100, spread real | Con 1,75 pb |
|---|---:|---:|---:|---:|
| T | 0,82 | 1,90 | 2,18 | 1,99 |
| R | 0,94 | 2,00 | 1,93 | 1,89 |
| Z | 0,94 | 1,09 | 1,32 | 1,28 |
| Los tres | – | 2,40 | 2,58 | – |

- El cambio de proveedor de precio no rompe la ventaja. Era la duda principal, porque T depende de velas de un minuto.
- 2018 y 2019 son negativos para T; Z también pierde en esos años.

## 2. Stop y robot

- De fábrica, R y Z **no tienen stop**: hubo operaciones con más de 3 % en contra. Un stop de 0,5 ATR de 20 sesiones casi no cuesta (R 1,81 a 1,76; Z 1,07 a 0,87 en R).
- `EdgeLabTRZ_US100.mq5` (nuevo) usa el motor MT5 que ya existía: T con el stop de fábrica (1,25 veces el rango), R y Z con 0,5 ATR, riesgo por operación en % del saldo y corte diario. No arranca en cuenta real salvo que se cambie `InpSoloDemo`.
- Paridad del gemelo en C# contra Python en US100: misma entrada en 0,99 de T y 1,00 de R y Z; resultado con correlación 1,00. El gemelo ya era idéntico al de MT5 (2026-11-23); el robot nuevo **no se corrió todavía en el probador de MT5**.
- El stop de T que traían los robots (1,0) rinde algo menos: Sharpe de la canasta 1,90 contra 2,13; igual ganancia por mes.
- El editor de MT5 5.0.0.6318 falla con cualquier archivo en esta PC (error 124); el 5.0.0.5430 compila bien.

## 3. Cuenta FTMO de 100K, dos fases, riesgo fijo por operación (T 1,25; R y Z 0,5 ATR)

Costo de 1,75 pb; mitad de la ventaja medida:

| Riesgo por operación | Cobra en 12 meses, plan 5 % (10+5) | Meses al cobro | Plan 3 % (10+6) | Un paso | Sin ventaja, plan 5 % |
|---:|---:|---:|---:|---:|---:|
| 0,50 % | 0,29 | 13,6 | 0,25 | 0,45 | 0,05 |
| 0,75 % | 0,55 | 9,9 | 0,52 | 0,66 | 0,21 |
| **1,00 %** | **0,72** | **7,6** | **0,69** | **0,76** | 0,36 |
| 1,25 % | 0,81 | 6,2 | 0,78 | 0,81 | 0,49 |

- **Corrige la nota `ftmo_dos_fases_y_noche_dia_20261223`:** con stop y riesgo fijo, el 3 % diario deja de ser un problema hasta 1,25 %. A 1,5 % el peor mínimo del día supera ese límite.
- 1 % es el punto prudente: el peor mínimo de un día fue 3,1 % sumando las tres. En el plan de 3 % hace falta el corte propio de 2,5 % que trae el robot (la tabla no lo aplica).
- Más riesgo sube también la chance de cobrar sin ventaja: es azar, no mérito de la regla. A 1 % ese piso es 0,36.
- Un paso cobra antes, pero no devuelve la cuota; su precio de 100K sigue sin verificar.
- Con 1 pb más de costo, el Sharpe baja de 2,23 a 1,95.

## 4. Europa con señal de EE. UU.: cerrada

| Misma señal y mismas fechas | EE. UU. | Europa | Ventaja propia de Europa |
|---|---:|---:|---:|
| 02:00, 2 sesiones (0,3/0,3; 66 casos) | +0,36 | +0,32 | +0,05 (t 0,6) |
| 02:00 a 16:00 del mismo día (68) | +0,21 | +0,21 | +0,04 (t 0,8) |
| 18:05, 3 sesiones (45) | +0,57 | +0,29 | −0,06 (t −0,6) |
| 02:00, 2 sesiones (0,2/0,2; 119) | +0,22 | +0,18 | −0,01 (t −0,1) |

- Europa sube porque acompaña a EE. UU. (correlación 0,68 a 0,81): no agrega nada propio y mezclarla no mejora el Sharpe.
- **Corrige la nota anterior**, donde figuraba como pista: el control era Europa sin la señal, no EE. UU. las mismas fechas.
- Queda algo útil: la señal también rinde comprada a las 02:00 y vendida a las 16:00 del mismo día (+0,21 ATR, Sharpe 0,68, medio caso por mes). Sin noche ni swap, pero con pocas operaciones.

## Sigue

1. Correr `EdgeLabTRZ_US100` en demo o prueba gratis de FTMO, en US100 M1, y comparar cada operación con Python.
2. No comprar evaluación hasta tener esa comparación.
