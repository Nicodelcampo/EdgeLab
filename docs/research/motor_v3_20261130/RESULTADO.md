# MOTOR_V3: con topes de concentración el motor mejora en exceso de caja (0,56 → 0,66) y diversifica el doble; elegir por timing acierta el momento (1,29) pero pierde en exposición (resultado, 2026-11-30)

> **Aviso K69 (2026-12-05): las cifras de abajo usan la fricción vieja de USDJPY, ≈ 10.000 veces menor (corregida el 1-dic en
> `ea6de4ae6`).** Corregidas (DESC+REP, exceso de caja):
> - V2 de referencia 0,334 (t 1,16);
> - V3-T 0,452 (t 1,57);
> - V3-X 0,123;
> - V3-M −0,256.
>
> V3-T sigue adoptado (+0,12 sobre V2). En la cartera del origen 2026, `H1_TSMOM24_LS__USDJPY_H1` se reemplaza por `RSI2_L__NQ`. Detalle y
> reproducción exacta en `docs/research/motor_v4_primas_20261205/RESULTADO.md`.

Estado: RESULTADO — EF2, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (3 pruebas, `MOTOR_V3`). Sólo DESC+REP: el holdout de la línea
del motor ya se usó. Herramienta: `python tools/motor_v3_20261130.py` → `RESULTADO.json`.

> **AFECTADO por K68 (2026-12-05)**: continuo de futuros NT8 sin ajustar el roll en tenencias de más de una sesión. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

> **AFECTADO por K70 (2026-12-08)**: el pozo del motor (datos_v2) incluye CME sin ajuste de roll y H1 sin costo canónico; la mitad del Sharpe de V3-T era eso. Las cifras de abajo no sostienen evidencia ni ejecución mientras la carpeta figure en `config/errores_afectados.json`. (Aviso generado por `python tools/grafo_integridad.py avisos --write`.)

| Variante (16 orígenes, 144 meses, exceso de caja) | Sharpe en exceso | Timing | Activos distintos (medio) | Riesgo del activo más pesado |
|---|---|---|---|---|
| V2, referencia (t del total, sin topes) | 0,56 (t 1,93) | 0,59 | 5,4 | 45 % |
| **V3-T** (t del total, ≤ 2 por activo, ≤ 4 por arquetipo) | **0,66 (t 2,30)** | 0,68 | **8,2** | **26 %** |
| V3-X (t del exceso, topes) | 0,51 (t 1,76) | 0,54 | 8,5 | 29 % |
| V3-M (t del timing, topes) | 0,20 (t 0,69) | **1,29 (t 4,47)** | 8,1 | 36 % |

- Con 144 meses, el efecto mínimo detectable con potencia 0,8 es 0,77: las diferencias entre variantes (0,1–0,5) no se distinguen como
  pruebas. La decisión sigue la regla pre-registrada.
- **Regla operativa:** se adopta **V3-T** (0,66 ≥ 0,56 − 0,15). Los topes no cuestan Sharpe. Llevan a 8 activos y bajan el peso del activo
  principal de 45 % a 26 %. Es más N efectivo y menos dependencia de las tasas cortas.
- **Hallazgo para la próxima iteración (no confirmado):** elegir por timing da timing fuera de muestra de 1,29 en los 16 orígenes, pero esas
  estrategias pierden en su exposición media y el total queda en 0,20.
  - Si el acierto de momento es persistente, la forma de capturarlo es operar sólo la parte de timing: la posición menos su exposición media
    causal (señal «desmediada»).
  - Es una hipótesis para MOTOR_V4, con su pre-registro.
- **V3-X** (por exceso) no mejora a V3-T: elegir por la t del total con topes sigue siendo lo mejor medido.

## Cartera vigente V3-T (origen 2026; regenerar 2027-01-01)
EMA 20/100 compra-venta y Donchian 50 compra-venta en SHY (o ZT) · TSMOM 24 H1 en USDJPY · IBS comprado en NQ · IBS comprado en ES · TOM
comprado en IEI · TOM comprado en TIP · Turnaround Tuesday en XLK · Turnaround Tuesday en SPY · TSMOM 126 compra-venta en GLD.
- Ya no está concentrada en SHY: 2 de 10 estrategias.
- Reemplaza a la cartera V2 en §3 de `metasimu_v2_holdout_20261129/RESULTADO.md` para el forward.
- La evidencia del holdout (0,84) es de la regla V2. V3-T se confirma sólo en forward.

Diagnóstico de grilla: sin grilla. Tres variantes declaradas más la referencia; topes fijos (2 por activo, 4 por arquetipo).
Episodios: 16 orígenes 2010–2025. La concentración media baja de 45 % a 26 % y la cantidad de activos sube de 5,4 a 8,2.

Aporte al referente: mejora el motor en la medida correcta (exceso de caja) y lo diversifica. Deja una hipótesis concreta, operar sólo el
timing, que puede valer más que el motor actual.
