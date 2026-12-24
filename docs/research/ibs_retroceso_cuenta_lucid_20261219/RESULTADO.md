# La pata IBS con retroceso y fill realista sube la probabilidad de cobrar en LucidFlex 150K en los 5 planes y reemplaza a la pata base (resultado, 2026-12-19)

Estado: RESULTADO de [PREREGISTRO.md](PREREGISTRO.md) (`IBS_RETROCESO_CUENTA_LUCID_20261219`). Generado por `python -m edgelab cerrar` desde `LECTURA.json` y los JSON de la corrida; no editar a mano.
Herramientas: `tools/ibs_retroceso_cuenta_lucid_20261219.py`, `tools/cartera_lucid.py`, `tools/ibs_retroceso_ejecucion_20261219.py`.

**Veredicto: REEMPLAZA_A_BASE: con la media contraída por el libro (0,51), la probabilidad de cobrar más que la evaluación sube en 5 de 5 planes (peor cambio +0,011) y supera a la pata base en todos.**

Lectura en dos preguntas: ¿gana? Sí, poco pero en todos los planes: +0,019 (UNOx1) a +0,061 (INV_VOL B400) de probabilidad de cobrar y +97,0 a +234,0 USD de cobrado esperado por cuenta. Con la media escéptica (0,32) sigue subiendo en los 5 (+0,005 a +0,04). ¿De dónde? De que la pata casi no se mueve con la cartera: correlación diaria 0,037 (0,123 en los días en que opera, contra 0,423 de la pata base). Con media cero la cuenta no gana nada (probabilidad de cobrar 0,11 en UNOx1): la mejora viene de la ventaja contraída, no del simulador.

## LucidFlex 150K, media contraída con el libro (0,51): probabilidad de cobrar más que la evaluación
| Plan | Sin IBS | Con IBS base | Con RET | Cobrado esperado con RET (USD) | Peor caída sin / con RET (USD) |
|---|---|---|---|---|---|
| UNOx1 B0 | 0,275 | 0,261 | 0,294 | 641,0 | −12.580 / −12.568 |
| UNOx2 B0 | 0,162 | 0,157 | 0,173 | 589,0 | −25.161 / −25.137 |
| UNOx3 B0 | 0,137 | 0,137 | 0,148 | 720,0 | −37.741 / −37.705 |
| INV_VOL B200 | 0,26 | 0,252 | 0,282 | 657,0 | −18.770 / −12.568 |
| INV_VOL B400 | 0,193 | 0,218 | 0,254 | 840,0 | −37.913 / −21.590 |

## Qué se aprendió
- La versión con retroceso y fill realista hace lo que la base no hacía: sube la probabilidad de cobrar, no sólo el dinero esperado.
- En los planes INV_VOL baja mucho la peor caída (B400: de −37.913 a −21.590 USD) porque diversifica a la cartera.
- Ganancia por operación con 1 micro: ES 50,6, NQ 64,1, YM 40,5, RTY 11,6 USD (base: ES 23,0, NQ 44,9).

## Límites
- Sólo días DESC y REP desde 2020; sin HOLDOUT (contiene los días de IBS leídos en Carril 2).
- La mejora es chica en términos absolutos (+0,01 a +0,06): el límite de la cuenta lo pone la cartera base.
- Fill con velas M1; la cola dentro del tick no se modela.
- Contracción de la media aplicada a toda la serie (cartera y pata) con el factor del libro de la pata.

## Sin medir
- Cuentas de 50K.
- Forward real de la pata RET.
- Peso del plan INV_VOL ajustado a la pata.

Frecuencia: ≈ 4,4 operaciones RET por mes en los cuatro índices, sumadas a las de la cartera, planas de noche.
Diagnóstico de grilla: simulación de cuenta con planes fijos; una decisión declarada antes.
Episodios: No aplica: simulación de cuenta.
K68: excluye — como la campaña de ejecución.
