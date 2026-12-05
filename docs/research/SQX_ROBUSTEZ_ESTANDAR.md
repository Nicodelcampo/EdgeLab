# Plantilla de robustez estándar de SQX (2026-12-01)

Estado: VIGENTE (herramienta). Pedido de Nico: «armá todo y subí todo para que también mi agente de Antigravity esté al tanto y pueda lanzar
corridas». Marco general: `SQX_HERRAMIENTAS_PARA_EDGELAB.md`.

## Veredicto: ¿vale la pena SQX?
Sí, pero con un rol preciso:
- **Para construir y diagnosticar, sí.** Bloques de indicadores ya probados, Monte Carlo, precisión tick, mercados adicionales, opciones
  de prop firm, AlgoWizard y ejemplos. Ahorra construir cada módulo en EdgeLab.
- **Para decidir, no.** Lo que el Builder elige no sobrevive fuera de muestra (S&P en F-SQX-TSMOM-SP-D1; EURUSD H1 en la búsqueda de Nico,
  §Caso 1). La decisión sigue en EdgeLab: pre-registro, placebo, partición A5, costos canónicos y contador global.

## Qué hace la plantilla (`tools/sqx_robustez.py`)
- Clona el proyecto origen a `ROBUSTEZ_<origen>`; **el origen no se toca**. Copia (nunca mueve) las estrategias del databank de entrada.
- Configura su tarea Retest:
  - **Ventana:** por defecto 2005-01-01 → 2025-07-31. El tope 2025-07-31 está forzado en código: nunca toca réplica ni holdout.
  - **Sin OOS interno.**
  - **Spread total:** 2 pips por defecto. En FX es un proxy conservador del costo canónico de 6E: spread 1,34 ticks = 0,67 pip,
    comisión ≈ 4,5 $ RT y slippage. Para otros instrumentos se pasa el valor que salga de `edgelab/costos.py`.
  - **Cross checks activos:**
    - Monte Carlo de operaciones (orden y omisión del 10 %, 200 simulaciones);
    - Monte Carlo de re-test (ruido de datos, spread, slippage);
    - precisión más alta;
    - mercados adicionales (GBPUSD, USDJPY).
  - **Todas las condiciones de aceptación apagadas:** registra, no filtra.
- **Pendientes de la v1:**
  - Optimización secuencial / SPP: no tiene bloque de settings en la tarea modelo; se agrega en la v2.
  - Walk-forward: no se usa (sus ventanas son contiguas; ver el doc marco).

## Cómo lanzarla (para Antigravity u otro agente)
```
python tools/sqx_robustez.py preparar "<proyecto SQX con databank y tarea Retest>" [desde] [hasta<=2025.7.31] [spread]
python tools/sqx_robustez.py correr   "<proyecto>"
python tools/sqx_robustez.py leer     "<proyecto>"   # → docs/research/sqx_robustez/ROBUSTEZ_<proyecto>.json
```
Reglas para lanzarla:
1. **Sólo con SQX local abierto.** No usar `execute_shell`/`run_python` de SQX. No borrar databanks de Nico.
2. **No mirar datos posteriores a 2025-07-31** para elegir nada.
3. **Su salida es diagnóstico.** No promueve estrategias. Si de una sale una idea, se reescribe como regla simple y entra a la cadena
   normal: pre-registro, contador global, placebo, A5.
4. **Registrar en la auditoría de sesión** qué proyecto se corrió y con qué parámetros.

## Caso 1: búsqueda EURUSD H1 de Nico (8 estrategias, pausada el 2026-12-01)
- **Configuración de Nico:** construcción 2005–2018, OOS 2018-04-18 → 2023-12-29, spread 0,3 pips, sin comisión.
- **Construcción:** Sharpe 0,72–1,13, PF 1,34–1,93.
- **OOS:** Sharpe −0,18–0,53, PF 0,92–1,25. Ganancia por operación (0,1 lotes, 1 $/pip) ≈ −1 a +4 $. Con ~1,7 pips de costo extra
  realista se va a ≈ 0 en casi todas.
- **La única con algo en OOS** es la 4.3.124: ≈ 3,9 $/op bruto, ≈ 2 $ neto. Es una sola entre miles de candidatas; no es evidencia.
- **Resultado de la plantilla:** ver `docs/research/sqx_robustez/ROBUSTEZ_Busqueda_EURUSD_H1_con_validacion.json` y la sección de abajo
  (se completa al terminar la corrida).

## Incidente 2026-12-01 23:4x: el reinicio por memoria borró las 8 estrategias de Nico
- **Qué pasó:** la cola de la fábrica reinició SQX con `taskkill /F` (memoria > 8 GB). El guardián sólo esperaba a proyectos *corriendo*.
  La búsqueda de Nico estaba *pausada* y su databank `Results` vivía sólo en memoria: quedó vacío, y el clon `ROBUSTEZ_…` también.
  El piloto del Builder perdió su corrida REAL (0 generadas) en el mismo reinicio.
- **Qué se conserva:** las métricas de las 8 (IS y OOS), leídas antes del reinicio (Caso 1 de arriba). Su lógica NO se guardó.
- **Corrección (causa raíz):** `tools/sqx_reiniciar.py::respaldar_databanks()`. Antes de matar SQX guarda cada databank con estrategias
  de todo proyecto que no sea de la fábrica en `user/respaldos/<fecha>/<proyecto>/<databank>`; si un respaldo falla, no reinicia.
  Probado: 4 databanks respaldados.
- **Segundo defecto de la plantilla, corregido:** la sección Rankings de la tarea Retest traía condiciones (PF > 1,3, Ret/DD > 4) que
  habrían filtrado la salida. Ahora se apagan todas.
- **Pendiente:**
  - Re-correr la plantilla cuando haya estrategias (de una nueva búsqueda o de los ejemplos de AlgoWizard).
  - Re-correr la corrida REAL del piloto.
