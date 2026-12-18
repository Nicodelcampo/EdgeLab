# Pre-registro: japon_nocturno_confirma_20261217 (`LEAD_LAG_NOCTURNO_CONFIRMA`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF3 (confirmación en meses DESC y REP anteriores a 2015, no mirados; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `F-JAPON-NOCTURNO-A-INDICES-US` (PISTA_VIVA, `senal_nocturna_cruzada_20261217`): con 6J y NKD desde 2015, yen neto +0,087 R y Nikkei−ES +0,061 R, placebo p 0,0025 en ambas, sin BH sobre 5. Su «siguiente» fijó esta confirmación: misma regla congelada en 2007–2014. Nico descargó 6J y NKD 2006-12 → 2014-12 de NT8 después de esa corrida; esas sesiones nunca entraron en ninguna medición.
Cambio respecto a falla previa: ninguno en la regla. Sólo cambia la muestra: sesiones con fecha < 2015-01-01.
Puerta previa (sin mirar ganancias): la del original (índices 09:35–15:55, 0,03–0,06 desvíos necesarios).
Potencia previa: (conteo sin resultados, con la herramienta) YEN_A_INDICES: DESC 950 operaciones en 51 meses (18,6/mes), REP 264 en 14 meses; NIKKEI_MENOS_ES_A_INDICES: DESC 255 en 20 meses (NKD en NT8 casi sin velas a las 19:00 y 02:00 antes de 2012), REP 84 en 5. El costo canónico de micros pesa más en estos años (0,10 R contra 0,03 R desde 2015, por el precio más bajo). Con el bruto de 2015–2026 (0,12 y 0,10 R), el neto esperado es ≈ 0,02 R: t ≈ 0,3 en neto. En bruto y en el placebo (que compara contra la misma operación los días sin señal) la potencia es buena para YEN (≈ 400 efectivas, t ≈ 2,4) y baja para NIKKEI (≈ 85, t ≈ 1).
Encaje: cuenta=intradia_prop; ops_mes=12; ops_rep=84; bruto_sd=0.06

## Regla (fija, copiada)
`tools/senal_nocturna_cruzada_20261217.py` sin cambios (umbral tercio superior de 250 sesiones, entradas, salidas, unidad, costos), reglas YEN_A_INDICES y NIKKEI_MENOS_ES_A_INDICES, filtrada a fecha < 20150101.

## Decisión
- Formal (`edgelab.sdk.regla_fija`, BH sobre 2): la de siempre; con el costo de estos años se espera que no nomine.
- Confirmación del mecanismo, declarada acá antes de correr: el yen confirma si en DESC < 2015 el bruto es > 0 y el p del placebo ≤ 0,10. Con eso, y el neto de 2015–2026 positivo, pasa a forward con e-proceso en la canasta prop. Si el bruto es ≤ 0 o el placebo > 0,10, la pista se cierra. NIKKEI se informa pero no decide (sin potencia).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** la del original: el yen y Tokio incorporan información de riesgo antes que la sesión regular de EE. UU.
- **Cómo podría refutarse:** bruto ≤ 0 o placebo sin diferencia en 2007–2014 (el efecto de 2015–2026 sería de un régimen o casualidad).

K68: excluye — saltos de empalme roll_nt8 excluidos en futuros NT8
Diagnóstico de mecanismo: no aplica — regla copiada sin búsqueda
Pregunta 1: serie neta mensual en DESC y REP < 2015 con BH (q = 0,10) sobre 2 pruebas.
Pregunta 2: exceso sobre la misma operación los días con señal chica (`NADA`, 400 sorteos de igual cantidad).
Frecuencia: unas 19 (yen) y 13 (Nikkei) operaciones por mes en cuatro índices.
