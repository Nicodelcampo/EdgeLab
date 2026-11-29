# META_SIMULADOR_EDGELAB_V2: apertura única del HOLDOUT A5 del motor configurado (pre-registro, 2026-11-29)

Estado: PRE-REGISTRO — **BLOQUEADO por K27** (potencia 0,22 con la mitad del efecto, 0,55 con el efecto completo, contra 0,8). No se
abre sin autorización escrita de Nico que levante K27 para esta apertura, como en `canasta_amplia_20261127/PREREGISTRO_HOLDOUT_CARRIL2.md`.
- La lectura está implementada: `python tools/metasimu_v2_holdout.py leer`, que se niega a correr con `AUTORIZACION_K27` vacío.
- North Star sha256 `16a108dfce2671b7a7c502d7db3eccdb71aabdca1cd1bd6bb7ea0f847d66e345`.
- **Etapa EF4** (confirmación en datos no mirados). **Familia:** `META_SIMULADOR_EDGELAB_V2` (su única apertura de HOLDOUT A5).
  **Pruebas:** 1 (la primaria; los secundarios no deciden).

Pedido de Nico (2026-11-29): «medí las correlaciones y pre-registrá la apertura del motor».

Antecedentes:
- `python tools/antecedentes.py "holdout meta simulador motor V2 P1 top10 fechado"`: la familia `META_SIMULADOR_EDGELAB_V2` (18 pruebas, sin
  desenlace del embudo) y sus padres `META_SIMULADOR_EDGELAB` y `METASIMU_BETA_TIMING`. Ninguna abrió holdout.
- `metasimu_v2_20261128/RESULTADO.md`: P1 fechado Top-10, 16 orígenes, 144 meses DESC+REP: total 0,85 (t 2,96), timing 0,59 (t 2,03).
- `vias_rentabilidad_20261129/CORRELACIONES.json`: el motor contra Carril 2 da −0,09 [−0,22; 0,05] y contra Macro RP 0,02; contra MVC1,
  0,49.

Lectura previa: LEER_ANTES_DE_CADA_CORRIDA v5 — §0–§8:
- K27: la potencia no pasa (ver abajo);
- K42: α de la familia, 0,05, sin reserva LORD++ abierta;
- K58: el universo V2 ya está alineado;
- K60: la máscara A5 se verifica en código;
- K62: los datos quedan congelados con sha256.

Potencia previa: con la serie mensual DESC+REP (16 orígenes, 144 meses): media 0,00204, sd 0,00828 (Sharpe 0,85). La lectura fija es de
**51 meses HOLDOUT** (2010-01 → 2026-09).
- Con la mitad del efecto (protocolo, la configuración se eligió entre protocolos): **potencia 0,22**; harían falta 408 meses.
- Con el efecto completo: **0,55** (102 meses).
- Con la media del posterior de `vias_rentabilidad` (0,37): ≈ 0,19.
- **K27 NO.** `PLAN_POTENCIA.json`.
- **Por qué igual se pre-registra.** La ventana HOLDOUT A5 es historia fija. Esperar no le agrega meses (lo nuevo va al TERMINAL), así que
  su potencia no va a subir nunca. La decisión real no es «abrir ahora o con más datos», sino «abrirla alguna vez o no».
- Leída como actualización bayesiana (`vias_rentabilidad`, §3 de TABLAS), reduce el desvío del posterior del motor ≈ 18 %. Es la prueba
  pendiente de más valor de información del libro, pero no confirma con la regla K27.

Diagnóstico de mecanismo: sin grilla. La configuración es única y está congelada abajo; no hay perillas que elegir.
- Ensayo en DESC+REP (`ENSAYO_DR.json`, mismo código que la lectura): reproduce el V2 publicado (0,853 / 0,585).
- Con 17 orígenes: 0,858 total, 0,601 timing.
- **Sin las familias de reglas de Carril 2** (D7, TOM, TURN_TUE, IBS): 0,551 total (t 1,95), 0,31 timing. **Un tercio del total y la mitad
  del timing del motor vienen de mecanismos de la familia Carril 2**, aplicados a otros activos y pesos (la correlación mensual con Carril 2
  es −0,09).
- Episodios: el timing por origen es positivo con t 2,41 (16 orígenes).

## Regla congelada
- **Universo:** el caché V2 del 2026-11-29, 56 series y 1.574 estrategias reales (`data/metasimu_cache/`). Los 57 archivos del catálogo y
  las barras quedan congelados con sha256 en `MANIFIESTO_DATOS.json`; si cambian, `leer` no corre.
