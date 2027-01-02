# Cripto: llevar CRIPTO_COMBO, FC84 y OFI a intradía

Estado: EXPLORACION (sólo DESC, 2022–2026; nada está confirmado).
**Respuesta: no conviene. La ganancia sigue estando dentro del día, pero cerrar y reabrir todos los días la paga entera en costo.** Queda una pista chica: RUPTURA_NY gana casi todo en días de funding bajo.

Variantes: 169. Son 78 declaradas en `LECTURA.md`, 20 controles, 52 posteriores al dato, 18 de una réplica de OFI mal hecha que se descartó y 1 repetida por un error mío (ceros en vez de vacíos en el funding). Aparte, 72 celdas del perfil por hora.
Costo ida y vuelta: 12 pb BTC/ETH y 20 el resto, más funding. Placebo: los mismos pesos barajados entre las monedas de la canasta.
Control: las series rehechas correlacionan 0,991 (COMBO) y 0,997 (FC84) con las publicadas; RUPTURA_NY sale idéntica (370 operaciones, +36,0 pb).

## 1. ¿A qué hora se gana?
A ninguna en especial. Son 24 horas de entre −2 y +2 pb, y el perfil de 2022–23 casi no se parece al de 2024–26 (correlación 0,03 COMBO, 0,26 FC84, −0,14 OFI). FC84 junta su ganancia de 00 a 12 UTC (10,0 de 11,1 pb), pero eso no paga 18,5 pb. Tabla: `PERFIL_HORA.csv`.

## 2. Entrar y salir todos los días
| Regla | Días | Ops/mes | Bruto pb (= costo de equilibrio) | Neto pb | Sharpe | Años + | Sin 3 mejores meses | p placebo |
|---|---:|---:|---:|---:|---:|---|---:|---:|
| COMBO, 00–24 UTC | 942 | 493 | 13,6 | −5,2 | −0,60 | 1/5 | −1,95 | 0,003 |
| FC84, 00–24 | 639 | 451 | 11,1 | −7,4 | −1,53 | 0/5 | −2,08 | 0,010 |
| OFI, 00–24 | 541 | 361 | 20,6 | +1,5 | 0,18 | 2/5 | −2,21 | 0,003 |
| COMBO, sólo BTC y ETH | 942 | 60 | 14,6 | +2,6 | 0,14 | 3/5 | −0,55 | |
| COMBO, 3 por lado de mayor peso | 942 | 182 | 18,4 | −0,2 | −0,02 | 1/5 | −1,30 | 0,003 |
| COMBO, límite a 0,25 desvíos | 686 | 247 | 25,2 | +6,5 | 0,53 | 3/5 | −0,36 | 0,037 |
| **Sólo monedas donde las tres coinciden, 00–24** | 489 | 147 | 39,1 | +20,8 | 1,29 | 3/5 | −0,43 | 0,010 |
| Lo mismo, con stop de 2 desvíos | 487 | 129 | 31,9 | +13,7 | 0,80 | 2/5 | −1,30 | 0,047 |

- La señal es real dentro del día (le gana al placebo) y se conserva 95 % del bruto del COMBO. Del neto, 0 %: el swing deja 8,5 pb por día y el intradía pierde 4,1.
- Recortar a cualquier tramo es peor: el bruto baja y el costo es el mismo. Los 21 tramos menores a 24 horas pierden.
- **«Las tres coinciden» no alcanza.** Conserva 55 % del neto de la misma canasta mantenida (Sharpe 2,36 sin cerrar). De 35 puntos, 29 son de 2026; SIREN aporta un tercio del bruto. Sin SIREN +8,2 pb; sin SIREN ni ETH +3,2.
- **Entrar en cada ruptura a favor de la señal no sirve** (−24 a +1 pb). Desde las 00 UTC las rupturas se devuelven.
- **La orden límite mejora, pero no por la señal:** comprar el retroceso en cualquier moneda da 32 pb brutos, y los pesos barajados 16. Con stop de 2 desvíos quedan +2 pb.
- **Funding:** las canastas cobran, no pagan: 0,9 a 1,5 pb por operación en 00–24 y 0 en tramos de 8 horas.

