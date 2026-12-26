# Puntos ciegos: auditoría adversarial del árbol `fichas`

Estado: INFORME DE SUBAGENTE (2026-12-24). Insumo de `EXPLORACION.md`; propuestas sin aprobar.

Fecha: 2026-12-24. Rutas relativas a `fichas`.
Scripts: `agentes/ciegos/`.

**Alcance de los datos.** Todos los resultados que calculé son DESC. `orb.py` corre la regla del repo tal cual, que usa precios anteriores de cualquier bloque para ATR y contextos, sin calcular ganancias fuera de DESC. Los Sharpe de REP que cito son los ya publicados en los `RESULTADO.json`. Para el punto 1 bajé velas diarias públicas de Binance de febrero y marzo de 2026 y miré sólo los días indicados, que son DESC.

**Conclusión.** No encontré un error de futuro que fabrique alguno de los resultados de la lista. Lo que puede hacer cambiar decisiones es la concentración del combo cripto, el significado de «sin ventaja» en la cuenta y la poca potencia de las lecturas.

## Hallazgos, de mayor a menor

### 1. El combo cripto depende de una sola moneda en tres días. CONFIRMADO
- Qué: en DESC suma 90,4 % a 1x en 942 días. Los días 22, 25 y 28 de marzo de 2026 aportan +12,9, +9,5 y +6,6 %: 28,9 puntos, el 32 % del total. Esos días SIRENUSDT subió 145, 103 y 107 %; ninguna otra moneda del universo del mes pasó de 16 %.
- El 24 de marzo, con SIREN −57 %, el combo perdió 5 %.
- Con el 8 y el 10 de febrero (PIPPINUSDT +51 y +43 %), cinco días hacen el 44 % del total.

| Combo, DESC | Sharpe | Suma % | t mensual |
|---|---:|---:|---:|
| Todo | 1,46 | 90,4 | 1,73 |
| Sin los 3 días de SIREN | 1,12 | 61,5 | 1,48 |
| Sin esos 3 ni la caída del 24 | 1,22 | 66,5 | 1,58 |
| Sin los 5 mejores días | 0,94 | 50,7 | 1,24 |
| Sin 2026 | 0,72 | – | – |

- Por año: 2022 −7,9 %; 2023 +28,9; 2024 +11,3; 2025 +0,2; 2026 +58,0 en 117 días.
- Reparo a mi propia prueba: quitar los mejores días siempre baja un Sharpe. Lo relevante es que tres salen de una moneda chica en siete días.
- La atribución a SIREN sale de cruzar la serie con los precios. No pude reconstruir los pesos: faltan los paneles locales.
- Dónde: `tools/cripto_prop_hyro_20261215.py:88` pone tope por moneda (12,5 %) sólo a los cortos de la pata de 4H. No hay tope para compras. `RESULTADO.md` avisa que 2026 aporta 63 %, pero ninguna nota nombra a SIREN.
- FC84 casi no depende de esto: Sharpe 2,10 con todo y 1,94 sin los tres días; positivo los cinco años. Por estabilidad es mejor candidato, aunque se eligió mirando DESC.
- En la cuenta de HyroTrader con media ventaja casi no cambia (P de cobrar 0,50 con y sin esos días), porque el simulador vuelve a escalar la volatilidad.
- Arreglo: informar aporte por moneda y por día en toda cartera de sección cruzada, y probar la regla con tope por moneda en los dos lados antes de leer REP.

### 2. «Sin ventaja: cobra 36 %» no quiere decir operar al azar. CONFIRMADO por lectura; tamaño ESTIMADO
- Dónde: `docs/research/panorama_20261224/plata.py:11` y `edgelab/propfirm/cuenta.py` (`evaluar`). Restan la media del **neto**: el caso «cero» ya cubre todos los costos. Además `p_retiro12` cuenta recompras sin límite dentro de los 12 meses.
- Quien no tiene ventaja pierde el costo. Con T+R+Z, 1 pb de costo vale unos 0,28 de Sharpe; 1,75 pb, cerca de 0,49.
- Medido con una serie sintética calibrada al caso de 1 % (`cta.py`; la serie real no está en esta máquina):

