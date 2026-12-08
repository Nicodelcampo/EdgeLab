# Auditoría de profundidad — exploración del marketplace SQX y auditoría de los 233 bloques AlgoCloud

Estado: VIGENTE — auditoría de resultados ya publicados (`EXPLORACION_DESC.md` del 2026-12-07 y
`algocloud_233_bloques_20261206/AUDITORIA_PROFUNDA_233_BLOQUES.md`). Reproducción sólo sobre sesiones DESC de A5; ningún
REP, HOLDOUT ni TERMINAL. No elige reglas ni agrega pruebas al contador: re-mide lo ya medido.

Fecha: 2026-12-08 · Herramienta: `tools/reproducir_gap_atr_marketplace.py` · Datos: `REPRODUCCION_GAP_ATR.json`

## Resumen

1. **El titular del frente 1 no se reproduce en R.** La continuación del gap en NQ (Sharpe neto 0,6–0,9) se mide en
   puntos. En R, la única configuración comparable (`DIR r0.0 k0.25 SL1.5`, mismo N) da +0,012 R por operación con t 1,50:
   Sharpe ≈ 0,4. El efecto se concentra desde 2020 (t 2,44) y es ≈ 0 o negativo en 2006–2019.
2. **El informe no es reproducible tal como está.** No hay script versionado que genere `RESULTADOS.json`. El parámetro
   `r` no significa lo que dice el texto: con brecha > 1·ATR de sesión salen 55 operaciones, no 655. No hay entrada en el
   registro global (K32).
3. **No hay contradicción con el motor de retiros prop.** `PROP_GAP_CONT_RTH__NQ` (entrada a mercado, brecha > 0,35 ATR)
   da negativo; la versión filtrada por brecha de esta reproducción (r 0,5, 340 operaciones) da ≈ 0 (t 0,43). Lo único
   con algo de señal es operar TODOS los días a favor de la brecha con entrada STOP, emparentado (corr 0,27, no idéntico) con la «continuación de la
   apertura desde 2020» que ya describe T en NQ.
4. **Sharpe y R con signos opuestos** en 15 de las 110 filas publicadas. Es la firma de medir en puntos sobre un precio
   que se multiplicó por 15 (NQ ≈ 1.700 → 25.000): los años recientes pesan 10× más.
5. **Los tiers de la auditoría de 233 bloques son a priori, y la medición del día siguiente los contradice**: los
   bloques «TIER_1_EXPLOTAR» ENTRY_BO/ENTRY_VOL dan mediana de Sharpe −0,60 en M15 (5/36 positivos) y +0,04 en D1
   (24/42, una moneda). Sólo NR7 se separa.

## 1. Gap ATR en NQ: reproducción en R

Regla según el informe, reimplementada con lectores y costos del repo (`leer_m1nt8`, `costos.friccion_rt_puntos`, ATR de
20 rangos de sesión previos como `motor_prop_retiros`). Sólo DESC de A5, 2006–2026-09.

| Configuración | N informe | N reproducido | R/op informe | R/op reproducido (t) | t en puntos | 2006–11 | 2012–19 | 2020–26 |
|---|---:|---:|---:|---|---:|---:|---:|---:|
| NQ DIR r0.0 k0.25 | 1.652 | 1.705 | +0,011 | **+0,012 (1,50)** | 2,27 | −0,011 | +0,011 | **+0,035 (t 2,44)** |
| NQ OCO r0.0 k0.25 | 2.712 | 2.777 | +0,003 | −0,001 (−0,08) | 1,78 | −0,028 | +0,001 | +0,022 |
| NQ DIR r0.5 k0.25 | 969 | 340 | +0,013 | +0,009 (0,43) | −0,18 | +0,006 | −0,012 | +0,032 |
| NQ DIR r1.0 k0.25 | 655 | 55 | +0,016 | −0,016 (−0,23) | −0,58 | | | |
| ES DIR r0.0 k0.25 | — | 1.671 | — | −0,015 (−1,72) | −0,22 | −0,039 | −0,024 | +0,020 |
| ES OCO r0.0 k0.25 | — | 2.719 | — | −0,023 (−3,44) | −0,82 | −0,043 | −0,032 | +0,007 |

Lectura:
- Donde el N coincide (`r0.0`), el R por operación también coincide (+0,011 contra +0,012). Lo que no coincide es el
  Sharpe: 0,88 publicado contra ≈ 0,4 en R. La diferencia es la unidad: en puntos, los últimos años dominan.
- La señal es «a favor de la brecha, todos los días, desde 2020». En ES aparece el mismo giro desde 2020 (+0,020), más
  débil. Es el patrón conocido de T (`m1_largo_20261117/RESULTADO_T_2020.md`: salto desde 2020 en NQ/ES/YM).
