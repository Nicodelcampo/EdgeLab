# SUBASTA_TESORO: la venta previa a las subastas no paga y la recuperación posterior es el fin de mes, no la subasta (resultado, 2026-12-11)

Estado: RESULTADO — EF3 pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (`2` pruebas, familia `SUBASTA_TESORO`, campaña
`SUBASTA_TESORO_20261211` en el registro global). Sólo sesiones **DESC** de A5 (`3060` sesiones); REP sin tocar; nada de HOLDOUT, EMBARGO
ni desde la sesión 2026-10-01 (filtro por tramo al leer el parquet y `assert` por sesión en cada vela y en cada evento).

Corrida: notebook privado de Kaggle `nicolasbuttaro/edgelab-subasta-tesoro-20261211`, **versión 2** (sin internet, un solo dataset
adjunto: `edgelab-nt8-m1-futuros`), texto generado por `tools/kaggle_subasta_tesoro_20261211.py` (md5 `601f4470224ad6756ccd55332e79b1c1`,
huella sha256 de lo copiado al puente verificada por el propio script al arrancar), `60 s`. La versión 1 se detuvo en el `assert` del
calendario (fecha final mal escrita a mano) **antes de leer un precio**; no produjo números. [RESULTADO.json](RESULTADO.json) es la
salida completa copiada del log; `EVENTOS.csv.gz` quedó en la salida del notebook (el proxy de esta sesión no deja bajarlo).

Unidad: retorno con tamaño por volatilidad (w = clip(0,10 / vol20, 0,25, 2)), en puntos básicos (pb) por evento; neto con la fricción
ida y vuelta base de `costos.py` (K33, spreads estimados). Con el tamaño por volatilidad de los bonos (w cerca de 2) la fricción media
por evento queda en ≈ 7,1 pb en ZN y ≈ 7,9 pb en ZB.

Cobertura: 616 rachas de subastas de cupón 2006-01 → 2026-09; ZN `3 004` sesiones DESC (339 eventos PRE, 314 POST), ZB `2 283`
(267 y 249). Sin precio de las 13:00: 3 sesiones en ZN y 1 en ZB. El resto de las rachas se pierde por caer fuera de DESC o por roll (K68).

## 1. Las dos pruebas (canasta ZN + ZB)
| Prueba | Fechas | Neto pb/fecha (t) | Bruto pb/fecha (t) | Placebo pb | Exceso sobre placebo (t) | Sharpe mensual | N efectivo |
|---|---|---|---|---|---|---|---|
| SUBASTA_PRE_CORTO | 339 | **−6,7 (−2,50)** | +0,7 (0,26) | −7,5 | +0,8 (0,22) | −0,68 (144 m) | 1,09 |
| SUBASTA_POST_LARGO | 314 | **+1,0 (0,30)** | +8,4 (2,49) | −7,3 | +8,4 (2,02) | +0,08 (144 m) | 1,09 |

Lectura en dos preguntas: SUBASTA_PRE_CORTO → pregunta 1 `NO_GANA` (Sharpe −0,677, t −2,35, IC90 [−1,11, −0,24] entero bajo lo útil
0,3; MDE 0,61), pregunta 2 `EXPOSICION` (p dirección 0,988, p momento 0,561), decisión **`DESCARTAR`**. SUBASTA_POST_LARGO → pregunta 1
`NO_CONCLUYENTE` (Sharpe 0,084, t 0,29, p 0,385, IC90 [−0,37, 0,56]; MDE 0,61), pregunta 2 `ACIERTO` (p momento 0,002, p dirección 0,399;
la exposición equivalente rinde 0,245, más que la regla), decisión mecánica con prior económico **`FORWARD_REGLA`**.

## 2. La separación fin de mes / resto (pre-declarada en «Cómo podría refutarse»)
| Pierna | Mercado | Neto pb fin de mes (n) | Neto pb resto | Bruto aprox. resto* |
|---|---|---|---|---|
| POST_LARGO | ZN | **+9,3 (87)** | −2,6 | ≈ +4,6 |
| POST_LARGO | ZB | **+4,6 (66)** | −0,7 | ≈ +7,2 |
| PRE_CORTO | ZN | +7,1 (13) | −5,9 | ≈ +1,2 |
| PRE_CORTO | ZB | +9,9 (5) | −9,8 | ≈ −1,9 |

