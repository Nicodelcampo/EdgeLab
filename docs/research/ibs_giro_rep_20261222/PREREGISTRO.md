# Pre-registro: ibs_giro_rep_20261222 (`S2I_CAIDA_PREVIA_REP`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-22
Etapa del embudo: EF3 (`DESC` y **una sola lectura de `REP`** de A5, autorizada por Nico el 2026-12-21; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `buscar "IBS sesion CME entrada en giro"`. Parientes: F-IBS-SESION-CME, F-S2I-IBS-PREFOMC-CME-ST15-K73, F-ENTRADA-FINA-RESCATA-STOP-IBS, F-IBS-REENTRADA-CIEGA-EXPLICA-RESCATE, F-S2I-NEON-IBS-DISPARADORES-PROP.
Cambio respecto a falla previa: no viene de una falla. La señal base ya se leyó en REP y salió a favor; lo nuevo es la forma de entrar.
Potencia previa: con el Sharpe de DESC (1,01) y 42 meses de REP, 0,73 a p <= 0,10; con la mitad del efecto, 0,37.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** tras un cierre muy débil quien compra cobra por dar liquidez. Esperar una caída más y un giro deja pasar las ventas forzadas de la noche y entra casi siempre en horario de Nueva York, con spread menor.
- **Cómo podría refutarse:** neto <= 0 o p > 0,10 en REP; o una caída máxima que no sea menor que la de reentrar a ciegas.

## Reglas congeladas (`FICHAS.json`, motor `edgelab/sdk/fichas.py`)

- **Señal `IBS10`:** (cierre − mínimo) / (máximo − mínimo) de la rueda anterior menor que 0,10, por índice.
- **Primaria, la única que decide, `GIRO`:** entre 18:30 y 16:35 NY, comprar MES, MNQ, MYM o M2K cuando el mínimo de los últimos 10 minutos queda al menos 0,5 ATR por debajo del máximo de los últimos 60, y el cierre de 1 minuto supera el máximo de las 5 velas anteriores (disparador `giro`; entra en la vela siguiente). Stop de 1 ATR, hasta 3 disparos por sesión, salida 16:35.
- **Secundarias, descriptivas:** `REENTRADA_CIEGA` (misma ventana, stop y disparos, sin esperar el giro) y `FIJA_ST15` (una entrada 18:30, stop 1,5 ATR).

## Decisión declarada antes de leer

- `REPLICA`: neto > 0 y p mensual <= 0,10 en REP. `SIN_POTENCIA`: neto > 0 y p > 0,10. `NO_REPLICA`: neto <= 0.
- **La mejora de riesgo se sostiene** sólo si la caída máxima diaria de `GIRO` en REP es menor que la de `REENTRADA_CIEGA` y la de `FIJA_ST15`. Es descriptiva: no tiene prueba propia.
- Si replica sin rechazo de LORD++, queda PISTA_VIVA y sigue en papel; no pasa a cartera. La lectura no se repite ni se ajusta la regla después.

## Lo que hay que saber para auditarla

- **No es evidencia independiente:** la misma señal ya se leyó en REP. Que gane dinero dice poco; lo informativo es si el giro mantiene el retorno con menos riesgo. Por eso usa la misma familia de LORD++, no una nueva.
- **Selección:** los 0,5 ATR vienen de `sniper_reversion_20261221`; la memoria de 60 minutos, el inicio 18:30 y el stop de 1 ATR se eligieron en DESC entre 704 variantes de Antigravity.
- **En DESC el giro no gana más que reentrar a ciegas** (+0,008 R por mes, t 0,17). La diferencia está en la caída máxima (2,5 contra 8,6 R).
- **Sola no alcanza para Lucid:** `ibs_giro_cuenta_20261222`, 7 % de chance de cobrar en un año con 800 USD por R en 50K.
- **Los cuatro índices se mueven juntos:** la prueba es mensual, no por operación.

K68: excluye — la sesión con empalme y la siguiente quedan afuera.
Diagnóstico de mecanismo: no aplica — tres reglas fijas, sin grilla en esta campaña.
Pregunta 1: neto mensual de la primaria en REP contra cero, con BH (q = 0,10) en DESC sobre las 3 y LORD++ en REP.
Pregunta 2: exceso sobre las sesiones sin señal, con placebo de calendario en `canasta_REP`.
Encaje: cuenta=intradia_prop; ops_mes=4.1; ops_rep=170; potencia_rep=0.73; bruto_sd=0.2
Frecuencia: ~4 operaciones por mes entre los 4 índices, en ~1,8 días; ~170 operaciones en REP.