- Con filtro de brecha grande (`r ≥ 0,5`) no queda nada: N chico y t < 0,5. La «meseta» de 8/8 configuraciones positivas
  en NQ que muestra el informe es en puntos y con un `r` cuyo significado no está documentado.
- En el `OCO` publicado, largos y cortos tienen exactamente el mismo N (1.356 y 1.356). Es compatible con contar las dos
  patas cada día en lugar de cancelar la segunda; sin el script no se puede confirmar.

Diagnóstico de grilla: 7 configuraciones del informe por instrumento (2 instrumentos), sin selección propia; la única con
N comparable al informe es `r0.0`.

Episodios: el R de NQ `DIR r0.0` se reparte en tres períodos con signos −, +, + y crece con el tiempo; 2020–2026 aporta
547 operaciones con t 2,44. No lo sostiene un solo año (66,7 % de años positivos).

## 2. Sharpe en puntos contra R

| Frente | Filas | Signo de Sharpe ≠ signo de R |
|---|---:|---:|
| Gap ATR | 32 | 5 (todas ES/GC) |
| D1 swing | 42 | 8 |
| M15 RTH | 36 | 2 (NQ WR7: Sharpe +0,05 con −0,10 R/op; ES NR7: +0,23 con −0,024) |

Ejemplo: ES NR7 M15 figura tercero del ranking M15 con Sharpe +0,233, pero pierde 0,024 R por operación. Para una prop,
que dimensiona por riesgo, es una regla perdedora. Regla del proyecto (`MEDIR_EN_R_20261102.md`): rankings en R.

## 3. Los 233 bloques: tiers contra medición

| Categoría | Tier asignado | Medición (exploración del 07-12) |
|---|---|---|
| ENTRY_BO + ENTRY_VOL, M15 RTH | TIER_1_EXPLOTAR | mediana Sharpe −0,60; 5/36 positivos; sólo NR7 > 0 en NQ/YM/ES (y ES negativo en R) |
| ENTRY_BO + ENTRY_VOL, D1 | TIER_1_EXPLOTAR | mediana +0,04; 24/42 positivos (coin flip); NR7 lidera en NQ (0,56) y GC (0,43) |
| SCORES (cripto) | TIER_1_EXPLOTAR | `F-ALGOCLOUD-SCORES-CRIPTO`: correlación 0,71–0,84 con V2, momentum disfrazado |

- Los tiers son una clasificación por prior económico, útil para ordenar, pero no evidencia: el TIER_1 de rupturas
  intradía no tiene ventaja medida.
- Sobre el «hallazgo crítico» de `Shift=0`: `Close[0]` en una regla diaria que opera en la apertura siguiente **no** mira
  hacia adelante. Sólo hay look-ahead si se llena en la misma vela cuya información usa la señal. La regla correcta es
  «ejecución estrictamente posterior a la última barra usada», no «forzar Shift=1 siempre»; forzarlo atrasa un día reglas
  diarias válidas.
- NR7 aparece positivo en tres corridas independientes (D1 NQ/GC, M15 NQ y `PROP_NR7_STOP_RTH` en NQ 0,22, CL 0,31). Es el
  único bloque del paquete con indicios repetidos. Al ser compresión de volatilidad, el mecanismo es plausible
  (expansión después de rango estrecho). No está confirmado.

## 4. Frente 3 (cripto): mezclas

- Las mezclas (50/30/20, 50/25/15/10) se eligieron mirando DESC+REP: el +0,1 de Sharpe sobre V2 sola (1,54 → 1,65) está
  dentro del error de un Sharpe de 5,5 años (≈ 0,43).
- AC_S3 tiene correlación 0,71 con V2: agregarla al 20 % **baja** el Sharpe (1,48 < 1,54). Sólo AC_S5 (NATR negativo)
  descorrelaciona (−0,20), y sola no rinde (Sharpe 0,04). Mantener V2 + H4 como está; un incremento de mezcla necesita su
  HOLDOUT A5, como ya dice `F-ALGOCLOUD-SCORES-CRIPTO`.

## Qué queda y qué se hace

- **Gap ATR NQ:** emparentado con T pero **no es T** (medido después, revisión de sesgo del 2026-12-08: correlación diaria 0,27 con T
  en 2020–2026 DESC; 0,38 en los 503 días en que operan los dos, misma dirección 67 %). Tiene un componente propio. Su valor se juzga
  como pata adicional de la canasta T+R (aporte marginal con la correlación medida), con pre-registro y sin abrir holdout por el
  informe del 07-12. La primera versión de esta auditoría lo daba por igual a T sin haberlo medido.
- **NR7:** el único bloque AlgoCloud con señal repetida. Si se sigue, pre-registrar una sola especificación (NR7 STOP
  simétrico, NQ/GC/CL) y leerla en REP de A5.
- **Para toda corrida de Antigravity sobre SQX:** script versionado que regenere el JSON, ranking en R y registro global
  antes de correr (K32). Sin eso los números no son auditables.