- **Generador:** fechado simétrico (`null_kind == REAL`, `is_prior_sym`, `fechas_publicacion.habilitada(regla, origen)`).
- **Selección (P1):** en cada origen (1-ene de 2010 … 2026), las K = 10 estrategias con mayor t sobre los días DESC+REP anteriores al
  origen (`compute_col_stats`, mínimo 160 días), con pesos iguales.
- **Ventana de cada origen:** su año calendario (2026: hasta el 2026-09-30).
- **Retorno:** `r1` del motor V2 (costos y deslizamiento del V2, sin cambios). Se regenera con `generate_universe_v2` y debe coincidir con
  el caché en DESC+REP (diferencia ≤ 1e-5), o no se interpreta.
- **Meses leídos:** los 51 meses HOLDOUT A5 entre 2010-01 y 2026-09 (días con `a5_bloque == HOLDOUT`). Nada del EMBARGO ni del
  TERMINAL (≥ 2026-10-01).
- **Medida:** suma diaria agregada por mes, la misma que `_stats_4cols` del V2.

## Cómo se lee (decidido antes)
- **Primario: Sharpe total del motor en los meses HOLDOUT.**
  - **CONFIRMA:** t mensual de una cola ≥ 1,645 (α 0,05).
  - **NO_CONCLUYENTE:** 0 < t < 1,645. Se informa con la potencia que tenía, su IC y su efecto mínimo detectable (K65).
  - **EN_CONTRA:** media ≤ 0.
- **Secundarios (no deciden; se publican todos):**
  1. **Timing** (`r_timing`, nulo de exposición igual con 100 desplazamientos).
  2. **Sin reglas de Carril 2:** la misma selección excluyendo D7, TOM, TURN_TUE e IBS. El HOLDOUT A5 de Carril 2 ya se leyó el 2026-11-27
     (CONFIRMA, Sharpe 1,06) y quien diseñó esta apertura conoce ese resultado. Esta variante mide al motor sin esa información compartida.
  3. **Residuo contra Carril 2:** total del motor menos β × la serie canónica de Carril 2 en los mismos meses HOLDOUT; t del residuo y β.
  4. **Combinación declarada (modo exploratorio, Nico 2026-11-08):** Stouffer de DESC+REP y HOLDOUT, z = (2,96 + t_HOLDOUT)/√2. La
     probabilidad de azar de desarrollo es la del P1 fechado: t 2,96, p ≈ 0,0016.
- **Después de leer:** la evidencia se agrega a `vias_rentabilidad_20261129/LIBRO_EVIDENCIA.json` como muestra `holdout` con h = 0, y se
  vuelve a correr `tools/vias_rentabilidad.py`. La lectura nunca se usa para cambiar K, el protocolo, el universo ni los pesos.

## Justificación económica
- Un generador de reglas simples ya publicadas (reversión, calendario, tendencia y rotación entre activos), filtradas por su evidencia
  anterior y renovadas cada año, captura primas que cambian de lugar en el tiempo.
- La ventaja es de proceso: elegir dónde rinden hoy reglas conocidas, en 56 series de clases distintas.
- Su exposición a índices es baja (correlación −0,09 con Carril 2 y 0,02 con primas no-equity).

## Cómo podría refutarse
- **Media ≤ 0 en los 51 meses HOLDOUT (EN_CONTRA):** el motor configurado no tiene ventaja fuera de su desarrollo.
- **t < 1,645 (NO_CONCLUYENTE):** no lo mata. Con potencia 0,22–0,55 es lo más probable aunque el efecto sea real. Queda para el forward
  en papel y como actualización del libro.
- **Positivo sólo por las reglas de Carril 2** (secundarios 2 y 3 ≤ 0): la ventaja propia del motor no se distingue de Carril 2, ya
  confirmado. El motor no suma una vía independiente.

## Riesgos y datos faltantes
- **Potencia baja (K27):** el motivo del bloqueo.
- **Información compartida con el holdout de Carril 2,** ya leído: se controla con los secundarios 2 y 3.
- **Precios de Yahoo** bajados el 2026-11-29: el manifiesto los congela, pero pueden diferir de la copia de Antigravity (h 0,35 en el libro).
- **Sin control nulo en el holdout:** los NULO_SIM no se regeneran en la lectura, para no tocar más datos sellados que los necesarios.
- **Origen 2026:** suma 6 meses DESC+REP de referencia al ensayo, sin cambiar la regla de 12 meses.