## 3. A qué costo empezaría a ganar (Sharpe según costo ida y vuelta, igual para todas)
| Regla | 4 pb | 8 pb | 12 pb | 16 pb | 20 pb |
|---|---:|---:|---:|---:|---:|
| COMBO 00–24 | 1,11 | 0,64 | 0,18 | −0,28 | −0,74 |
| FC84 00–24 | 1,45 | 0,63 | −0,19 | −1,01 | −1,84 |
| COMBO con límite | 1,72 | 1,40 | 1,08 | 0,75 | 0,43 |
| Las tres coinciden | 2,18 | 1,93 | 1,68 | 1,44 | 1,19 |

Con entrada y salida límite se llegaría a unos 4–8 pb, pero acá no se midió cuántas órdenes de las 00 UTC se llenan. El propio trabajo citado avisa que se llenan más las que van en contra.

## 4. ¿La señal diaria elige los días de RUPTURA_NY?
Las canastas, no. Con el peso COMBO a favor gana 12 pb y sin él 68; OFI y FC84 tampoco suman. Tras 5 días buenos del COMBO la ruptura no gana (1 pb contra 83): se compensan, y por eso combinan bien. Eso último se vio al revés de lo declarado.

Lo único que se movió a favor: **funding de ayer bajo su mediana de 30 días.**
| Desde 2022 | Ops | Ops/mes | Neto pb | Sharpe | Suma | Peor caída |
|---|---:|---:|---:|---:|---:|---:|
| Funding bajo | 137 | 4,4 | +69,4 | 1,49 | 47,5 % | −3,2 % |
| Funding alto | 125 | 4,0 | +1,7 | | 1,1 % | |
| Todas | 262 | 8,4 | | 1,29 | 48,6 % | −7,7 % |

- A favor: p placebo 0,006 (0,06 por los 10 filtros); a menor funding, más ganancia (98, 69 y 46 pb con cortes de 33, 50 y 67 %); el signo se repite en los 20 vecinos alcistas y en 2020–21 (58 contra 22, sólo 16 casos del otro lado).
- En contra: con todo lo mirado, q 0,90. Fuera del ancla de las 9:30 la diferencia baja de 68 a entre 5 y 43 pb y el Sharpe casi no mejora o empeora; medido con velas de 1 hora desaparece. En altcoins, 32 contra 17 pb brutos por operación, pero promediando por día ambos grupos dan negativo. En el lado bajista no hay efecto. 2026 da −2,4 %.
- Con COMBO, 2 partes a 1: Sharpe 2,00 contra 1,90 sin filtro. Es una mejora que no se distingue del azar.

## Límites
- Las velas de 1 hora cubren 79 % del peso de OFI (100 % en COMBO y FC84); la fila de OFI de arriba usa las de 4 horas. Con las de 1 hora daba +5,8 pb. «Las tres coinciden» tiene cobertura completa.
- Los pesos del COMBO vienen congelados y se calientan con toda la historia; sólo se usan y miden días DESC. FC84 y OFI se rehicieron sólo con días DESC.
- Funding diario repartido en tres cortes iguales. Las canastas y la ruptura se eligieron en estos mismos datos: todo es optimista.

## Qué sigue
No insistir con canastas cripto cerradas a diario: conviene mantenerlas (HyroTrader lo permite). En papel, anotar junto a cada RUPTURA_NY si el funding de ayer estaba bajo su mediana, sin filtrar.

Reproducir: `panel.py`, `medir1.py`, `medir2.py`, `medir3.py`, `medir4.py`, cada uno con una carpeta temporal como argumento; los dos parquet de 15 minutos van en la carpeta que la contiene.
