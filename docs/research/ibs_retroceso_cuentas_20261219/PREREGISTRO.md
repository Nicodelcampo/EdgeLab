# Pre-registro: ibs_retroceso_cuentas_20261219 (`IBS_RETROCESO_CUENTAS`, `1` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-19
Etapa del embudo: EF3 (simulación de cuenta prop con patas ya medidas; `DESC` y `REP` de A5; `HOLDOUT` y `TERMINAL >= 2026-10-01` sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos`; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `ibs_retroceso_cuenta_lucid_20261219` (REEMPLAZA_A_BASE en LucidFlex 150K: la pata IBS con retroceso sube la probabilidad de cobrar en 5 de 5 planes con la media del libro). `F-PROP-POR-MES-VS-POR-INTENTO-C`: elegir el plan por ventaja por mes, no por probabilidad por intento. `tools/cartera_lucid.CUENTAS`: 25K (evaluación 45,5 USD), 50K (95,2), 150K (214,25). Nico pidió priorizar sumar dinero.
Cambio respecto a falla previa: la misma cartera con la pata RET, en las tres cuentas; la medida principal es lo cobrado esperado por dólar de evaluación y por mes, no la probabilidad por intento.
Puerta previa (sin mirar ganancias): no aplica (cuenta).
Potencia previa: (conteo) la misma serie de la campaña anterior; simulación descriptiva.
Encaje: cuenta=intradia_prop; ops_mes=4.4; ops_rep=177; bruto_sd=0.06

## Regla (fija)

1. Cartera: las 8 de `tools/cartera_lucid.ESTR` más la pata RET de `tools/ibs_retroceso_cuenta_lucid_20261219.py`, sin cambios.
2. Cuentas 25K, 50K y 150K con `tools/cartera_lucid._sim_cuenta` y sus parámetros de `CUENTAS`; los mismos 5 planes, 10.000 caminos, días DESC y REP desde 2020; media contraída con el libro (0,51) y escéptica (0,32).
3. Por cuenta y plan: probabilidad de cobrar, cobrado esperado (`ev`), `ev` por dólar de evaluación y `ev_por_mes`.

## Decisión

- Se recomienda la combinación cuenta × plan de mayor `ev_por_mes` por dólar de evaluación con media 0,51, siempre que con media 0,32 siga positiva. Lo descriptivo no decide si se opera: el dinero real lo decide Nico.

## Justificación económica y cómo podría refutarse

- **Justificación económica:** con una ventaja chica y evaluaciones baratas, varias cuentas chicas pueden rendir más por dólar que una grande, porque el límite de pérdida escala con la cuenta y el costo no tanto.
- **Cómo podría refutarse:** la cuenta grande domina en `ev` por dólar, o las chicas sólo ganan con la media del desarrollo.

K68: excluye — como las campañas de la pata.
Diagnóstico de mecanismo: no aplica — simulación de cuenta con planes fijos.
Pregunta 1: `ev` por dólar de evaluación y por mes, por cuenta y plan, con media 0,51.
Pregunta 2: lo mismo con media cero: ¿alguna cuenta gana sin ventaja?
Frecuencia: ≈ 4,4 operaciones RET por mes sumadas a las de la cartera.
