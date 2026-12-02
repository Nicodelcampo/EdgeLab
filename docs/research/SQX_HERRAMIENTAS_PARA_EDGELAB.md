# Herramientas de StrategyQuant: qué conviene usar en EdgeLab y cómo (2026-12-01)

Estado: PROPUESTA — evaluación de Claude a pedido de Nico («determiná si son de utilidad; nos ofrecen soluciones estandarizadas y probadas
para no armar cada módulo»).
- **Todo es configurable por la conexión MCP:** `set_task_config` edita cualquier sección de una tarea (Data, Trading options, Building
  blocks, Money management, ATM, Cross checks, Ranking); además `list_crosschecks`, `list_building_blocks`, `apply_build_template`,
  `run_project`, `query_databank` y `get_strategy_stats`.
- **Lo único bloqueado** (regla de la sesión) es ejecutar código arbitrario dentro de SQX (`execute_shell`/`run_python`) sin OK.

## Principio
SQX trae herramientas probadas de **construcción y robustez**. EdgeLab trae lo que SQX no tiene: **disciplina de inferencia**.
- pre-registro y contador global de pruebas;
- partición A5 intercalada con holdout sellado;
- placebo multisemilla;
- costos canónicos por futuro;
- potencia antes de leer.

La regla: **usar SQX para construir y para diagnosticar; dejar a EdgeLab decidir.** Un filtro de robustez de SQX aplicado DESPUÉS de elegir
entre miles no corrige la selección: ya lo mostró F-SQX-TSMOM-SP-D1, donde el nulo superó al real.

## Herramienta por herramienta
| Herramienta (pestaña) | Utilidad para EdgeLab | Cómo usarla | Cuidado |
|---|---|---|---|
| **Builder (genético)** | Volumen y creatividad de ideas | Sólo con nulo emparejado (BUILDER-PILOTO) y en una ventana que la confirmación no usa (≤ 2011). Lo que sobrevive se reescribe como regla simple y entra a la cadena. | Sin nulo, selecciona ruido. |
| **Building blocks / Signals** | Biblioteca enorme de indicadores ya implementados y probados | Las plantillas de la fábrica pueden usar estos bloques (RSI, ADX, Bollinger, VWAP, Ichimoku…) en vez de reimplementarlos en Python | Paridad: lo que SQX calcula y lo que se opera en NT8 tiene que coincidir (contrato de paridad). |
| **Cross check: Monte Carlo de operaciones** (orden y omisión) | Distribución de la caída máxima y del tiempo bajo el agua de una regla YA confirmada | Tamaño en prop firms: P(tocar el DLL o el trailing DD) con 1–N micros | No es evidencia de ventaja: re-muestrea las mismas operaciones. |
| **Cross check: Monte Carlo de retest** (spread, slippage, datos con ruido, parámetros) | Sensibilidad a costos y a ruido del precio | Estrés de costos ×2 (ya lo pedimos en cada resultado) y ruido de datos | Usar los costos canónicos como base, no el spread 0,3 de la configuración de ejemplo. |
| **Higher backtest precision** (tick simulation) | Análogo a la calibración K30 (M1 contra ticks) | Para reglas con stops cortos: si cambia mucho con más precisión, el M1 no alcanza | Los ticks de SQX son sintéticos salvo que se importen reales. |
| **Backtests on additional markets** | Transferencia (palanca de confianza sin forward) | Una regla congelada en otros mercados de la misma clase o de otra | Los mercados tienen que estar fuera de la selección y en EST+07 (hay símbolos en UTC). |
| **Sequential Optimization / System Parameter Permutation** | Meseta de parámetros (K55/K56: ¿la variante es aislada o está en una meseta?) | Diagnóstico de vecindad de una regla congelada | Mirar el número efectivo de variantes, no «N/N positivas». |
| **Walk-Forward Optimization / Matrix** | Estabilidad de la re-optimización en el tiempo | Sólo diagnóstico | Sus ventanas OOS son contiguas y pueden caer en meses HOLDOUT de A5. Usarlo sólo con datos ≤ 2025-07 y sabiendo que mezcla bloques. |
| **What If** (filtrar por día u hora) | Diagnóstico de concentración | Episodios: ¿la ganancia está en pocos días u horas? | Si se usa para elegir filtros, es selección: cada filtro es una prueba. |
| **Trading options** (fin de día, viernes, rango horario, máx. operaciones por día) | Reglas de prop firm (plano 16:45 NY, sin fin de semana) | Plantillas «prop» estándar | Horas en el reloj del símbolo (EST+07 = NY + 7). |
| **Money management** (riesgo fijo %, ATR) | Sizing para cuentas | Después de confirmar | El tamaño no crea ventaja. |
| **ATM** (salidas múltiples) | Salidas escalonadas | Regla nueva, con pre-registro | Experimental en SQX. |
| **Portfolio Master / Composer** | Canasta: correlación y pesos | Complemento de ADENDA_V3 (V3, pesos) | La selección de la canasta ya está pre-registrada en EdgeLab. |
| **Ranking / filtros** | Filtros de calidad | En la fábrica: sin filtros de P&L (registramos todo) | Filtrar por PF o Ret/DD en el Builder es seleccionar en la muestra. |

## Lo que NO reemplaza SQX (y por qué EdgeLab sigue siendo necesario)
- **Partición A5 intercalada:** SQX sólo conoce IS/OOS contiguos. Toda lectura de REP y HOLDOUT sigue en EdgeLab.
- **Placebo multisemilla y nulo emparejado del proceso:** SQX no lo tiene.
- **Contador global de pruebas y corrección por multiplicidad (BH, LORD++).**
- **Costos canónicos por futuro** (spread medido + comisión de las prop firms + slippage) y la fricción en la unidad correcta (6J/USDJPY).
- **Calibración contra ticks reales del release.**

## Próximos pasos propuestos
1. **BUILDER-PILOTO** (corriendo): si el real le gana a su nulo, el Builder entra como generador de ideas en la fábrica.
2. **Plantilla de robustez estándar:** un proyecto Retester con Monte Carlo de operaciones, Monte Carlo de retest (costos ×2),
   precisión alta y mercados adicionales.
   - Se aplica a cada candidata confirmada. Su salida (P(DLL), caída en el percentil 95, sensibilidad de costos) va a la decisión de
     tamaño en prop firms.
3. **Biblioteca de bloques:** las próximas plantillas de la fábrica usan los Signals de SQX en vez de indicadores propios.
   - Antes de operar, cada bloque usado pasa paridad contra NT8.
