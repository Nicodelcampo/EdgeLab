# CRIPTO_BUILDER_FLUJO_V2: Builder Cripto de Flujo v2 sobre Simulador Realista K28 (pre-registro, 2026-12-05)

Estado: PRE-REGISTRO — EF2. Evalúa estrictamente `DESC` (`39m`) y `REP` (`12m`) sobre `226` perpetuos Binance USDT-M PIT (`2021-01 → 2026-09`); `HOLDOUT A5` (`18m`) y sesiones `>= 2026-10-01` permanecen estrictamente SELLADOS (`NaN` / excluidos). Familia nueva `CRIPTO_BUILDER_FLUJO_V2` (padres `CRIPTO_BUILDER_FLUJO`, `CRIPTO_ORDERFLOW_PIT`, `CRIPTO_MICROESTRUCTURA_PIT`, `CRIPTO_BINANCE`). **Pruebas:** `2` (`V2_WF_FAMILIA_NET` y `V2_ENS_FAMILIA_NET`) en `binance_taker`, BH `q <= 0,10`.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- Pedido del usuario (2026-12-05): construir en conjunto las mejoras al builder cripto y un simulador realista para cripto (sin mandar a forward ni abrir holdout).

Cambio respecto a falla previa: corrige los 3 defectos medidos en `CRIPTO_BUILDER_FLUJO` v1 (`WF 0,55` / `ENS REP -0,19`), evita las señales OI semanales estériles (`CRIPTO_OI_POSICIONAMIENTO`, `0/5` BH) y no usa carry puro (`F-CRIPTO-FUNDING-CARRY-PIT`, `NO_REPETIR`).
- Específicamente: (1) elimina la inversión de signo al multiplicar z-scores centrados en cero (`B4`/`B6` de v1) usando únicamente magnitudes `>= 0` (`log1p(cnt_14/cnt_60)`, `rank_pct` de ticket); (2) sustituye el filtro greedy `|corr| < 0,70` por selección por 3 familias económicas (`OFI_TAKER`, `EFF_ACTIVITY`, `XSMOM_FLOW`); (3) reemplaza la suma ingenua de PnL por **`Signal Netting` (`W_net`) evaluado en `edgelab/cripto_simulador.py` (calibrado K28)** con spread dinámico por `ADV20`, impacto `sqrt(USD/ADV20)`, modelo conservador `Post-Only` (`atraviesa`) y riesgo intradía (`H/L`).

Antecedentes:
- `python tools/antecedentes.py "cripto simulador builder flujo netting post only" --familia CRIPTO_BUILDER_FLUJO_V2`
- `docs/research/cripto_builder_flujo_20261205/RESULTADO.md` (`B7` `1,23`, `B8` `1,06`, `WF 0,55`, `ENS REP -0,19`).
- `docs/research/cripto_builder_flujo_20261205/BROKERS_Y_ORDENES_LIMITE.md` (tarifas Binance BNB / Hyperliquid / Lighter y `F-SELECCION-ADVERSA-PASIVA`).
- `docs/research/cripto_microestructura_20261128/RESULTADO.md` (`CM4_Flow_Efficiency_14d` DR Sharpe `1,38`).
- `docs/research/cripto_ofi_20261127/RESULTADO.md` (`OFI1` DR Sharpe `0,91`).

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v6 — §0–§9:
- K28: `edgelab/cripto_simulador.py::simular_cartera_cripto` registrado en `config/simuladores_baseline.json` y calibrado contra `_pnl`, `30` caminatas aleatorias y custodia terminal en `tests/research/test_cripto_simulador_y_builder_v2.py`.
- K34: 5 perfiles explícitos (`binance_taker`, `binance_bnb_postonly`, `hyperliquid_postonly`, `lighter_postonly`, `stress_40bps`) más curva de capacidad `$10k..$2M` y penalidad del `-30%` en delisting.
- K36: causalidad estricta por prefijo, neutralidad en dólares y ausencia de inversión de signo verificadas en pytest.
- K51/K32: pre-registro committeado antes de contar `2` pruebas en `TRIAL_REGISTRY_GLOBAL.jsonl`; `HOLDOUT A5` (`18m`) y `>= 2026-10-01` sellados (`NaN`).

Potencia previa: no abre `HOLDOUT A5`. Sobre `51m` útiles (`DESC 39m + REP 12m`), `SE = √(12/51) ≈ 0,485` y MDE (`80%`) `≈ 1,21` (`~37m` OOS en WF, `SE ≈ 0,57`, MDE `≈ 1,42`). Resultados positivos por debajo de MDE quedan para seguimiento técnico y optimización de ejecución sin pasar a forward ni abrir holdout.

Diagnóstico de mecanismo: catálogo limpio de `12` candidatos (`3` familias × `4` reglas sin inversión de signo, `Stag5d` / `Stag10d`, universo PIT `top-20` con histéresis `25`, ex-TradFi, neutral USD, `max_w = 0,20`) evaluados exclusivamente a través de `2` procesos neteados (`BH q <= 0,10` en perfil conservador `binance_taker`):
1. `V2_WF_FAMILIA_NET`: walk-forward mensual causal (`DESC < m`, `min_train_m = 12`, mejor estable `> 0,20` Sharpe por familia), combinando `W_wf_net` antes de simular y contrastado contra `20` placebos de signo mensual (`p_placebo_wf`).
2. `V2_ENS_FAMILIA_NET`: ensamble por familias entrenado en `DESC (39m)`, congelado en `REP (12m)`, simulando `W_ens_net`.

Se reportan: Sharpe/`t`/`p`/`q_BH` en `DESC`, `REP` y `DESC+REP` bajo `binance_taker`, ahorro exacto de `Signal Netting`, comparativa en `binance_bnb_postonly`, `hyperliquid_postonly`, `lighter_postonly` y `stress_40bps` (`% fill maker`, `bps RT` efectivos), curva de capacidad `$10k..$2M`, riesgo intradía (`max_squeeze_usd`, `mdd_intradia_usd`) y correlaciones contra `CM4`, `OFI1` y `XSMOM`.

## Justificación económica
Los tres bloques que mostraron filo económico genuino en cripto PIT —desequilibrio agresor (`OFI`), eficiencia direccional ponderada por actividad (`CM4`/flujo firmado) y momentum transversal ajustado por volatilidad (`XSMOM`)— se benefician operativamente de dos mecanismos reales: (1) netear pesos (`Signal Netting`) cuando distintas familias toman lados opuestos en el mismo activo, evitando pagar doble rotación; y (2) ejecutar rebalanceos escalonados `Stag5d/10d` con órdenes `Post-Only` y fallback `TWAP-Taker` para capturar spreads sin incurrir en selección adversa gratuita.

## Cómo podría refutarse
- Ni `V2_WF_FAMILIA_NET` ni `V2_ENS_FAMILIA_NET` alcanzan `q_BH <= 0,10` bajo el perfil realista `binance_taker`, o `REP <= 0` o `p_placebo_wf > 0,10`.
- El simulador muestra que el supuesto ahorro `Post-Only` desaparece tras descontar la selección adversa (`atraviesa`) y la caída al fallback `TWAP-Taker`, o que el impacto de mercado destruye el Sharpe a partir de `$100k–$500k`.
- Ninguno de los ensambles neteados mejora la relación Sharpe / drawdown / capacidad respecto a `CM4` individual en el mismo simulador.
