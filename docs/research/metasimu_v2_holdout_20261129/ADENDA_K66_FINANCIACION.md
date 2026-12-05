# META_SIMULADOR_EDGELAB_V2: adenda por error de medición: apalancamiento sin costo de financiación (K66, 2026-11-29)

Estado: PRE-REGISTRO (adenda de corrección), escrita y committeada **después** de la lectura primaria y **antes** de recalcular.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Etapa EF4.** Es la misma prueba pre-registrada medida bien. No suma pruebas y no abre otra ventana: es la misma apertura de la
  familia `META_SIMULADOR_EDGELAB_V2`.

Antecedentes: la lectura primaria (`RESULTADO.json`) dio CONFIRMA con Sharpe 1,38 en 51 meses HOLDOUT. Al revisar la cartera vigente
(6 de 10 estrategias sobre SHY), se encontró el error descrito abajo.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K34: costo representativo;
- K65: IC y efecto mínimo detectable;
- regla de grilla masiva: «una corrida lanzada con código que después se corrigió no se mira: se documenta como descartada y se relanza».

Potencia previa: la misma del pre-registro: 0,22–0,55 con 51 meses, ventana fija. K27 lo levantó Nico para esta apertura.

Diagnóstico de mecanismo: sin grilla. Una sola corrección de medida, aplicada igual a todas las estrategias y a todos los meses.

## El error (K66)
- `edgelab/metasimu/motor_v2.py` lleva cada activo al 10 % de volatilidad (`lev = 0,10 / vol60`, tope 3) y calcula
  `r1 = (bruto − costo) × lev` sobre precios ajustados por dividendos: retorno **total**. No descuenta la financiación.
- Una posición apalancada en un activo de poca volatilidad gana así el rendimiento de la caja multiplicado por el apalancamiento, sin
  acertar nada.
  - SHY (bonos del Tesoro de 1 a 3 años, volatilidad ≈ 1,5 %) se opera con lev ≈ 2,5.
  - Con tasas de 4–5 %, eso son ≈ 10–12 % anuales de «retorno» por estar comprado.
  - El selector elige SHY en todos los orígenes (3 a 6 de las 10 estrategias).
- **Lo correcto** es el retorno en exceso de caja, el que da la misma posición con futuros: `r1_exceso = r1 − p_daily × rf_diaria`, con
  `p_daily` la exposición escalada (posición × lev) y `rf_diaria` la letra a 13 semanas (`IDX_IRX`) del día anterior / 100 / 252.
  - Afecta a los ETF (renta fija, oro, acciones, monedas).
  - Los futuros CME y el FX al contado ya son retornos en exceso de caja: no cambian.

## Qué se recalcula (la regla no cambia)
1. **Primario con la misma regla congelada.** Misma selección por origen (Top-10 por t de `r1`, como se pre-registró: la regla incluye su
   defecto) y retornos en exceso en los 51 meses HOLDOUT.
   - **Este número reemplaza al de `RESULTADO.json` para decidir:** CONFIRMA, NO_CONCLUYENTE o EN_CONTRA, con los mismos umbrales.
   - El valor sin corregir se conserva como descartado.
2. **Secundarios** iguales, en exceso:
   - el timing, aproximado como `r_timing − (p_daily − media de p_daily en el origen) × rf`;
   - sin reglas de Carril 2;
   - residuo contra Carril 2;
   - Stouffer, con el t de DESC+REP en exceso.
3. **Diseñar en el pasado** (`ADENDA_DISENO_EN_EL_PASADO.md`) en exceso; la prueba contada se decide con este número.
4. **Diagnóstico en DESC+REP solamente** (no confirma nada): la regla elegida por t del exceso (lo que habría que operar). Su HOLDOUT no se
   mira, porque sería elegir una regla nueva después de ver la ventana.
5. **Auditoría de alcance:** listar las otras familias medidas con ETF apalancados sin financiación (Macro RP, MVC1/MVC4, FXF3, motor M5) para
   su remedición. No se remiden acá.

## Cómo se lee
- Los umbrales son los del pre-registro y de la adenda de diseño en el pasado. Si el exceso da NO_CONCLUYENTE o EN_CONTRA, ese es el
  veredicto aunque el retorno total haya dado CONFIRMA.

## Justificación económica
El Sharpe mide la ganancia por encima de la caja. Cobrar la tasa corta apalancada no es una ventaja: cualquiera la obtiene con letras, y
financiarla cuesta lo mismo.

## Cómo podría refutarse
Si con el exceso de caja el motor queda ≤ 0 en los meses HOLDOUT, su ventaja era el carry de la caja apalancado, no timing ni selección.
