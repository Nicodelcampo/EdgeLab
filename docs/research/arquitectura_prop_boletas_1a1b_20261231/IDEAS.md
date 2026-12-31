# Pre-registro — Prioridad 1A y 1B: Arquitectura Prop, spreads CFD reales y boletas/lotajes adaptados a Claude (`DESC` A5)

Estado: `PRE-REGISTRADO` (sólo `DESC` A5, `< 2026-09-30T22:00:00Z`; **cero `REP`, cero `HOLDOUT`**).
Fecha: `2026-12-31`
Rama: `gemini/ticks-forex-y-binarias-20261230`

## 1. Reglas de Claude que se integran explícitamente
Fuentes: [fundednext_stellar_20261228](../fundednext_stellar_20261228/EXPLORACION.md), [canasta_intradia_t_20261228](../canasta_intradia_t_20261228/RESULTADO.md), [optimizar_intradia_20261228](../optimizar_intradia_20261228/EXPLORACION.md), [t_siete_causas_20261228](../t_siete_causas_20261228/RESULTADO.md), [CUENTAS_Y_ROTACION.md](../../cartera/CUENTAS_Y_ROTACION.md) y [AMENDMENT_BOLETA-VIVA_2026-12-24.md](../../incidents/AMENDMENT_BOLETA-VIVA_2026-12-24.md).

- **`R` y `Z` con stop de seguridad obligatorio:** `STOP_RZ = 0,40 × U_20d` (fijo desde la entrada, evaluado intradía barra a barra `M1`). Comparar `R/Z` con vs sin `0,40 U`.
- **`T` dentro de `T+R+Z`:** `T` original (`1×`) como base en `Lucid Flex 50K`; medir además `T` con `>= 7` causas (`1,5× / 2×` cuando va sola o con lotes fraccionarios CFD).
- **Reglas propias (`ORB_NQ`, `RUPTURA_PREVIA`) separadas de `T+R+Z` en futuros `Lucid Flex 50K`:** `ORB_NQ` (`stop 0,40 U`) y `RUPTURA_PREVIA` (`stop 0,15 U`) son reglas propias no comerciales; en `canasta_trz_complementos_20261228`, sumar `ORB_NQ` a `T+R+Z` en la misma cuenta de 50K subió `P_loss` de `32 %` a `55 %`. Evaluar arquitectura de **2 cuentas separadas (`CTA1_TRZ_SAFE` + `CTA2_PROPIAS_RTH`)** vs 1 cuenta combinada.

## 2. Bloques de medición (`DESC` A5, `lo_real_m1`, `25 000` caminos Monte Carlo, `0,5×` y `1×`)
1. **Spreads reales en ticks Dukascopy (`DESC`, sin mirar retornos):**
   - `USATECH`: `09:30–09:45 NY`, `09:45–10:30 NY`, `10:30–15:55 NY`, `15:55 NY` (cubre el faltante señalado por Claude para la apertura de `NDX100`).
   - `XAUUSD`: `15:05 NY`, `16:30 NY`, `18:05–20:00 NY`, `02:00 NY` (`ORO_MADRUGADA`, `METALES_03`).
   - `USDJPY`: `19:55–21:05 NY`, `02:00 NY` (`YEN_PAGO`).
   - `EURUSD`: `09:30 NY`, `15:55 NY` (`BCE_SIGUE`).
2. **Reconstrucción `M1` exacta de patas (`T`, `R(0.40U)`, `Z(0.40U)`, `ORB_NQ`, `RUPTURA_PREVIA`, `ORO_MADRUGADA`, `YEN_PAGO`, `METALES_03`, `BCE_SIGUE`):** excluye `K68` (cambio de contrato + día siguiente) y `K76` (`2020-10-19..23`). Doble reporte para NQ: escalado a `HOY = 28 402,75` e histórico nominal sin escalar.
3. **1A — Props CFD (`FundedNext Stellar 2-Step 25K/100K`, `The5ers High Stakes 100K`, `FTMO 2-Step 100K`):**
   - `CFD_TRZ_SAFE` (`0,05 / 0,06 / 0,07` lotes NDX100 por `10K`),
   - `CFD_PROPIAS_ORB_RUP` (`0,05 / 0,07 / 0,10` lotes NDX100 por `10K`),
   - `CFD_B2_INTRADIA_5_REAL_CFD` (`ORB_NQ + RUPTURA_PREVIA + ORO_MADRUGADA + YEN_PAGO + METALES_03` con spreads medidos),
   - `CFD_HIBRIDA_TRZ_ORO_YEN` (horarios separados, lotes fraccionarios).
   - Medir `%` de días que exceden el tope de `3 %` de riesgo abierto en `FundedNext`.
4. **1B — Props futuros (`Lucid Flex 50K`, plano `<= 16:45 ET`):**
   - `CTA1_TRZ_SAFE` (`T + R(0.40U) + Z(0.40U)`, `1 MNQ` c/u),
   - `CTA2_PROPIAS_RTH` (`ORB_NQ`, `RUPTURA_PREVIA`, `ORB+RUP`, `B2_FUTUROS_RTH = ORB+RUP+ORO_MADRUGADA[1 MGC]+BCE_SIGUE[1 M6E]`),
   - Arquitectura de **2 cuentas separadas (`CTA1 + CTA2`)** vs 1 cuenta combinada.

> **Criterio consultivo (`guia_prop`):** las etiquetas `APTA_PROP` / `RENTABLE_NO_DESCARTAR` son guía operativa; ninguna estrategia rentable se descarta por no encajar sola en una simulación específica.
