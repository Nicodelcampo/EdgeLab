# Pre-registro: agt_profundizacion_20261214 (`AGT_PROFUNDIZACION_20261214`, `3` pruebas)

Estado: PRE-REGISTRO
Fecha: 2026-12-14
Etapa del embudo: EF2/EF3 (`DESC` exclusivamente `< 2026-04-01`; lectura única de `REP` con regla congelada SÓLO si la prueba supera `BH q=0,10` + placebo en `DESC`; `HOLDOUT` y `TERMINAL >= 2026-10-01` intactos y sellados).
North Star sha256: `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v8 — revisado (§2 partición A5 sin tocar TERMINAL; §3 costos canónicos `edgelab.costos` + K33 explícito; §4/#11 lectura en dos preguntas y causalidad K61/K68).
Antecedentes: `memoria_activa`: NO_REPETIR=[F-AGT-LITE-M15-Y-PERFIL-SIN-VENTAJA, F-STOP-GRANDE-FRENTE-A-FRICCION, F-SQX-CATALOGO-NO]; `PISTA_VIVA`=[F-IBS-INDICES-TRANSFIERE-DESC, F-CRIPTO-COMBO-HOLDOUT-A5, F-PRE-FOMC-TRANSFER-CLASES].
Cambio respecto a falla previa: Frente a `F-AGT-LITE-M15-Y-PERFIL-SIN-VENTAJA` (que falló por usar filtro binario duro que recorta meses y salidas intradía forzadas 15:55 NY en M15 sobre índices US), aquí evaluamos exclusivamente reglas sin esos dos defectos: (1) modulación continua ex-ante sin apagar operaciones (`1.25x` en `vm_dir=-1`/`b`/`I`, `0.50x` en `vm_dir=+1`/`P`, `1.00x` resto) sobre `IBS < 0.10 -> > 0.50` (`ES, NQ, YM, RTY`); (2) `#36 Breakout Channels` (`12` velas `<= 2.0*ATR14`, `qvol >= 1.2x SMA20[1]` y taker imbalance real) en universo `Cripto 4H` (`15` majors `crypto_binance_pit_4h`, `6` velas = `24h`, neutralización dollar-neutral / BTC-beta y costos `0/10/40 bps`); (3) `#26 LAT Balance Ledge` 5 sesiones en futuros no-equity tendenciales (`GC, CL, 6E, 6B, HG, SI`) con horizonte **Swing 5 días** y stop `1.5*ATR20_prev` (K33 explícito dentro de `estimados_permitidos`).
Potencia previa: En ~144 meses de `DESC` (`ES/NQ/YM/RTY` y no-equity) y ~42+ meses `DESC` de Cripto `4H`, se esperan `120–1.000+` operaciones por prueba (`MDE ~ 0.25–0.40` en Sharpe mensual, bootstrap 2.000 réplicas).

## Justificación económica y cómo podría refutarse

- **Justificación económica:** (1) Un `IBS < 0.10` tras liquidación de valor (`vm_dir=-1` / `b`) refleja sobreventa genuina más fuerte que tras un día `P`; modular peso continuo captura el gradiente sin perder diversificación mensual. (2) Las compresiones de volatilidad con expansión de volumen taker en Cripto `4H` y rupturas de balance compuesto 5d en commodities/FX responden a flujos multi-día con menor impacto relativo de fricción (`F-STOP-GRANDE-FRENTE-A-FRICCION`).
- **Cómo podría refutarse:** Si en `DESC` Trial 1 no mejora `Sharpe`/`Ret/MDD` OOS frente al nulo barajado en bloques (`B=1000`); o si Trials 2 y 3 rinden `<= 0` neto bajo fricción estándar (`10 bps` fallback cripto / canónico+K33 futuros), se anulan bajo estrés (`40 bps` / adverso) o no superan su placebo de momento (`B=400`).

K68: excluye — saltos de empalme `roll_nt8` ajustados con `ajustar_m1_k68` antes de perfilar sesiones consecutivas; fechas `TERMINAL >= 2026-10-01` excluidas en todos los cargadores.
Diagnóstico de mecanismo: no aplica — 3 hipótesis prespecificadas congeladas sin grilla ni optimización sobre `DESC` o `REP`.
Pregunta 1: Corrección BH (`q = 0,10`) sobre 3 pruebas en `DESC`: `IBS_SIZING_CONTINUO_VM_SHAPE` (`ΔSh` y `ΔRet/MDD` vs `1.0x`), `CRIPTO_4H_BREAKOUT_CH_DN` (`10 bps` fallback y `0 bps` Post-Only) y `NO_EQUITY_LAT_SWING_5D` (neto K33 en `GC, CL, 6E, 6B, HG, SI`). Lectura única congelada en `REP` únicamente para las pruebas que ganen BH + placebo en `DESC`.
Pregunta 2: Exceso contra nulo barajado en bloques (`B=1000` para Trial 1) y placebo de momento (`B=400` para Trials 2 y 3), más correlación con `CARRIL2` / `CRIPTO_COMBO`.
Frecuencia: Esperada `4–25 ops/mes`; el reporte declarará operaciones totales, `ops/mes`, `R/op`, `R/mes`, Sharpe mensual (`IC90`), `Ret/MDD` y episodios (`3` peores/mejores meses).