| Sharpe neto | Cobra en 12 m, con recompras | Una sola evaluación |
|---:|---:|---:|
| 1,12 (mitad de la ventaja) | 0,76 | 0,53 |
| 0 (el «sin ventaja» actual) | 0,40 | 0,24 |
| −0,49 (bruto cero) | 0,25 | 0,14 |
| −1,00 | 0,13 | 0,07 |

- Esto explica buena parte de la distancia con el 7 % público, sin que el simulador tenga un error de reglas. La población y las reglas siguen siendo distintas.
- Consecuencia: neto 12 m sin ventaja pasa de unos +1.600 USD a cerca de −100. La afirmación «aun sin ventaja se gana» no se sostiene. Con el tope propuesto de dos evaluaciones, la tabla del panorama (recompra libre) promete de más.
- Arreglo: agregar la columna «bruto cero» y un tope de evaluaciones igual al que se va a comprar.

### 3. Las lecturas de REP casi no pueden confirmar una ventaja real. CONFIRMADO (cálculo)
Potencia con aproximación normal (`pot.py`). Meses de REP: 18 desde 2018 y 38 desde 2008.

| Sharpe verdadero | REP 18 m, p < 0,10 | REP 18 m, corte LORD 0,011 | REP 36 m, p < 0,10 | REP 36 m, LORD |
|---:|---:|---:|---:|---:|
| 0,6 | 0,29 | 0,06 | 0,40 | 0,11 |
| 0,8 | 0,38 | 0,10 | 0,54 | 0,18 |
| 1,0 | 0,48 | 0,14 | 0,67 | 0,29 |

- ORB con contexto: si quedó la mitad de la ventaja (Sharpe cercano a 1,3), la chance de pasar p < 0,10 era 62 % y la de pasar 0,011, 24 %. «No llegó» no es «falló».
- Forja: el filtro que mata es el t ≥ 3 final, no las etapas. Con unos 86 meses, una regla de Sharpe 0,6 lo pasa 8 % de las veces y una de 0,8, 20 %. Los cortes de ¼ y ½ sólo agregan 7 % y 20 % de pérdida en los casos plantados. Cero hallazgos es compatible con muchas ventajas chicas.
- Los fracasos con Sharpe cercano a cero o negativo en REP (banda NQ 0,04; caída ES −0,26; canasta de 4 patas −0,07) sí informan: con Sharpe real 0,8 y 38 meses, salir en cero o menos pasa 8 % de las veces.
- Arreglo: nombrar «sin potencia» aparte de «no replica» también en los resúmenes, y juntar patas en una sola lectura en vez de gastar una por pata.

### 4. Tres apuestas de índices dependen de pocos días. CONFIRMADO
Las rehíce por separado con `edgelab.sdk.senales.cargar`, costos de micro y cuatro índices (`ind.py`). Una sola sesión, DESC 2008–2026, Sharpe mensual.

| Regla | Días | Neto | Sharpe | 2018+ | 2022+ | Parte de los 5 mejores días | Sharpe sin ellos |
|---|---:|---:|---:|---:|---:|---:|---:|
| IBS < 0,10 con límite 0,25 U | 296 | +0,184 R | 0,72 | 0,50 | 0,43 | 41 % | 0,41 |
| IBS < 0,3 con miedo (pariente de PÁNICO) | 258 | +0,146 ATR | 0,87 | 0,57 | 0,30 | 40 % | 0,64 |
| Noche arriba y día abajo | 215 | +0,119 ATR | 0,55 | 1,05 | 0,81 | 67 % | 0,25 |

- Las tres existen y no salen de un error, pero lo reciente de las dos primeras es más flojo que el total.
- Los cuatro mercados son casi una operación: las 648 operaciones del límite son 296 días. En RTY el límite da −0,03 R (83 operaciones): la ventaja es de ES, NQ e YM.
- Noche/día es la más frágil: mi versión de una sesión da t 1,9.
- El pariente de PÁNICO no depende de entrar a las 18:05: a las 20:00 da +0,135 y a medianoche +0,141. Se puede evitar la reapertura, que tiene la peor punta.
- Diferencias con lo publicado: mi unidad y mi ATR no son idénticos y usa sólo días DESC; no son una réplica exacta.

