# LECTURA — vías para operar swing (25-dic-2026)

Carril EXPLORAR, sólo DESC. Qué dice cada fuente, qué manda y qué está vencido.

## 1. Reglas de cuentas: manda la web oficial de hoy
| Tema | Repo decía | Hoy (oficial) |
|---|---|---|
| FTMO dos pasos | 10+5, 5/10 fija, 580 USD | Igual en reglas. Precio en EUR: 89 / 250 / 345 / 540 (oferta 439) / 1.080 para 10K a 200K. Se devuelve con el primer cobro |
| FTMO Swing | igual que Standard | Sigue; desde 17-dic-2026, en «países seleccionados» 10+6 y 3 % diario. **La lista de países no se publica**: sólo se ve al pagar |
| FTMO un paso | 580 USD, consistencia sobre días positivos | 79 / 199 / 319 / 499 (oferta 399) / 999 EUR. Consistencia 50 % de la ganancia TOTAL desde 12-oct-2026. No se devuelve. Sólo Standard |
| FTMO Standard y la noche | «no deja pasar la noche» | Fondeada: sólo obliga a cerrar antes de pausas de MÁS de 2 h. Noche de semana en índices sí; fin de semana no |
| FTMO Instant | no estaba | 3 % / 10 % móvil dentro del día, 169 a 2.999 EUR, uno por persona |
| Hyro, retiro | «mínimo 5 %» | Se pide desde 25 USD; lo que pase de 5 % por pedido **no se paga** |
| Hyro, varias cuentas | no estaba | **Prohibido repetir las mismas operaciones en dos cuentas propias** (§10.2 b y e). Tope 400K en prueba y 200K fondeadas |
| Hyro Zero-Step | figuraba | No se vende más |
| Phidias Premium | futuros con noche | Prohíbe bots totalmente automáticos: sólo sirve a mano |

## 2. Resultados del repo: el más nuevo manda
| Tema | Manda | Reemplaza a |
|---|---|---|
| T+R+Z en US100/FTMO | `ftmo_us100_trz_20261223` (velas de US100, mínimo del día) | `ftmo_dos_fases_y_noche_dia_20261221` |
| COMBO en Hyro | `cripto_tope_moneda_20261224` (mínimos de 1 minuto) | `cripto_prop_hyro_20261215` |
| IBS y TEMPORADA en FTMO | `ftmo_swing_sin_swap_20261216` | `ftmo_swap_20261130` (salvo Carril 2) |
| Sharpe por estrategia y «esperado en vivo» | `curvas_top15_20261224/TABLA.csv` | cifras sueltas anteriores |
| PÁNICO | `devuelve_vs_panico_20261224` | — |
| Comisiones de broker | web de hoy | `BROKERS_Y_ORDENES_LIMITE` (5-dic) |

## 3. Contradicciones
1. **IBS_US2:** la confirmada usa rango 09:30–15:55; la boleta usa la sesión completa. Incidente abierto. Acá: la confirmada.
2. **TEMPORADA_INTL4:** 0,02 en DESC con swap de CFD; el 0,57 sin swap mezcla DESC y REP: no son comparables. Lo firme es que en CFD el costo (0,108 R) supera a lo que rinde (0,075 R).
3. **Sharpe grandes de DESC** (T+R+Z 2,27; FC84 2,46) contra «esperado en vivo» 0,5–0,7: se decide con MITAD.
4. Informe Antigravity de rotación: histórico, sin volver a correr; no se usa.
5. `cuentas_activas.json` (25-nov) está vencido.
6. **Residencia:** el repo no la declara. No supongo: se listan los países que excluye cada firma.

## 4. Lista cerrada de lo que se simuló
- **Series DESC:** IBS_US2, PÁNICO, PÁNICO+IBS, COMBO, COMBO+RUPTURA_NY 2 a 1, T+R+Z y T+R+Z con PÁNICO+IBS. En capital propio, además, Núcleo 3P y TEMPORADA (sólo hay serie con swap de CFD).
- **Cuentas:** FTMO dos pasos (5 %), Swing países (3 %) y un paso; Hyro un paso, dos pasos y Core; The5ers y FundedNext en 25K. Tamaños de 5K a 100K.
- **Ventaja:** medida, MITAD (decide), tres décimos (lo que el repo espera en vivo para T+R+Z) y CERO.
- **Rotación:** riesgo, cuentas, compra junta o escalonada, recompra, retiro, reinversión, tope por mes.
- **Golpes:** mitad de ventaja 3 meses; 1 de cada 5 cobros negado; firma que cierra al mes 9.
- **Comparación:** la misma plata en capital propio y mitad y mitad, a 12 y 24 meses.
- **No se simuló:** FTMO Instant (falta la consistencia sin reinicio); Hyro con cuentas copiadas (prohibido); mezclar firmas con billetera común; riesgo según distancia al piso (`cuenta.py` no lo tiene; ver F-RIESGO-SEGUN-ESTADO-DE-CUENTA-V2).
