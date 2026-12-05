# FABRICA_SQX — adenda v5: tanda 5 (propuesta de Antigravity, ejecutable con los datos de SQX) — pre-registro, 2026-12-01

Estado: PRE-REGISTRO (adenda) — EF3. Se commitea antes de correr la tanda 5. Selección y lectura sin cambios (ADENDA_V3).
- **Pruebas:** +27.
- **Reporte:** se informa también `V2_honesta` (edge_requerido ≤ 0,07), según la propuesta de Antigravity.
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Origen:** `PROPUESTA_TANDA_5_ANTIGRAVITY.md` (auditoría de Antigravity, 2026-12-01), con el pedido de Nico «lanzá lo que corresponde».
- **Código:** `tools/sqx_plantillas_t5.py` y `tools/sqx_tanda_t5.py`; plan en `PLAN_T5.csv`.

Antecedentes: `PROPUESTA_TANDA_5_ANTIGRAVITY.md` §1 (excluidos de NO_REPETIR y réplicas de Carril 2), F15 de la tanda 4, NDR y AFS de
GEN-SESION2, H01 de la tanda 4. Verificado contra FACTORES:
- J08 (Donchian 50) cae en F-MULTIACTIVO-MECANISMOS-PERSISTENCIA y F-SQX-CATALOGO-NO, así que no se corre. Su variante con medias
  duplica H03/H04 de la tanda 4 en los mismos mercados.

Cambio respecto a falla previa:
- **Fricción 6J/USDJPY corregida** en la ingesta (×10.000; hallazgo de Antigravity). Reingesta hecha.
- **Horario de verano EXACTO** de EE. UU. y del Reino Unido, con bloques de fecha. F15 de la tanda 4 lo aproximaba por mes.
- **Falso quiebre multi-vela:** la vela que rompe nunca es la que vuelve; corrige la mecha de una vela.
- **Tenencias hasta las 16:40 NY**, aptas para prop.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8.
- K27/K29/K42/K49: potencia.
- K30: M1 sin ticks.
- K33/K34: spreads estimados de CL y 6J.
- K48: D1 [1], cierre de la M1 previa.
- K58: relojes NY/Londres/Tokio exactos.

Potencia previa: decide la canasta (ADENDA_V3).
- **Conteos esperados por año:** gotobi ≈ 40–50; J02 ≈ 10–40; WMR ≈ 60–100; NDR ≈ 30–90 por mercado; falso quiebre ≈ 80–100; compresión
  ≈ 15–25.
- La integridad (conteos, horas, duraciones) se revisa sin P&L antes de los placebos.

Diagnóstico de mecanismo:
- 6 familias, 27 estrategias.
- Las únicas perillas son u (J02, J04) y la hora e (J01).
- J04 es la misma regla en 6 mercados de 4 clases: se lee también agrupada.

## Familias (justificación económica | cómo podría refutarse)
| Familia | Estrategias | Regla | Por qué | Se refuta si |
|---|---|---|---|---|
| J01 gotobi exacto | USDJPY × e {01:00, 03:00 JST} | Compra a la hora e de Tokio en gotobis 5/10/15/20/25 hábiles; vende 09:55 JST; stop 0,5·ATR | Demanda de dólares de importadores en el fixing de Tokio | Neto ≤ 0 con la fricción corregida o no supera al placebo |
| J02 salida del gotobi | USDJPY × u {0; 0,25} | En gotobi, si 03:00→09:55 JST subió > u·ATR, vende 10:00 JST y recompra 15:00 JST | Pasado el fixing desaparece la demanda forzada y el inventario de dealers revierte | ídem |
| J03 fixing WMR | EURUSD, GBPUSD, USDJPY | Si 08:00 NY → 5 min antes del fixing de las 16:00 Londres se movió > 0,35·ATR, entra en contra 5 min después; sale 16:40 NY | Rebalanceo de fondos al fixing: empuje temporal que se revierte | ídem |
| J04 noche vs día multiclase | NQ, ES (futuros NT8), CL, EURUSD, GBPUSD, USDJPY × u {0,4; 0,7} | Noche (18:00 → 09:30) > u·ATR → en contra a las 09:31; sale 16:40 | Tira y afloje noche/día en 4 clases (ρ bajo → más N efectivo) | Neto ≤ 0 agrupado |
| J05 falso quiebre multi-vela | NQ, ES, CL, EURUSD, USDJPY | Rango 09:30–10:28; entre 10:35 y 11:59 una vela rompe y una POSTERIOR cierra adentro → en contra; sale 16:40 | Día de rango marcado por un quiebre fallido | Neto ≤ 0 |
| J06 compresión, sesión entera | NQ, ES (futuros), GC | ATR5 < 0,75·ATR20 → compra 18:01; sale 16:40 | Volatilidad comprimida → deriva compradora (H01 con tenencia de sesión) | No supera al placebo |

## No se corre (motivo fijado antes de correr)
- **J07 (fin de mes en Tesoros ZB/ZN):** SQX no tiene ZN, y el CFD del bono (USTBONDTRUSD) empieza en 2019, con N insuficiente para V1.
  Queda para cuando haya M1 de ZB/ZN.
- **J08:** ver Antecedentes.
- **ZB/ZN en J04 y J06:** sin datos.
- **El «fin de mes» de J01:** el último día hábil no se calcula con bloques sin calendario.

## Ejecución
- Datos: toda la historia de cada símbolo hasta 2026-09-29; índices sobre futuros de NT8; CL sobre el clon EST+07.
- Integridad sin P&L antes de los placebos (10 semillas). Aplica la enmienda de ADENDA_V4 §4 (huecos de datos > 72 h).