### 5. REP del IBS leído muchas veces; pruebas nuevas sin contar. CONFIRMADO
- Hay al menos siete lecturas de REP de variantes IBS sobre los mismos días (límite «toca» y «atraviesa», sesión siguiente, freno 1,5, giro, reentrada, esperas). El 0,215 R con p 0,052 es una re-medición, no una prueba independiente. La nota original lo dice; la lista resumen no.
- `docs/research/TRIAL_REGISTRY_GLOBAL.jsonl` no crece desde el 2026-12-17. De 87 carpetas desde el 20-12, 79 no tienen ningún contador. Hay 18 `trial_shard.json` sin consolidar.
- Fuera de la cuenta: 43.486 bases reales de la forja por 5.461 variantes, unas 1.600 variantes de swing, 130 de V/ORB/PÁNICO y 91 de ORB rentable. El 997 no sirve como corrección por búsqueda.
- El HOLDOUT de la familia ORB figura gastado en `orb_a5_20261118` y sin abrir en otras notas. Tratarlo como gastado.
- Arreglo: que `explorar` y la forja escriban un renglón con carpeta, familia y número de variantes.

### 6. «Encaje» frena reglas por frecuencia, y su control no coincide con la regla. CONFIRMADO
- Dónde: `edgelab/research/encaje.py`, `verificar_medido` contra `evaluar`. Antes de medir alcanza con 100 operaciones en REP **o** potencia ≥ 0,5. Después de medir se exige siempre 100 operaciones y la potencia se ignora.
- Caso mínimo (`fin.py`): `swing_prop`, 5 por mes, potencia 0,6 → «ENCAJA»; medida con 90 operaciones esperadas → rechazada.
- De 68 reglas, 8 caen sólo por encaje: YEN_VOL (Sharpe 0,97, p 0,0006; 95 operaciones esperadas contra 100), REZAGO (0,75; 97), YEN_CHOQUE (0,68), RETROCESO_050U (0,89), TRAMPA_BAJISTA_30 (0,82) y otras tres de IBS.
- Matiz: todas fallan también el mínimo de 4 por mes, así que arreglar el «o» no cambia ningún veredicto actual. Las tres primeras eran candidatas de la canasta de 4 patas, cuya lectura conjunta de REP dio −0,07: no hay motivo para rescatarlas ahora.
- Arreglo: aceptar la potencia en `verificar_medido` y medir la frecuencia de la canasta, no la de cada pata.
- Ninguna regla se descarta sólo por costo, por costo adverso o por placebo. Ese filtro no tira nada por sí mismo.

### 7. La señal con `hora` tardía puede ver el futuro. CONFIRMADO, sin efecto en lo medido
- Dónde: `edgelab/sdk/senales.py:448` y `:454`; control en `edgelab/sdk/fichas.py:44`. El minuto desde el que se conoce la señal es fijo aunque cambie el parámetro `hora`.
- Caso mínimo (`causal2.py`): `RUPTURA_24H_NY` con `hora="11:00"` se acepta en una ventana que empieza 10:00 y, al alterar velas desde esa hora, cambia la señal en hasta 72 % de las sesiones. `DIA_EXTREMO` con `hora="15:50"` se acepta desde 15:31 y cambia 4 %.
- Las fichas medidas usaron la ventana correcta (11:00 con 11:00; 15:31 con 15:30). Nada que recalcular.
- Arreglo: que `desde` pueda ser función de los parámetros.

### 8. ATR viejo al empezar cada bloque DESC. CONFIRMADO, efecto sobre resultados sin medir
- `senales.cargar(sym, ("DESC",))` calcula ATR20 y percentiles saltando los meses sellados. El 45 % de las sesiones cae en las 20 primeras después de un salto. Ahí el ATR usado contra el rango real va de 0,59 a 1,85 (percentiles 10 y 90, ES); en tramos normales, de 0,65 a 1,40.
- Mete ruido, no futuro: tamaño y stops distintos de los que tendría la regla en vivo. Puede debilitar ventajas reales y hace que la regla explorada no sea exactamente la confirmada o la operada.
- El ORB y la forja calculan el ATR con todas las sesiones previas: no comparten este problema.

