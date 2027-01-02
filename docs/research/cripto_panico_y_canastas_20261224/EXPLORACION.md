# Cripto: PÁNICO en BTC y ETH, y gestión de la canasta

Estado: EXPLORACION (sólo DESC; nada está confirmado).
Variantes: 24, fijadas en el código antes de mirar (8 de PÁNICO, 2 mezclas, 14 de gestión). La primera corrida de gestión salió mal (columna de funding equivocada) y se descartó; no se cambió ninguna regla después de verla.

## 1 y 2. PÁNICO
Señal del ES y del VIX al cierre; entrada 18:00 NY, salida 16:00 NY siguiente. En el ES la señal reproduce lo conocido (+0,24 ATR bruto, t 3,9, 220 días). Falta un motivo de miedo de los cinco (prima de opciones del QQQ).

| Prueba | Días | Bruto pb | Neto pb | t | p contra días al azar |
|---|---|---|---|---|---|
| BTC y ETH, 1 sesión, regla original | 65 | 59 | 44 | 0,8 | 0,13 |
| BTC y ETH, 1 sesión, VIX sobre 1,2 veces su media | 41 | 59 | 44 | 0,6 | 0,19 |
| BTC y ETH, 2 sesiones, regla original | 62 | 76 | 58 | 0,7 | 0,18 |
| BTC y ETH contra las otras monedas, 1 sesión | 65 | 10 | −25 | −0,8 | 0,51 |
| Lo mismo, 2 sesiones | 62 | −6 | −44 | −1,0 | 0,72 |

- Comprar tras una caída sin miedo da casi igual (32 pb netos): el miedo no agrega nada en cripto. Sin los 3 mejores días quedan 4 pb.
- La cobertura con altcoins no sirve: en esos días rebotan parecido o más, y se pagan dos patas.

## 3. CRIPTO_COMBO con la ruptura de Nueva York
942 días comunes, correlación −0,04. Cada pata llevada a igual volatilidad con la de todo el período.

| Cartera | Sharpe | Sin 2026 | Peor caída a 15 % de volatilidad |
|---|---|---|---|
| Combo solo | 1,46 | 0,72 | −13,4 % |
| Ruptura sola | 1,25 | 1,35 | −7,9 % |
| 2 partes de combo y 1 de ruptura | 1,90 | 1,36 | −11,0 % |
| 1 y 1 | 1,95 | 1,54 | −8,5 % |

p de no mejorar: 0,056 y 0,155. La ruptura se eligió mirando estos mismos datos entre 436 variantes: la mejora real será menor.

## 4. Gestión de la canasta
Motor de 4 horas, 10 pb por lado. Reproduce la serie publicada con correlación 0,994, pero con Sharpe 1,29 contra 1,46 (no investigué la diferencia); se compara todo contra ese 1,29.

| Regla | Sharpe | Placebo | p placebo | p no mejora |
|---|---|---|---|---|
| Sin gestión | 1,29 | | | |
| Volatilidad pareja | 1,29 | 1,21 | 0,38 | 0,44 |
| Mitad si perdió en 60 días | 1,42 | 1,19 | 0,13 | 0,26 |
| Mitad si las monedas se mueven parejo | 1,36 | 1,22 | 0,09 | 0,35 |
| Mitad con BTC bajo su media de 100 días | 1,42 | 1,23 | 0,07 | 0,22 |
| Mitad con BTC volátil | 1,35 | 1,21 | 0,23 | 0,37 |
| Mitad 5 días tras perder 5 % | 1,36 | 1,27 | 0,06 | 0,27 |
| Cortar la moneda que pierde 15 % | 1,52 | 1,35 | 0,25 | 0,18 |
| Cobrar la moneda que gana 30 % | 0,17 | 0,40 | 0,90 | 0,93 |
| No vender lo que subió 20 % en un día | 0,96 | 0,95 | 0,48 | 0,89 |
| No comprar lo que subió 50 % en 3 días | 0,79 | 0,88 | 0,65 | 0,97 |
| Beta cero contra BTC | 1,25 | | | 0,69 |
| Beta cero contra BTC y ETH | 1,22 | | | 0,75 |
| Sólo compras, cubiertas con BTC y ETH | 0,51 | | | 0,96 |
| Sólo ventas, cubiertas con BTC y ETH | 0,98 | | | 0,64 |

- Ninguna mejora se distingue de la suerte. Bajar exposición en momentos malos suma 0,06 a 0,13 en todas menos una, siempre por debajo de lo que se puede demostrar.
- Lo que sí es claro es lo que no hay que hacer: cobrar rápido la ganancia de una moneda. La ganancia viene de pocas monedas que corren mucho.
- La canasta ya es neutral a BTC (beta −0,02, correlación −0,04): cubrirla más sólo paga costo.
- Partirla en dos no ayuda: las dos patas juntas rinden más que cada una.

## Qué sigue
La palanca es sumar otra fuente de ganancia, no administrar monedas. Primero, en papel, combo y ruptura juntos con peso 2 a 1.

Reproducir: `bajar.py`, `medir.py`, `gestion.py` (la última necesita `data/cripto_tope_1m/pesos.pkl`, que escribe `cripto_tope_moneda_20261224/medir.py`). `VOL.csv`: VIX3M de FRED y VVIX de CBOE, hasta 2026-09-30.
