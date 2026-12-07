# Revisión de Claude del stack cripto y de las pautas de Antigravity (2026-12-06)

Estado: REVISIÓN — responde a `PAUTAS_AUDITORIA_Y_APLICACION_CLAUDE.md`. Pedido de Nico: «revisalo, y continuá indagando, profundizando
y mejorándolo para maximizar su retorno monetario esperado». Sin tocar el HOLDOUT A5 ni el terminal (≥ 2026-10-01).

## Veredicto corto
- **Operar V2_COMBO_UNIT (50 % V2 1D + 50 % V2 4H limpio), no el HÍBRIDO.** Es la cartera con el HOLDOUT A5 leído.
- **Su evidencia externa queda MÁS firme después de esta revisión:** la re-medición spot 2018–2020 con universo completo da Sharpe
  1,52 (antes 1,37).
- **Ejecutar con órdenes taker en Binance**, no con el re-peg post-only: según los propios números del autor, en Binance el re-peg
  cuesta más.
- **Tamaño:** empezar con bruto 0,5× del capital asignado y subir a 1× como máximo (≈ ¼ Kelly con Sharpe futuro de 1,0).

## 1. Auditoría (pautas §1)
| Pauta | Qué se hizo | Resultado | Decisión |
|---|---|---|---|
| 1. HÍBRIDO contra V2 | Bootstrap apareado por bloques de 21 días (2.000 réplicas) sobre las series del autor | DESC: ΔSh **−0,068**, IC95 [−0,24; +0,09], P(Δ ≤ 0) 0,82. REP: +0,11 [−0,24; +0,42]. Spot pre-2021: +0,11 [−0,11; +0,35]. Correlación 0,98 | El HÍBRIDO no le gana a V2 en DESC. Su ventaja aparece sólo en REP, el tramo que se miró al diseñarlo. **Quedarse con V2** (lo que la propia pauta pedía si no había significancia) |
| — Confirmación spot de V2 (sesgo de supervivencia) | Universo con los 707 pares USDT de Binance (181 con datos antes de 2021), regla congelada | Sharpe 1,52, t 2,48, p 0,007 (antes 1,37, p 0,013). Sólo 6 monedas reales del top-25 faltaban en la lista a mano | **SOBREVIVE.** Sospecha refutada (`cripto_pre2021_universo_completo_20261206`) |
| 2. Paridad de ejecución en alts de rango 11–25 | No se corrió: hace falta bajar 15m de alts medianas | — | Pendiente. Vale antes de pasar de canario a tamaño |
| 3. Bruto 1,00× y rotación | Banda muerta 0 / 0,01 / 0,015 sobre V2 en DESC (pre-registrada, 2 pruebas) | Mejor caso +0,02 de Sharpe (~+4 USD/mes cada $10k); rompe la neutralidad 4H (0,06 > 0,05) | **No se adopta.** La rotación no es la palanca (`cripto_deadband_v2_20261206`) |
| 4. Funding /6 en 4H | Lectura de `cargar_paneles_4h_pit` | Reparte el funding diario en 6 barras iguales; el cobro real es a 00/08/16 UTC. Sin sesgo en promedio salvo correlación entre posiciones y esos cortes | Aproximación aceptable. Verificación fina con funding de 8h: pendiente, baja prioridad |
| Motor mini (índices) | Lectura | La v1 (+1,31 R/op) ya estaba descartada por cruzar huecos entre meses; la v2 da +0,01 a +0,09 R/op | Correcto como está; no es operable por regla suelta |

## 2. Corrección a las pautas de ejecución (§3.1)
- **Contradicción con los números del autor:** la pauta propone Binance GTX con re-peg cada 15m como venue primario. Pero la tabla de
  `RESULTADO.md` del híbrido da para ese perfil un costo de **15,1 / 16,2 bps** (1D / 4H) y Sharpe 1,66. Taker simple: **13,6 / 13,5
  bps** y Sharpe 1,71.
  - El re-peg no llena el ~8 % y persigue el precio ~57 bps en esas ventanas. Eso se come el ahorro de comisión.
- **Recomendación:** ejecución taker en Binance (más simple, más barata medida, sin máquina de estados). Lighter (11,7 / 12,8 bps) es la
  única mejora medida, pero es un DEX nuevo: sólo con ≤ 25 % y después de la auditoría de profundidad en alts.

## 3. Tamaño para maximizar retorno compuesto (§3.2)
- **V2 a bruto 1× en DESC+REP:** retorno 48 % anual, volatilidad 30 %, caída máxima ≈ −25 % del capital.
- **Kelly según el Sharpe futuro supuesto:**

| Sharpe futuro supuesto | Kelly completo | Crecimiento con ¼ Kelly | Con ½ Kelly |
|---|---|---|---|
| 1,47 (el del holdout) | 4,9× | 47 %/año | 81 %/año |
| 1,0 (prudente: selección + cambio de régimen) | 3,3× | 22 %/año | 38 %/año |
| 0,7 (pesimista) | 2,3× | 11 %/año | 18 %/año |

- **Recomendación:** suponer Sharpe 1,0 para dimensionar. El bruto 1× actual ≈ ¼ Kelly. Arrancar el canario a 0,5× y no pasar de 1×
  hasta que el e-proceso confirme.
  - Por arriba de 1×, una semana tipo squeeze (peor caída intradía −4.337 USD cada $10k) se vuelve un riesgo de ruina real en perps.
- **La palanca de verdad es la cartera multi-frente,** no el apalancamiento cripto. Correlación −0,15 con Macro_MVC; Carril 2
  con HOLDOUT A5 leído.
  - **Pendiente:** revisar `run_cartera_multifrente_cripto_tradfi.py` (Sharpe 1,85 conjunto) con el mismo cuidado antes de escalar el
    riesgo conjunto.

## 4. Lo que falta para el dinero real, en orden
1. **Auditoría de profundidad y fills en alts de rango 11–25 (pauta 1.2).** Es la mayor incertidumbre de costo: el 13,5 bps se calibró en
   los 15 pares más líquidos.
2. **Shadow/paper 4–6 semanas con taker,** midiendo el costo real contra 13,5 bps.
3. **Canario a 0,5× bajo e-proceso** sobre ≥ 2026-10-01. La decisión de operar con dinero real es sólo de Nico.

Aporte al referente: confirma que la cartera cripto V2 resiste el chequeo de supervivencia más duro. Además descarta dos «mejoras» que no
suman (el HÍBRIDO y la banda muerta) y corrige la recomendación de ejecución con los números propios del autor. Así queda una regla
operable, más simple y con tamaño prudente.
