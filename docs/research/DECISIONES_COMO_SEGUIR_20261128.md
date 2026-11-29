# Cómo seguir: decisiones a partir de lo medido entre el 27 y el 28-nov (2026-11-28)

Estado: VIGENTE — síntesis para decidir.
- Cada fila dice qué quedó establecido, cuánto confiar, qué hacer y **qué resultado haría cambiar el rumbo**.
- Fuentes: el meta-simulador (M0–M5), la Espiral (fases 1–3), las auditorías cruzadas (`auditoria_claude_20261128/`) y la revisión propia
  (`REVISION_PROPIA_20261128.md`).
- Las decisiones de dinero real son de Nico.

## 1. La pregunta del meta-simulador: ¿el motor es la ventaja?
| Módulo | Qué quedó establecido | Confianza | Decisión |
|---|---|---|---|
| M0 Pre-registro y arquitectura | Bien hecho; 15 pruebas contadas antes de correr | Alta | Mantener el formato modular con push por módulo |
| M1 Universo y generador | 27 series y 1.370 estrategias, causal, A5 enmascarado. El prior favorece el lado comprado (es exposición) | Alta en lo técnico | Usar el **generador fechado** (`fechas_publicacion.py`) y un prior simétrico en dirección por defecto |
| M2 Ejes de N y protocolos | Más activos → mejor fuera de muestra; P2/P5 superan a P1. **Medido contra un nulo de signo: mezcla exposición** | Media | Repetir sus tablas con timing (M6) antes de usar K* = 10–25 |
| M3 Predictores y decaimiento | La t y la tasa de aprobación multi-activo predicen; la linealidad de la curva y la alta frecuencia predicen peor. Regenerar cada < 24 meses no ayudó | Media (7 orígenes, sin error estándar) | Usar los predictores como filtro ex ante; **no regenerar más seguido que cada 24 meses** hasta tener mejor evidencia |
| M4 Calibración actual | Haircuts de confianza por frente | Baja (heredan la mezcla de M2) | No usarlos para tamaño hasta M6 |
| **M5 Timing contra exposición** | Ventaja del motor ≈ **0,3 de timing + 0,4 de exposición**. Ninguna se distingue de cero con 9 series y 126 meses. Más K no sube el timing | Media (el intervalo incluye 0 y 0,8) | **El motor todavía no es una ventaja demostrada.** Hace falta N independiente |

**Qué hacer para responder la pregunta, en orden:**
1. **M5 con `--completo`** en la máquina de Antigravity: FX H1, 16 ETFs y las 12 multi-activo, con el nulo multi-activo que ya está en
   `nulo_timing.py`. Pasar de 9 a 30 series triplica la información.
   - **Cambia el rumbo si** el timing de la Top-10 da t ≥ 1,645: el motor tiene ventaja y vale la pena escalar K y activos.
   - **Si queda < 1** con el universo completo, la ventaja del motor es sobre todo exposición, y el esfuerzo va a fuentes de timing
     específicas (Carril 2, cripto OFI), no al motor genérico.
2. **M6:** rehacer M2 y M3 con timing como medida principal (curvas de K, activos, ventana, cadencia de regeneración), con error estándar
   por origen y una regla pre-registrada para elegir K*.
3. **M7:** sumar series independientes de otras clases de activos (tasas, FX, materias primas, cripto). La información crece con series
   independientes, no con estrategias sobre las mismas series.
4. **No sumar alta frecuencia por cantidad:** el timing del H1 existe, pero la fricción lo supera. Antes de sumar estrategias H1, bajar el
   costo por operación (micros, órdenes límite, menos rotación).

