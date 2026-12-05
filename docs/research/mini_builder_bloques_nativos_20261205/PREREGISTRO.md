# MINI_BUILDER_BLOQUES_NATIVOS: ¿cada gatillo diario nativo del catálogo v2 le gana a su placebo? (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Es una **calibración del constructor**, no un descubrimiento. Se usan sólo los meses **DESC** de A5 de ES, NQ, YM,
RTY y EMD (M1NT8 a 1 h, 2008-01 → 2025-07). REP, HOLDOUT A5 y TERMINAL no se leen.
- Familia nueva `MINI_BUILDER_BLOQUES_NATIVOS` (padre `MOTOR_MINI_BUILDER`).
- **Pruebas:** 3, una por gatillo, con Fisher entre los 5 índices y BH q 0,10.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-12-05): «continuá con el paso que corresponda de los 5». Es el paso 2 de
  `docs/research/auditoria_descartes_20261205/AUDITORIA.md` §3, la paridad de cada bloque contra su placebo.
- Módulo: `tools/mini_builder_paridad_placebo_20261205.py`, commiteado antes de correr.
- Bloques medidos: catálogo `config/mini_builder/catalogo_bloques_v2.json`, commit `Mini-Builder catálogo v2`.
- Costos estimados permitidos: EMD (K33; el costo canónico de EMD es estimado y lo declara `edgelab/costos.py`).

Cambio respecto a falla previa: MOTOR_MINI_BUILDER_MEJORAS (F-MOTOR-MINI-BUILDER-MEJORAS-DESC) mostró que el motor congelado elegía por
debajo de sus nulos en DESC. Una de las causas declaradas es que sus bloques de IBS y de fin de mes se calculaban en cada barra de 1 h, no
sobre la sesión: TOM disparaba en todas las barras de los últimos días. El catálogo v2 los reemplaza por bloques que leen el OHLC de la
sesión CME y disparan una vez, en la última barra de la sesión. Antes de volver a usar el motor, cada bloque tiene que reproducir el efecto
conocido de su mecanismo contra un placebo. Si no lo reproduce, el bloque o la cadena están mal, y el motor no vuelve a correr.

Antecedentes:
- F-CARRIL2-TRANSFIERE-Y-SUPERA-PLACEBO (PISTA_VIVA): IBS, cambio de mes y reversión de varios días le ganan al placebo en futuros de EE. UU.
  2006–2026, con un tamaño que decae después de su difusión.
- F-REVERSION-CORTA-APAGADA-2018 (PISTA_VIVA): la reversión corta en índices se apaga desde 2018 sin un filtro de crash.
- F-CONNORS-INDICES-SQX; METASIMU_FUTUROS: IBS es la mejor regla D1 en NQ y ES (Sharpe 0,90 y 0,77).
- F-MOTOR-MINI-BUILDER-MEJORAS-DESC (NO_REPETIR).
- `tools/antecedentes.py "IBS fin de mes reversión diaria índices mini builder"`.
- No encontré un placebo de sesiones al azar en la barra de cierre. Los que hay (`campaign_ticks_multi` A1.6, `u1_cruzado.placebo`)
  sortean momentos dentro de una misma sesión.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — K1–K68:
- K28: ejecución con la lógica del simulador calibrado. `resultado_por_entrada` la reproduce exactamente (test de equivalencia).
- K34: fricción canónica.
- K39 / K55: R definido antes de correr, como stop de 2 ATR(20) de 1 h.
- K68: no se usan retornos de varios días sobre el continuo sin ajustar. Cada operación dura como mucho una sesión, y las que cruzan un hueco
  entre bloques A5 (como un roll en medio de un hueco) no cuentan.
- **Sesgo declarado:** los meses DESC se solapan con los datos donde Carril 2 se desarrolló, así que un resultado positivo no es evidencia
  nueva de un edge. Sólo dice que el bloque mide bien un efecto ya conocido.