### 9. Corrimiento de un minuto. CONFIRMADO, efecto chico
- Las velas locales están marcadas por apertura: el volumen salta en la de 9:30 y la última es 16:59.
- `edgelab/forja/datos.py`, `_armar`, les resta un minuto. Su barra de las 9:30 es en realidad 9:31–9:35 (2024-07-17, NQ: coincide exacto en OHLCV). La primera vela de la rueda cae en la barra anterior. No mira el futuro, pero el rango de apertura pierde el minuto más importante.
- En el ORB, restarlo o no da 805 operaciones a 0,131 R o 785 a 0,130 R. No cambia nada.
- PLAUSIBLE: la copia de la forja en la PC del dueño puede tener otra marca. Conviene verificar la marca al cargar (pico de volumen en 9:30).
- `edgelab/research/catalogo_condiciones.py`, `resumen_sesiones`, supone marca de cierre: `p930` y los extremos de la noche incluyen la vela 9:30–9:31. Quien los use para entrar a las 9:30 mira un minuto adelante. `edgelab/research/filtros_masivos.py:213` y `edgelab/discovery/e0_canastas.py:77` los consumen; no medí si entran antes de 9:31.

### 10. COT en semanas con feriado. PLAUSIBLE, efecto chico
`edgelab/sdk/cot.py` y `docs/research/cien_ideas_20261222/motor.py` suponen publicación el viernes. En algunas semanas con feriado sale el lunes por la tarde, después de la sesión que ya lo usa. Hay unos 3,5 feriados federales por año entre miércoles y viernes. No verifiqué las fechas reales.

## Sospechas que probé y descarté
- **Cambio de contrato dentro de la noche del ORB.** Creí que ensuciaba la noche y el ATR. No: esa noche los datos empiezan a las 22:00 o 23:00, así que el salto queda entre sesiones. Al quitarlo no cambia ninguna de las 785 operaciones. La nota de K68 es correcta.
- **PÁNICO comprado en noches de cambio de contrato.** Mismo motivo por lectura: sin vela a las 18:05 no hay operación.
- **ORB reproducido** en otra copia del dato: 0,130 R contra 0,127 publicado; sin contexto, −0,075.
- **Límite del IBS llenado en el primer minuto.** Exigir que llene desde 9:31 o 9:35 no cambia el neto por operación en ES, NQ e YM.
- **Señales causales.** Alteré las velas desde el minuto declarado en las 22 señales con datos locales: ninguna mira su propia sesión. La prueba altera las velas; la tabla de sesiones (`M.S`) sólo la alteré en tres, el resto lo revisé por lectura. No pude probar COT, IV_NASDAQ, JAPON_COMPUESTO, VOL_SURFACE, COMBINADA, TEMPORADA_NKD, DESINFLE_VOL ni CHOQUE_SPY.
- **Universo cripto.** Se arma con el volumen de los 30 días previos al mes e incluye monedas dadas de baja. El funding se cobra a la posición previa. No hay supervivencia evidente.

## Correcto por lectura
VIX, SKEW y opciones de la víspera; exclusión de empalmes en fichas; límite que debe ser atravesado; stop antes que objetivo; stop con hueco a la apertura; partición DESC; ajuste de saltos en `swing_y_canastas`; contextos del ORB conocidos a las 9:30.

## ¿Hubo descartes injustos en la sección D?
- **Intradía de sólo precio: bien descartado.** El costo no actúa como filtro único en ninguna regla.
- **ORB: mal descrito si se lee como fracaso.** Es «sin potencia».
- **Forja, 14,1 M de celdas igual al placebo:** prueba que esa búsqueda no distingue ventajas chicas, no que no existan.
- **YEN_VOL y REZAGO:** cayeron por frecuencia, no por evidencia, pero la canasta conjunta falló en REP.

## Sin medir
T+R+Z con sus operaciones reales, caída dentro de la hora de las altcoins, pesos por moneda del combo, SKEW25 y put/call (faltan las cadenas de SPY) y efecto del ATR viejo sobre cada ficha.
