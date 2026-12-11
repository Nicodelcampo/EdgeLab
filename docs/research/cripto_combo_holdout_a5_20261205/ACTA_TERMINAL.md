# Acta — CRIPTO_COMBO en TERMINAL (>= 2026-10-01) y forward (2026-12-11)

Estado: ACTA DE APERTURA (committeada antes de lanzar). Autorizada por Nico en chat (2026-12-11: «si» a crear los datasets y correr).
North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`. Familia `CRIPTO_COMBO_HOLDOUT_A5`, cid
`CRIPTO-COMBO::terminal_forward`.

- **Regla congelada:** 50 % 1D `V2_ENS_FAMILIA_NET` + 50 % 4H `H4_ENS_SQUEEZE_CTRL` (pesos `ens_pesos_desc` de los RESULTADO.json de
  `cripto_builder_v2_20261205` y `cripto_builder_4h_20261205`), squeeze 0,125 / vol 0,35, capital 10.000 USD, mismo simulador y perfiles.
  Idéntica a `tools/run_cripto_combo_holdout_a5.py`; el kernel sólo extiende datos.
- **Datos:** `edgelab-cripto-pit-desarrollo` (caches < 2026-10-01) + `edgelab-cripto-terminal-sellado` (zips Binance UM 2026-10/11, bajados
  sin abrir por `tools/cripto_terminal_descarga.py`). Universo de oct/nov con el criterio pre-registrado (top-25 por volumen 30 días
  previos, ≥ 60 días cotizando), sólo volumen y fechas. Sólo se agregan días >= 2026-10-01: las monedas sin historia de desarrollo entran con sus días TERMINAL (rasgos con ventanas cortas; declarado).
- **Plan (K27):** `PLAN_TERMINAL.json` — e-proceso diario, efecto = media diaria del HOLDOUT A5 (ya fuera de muestra, sin encoger),
  ≈ 35 meses para decidir. La lectura de oct–nov es la **primera del forward**: informativa, no decide; el e-proceso se actualiza mes a mes.
- **Paridad previa:** el mismo kernel corrido localmente sobre septiembre (sólo desarrollo) reproduce la serie publicada antes de lanzar: **diferencia máxima 0,0 USD** en combo, pata 1D y pata 4H (2026-12-11).
- **Prohibido:** usar el resultado para cambiar pesos, perfiles, universo o costos, o relanzar con otra configuración.

## Decisión de Nico (2026-12-11): continuación de la apertura existente
El protocolo admite una sola apertura por familia y `CRIPTO_COMBO_HOLDOUT_A5` ya la tenía (`cripto_combo_holdout_a5_20261205`, plan fijo
n = 50 hasta 2026-09-30, cerrado). Nico eligió que el TERMINAL (2026-10-01 en adelante) sea la **continuación de esa misma apertura**,
leída con el e-proceso (válido ante miradas repetidas), no una apertura nueva ni un nombre de familia distinto. La línea nueva del
libro `HOLDOUT_VENTANAS.jsonl` lleva el mismo `cid`, `desde` 20261001 y el plan e_proceso de `PLAN_TERMINAL.json`. La regla del combo
no cambia (congelada en el commit ec058dfb0).