Potencia previa: `python tools/potencia_previa.py --conteo` da `{"GAT_IBS_DIARIO_LONG": 2485, "GAT_REV_DIA_DIARIO_LONG": 960,
"GAT_TOM_DIARIO_LONG": 615}` → las 3 pruebas en la familia BH, ninguna SIN_POTENCIA_PREVIA. Los conteos salen de ES DESC (IBS 497, racha
192, TOM 123; sin retornos) multiplicados por 5 índices. Con el efecto de Carril 2 en su HOLDOUT (≈ +0,05–0,10 R/op contra el placebo) y
una sd ≈ 1 R/op, la potencia con N ≈ 2.500 (IBS) es > 0,9. Con N ≈ 600 (TOM) es ≈ 0,5–0,8. La potencia de TOM es la más baja, por eso un
nulo de TOM no cierra el bloque.

Diagnóstico de mecanismo: sin grilla. Hay 1 juego de parámetros por gatillo, fijado antes de correr:
- IBS de la sesión < 0,20.
- Dos sesiones negativas con z del retorno ≤ −1.
- Fin de mes con `dias_antes_cierre_mes` = 2, que dispara en la primera sesión a la que le quedan ≤ 3 días hábiles.

Por gatillo e índice se reportan las operaciones, las operaciones por mes, el R/op real y el del placebo, el exceso, p, los años positivos y el
R por año (los episodios). La verificación target-free en ES DESC dio:
- ≈ 95 % de los disparos en la barra de las 16 h. El resto cae en sesiones cortas o en cortes entre meses A5; los de los cortes cruzan un
  hueco y quedan fuera.
- TOM: un disparo por mes.

## Prueba
- **Ejecución fija:** largo a la apertura de la barra siguiente, stop de 2 ATR, salida por tiempo a las 23 barras (una sesión).
  R = (puntos − fricción) / (2 ATR).
- **Placebo:** la misma cantidad de entradas en la última barra de sesiones al azar, sin reemplazo, entre las simulables. Para TOM se
  sortea una sesión al azar en cada mes con disparo.
- **Estadístico:** el p de cada índice es el rango del R/op real entre 999 placebos (semilla 20261205). Fisher combina los 5 índices y
  BH q 0,10 corrige las 3 pruebas.
- **Veredicto por gatillo:**
  - SUPERA_PLACEBO: pasa BH y tiene exceso > 0 en ≥ 4 de 5 índices.
  - NO_CONCLUYENTE: exceso medio > 0 sin llegar a SUPERA_PLACEBO.
  - NO_SUPERA_PLACEBO: el resto.

Qué se hace con el veredicto:
- Un bloque SUPERA_PLACEBO queda habilitado para el motor.
- Un bloque NO_SUPERA_PLACEBO lleva a buscar la causa raíz: puede ser el bloque, la ejecución o el mecanismo apagado
  (F-REVERSION-CORTA-APAGADA-2018). Se mira el R por año antes de concluir.

## Justificación económica
- **IBS:** un cierre de sesión cerca del mínimo marca presión de liquidez de vendedores que se revierte en la sesión siguiente.
- **Racha negativa:** las sesiones negativas con caída extrema hacen lo mismo con vendedores forzados.
- **Fin de mes:** los flujos de rebalanceo y de aportes empujan los últimos días hábiles.

Los tres están documentados y medidos en Carril 2. Por eso, si el bloque está bien construido, tiene que reproducirlos.

## Cómo podría refutarse
- La calibración falla si un gatillo no le gana a su placebo (NO_SUPERA_PLACEBO), o si le gana sólo en un índice.
- Si el exceso aparece sólo antes de 2018, el bloque está bien pero el mecanismo está apagado. Lo dice el R por año. En ese caso el motor
  no gana nada con el bloque.
- Si el R/op del placebo ya es grande y el real no lo supera, lo que había era la deriva de la hora de cierre y no la condición.
