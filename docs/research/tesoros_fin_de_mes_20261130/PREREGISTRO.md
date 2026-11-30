# TESOROS_FIN_DE_MES: la regla FXF3 congelada en la pre-muestra no usada 2002-07 → 2004-12 (pre-registro, 2026-11-30)

Estado: PRE-REGISTRO — EF3 (réplica en datos que nadie usó para elegir). Familia nueva `TESOROS_FIN_DE_MES` (padres `FX_MACRO_FIX_20Y` y
`META_SIMULADOR_EDGELAB_V2`). **Pruebas:** 1.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido de Nico (2026-11-30): «dale con todos los pasos» (paso 2 de `revision_motor_20261130/REVISION.md`).

Cambio respecto a falla previa: no tiene relación con F-PICOS-DEFENDIDOS-ES-REFUTADA (zonas intradía de ES). Esto es un flujo de
calendario en bonos, sobre otra clase de activo, con la regla ya publicada y datos de otra época.

Antecedentes:
- `python tools/antecedentes.py "fin de mes tesoros bonos rebalanceo TLT IEF month end"` → `FX_MACRO_FIX_20Y` (5 pruebas) y
  `F-FIN-DE-MES-TESOROS-TRES-SENALES`.
- FXF3 en DESC+REP 2006–2026: Sharpe 0,39 (t 1,55; elegida entre 4).
- El motor V2 elige TOM_L en SHY e IEI (t 3,8 y 3,6).
- SHY gana 2,8 pb en los dos últimos días del mes contra 0,5 pb el resto (t 3,9).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: potencia baja, declarada abajo;
- K34: costo de FXF3 sin cambios;
- K60/K66: sin holdout y exposición que se compensa.

**Por qué no se abre el HOLDOUT A5 de FXF3.** El patrón de SHY del 2026-11-29 se midió sobre todos los meses hasta 2025, incluidos los
HOLDOUT A5. Para este mecanismo la ventana ya no es ciega, y abrirla sería confirmar con datos vistos. Queda sin abrir, anotada como
contaminada para este mecanismo. La única muestra limpia es anterior a 2005: el caché local empieza en 2005-01-03 y nadie bajó datos antes.

Potencia previa: con el Sharpe de DESC+REP (0,39) y 29 meses, potencia 0,17 (una cola, α 0,05). Con la mitad del efecto, 0,09. **No
confirma con este N.** Se corre como actualización del libro de evidencia: un resultado en contra baja el posterior y uno a favor lo sube,
con su peso. No reabre nada ni cambia la regla.

Diagnóstico de mecanismo: sin grilla. Regla única: la de FXF3 tal como está en `tools/fx_macro_fix_20261127.py`.
- Compra TLT e IEF los últimos 3 días hábiles del mes y los vende los primeros 3.
- Pesos 1/vol 21 días normalizados a exposición bruta 1.
- Costo 5 pb por operación más préstamo de 50 pb anuales (`MRP._eval_weights`).
- Episodios: se publican todos los meses.

## Regla y datos congelados
- **Datos:** Yahoo `chart` ajustado de TLT e IEF, de 2002-07-30 a 2004-12-31, bajados en esta corrida con sha256 en
  `PROCEDENCIA.json`. No se baja nada posterior a 2004-12-31.
- **Medida:** retorno diario de la cartera FXF3, agregado por mes, en exceso de caja.
  - Como compra y vende la misma cantidad de días, la tasa casi se cancela; se resta igual (IRX del día anterior, `^IRX` 2002–2004).

## Cómo se lee
- **A_FAVOR:** t mensual ≥ 1,645.
- **NO_CONCLUYENTE:** 0 < t < 1,645, con IC y efecto mínimo detectable.
- **EN_CONTRA:** media ≤ 0.
- **Descriptivo, no decide:** los últimos 2 días contra el resto del mes en TLT e IEF (pb por día y t).
- **Después de leer:** se agrega al libro de evidencia como muestra `pre_muestra` de FXF3, con h = 0,15 (otra época), y se vuelven a correr
  `vias_rentabilidad` y `edges_probables`.

## Justificación económica
Los índices de bonos alargan su duración el último día hábil del mes, al reponer lo que vence. Los fondos indexados compran bonos largos en
los últimos días y el precio sube antes del rebalanceo. Está documentado desde hace años (efecto de extensión de índices). Es flujo
mecánico, no información, así que debería persistir mientras exista la indexación.

## Cómo podría refutarse
Media ≤ 0 en 2002–2004, o un patrón de días opuesto (los últimos días peores que el resto). Con 29 meses, un resultado nulo no mata la regla:
sólo baja su peso en el libro.
