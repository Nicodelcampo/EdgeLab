# Qué sugieren las estrategias probables y las pistas vivas sobre qué más probar

Estado: PROPUESTA — 2026-12-17. Lectura de `docs/cartera/EDGES_PROBABLES.md` (11 PROBABLE, 5 POSIBLE, 3 PISTA) y de los factores `PISTA_VIVA` de `FACTORES.jsonl`. No gasta pruebas; cada punto que se haga lleva su pre-registro.

## Lo que muestra el repaso

1. **Lo que funciona casi no sirve para props intradía.** Las 11 PROBABLE son swing con noche (IBS, Carril 2, temporada, primas, motor, macro) o cripto. Para props quedan sólo POSIBLE: SOM_FRANKLIN, NQ_TR, RQ5, C2VZ_GLOBEX, más la pista nueva de yen y Nikkei.
2. **Las intradía que sobreviven tienen la señal fuera de la sesión.** C2VZ usa el VIX del cierre, Japón la noche asiática, PRE_FOMC el calendario y SOM el día del mes. Las reglas que leen el propio precio intradía (rupturas, reversiones, rangos) cayeron todas hoy: ID04, ID05, ID32 e ID58. También cayeron las de antes: ORB, Madonna, EOD, deriva europea. No es absoluto: NQ_TR lee el propio precio. Pero es lo bastante marcado para medirlo.
3. **El costo es lo que mata, no la falta de señal.** C2VZ pierde ¾ del bruto por fricción. Japón, la deriva europea y el placebo de muchas reglas muestran mecanismo presente con bruto 0,05–0,13 R. Hoy todo el modelo de costos supone entrar y salir como tomador.
4. **Varias pistas mueren por potencia, no por signo:** S3 cripto, USDJPY, OPEX, Japón (desde 2015) y la réplica de IBS en índices (N 43–69). La enmienda pendiente F-MUESTRA-REPLICA-MAS-MESES (réplica con más meses) atacaría esto en todo el embudo.
5. **El generador que mejor anduvo no es un modelo de lenguaje.** MOTOR_MINI_BUILDER eligió mejor que 39 corridas nulas en REP de NQ/ES/YM (p 0,029). Las ideas de Gemini van 0 de 9 corridas; la única pista de hoy salió de ID51/52.

## Qué probar, en orden

| # | Qué | Por qué | Costo |
|---|---|---|---|
| 1 | **Probar en una cuenta prop simulada lo que ya existe para props** (SOM_FRANKLIN + NQ_TR + RQ5 + C2VZ en canasta) con `python -m edgelab cuenta` sobre sus series DESC, planes LucidFlex y Tradeify | Puede que la canasta actual ya pase evaluaciones mejor que una idea nueva. Nadie lo midió junto | Sin pruebas; series existentes |
| 2 | **Partir los edges confirmados en noche y día** (IBS_US2, Carril 2, temporada): ¿cuánto del retorno cae entre 09:30 y 15:55 del día siguiente? | Si una parte relevante vive dentro de la sesión, hay una versión plana para props de algo ya confirmado. Es lo que se hizo con C2VZ → C2VZ_GLOBEX | 1 pre-registro, 1 prueba por edge; sólo DESC para medir la parte |
| 3 | **Medir la idea del punto 2 del repaso** en todo el registro: clasificar cada campaña intradía por origen de la señal (precio propio, otro mercado, calendario, dato externo) y comparar la tasa de nominación | Si se confirma, entra al contexto de los proponentes como regla: no proponer patrones del propio precio intradía | Sin pruebas; lee FACTORES y RESULTADOS |
| 4 | **Canasta de señales externas para la sesión regular:** C2VZ + yen + Nikkei−ES + PRE_FOMC, correlación en DESC y una canasta congelada | Sueltas no tienen potencia; juntas suben frecuencia y t, y son el tipo de señal que sobrevive | Después de confirmar Japón con 2007–2014 |
| 5 | **Costo con entrada pasiva:** con el registro de ticks de NT8, qué fracción de órdenes límite al precio de apertura de 09:35 se llena y qué selección adversa tiene | Si la entrada pasiva baja el costo a la mitad, C2VZ, Japón y la deriva europea cambian de veredicto. Es una calibración K28, no una regla | Sin pruebas de edge; medir sobre ticks guardados |
| 6 | **MOTOR_MINI_BUILDER con restricción prop** (plano 16:40, micros) en GC y 6E | Es su siguiente paso declarado y es el único generador con evidencia contra nulos | 1 pre-registro de motor; corridas nulas en Kaggle |
| 7 | **Falsos de F12/F24/P12** (réplica con más meses) en Kaggle | Reduce las muertes por potencia en todo el embudo | Sin pruebas de edge; Kaggle |

## Decisiones que están esperando a Nico (no son análisis)

- IBS en 11 ETFs sectoriales: REP positiva, pide abrir su HOLDOUT A5.
- RQ5 con 26 filtros congelados (DESC −0,06 → 0,28 y REP 0,09 → 0,59): forward o HOLDOUT.
- FAM_EVENTOS_FOMC_DRIFT (ES+ZB+GLD): HOLDOUT sin abrir; antes revisar su runner por K71.
- Flujo taker cripto (XS_TAKER_FLOW_7D_DB): peso 0 hasta decidir; revisar qué lista Lighter.

## Para los proponentes (Gemini u otro modelo)

Agregar al contexto: (a) el resultado del punto 3; (b) «el reverso de una regla ya medida en DESC está contaminado en DESC»; (c) la frecuencia se declara contada con la herramienta del proponente o queda como sin verificar. El triage debería detectar (b) y el TSMOM en mercados que no son acciones.
