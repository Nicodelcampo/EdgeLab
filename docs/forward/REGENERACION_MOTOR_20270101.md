# Regeneración del motor V3-C el 1 de enero de 2027 (2026-12-11)

Estado: VIGENTE — procedimiento operativo (item 6 del handoff, `docs/research/HANDOFF_PLAN_NICO_20261211.md`). Es el paso «regenera cada
año» del selector ya pre-registrado (`docs/research/motor_v3c_20261208/PREREGISTRO.md`): no es una prueba nueva.

## Qué hace
Elige las 10 piezas del motor para 2027 con el mismo código que la cartera 2026 (pozo sin CME ni H1, t del retorno total sobre
DESC+REP, K = 10, ≤ 2 por activo, ≤ 4 por arquetipo), con datos hasta 2026-09-30. En la práctica las filas DESC+REP llegan hasta
2026-08: septiembre de 2026 es mes HOLDOUT de A5. El TERMINAL no entra: el caché termina antes de 2026-10-01 y la herramienta lo verifica.

## Pasos
Camino normal desde el 2026-12-11: Claude lo corre en Kaggle con `python tools/kaggle_forward_desarrollo.py motor2027` sobre el
dataset `edgelab-desarrollo-forward` y commitea la salida (`docs/forward/KAGGLE_FORWARD.md`). Respaldo en la PC de Nico, el 1 de enero
de 2027 o el primer día que se pueda después:
1. `git pull` de la rama de trabajo.
2. `python tools/motor_v3c_regenerar_20270101.py`
   - se niega antes del 2027-01-01, si `CARTERA_2027.json` ya existe, si el pre-registro del motor no está contado (K51) o si el caché
     tiene alguna fecha ≥ 2026-10-01;
   - escribe `docs/research/motor_v3c_20261208/CARTERA_2027.json` con la cartera, qué cambió contra 2026, el sha256 del caché y el commit.
3. `python tools/forward_mensual.py foto --mes 202701`: la foto de enero toma la cartera 2027 (sin el paso 2 falla con «falta … correr
   antes la regeneración anual del motor»).
4. Commit de `CARTERA_2027.json` y de la foto de enero.
5. Desde ahí `python tools/forward_eproceso.py correr <AAAAMMDD>` mide 2026 con la cartera 2026 y 2027 con la 2027 (si falta la de 2027,
   la pata del motor queda en ERROR_DATOS con FALTA_CARTERA_2027 y las demás siguen).

## Qué no se hace
- No se corre antes del 1 de enero aunque el resultado ya esté determinado por los datos.
- No se cambia K, los topes ni el pozo: eso sería otra prueba y necesita un pre-registro nuevo.

## Corrección K68/K70 del 2026-12-11 (antes de regenerar)
`XASSET_EQ_GOLD_ROT_63d` (asset_key MULTI_ASSET) opera ES y GC con el cierre del M1 de NT8 sin ajustar el roll: es una serie CME sin
ajuste que la regla V3-C ya declara fuera del pozo, pero `excluidas_v3c` filtra por asset_key y no la veía. La regeneración 2027 la saca
(`motor_v3c_regenerar_20270101.excluidas_2027`). No cambia la cartera 2026: no estaba elegida, y el pozo reconstruido en Kaggle lo verifica
(`cartera_2026_igual_con_exclusion_2027`). No toca el resultado ni el holdout A6 ya leídos de `motor_v3c_20261208`.