## 2. Frentes de estrategia
| Frente | Estado | Decisión | Qué la cambiaría |
|---|---|---|---|
| **Carril 2** | Confirmado en HOLDOUT A5 (63 m, t 2,42); se transfiere afuera antes de 2009; Sharpe esperado en vivo 0,4–0,6 | **Única pata confirmada.** Forward y cuentas swing según la cartera operativa | Que el forward caiga por debajo de su banda de vigilancia (e-proceso) |
| Cripto OFI | Confirmado con 50 meses (Stouffer z 2,05–2,26), con la salvedad de la venta en corto en spot antes de 2019 | Piloto chico | Pata compradora sola en spot 2018–2020: si da ≤ 0, la confirmación pierde la mitad de su peso |
| CM4 (cripto) | DESC+REP t 2,85 y pre-muestra spot t 2,44; holdout sellado | Candidata a abrir holdout con plan de potencia | Su holdout de 18 meses (una sola apertura) |
| Macro RP / MVC1 / MVC4 | Primas no-equity; no es timing, pero diversifican (corr ≈ 0,04 con Carril 2) | Pata de diversificación a Sharpe esperado bajo (≈ 0,3) | — |
| Pre-FOMC | Limpio: t 1,45; desde 2015 t 0,68; potencia del holdout 0,12 | **Pausa.** No abrir holdout; seguir en forward por calendario | Más eventos (≈ 8 por año): reevaluar en 2028 |
| T+R intradía NQ | No se transfiere a Europa; el mecanismo de ETF apalancados no se cumple; sigue el forward desde 2026-11-14 | Forward con tamaño chico (la confianza previa bajó) | El forward (13–15 meses) |
| Bonos GD30/AL30 | NO_CONCLUYENTE con costo de rueda (DESC t 2,01; REP 11 meses) | **Grabar todos los días** (`tools/bonos_masella_grabar.py`) y conseguir el intradía histórico (BYMADATA Prefer o la API de Primary) | Con 3 meses grabados: rotación con banda muerta y costo real |
| Carril 2 EMD y volatilidad local | Leyeron holdout sin apertura; sin esos meses, NO_CONCLUYENTE | Nada más por ahora | — |

## 3. Pendientes de proceso (bloquean usar números)
1. **Calibrar los simuladores de cuenta de la cartera operativa (K28):** hoy la CI está en rojo por eso, y sus números por cuenta no son
   evidencia.
2. **M5 completo y M6** (sección 1).
3. **Reglas nuevas del 27–28 nov** (K58–K65): toda conclusión publica su IC y su efecto mínimo detectable, y usa costos representativos.

Aporte al referente: convierte dos días de mediciones y auditorías en un orden de trabajo con criterios de salida. Lo que más acerca a
una ventaja hoy es Carril 2 en forward y conseguir N independiente para decidir si el motor tiene ventaja de timing.

## Actualización 2026-11-29: resultado de la V2 y del M5 completo (corrida en la nube)
- **Se cumplió el criterio del paso 1** (timing de la Top-10 con t ≥ 1,645):
  - V2 con 56 series: timing 0,58 (t 1,87) en 7 orígenes, y 0,59–0,66 (t 2,0–2,3) en 16 orígenes, con BH;
  - M5 completo: 0,49 (t 1,59, por poco).
- **El motor tiene una ventaja de timing plausible**, de Sharpe ≈ 0,3–0,6 según la medida.
- **Decisiones que cambian:**
  1. **Configuración del motor:** generador fechado, selección simple (Top-10 por t o corte cronológico), **K = 5–15** (no más) y regenerar
     cada 12 meses. **Abandonar P5_v2 «completo»:** saca estrategias buenas.
  2. **«Más estrategias» no:** más de 25 empeora. Las no validadas promediadas no aportan timing. La N que suma es la de series y
     activos independientes, no la de estrategias.
  3. **Neteo:** no hace falta.
  4. **Próximo paso:** pre-registrar la confirmación del motor configurado en el HOLDOUT A5 de su familia (63 meses), con plan de potencia
     antes de abrir, y lanzar su forward en papel.
  5. **Cripto:** CM4 queda como la candidata más sólida (resiste sólo compradora y post-margen); OFI pasa a NO_CONCLUYENTE en lo operable.
  6. **ASX con volatilidad local:** cerrado sin efecto.
- Detalle: `metasimu_v2_20261128/RESULTADO.md`.