\* Bruto aproximado = neto del tramo + fricción media del mercado; no es una medición por evento (el CSV de eventos no se pudo bajar) y
no tiene t.

El pre-registro dijo: «si SUBASTA_POST_LARGO sólo gana en las de fin de mes, es el fin de mes y no la subasta». Es lo que pasa: fuera de
los últimos 3 días hábiles del mes la pierna larga pierde neto en los dos mercados, y todo el exceso sale de las ventanas que terminan en
el fin de mes, donde los Tesoros suben por la extensión de los índices (F-TESOROS-FIN-DE-MES-PREMUESTRA).

## 3. Decisión (según el North Star y el pre-registro)
- **SUBASTA_PRE_CORTO: DESCARTAR.** No hay concesión vendible en la ventana de 24 h antes de la racha: bruto +0,7 pb (el signo contrario
  al paper) y neto −6,7 pb. Pasa a NO_REPETIR con esta forma de ventana.
- **SUBASTA_POST_LARGO: no entra al forward como mecanismo de subasta.** La decisión mecánica es FORWARD_REGLA, pero la cláusula de
  refutación pre-registrada aplica: el acierto de momento es el fin de mes. Fuera del fin de mes queda, como mucho, una recuperación bruta
  de unos 5–7 pb que no cubre la fricción de los futuros a esta escala (el caso «aparece bruto pero no neto» del pre-registro). No se
  propone la variante «sólo fuera de fin de mes» ni «sólo en fin de mes»: las dos se elegirían mirando esta tabla.
- **Lo que suma al libro:** evidencia descriptiva, solapada y no independiente, a favor de TESOROS_FIN_DE_MES, que ya está en forward con
  su regla congelada. No cambia su nivel: estos eventos comparten días con su forward.

## 4. Coincidencia con la ronda 2 (PR 211)
La ronda 2 del generador midió el mismo mecanismo el mismo día, en otra familia (`subastas_tesoro_20261211`, SUBASTAS_TESORO, 2 pruebas,
2011–2026, costos propios más livianos que `costos.py`): V1 corto antes + largo después NO_CONCLUYENTE con ACIERTO débil, dos tercios del
efecto en el fin de mes; V2 sólo corto NO_CONCLUYENTE cerca de cero. Las dos lecturas coinciden. Son **4 pruebas sobre una idea** y se
cuentan juntas. Esta corrida, con costo canónico, contesta la duda que quedó abierta allá: la parte fuera de fin de mes no paga
(ZN −2,6 pb, ZB −0,7 pb neto por evento), así que el forward de V1 no aporta nada propio fuera del forward de TESOROS_FIN_DE_MES.

Frecuencia: PRE 4,21 ops/mes, −0,003 R/mes (t mensual −2,47, 44 % de meses positivos); POST 3,91 ops/mes, +0,000 R/mes (t mensual 0,21,
50 % de meses positivos); 144 meses DESC. La exposición equivalente (el mismo lado todos los días DESC) rinde Sharpe 0,245 en la pierna
larga, más que la regla.

Diagnóstico de grilla: sin grilla. Dos reglas congeladas (hora de la subasta, ventana de 24 h, todas las subastas de cupón); el cambio
de diseño a rachas de todos los plazos se hizo antes de leer un precio, por potencia.

Episodios: PRE media −0,001 R (n 606), sin los 3 peores meses −0,001, sin los 3 mejores −0,001 (peores 2022-05, 2023-08, 2020-06);
POST media +0,000 R (n 563), sin los 3 peores +0,000, sin los 3 mejores −0,000 (peores 2021-03, 2024-12, 2026-07; mejores 2021-08,
2023-03, 2014-12). Ningún episodio explica el signo.

Canasta: N efectivo 1,09 en las dos piernas (ganancia de varianza 1,07 × y 1,02 ×), como anticipó la ronda 2 (ZN+ZB 1,07): juntar dos
bonos de la misma curva casi no suma potencia.

Aporte al referente: cierra con datos un mecanismo de oferta publicado (Lou, Yan y Zhang 2013) en la clase donde nace, con la cláusula de
refutación escrita antes: la venta previa no paga y la recuperación posterior es el fin de mes ya conocido. Deja una regla del generador:
un evento de calendario en bonos que cae cerca del fin de mes se separa del fin de mes antes de contarse como mecanismo propio.
