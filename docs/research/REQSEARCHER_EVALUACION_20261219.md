# reQsearcher (21 reels): valor y aplicabilidad para EdgeLab (2026-12-19)

Estado: EVALUACIÓN — lectura del documento de Nico (`reQsearcher_Completo_Todos_los_Reels_Validado.md`) contra el repo; no mide nada.

## Veredicto
- **Método:** casi todo lo que propone ya está en EdgeLab, y con más rigor.
- **Ideas propias:** sus ideas concretas no traen datos ni resultados.
- **Valor incremental:** chico. Lo útil se reduce a tres piezas:
  - la pregunta de la contraparte forzada como campo del preregistro;
  - terminar la familia FLUJOS_FORZADOS, que ya nació de este canal el 2026-12-10;
  - volver a medir FF1 con el costo de hoy (C1 de `SSRN_COMBINACIONES_20261219.md`).

## Lo que propone y dónde ya está en EdgeLab

| Propuesta del canal | En EdgeLab | Diferencia |
|---|---|---|
| t-test, bootstrap, placebo de 3.000 muestras, fuera de muestra | Bootstrap mensual del SDK (9.999), placebos por regla, BH/Holm, partición A5 con REP y HOLDOUT sellado, MDE80 y potencia antes de abrir | EdgeLab es más estricto: una sola apertura por familia y el registro global de pruebas |
| t > 3 (Harvey-Liu-Zhu), DSR, PBO | Corte calibrado por placebos del mismo menú, `politica_motor`, contador global para la multiplicidad | Equivalente; el corte de EdgeLab sale del menú real y no es fijo |
| «Matar rápido y llevar el historial de ideas muertas» | `FACTORES.jsonl` con NO_REPETIR, `TRIAL_REGISTRY_GLOBAL.jsonl`, `inventario_aperturas` (335 campañas) | Ya existe y se usa en cada `buscar` |
| Pregunta 5: «¿cómo me pagan si no consigo el precio del backtest?» | Costos canónicos (`edgelab/costos.py`), escenario adverso, `movimiento` (costo antes de pensar la idea), llenado pasivo «atraviesa» | Ya existe |
| Apofenia: patrones visuales en series al azar | Placebos y cientos de NO_REPETIR sobre zonas, Order Blocks, POC, FVG (`LEDGER_EXPERIMENTOS`, EXP-004b, EXP-044) | Ya está demostrado con nuestros datos |
| Ficha del contrato (tick, horario, costos) | `config/costos/costos_canonicos.json`, `datasets_locales.json` | Ya existe |
| «Buscar donde alguien está obligado a operar» | Familia `FLUJOS_FORZADOS` (`flujos_forzados_20261210/ESPACIO_HIPOTESIS.md`, «origen: el ciclo de reQsearch»), FF1 medido | Se midió FF1; FF2–FF6 quedaron sin medir |

## Lo que sí suma
1. **Contraparte forzada en el preregistro.**
   - Hoy el preregistro pide justificación económica y cómo refutarla.
   - La pregunta 4, «¿por qué otro no se lo lleva?», no se exige.
   - Agregarla como línea obligatoria en la plantilla de `nueva-campana` filtra ideas antes de gastar pruebas. Es un cambio chico en el CLI.
2. **Terminar los flujos forzados pendientes,** con lo que tenemos:

   | Flujo | Situación | Qué hacer |
   |---|---|---|
   | FF1 (ETF apalancados al cierre) | Mecanismo real que se descartó por costo | Volver a medirlo con el costo de hoy (C1). Es lo más concreto que deja este canal. |
   | FF3 (roll de fondos de commodities, 5.º–9.º día hábil) | Es el ejemplo del canal | La versión limpia pide el spread entre el contrato cercano y el siguiente. En `data/m1nt8` hay un solo contrato continuo por mercado, así que hoy no se puede medir bien. La versión direccional sobre el cercano es más débil. Haría falta descargar el segundo contrato de CL, GC y NG desde NT8, con permiso. |
   | FF5 (vencimiento mensual de opciones) | Se puede medir sin datos de opciones | Rango del día antes y después del tercer viernes. Sirve para el tamaño de las cuentas prop, no como señal. |
   | FF6 (rebalanceo trimestral de índices) | 4 eventos por año | Sin potencia. No vale la pena. |
3. **Spike Card en ilíquidos.**
   - **En nuestro universo:** en cripto ya se probó el volumen extremo con cierre en el extremo (`F-CRIPTO-INTERDIA-SIN-BRUTO`, NO_REPETIR) y no hubo bruto.
   - **Lo único nuevo:** el filtro «sin noticia» y medir el camino del precio en minutos en los perpetuos menos líquidos del panel PIT. Hacen falta velas de 1 minuto de esos perpetuos, una descarga que requiere permiso.
   - **Prioridad baja:** los costos en ilíquidos suelen comerse estos efectos; el propio canal lo advierte.

## Lo que no sirve o está exagerado
- **«No hay lugar en mercados líquidos»:**
  - Nuestras estrategias confirmadas son todas en mercados líquidos: IBS en índices, CARRIL2, PRE_FOMC.
  - Funcionan porque no compiten en velocidad, sino que cobran una prima de horizonte días.
  - El documento ya lo matiza.
- **Sus PDFs (NQ_ES_STRAT, NKD):** curvas sin reglas, sin cantidad de operaciones ni costos. Son publicidad de su plataforma.
- **Las estrategias que el documento usa de ejemplo** (The Box, Climax, Asia, ORB) vienen de otros canales y no de reQsearcher. En EdgeLab, ORB de 5 minutos en NQ y ES ya está refutado (EXP-043).

## Aplicabilidad a props
- **Directa:** FF1 con el costo de hoy. Sale a las 16:00, dentro del cierre de Lucid, con unas 7 operaciones por mes por índice.
- **Indirecta:** la pregunta 4 en el preregistro, para gastar menos pruebas en ideas sin pagador forzado.
- **El resto** ya está en el repo o pide datos que no tenemos: segundo contrato para FF3 y velas de 1 minuto de cripto ilíquida para la Spike Card.
