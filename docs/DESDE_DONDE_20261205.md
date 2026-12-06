# EdgeLab — Punto de Partida Integrado ("Desde Dónde", 2026-12-05)

Estado: VIGENTE — mapa único de arranque para Nico y cualquier sesión (Antigravity o Claude local).  
Referente: `docs/ESTADO_VIVO.md`, `docs/cartera/EDGES_PROBABLES.md`, `config/modules.json`, `config/bloques_estado.json`.

---

## 1. Arquitectura conectada (end-to-end)

```
Datos sellados (M1NT8 + K68 roll + K34 costos + Holdout A5 >= 2026-10-01)
   │
   ▼
Registro único de bloques (config/bloques_estado.json · edgelab/bloques_registro.py)
   ├── VALIDADO: GAT_IBS_DIARIO_LONG, SAL_SL_TP_ATR_DIR, SAL_TRAILING_ATR_DIR, SAL_HORIZONTE_EOD, SAL_N_SESIONES
   ├── CANDIDATO: SQX STOP + AlgoCloud ORDERS STOP / SCORES / ENTRY_BO / ENTRY_VOL / FILTER_SEAS
   └── RECHAZADO (bloqueado): GAT_IBS_EXTREMO_LONG, GAT_REBALANCEO_TOM_LONG, GAT_REV_DIA_DIARIO_LONG, EXIT_TECNICA, H1_GENERICO_FUTUROS
   │
   ├──► 1) SQX MOTOR_BUILDER (H1 EURUSD/USDJPY/XAUUSD, techo <= 2011-12-30, 20 nulos/símbolo)
   ├──► 2) Mini-Builder STOP v4 (catalogo_bloques_v4_stop.json · bloques_stop.py, K28/K40, friccion/R <= 0,08, prop sin_overnight)
   └──► 3) MetaSimu Futuros D1 puro (0 H1 · bloques_transferidos.py: SQX STOP D1 + AlgoCloud SCORES + nativos) & ETFs (V3-T)
   │
   ▼
Validador de procesos causal por orígenes anuales (tools/proceso_generador.py · edgelab/metasimu/validador_proceso.py)
   │
   ▼
Libro de Evidencia (tools/vias_rentabilidad.py --sync-resultados) ──► EDGES_PROBABLES.md
   │
   ▼
Operación y Forward mensual congelado (tools/forward_mensual.py + e-proceso + TERMINAL >= 2026-10-01)
```

---

## 2. Los 4 frentes con utilidad real (rentabilidad, diversificación e información)

1. **Vía operativa ya `PROBABLE` (sostener forward, cero backtest nuevo sobre historia gastada):**
   - `CARRIL2` (`P=0,98`, resistió roll K68), `OFI` (`P=0,91`), `CM4` (`P=0,91`), `MACRO_RP` (`P=0,89`).
   - `MOTOR_V2 / V3-T` en ETFs (`P=0,86`, pendiente recalibrar K69 y decidir relanzamiento HOLDOUT A5).
2. **Cierre limpio de `SQX MOTOR_BUILDER` (`EURUSD` 21/21, `USDJPY` y `XAUUSD` en curso):**
   - Única validación confirmatoria limpia en `REP` fuera de índices EE.UU. Mantener ciego `2012+` hasta cerrar `XAUUSD`.
   - `MNQ_RTH_Gap_ATR_Template.sqx` reservado para fase prop posterior (cumple `F-LUCID-SIN-OVERNIGHT`).
3. **Fábricas nuevas ya conectadas y calibradas K28 (listas para pre-registro propio):**
   - **Mini-Builder STOP v4:** apunta a alta frecuencia con fricción acotada (`friccion/R <= 0,08`), ejecución `STOP` intrabarra K40, opción `sin_overnight` y selección por estabilidad temporal (`bloques_stop.py`) validada contra placebos de dirección en `proceso_generador.ops_de_mini_builder_stop`.
   - **MetaSimu Futuros D1 conectado (`0` reglas H1):** elimina la pérdida por fricción H1 de `METASIMU_FUTUROS` e incorpora reglas `SQX STOP D1`, `AlgoCloud SCORES` cross-sectional y bloques nativos sin duplicar `IBS`.
4. **Frentes ortogonales en reserva ("en la oscuridad" de `AUDITORIA.md`):**
   - **Cripto no-OHLC (`OI + Top-Trader L/S` en Binance, ítem J):** fuente ortogonal a `OFI/CM4/TradFi` con historia limpia.
   - **Piezas prop puntuales (`LUX-IMB` stop amplio ítem G + `RQ5+RQ6` en `ES+NQ` ítem H):** alta frecuencia controlada bajo `F-STOP-GRANDE-FRENTE-A-FRICCION`.

---

## 3. Qué NO repetir (para no quemar crédito ni tiempo)

- No correr reglas H1 genéricas sobre futuros CME con fricción canónica (`METASIMU_FUTUROS`: `-0,61` a `-2,52` Sharpe).
- No usar salidas técnicas por indicador en tendencia (`EXIT_TREND`, `EXIT_MOM`, `EXIT_CDL` de AlgoCloud; `F-SALIDA-TECNICA-REGALA-LA-GANANCIA`).
- No rankear por `t` crudo en grillas masivas ni re-medir primas de índices de EE.UU. sobre años ya consumidos.
- En cada turno de trabajo: cerrar con `python tools/check_modules.py` y `python tools/cierre.py`.
