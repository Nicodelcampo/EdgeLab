# Pre-registro: pinning_qqq_nq_20261219 (`PINNING_OPCIONES`, `1` prueba)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF2/EF3 (`DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`
Herramienta: `tools/pinning_qqq_nq_20261219.py` (arma las operaciones; `edgelab.sdk.regla_fija.correr` mide, decide y guarda).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `python -m edgelab buscar "pinning vencimiento opciones strike maximo interes abierto cierre"` → sin familia de pinning; el
GEX agregado (dirección y filtro) es NO_REPETIR y los muros por GEX máximo no tienen frecuencia (`docs/research/SSRN_COMBINACIONES_20261219.md`).
Es una hipótesis distinta: el strike de mayor interés abierto **del vencimiento del día**, cerca del precio, y sólo ese día.
Cambio respecto a falla previa: primera prueba de la familia.
Datos: espejo MIT de `philippdubach/options-dataset-hist` (QQQ 2011-03 → 2025-12-15), validado el 2026-12-19
(`docs/research/DATOS_NUEVOS_CRUCES_20261219.md`); se excluyen las series ajustadas por la OCC (strikes no múltiplos de 0,5).
Potencia previa: con el t que dé DESC, `python -m edgelab potencia --t <t> --meses <meses DESC> --desde 2011-04 --hasta 2025-12`; REP se
abre sólo si la potencia es ≥ 0,5. Si no alcanza: TRIAJE, REP no se gasta.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** al vencer, la gamma de los contratos cerca del dinero es máxima; los dealers que cubren posiciones grandes en
  un strike compran debajo y venden arriba de él, y eso tira el precio hacia ese strike en las últimas horas (Ni, Pearson y Poteshman 2005
  en acciones; Golez y Jackwerth 2012 en futuros del S&P). El que provee la cobertura no elige el momento: es un flujo forzado.
- **Cómo podría refutarse:** neto ≤ 0 en DESC; no le gana al mismo movimiento hacia el strike de mayor interés abierto de un vencimiento que
  no vence ese día (placebo `NADA`); se anula con costo adverso; NO_GANA en REP.

## Regla (congelada)
- Días: sesiones de NQ (M1 NT8) en las que vence algún contrato de QQQ, con foto de opciones del día hábil anterior (hueco ≤ 4 días).
- Interés abierto por strike: calls + puts del vencimiento, foto del día hábil anterior, sólo strikes estándar.
- Paso a NQ: strike × (cierre de NQ a las 16:00 de la víspera / cierre de QQQ de la foto).
- Strike de pin: el de mayor interés abierto entre los del vencimiento del día con |strike en NQ / precio de NQ a las 14:00 − 1| ≤ 1 %.
- Operación (**EVENTO**): si la distancia d = log(strike/precio 14:00) cumple 10 pb ≤ |d| ≤ 100 pb, entrar a la apertura de las 14:00 en la
  dirección del strike y salir a la apertura de las 15:55. Sin stop. Una por día.
- Placebo (**NADA**): la misma mecánica con el strike de mayor interés abierto de contratos que vencen dentro de 5 a 30 días (no vencen hoy).
- Unidad: 1 R = desvío de las 120 sesiones previas del retorno 14:00 → 15:55 de NQ, en pb. Costo canónico de NQ (base y adverso).
- K68: sesiones de NQ con empalme afuera.

K68: excluye — sesiones de NQ con empalme roll_nt8 afuera.
Diagnóstico de mecanismo: no aplica — ventana (±1 %), distancias (10–100 pb) y horarios fijados acá, sin grilla.
Pregunta 1: serie neta mensual en DESC (`regla_fija`, bootstrap mensual); REP sólo si nomina y la potencia ≥ 0,5, con LECTURA-A1.
Pregunta 2: exceso frente al placebo de vencimiento no inmediato (`NADA`, 400 sorteos) y por época (2011–2021 frente a 2022–2025, cuando hay vencimientos diarios).
Encaje: cuenta=intradia_prop; ops_mes=4.5; ops_rep=185; potencia_rep=0.5; bruto_sd=0.05

Nota de encaje: conteo previo sin ganancias (`--contar`, DESC 144 meses de NQ): 649 eventos (4,51/mes; 14,2/mes desde 2022), 1.651 placebos,
distancia mediana 54 pb. `ops_rep` ≈ 4,5 × 2/7 de los meses (proporción A5). `potencia_rep` = 0,5 es la condición para abrir REP.
`bruto_sd` de `python -m edgelab movimiento NQ --ventana 14:00-15:55`: desvío 54 pb, costo 1,4 pb, 0,05 sd (HAY_LUGAR).
Frecuencia: ≈ 4,5 operaciones por mes en toda la historia y ≈ 14 por mes desde 2022; intradía 14:00–15:55, plana antes del cierre de Lucid.
Limitación declarada: las opciones terminan el 2025-12-15; los meses de DESC y REP posteriores no tienen eventos.
