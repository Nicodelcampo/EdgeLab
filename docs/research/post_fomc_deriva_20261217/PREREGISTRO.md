# Pre-registro: post_fomc_deriva_20261217 (`POST_FOMC_DERIVA`, `2` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-17
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar "post FOMC drift bonos ZN 6E"`: sólo el pre-FOMC está medido (`F-PRE-FOMC-NO-EQUITY-HOLDOUT-NO`, `F-FABRICA-PRIMAS-PROP-V3`); la continuación posterior al comunicado no. Fuente: DR1 idea 8 (Brooks, Katz y Lustig, NBER w25127).
Cambio respecto a falla previa: después del anuncio y no antes; swing de 10 sesiones (cuenta sin límite overnight: Darwinex Zero o FTMO Swing), donde el costo es ≈ 0,01–0,03 R.
Potencia previa: (conteo sin resultados) DESC 141 eventos en bonos (ZN y ZB juntos, ≈ 70 fechas) y 73 en euro; REP 35 y 20. Con Sharpe anual 0,5 (≈ 0,18 por evento) se espera t ≈ 1,5 en DESC y ≈ 0,75 en REP (potencia ≈ 25 %): un REP sin resultado no refuta; antes de leerlo se corre `python -m edgelab potencia`.

## Regla (fija)
1. Días de comunicado del FOMC (`is_fomc_statement_day` del calendario de mercado). Reacción = retorno 13:55 → 15:15 NY del propio mercado.
2. Entra a las 15:15 a favor de la reacción y sale a las 15:15 de la décima sesión siguiente. Sin stop.
3. Fuera: eventos con empalme de vencimiento entre entrada y salida (K68) o con la salida más de 21 días corridos después.
4. 1 R = desvío de 120 sesiones del retorno diario 15:15 → 15:15 × √10. Grupos: `BONOS` (ZN y ZB) y `EURO` (6E).

## Costos
`costos.friccion_rt_puntos` base y adverso del propio contrato (≈ 0,01–0,03 R por ida y vuelta).

## Decisión (`edgelab.sdk.regla_fija`)
- DESC: nominada si el neto mensual es positivo, pasa BH q 0,10 sobre 2, bruto ≥ 2 × costo, neto adverso > 0 y p de placebo ≤ 0,10.
- REP: una sola lectura y sólo de las nominadas; si el neto 2022–2026 es ≤ 0 no se opera.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** los fondos que siguen a los bonos ajustan sus carteras despacio después de una sorpresa monetaria; el rendimiento sigue moviéndose en la dirección de la reacción durante días o semanas (Brooks, Katz y Lustig). El euro arrastra la misma sorpresa por el diferencial de tasas.
- **Cómo podría refutarse:** neto ≤ 0, o que seguir la reacción de 13:55–15:15 rinda lo mismo un miércoles cualquiera (entonces es momento general y no el FOMC).

K68: excluye — eventos con empalme entre la entrada y la salida.
Diagnóstico de mecanismo: no aplica — hipótesis prespecificada sin búsqueda de grilla
Pregunta 1: serie neta mensual en DESC y REP con BH (q = 0,10) sobre 2 pruebas.
Pregunta 2: exceso sobre la misma regla en miércoles sin FOMC (`NADA`, 400 sorteos).
Frecuencia: ocho comunicados por año, 1–3 operaciones por evento; ≈ 1,5 operaciones por mes.
