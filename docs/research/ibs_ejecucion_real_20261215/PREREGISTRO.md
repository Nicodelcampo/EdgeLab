# Pre-registro: ibs_ejecucion_real_20261215 (`IBS_EJECUCION_REAL_20261215`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-15
Etapa del embudo: EF3 (robustez de ejecución y de exposición sobre DESC+REP ya leídos; no nomina ni promueve; HOLDOUT A5 y `TERMINAL >= 2026-10-01` no se leen).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5, §3 costos, §4 y #11 lectura en dos preguntas).
Antecedentes: `F-IBS-U20-SECTORES-11ETF-REP` y su HOLDOUT (`holdout_a6_ibs_sectores_11etf_20261214`); `carril2_etf_20261209/RESULTADO.md` (NO_CONFIRMA: las reglas de Carril 2 en ETF de sectores y países no le ganan al control desde 2009), que el pre-registro del 2026-12-14 no citó.
Cambio respecto a falla previa: no se busca otra regla ni otro subconjunto de mercados. Se mide si la regla ya congelada (IBS <= 0,20, salida al primer IBS > 0,50, tope 5 sesiones, sin stop) sobrevive a lo que hizo caer a CARRIL2_ETF (control de exposición desde 2009) y a una ejecución posible.
Potencia previa: ~190 meses DESC+REP; con Sharpe 0,81 (entrada a la apertura siguiente, ya visto) t ~3 en todo el período y ~2,7 desde 2009.

## Pruebas
1. `ETF11_APERTURA_EXCESO_2009`: los 11 ETF, señal al cierre de d, compra en la apertura de d+1 y venta en la apertura siguiente a la señal de salida; K66 + 2 pb. Estadístico: canasta mensual (media de los 11) del R en EXCESO del control, desde 2009. Control: media de todas las ventanas del mismo ETF, mismo año y misma duración, con la misma ejecución y costo, haya o no señal (exposición). Bootstrap por bloques de 3 meses.
2. `FUT4_SENAL_1550`: ES, NQ, YM y RTY M1 NT8: IBS de 09:30 a 15:50 NY y operación al cierre de las 16:00, misma regla, neto de fricción canónica. Se compara con la versión ideal (señal con la sesión completa a las 16:00 y operación en ese mismo precio). Estadístico: canasta mensual neta.

No hay datos intradía de los ETF en el repo; la prueba 2 mide en futuros cuánto se pierde por anticipar la señal 10 minutos.

## Decisión
- La regla en ETF queda OPERABLE_EN_PAPEL si la prueba 1 da p < 0,05 (BH q 0,10 sobre 2) y la prueba 2 conserva al menos el 70 % del R por operación ideal.
- Si la prueba 1 no le gana al control, la ganancia es exposición: IBS en ETF pasa a factor de tamaño 0 aunque su HOLDOUT haya sido positivo.

Se publican además antes de 2009, por bloque, y al cierre, como descripción.

Justificación económica: provisión de liquidez a quien vende al cierre; si es real, debe quedar ganancia por encima de estar comprado el mismo tiempo y no puede depender de conocer el cierre exacto.
Cómo podría refutarse: exceso <= 0 desde 2009, o pérdida de más del 30 % por anticipar la señal.
Población: sesiones con IBS <= 0,20 no solapadas por activo. Alternativas no elegidas: IBS < 0,10 (ya medido en futuros), estado continuo, reversión corta tras IBS alto.

K68: excluye — en futuros se descarta toda ventana con empalme (`CC.saltos_por_empalme`); los ETF no tienen roll.
Diagnóstico de mecanismo: no aplica — regla congelada, sin grilla.
Pregunta 1: R neto mensual de las dos pruebas contra cero.
Pregunta 2: prueba 1 contra el control de exposición; prueba 2 contra su versión ideal.
Frecuencia: ~30 ops/mes en ETF y ~8 en futuros; se reporta.
