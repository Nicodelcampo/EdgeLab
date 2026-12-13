# Pre-registro: lectura única `HOLDOUT A5` bajo protocolo A6-2 para `IBS (YM, RTY, EMD)` y `DONCH-GC`

Estado: PRE-REGISTRO
Fecha: 2026-12-12
Etapa del embudo: EF4 (confirmación en `HOLDOUT A5`, primera lectura informativa bajo A6-2; `TERMINAL >= 2026-10-01` sellado).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — revisado; reglas heredadas de `IDEAS_BARATAS_T1` y `ATH_PLANTILLAS` congeladas en `DESC+REP` sin modificar parámetros ni reabrir `ES`/`NQ`.
Antecedentes: `tools/antecedentes.py`: `IDEAS_BARATAS_T1` (`LOTE6_DESC.md` + `LOTE7_REP.md`, IBS positivo en DESC y REP para `YM`, `RTY`, `EMD`) y `ATH_PLANTILLAS` (`RESULTADO_LOTE2.md`, `DONCH-GC` nominado en DESC `+0,096 R` y replica en REP `+0,146 R` venciendo a placebos de momento y dirección).
Potencia previa: `CONFIANZA_SIN_MAS_DATOS.md` (`holdout_ventanas.plan_potencia` con mitad del efecto de desarrollo): `DONCH-GC` potencia `0,17` (`n~160` en 57m), `IBS` potencia `0,17–0,22` por mercado (`~40–100` ops en 48–63m); se declara explícitamente lectura informativa A6-2 (`informativa=True`, K27 levantado por autorización de Nico).
Cambio respecto a falla previa: `IBS` se evalúa únicamente sobre futuros de índices bursátiles de EE.UU. cuyos holdouts siguen sellados (`YM`, `RTY`, `EMD`, excluyendo `ES`/`NQ` ya usados y excluyendo divisas/bonos donde Carril 2 no transfiere) junto con `DONCH-GC` en oro (`GC`), no como patrón de picos defendidos ni fuera de índices/oro.

## Justificación económica y cómo podría refutarse

- **Justificación económica:**
  - `IBS (YM, RTY, EMD)`: captura la reversión de corto plazo por presión liquidadora al cierre RTH (`15:55 NY`) cuando la sesión cierra en el decil inferior de su rango diario (`IBS < 0,10`), saliendo cuando el precio recupera el punto medio del rango (`IBS > 0,50`).
  - `DONCH-GC`: captura expansiones direccionales sostenidas en el futuro del oro (`GC`) tras ruptura de un canal amplio (`175` horas `H1`) con trailing ajustado una vez alcanzado `+0,5%`.
- **Cómo podría refutarse:**
  - Si en `HOLDOUT A5` el `R neto` medio (o `R/mes` / `Sharpe anual` mensual) de la canasta o regla cae `<= 0` con `IC90` por debajo de `0,30`, si los costos `adverso` anulan la ventaja, o si `DONCH-GC` no supera a sus placebos de momento y dirección (`p > 0,10`).

## Reglas congeladas y protocolo de lectura en dos preguntas

1. **`IBS` (`IDEAS_BARATAS_T1`, A6-2):** mercados `YM`, `RTY`, `EMD` (excluye `ES` y `NQ`, ya gastados en `CARRIL2`). Comprar cierre `15:55 NY` si `IBS_rth < 0,10`; salir al primer cierre `15:55 NY` con `IBS_rth > 0,50` o tope `10` sesiones dentro del mismo bloque contiguo (`<= 5` días, sin saltos de empalme). Unidad `R = ATR20` previo; costos `base` y `adverso` canónicos.
2. **`DONCH-GC` (`ATH_PLANTILLAS`, A6-2):** `GC`, `tools/ath_lote2.py::regla_donch` (`canal=175`, `fsl=0,005`), bloque `HOLDOUT` de A5 (`2008-01 .. 2026-09`).

Diagnóstico de mecanismo: no aplica exploración de grilla — se evalúan 4 celdas únicas congeladas de `DESC+REP` (`n_efectivo = 1` por celda); se reportan operaciones, meses y peores/mejores episodios vía `diagnostico_grilla`.
Pregunta 1: serie mensual neta (`R/mes` y `Sharpe anual` mensual con `IC90`) en los meses `HOLDOUT` nunca usados para elegir, pagando multiplicidad `Benjamini-Hochberg (q = 0,10)` sobre las `4` pruebas (`IBS__YM`, `IBS__RTY`, `IBS__EMD`, `DONCH-GC`) + lectura conjunta de la canasta `IBS (YM+RTY+EMD)`.
Pregunta 2: exceso frente a placebo de momento y placebo de dirección (`B = 300`, mismo lado/geometría) para `DONCH-GC`, y contraste contra placebo de momento (`IBS >= 0,10` del mismo año/bloque) para `IBS`.
Frecuencia: reglas de `1,4` a `2,8` ops/mes (`~5–6` ops/mes combinadas); no operan más porque filtran días extremos (`IBS < 0,10` o ruptura de `175` horas); se compara en `R/mes`, `Sharpe mensual` y consistencia contra `DESC` y `REP` y contra la variante más frecuente en índices.
