# MOTOR_V3: exceso de caja nativo, topes de concentración y criterio de selección (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF2 (exploratorio en DESC+REP; el HOLDOUT A5 de la línea del motor ya se usó el 29-nov). Familia nueva `MOTOR_V3`
(padre `META_SIMULADOR_EDGELAB_V2`). **Pruebas:** 3.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): «dale con todos los pasos» (paso 4 de `revision_motor_20261130/REVISION.md`).

Cambio respecto a falla previa: corrige M1–M3 de la revisión.
- M1: mide en exceso de caja dentro de la medida, no después.
- M2: compara el criterio de selección (total, exceso, timing).
- M3: limita la concentración (en V2, 70 % del riesgo estaba en un activo).

Antecedentes:
- `metasimu_v2_holdout_20261129/RESULTADO.md`: V2 en exceso, DESC+REP 0,56; holdout 0,84.
- `revision_motor_20261130/REVISION.md` §1.
- Elegir por t del exceso, sin topes, dio 0,33 en DESC+REP (diagnóstico del 29-nov).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K66: exceso de caja;
- K60: sólo DESC+REP;
- K55: diagnóstico de mecanismo.

Potencia previa: 16 orígenes, 144 meses de DESC+REP. El efecto mínimo detectable con potencia 0,8 es 0,77 de Sharpe. Las diferencias entre
variantes (≈ 0,1–0,3) no se distinguen con este N. Por eso la elección operativa es una regla fija, no el máximo.

Diagnóstico de mecanismo: tres variantes declaradas, sin grilla. Se publican todas, con el número de activos distintos y la concentración de
riesgo (participación del activo más pesado) por origen.

## Qué se corre (generador fechado simétrico, K = 10, pesos iguales, regenerar cada 12 meses, orígenes 2010…2025)
| Variante | Criterio de selección (sobre DESC+REP anteriores al origen) | Topes |
|---|---|---|
| V3-T (prueba 1) | t del retorno total (el de V2) | ≤ 2 estrategias por activo, ≤ 4 por arquetipo |
| V3-X (prueba 2) | t del retorno en exceso de caja | Ídem |
| V3-M (prueba 3) | t del timing (`r_timing`) | Ídem |
| Referencia | V2 (t del total, sin topes) | — (ya medida) |

- **Medida:** exceso de caja, `r1 − p_daily × tasa a 13 semanas` en ETF y canastas de ETF; futuros y FX sin cambio
  (`metasimu_v2_holdout.rf_diaria`, `cobra_rf`).
- Se publica el Sharpe total en exceso, el timing, la cantidad de activos distintos y la participación del activo más pesado en el riesgo.

## Cómo se lee (decidido antes)
- **Regla operativa** (no es el máximo):
  - el forward del motor adopta **V3-T** (mismo criterio que V2, con topes) si su Sharpe en exceso es al menos el de V2 menos 0,15;
  - si no, sigue V2.
  - Las variantes X y M quedan descriptivas: sólo reemplazarían al criterio si superan a V3-T por más de 0,3 (≈ 1 error estándar), y aun así
    pasarían al forward en paralelo, no en reemplazo.
- Ningún número de esta corrida es confirmación: el holdout de la línea ya se usó.

## Justificación económica
La ventaja del motor es el proceso de elegir dónde rinden hoy reglas conocidas. Con topes, ese proceso reparte el riesgo entre más activos:
más N efectivo y menos dependencia de un solo régimen (tasas cortas).

## Cómo podría refutarse
Si los topes bajan el Sharpe en exceso más de 0,15, la concentración era la ventaja y no conviene diversificar a la fuerza. Si ninguna
variante supera 0 en exceso, el motor en DESC+REP sin el carry no tiene ventaja propia.
