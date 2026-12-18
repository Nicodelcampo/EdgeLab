# La pata IBS en la cuenta LucidFlex 150K: pasa la regla por poco; sube lo que se cobra, casi no cambia la probabilidad de cobrar (resultado, 2026-12-17)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_CUENTA_LUCID_20261217`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_cuenta_lucid_20261217.py`, `tools/cartera_lucid.py`.

**Veredicto: SUMA PARA FORWARD (por la regla declarada, al límite). Con media contraída la probabilidad de cobrar más que la evaluación sube en 3 de 5 planes (0,001, 0,007, 0,027) y baja en 2 sin pasar 0,02 (−0,012, −0,015). Lo cobrado esperado sube en los 5 (32,0 a 139,0 USD).**

Lectura en dos preguntas: ¿gana? Poco. La pata agrega dinero (ES 23,0 y NQ 44,9 USD por operación con 1 micro) pero no cambia la chance de cobrar: el límite de la cuenta lo pone la cartera base. ¿De dónde? La correlación diaria con la cartera es baja en general (0,148) pero alta en los días en que la pata opera (0,423): esos días la cartera también va para el mismo lado, así que diversifica menos de lo esperado.

## LucidFlex 150K, media contraída a la mitad (DESC y REP)
| Plan | p cobrar sin IBS | p cobrar con IBS | Cobrado esperado sin | con | Peor caída sin | con |
|---|---|---|---|---|---|---|
| UNOx1|B0 | 0,269 | 0,257 | 517,673 | 549,96 | −12.580 | −13.103 |
| UNOx2|B0 | 0,153 | 0,154 | 448,742 | 489,453 | −25.161 | −26.206 |
| UNOx3|B0 | 0,129 | 0,136 | 568,083 | 634,243 | −37.741 | −39.309 |
| INV_VOL|B200 | 0,263 | 0,248 | 542,725 | 578,357 | −18.770 | −14.805 |
| INV_VOL|B400 | 0,193 | 0,22 | 597,077 | 736,559 | −37.913 | −31.495 |

## Placebo: media cero con IBS
| Plan | p cobrar con media cero |
|---|---|
| UNOx1|B0 | 0,107 |
| UNOx2|B0 | 0,069 |
| UNOx3|B0 | 0,069 |
| INV_VOL|B200 | 0,108 |
| INV_VOL|B400 | 0,105 |

## Qué se aprendió
- La pata IBS no mueve la probabilidad de cobrar de la cuenta (±0,03 según el plan); sí suma lo cobrado esperado.
- El plan de riesgo INV_VOL B400 es donde más ayuda: baja la peor caída y sube la chance de cobrar.
- Los días con IBS bajo la cartera base va en la misma dirección (correlación alta esos días).

## Límites
- Sólo DESC y REP (sin meses HOLDOUT): las cifras no son comparables con PLANES.json de cartera_lucid_20261125.
- Pesos INV_VOL con los meses fuera de DESC/REP como cero.
- Pata sólo en ES y NQ.

## Sin medir
- Pata IBS en YM y RTY dentro de la cuenta.
- Cuentas de 50K con la pata IBS.

Frecuencia: 128 + 129 operaciones IBS en 2019–2026 (DESC y REP).
Diagnóstico de grilla: planes fijos declarados; sin elección de parámetros.
K68: excluye — sesiones con empalme fuera de la tabla de IBS.
