# CRIPTO_PRE2021_UNIVERSO_COMPLETO: re-medición de la confirmación spot 2018–2020 de V2 con el universo completo (pre-registro, 2026-12-06)

Estado: PRE-REGISTRO. Se commitea antes de descargar o correr nada.
- **Autor:** Claude, auditando a pedido de Nico («revisalo, y continuá indagando… para maximizar su retorno monetario esperado»).
- **North Star** sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Familia:** `CRIPTO_BUILDER_V2` (re-medición de integridad de una prueba ya contada). **Etapa:** EF3 (confirmación externa).
- **Herramienta:** `tools/cripto_pre2021_universo_completo.py`.

Antecedentes:
- **`cripto_builder_v2_pre2021_20261205`** confirmó V2 en spot 2018-05 → 2020-12: L/S Sharpe 2,28, t 3,72.
  `cripto_combo_holdout_a5_20261205` combinó ese t con el del HOLDOUT A5 (t 1,80) en `z_Stouffer = 4,056`.
- **El universo spot** de esa prueba sale de `CANDIDATOS` en `tools/cripto_ofi_pre_2017_2020_20261128.py`: una lista escrita a mano de
  ~90 pares.
  - El bloque «Listados 2019-2020 Spot» (SOL, DOT, AVAX, UNI, AAVE, SRM, NEAR, FIL…) son pares que hoy se sabe que crecieron. Faltan
    los muchos pares USDT listados en 2018–2020 que se apagaron.
  - Es sesgo de supervivencia/selección retrospectiva. Favorece a la pata compradora de una regla de momentum de corte transversal.

Cambio respecto a falla previa:
- **Universo:** el mismo procedimiento PIT (top-25 por volumen del mes anterior, `live25`, `vol60 ≥ 0,25`, `TQV > 0`, `CNT > 0`) sobre
  **todos** los pares `*USDT` del listado público `data/spot/monthly/klines/` de data.binance.vision. Se excluyen sólo:
  - stablecoins y fiat (misma lista `STABLES` más `FDUSD`, `USDP`, `TRY`, `BRL`, `AUD`, `RUB`, `NGN`, `UAH`, `BIDR`, `IDRT`, `ZAR`);
  - tokens apalancados (`*UPUSDT`, `*DOWNUSDT`, `*BULLUSDT`, `*BEARUSDT`).
- **Sin cambios:** la regla, los pesos congelados de DESC (`ens_pesos_desc` de `cripto_builder_v2_20261205/RESULTADO.json`), costos
  (20 y 40 bps), ventana y funciones (`_correr_pre2021` reutilizada tal cual, con el universo inyectado).
- **Los datos no salen de < 2021-01-01.**

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- LEER_ANTES_DE_CADA_CORRIDA §4 (selección y nulo).
- K60: la muestra no se cambia después de ver resultados. Acá se cambia por un defecto de integridad documentado ANTES de mirar la nueva
  corrida, y se reportan las dos.
- Regla de CLAUDE.md «integridad precede a interpretación».

Potencia previa:
- 32 meses y la misma métrica que la prueba original (Sharpe y t mensual L/S, 20 bps).
- El MDE no cambia respecto de la prueba original. Lo que cambia es el sesgo del estimador.

Diagnóstico de mecanismo:
- Si el efecto es momentum genuino de corte transversal, debe sobrevivir al universo completo, con magnitud parecida o algo menor.
- Si dependía de haber incluido sólo a los futuros ganadores, cae.
- **Diagnóstico adicional (no decide):** cuántos pares del universo completo entran alguna vez al top-25 y no estaban en `CANDIDATOS`.

## 1. Justificación económica
- **Momentum de corte transversal en cripto:** se documenta por flujo minorista y difusión lenta de información.
- **Por qué importa:** la cartera V2 va camino a capital real. Su confirmación externa más fuerte (t 3,72) es la sospechosa de sesgo.
  Medirla bien cambia el tamaño de posición que se justifica.

## 2. Cómo podría refutarse
- **Regla de decisión, fijada antes de correr:**
  - Si con el universo completo el L/S 32m a 20 bps tiene `p_una_cola > 0,05`, la confirmación spot pre-2021 queda **INVALIDADA**.
    Entonces la evidencia externa de V2 se reduce al HOLDOUT A5 solo (t 1,80, p 0,036).
  - Si `p ≤ 0,05`, la confirmación **SOBREVIVE**. Se reporta el nuevo `z_Stouffer` con el t corregido.
- **Siempre:** se publican ambas corridas (original y universo completo), lado a lado.

## 3. Contador
- 1 prueba (re-medición de integridad) en `TRIAL_REGISTRY_GLOBAL.jsonl`, campaña `cripto_pre2021_universo_completo_20261206`.
