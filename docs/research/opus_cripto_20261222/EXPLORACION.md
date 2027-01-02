# Cripto: auditoría del 8H de Antigravity y candidato FC84

Estado: EXPLORACION (sólo DESC; nada está confirmado).
Variantes: 244 de mercado (14 auditoría, 152 componentes, 8 funding solo, 60 vecinos, 4 mezclas, 6 universo amplio) y 24 de cuenta (plan, volatilidad, freno).
Datos: velas 4H de Binance y funding, armados sólo con días DESC. Los indicadores se calientan dentro de DESC y por eso quedan 776 de 942 días para señales de 7 días y 669 para las de 14.

**Corregido el 2027-01-02 (K88):** con la historia entera FC84 da Sharpe 1,13, no 2,10. Ver `docs/research/camino_mas_rendidor_20270102/EXPLORACION.md`.

## Auditoría de K4H10 8H (Sharpe 1,37 TRIPLE / 1,56 FCARRY informado)
- Se reproduce: 1,28 / 1,41 con sus supuestos y calentamiento sólo-DESC (correlación diaria 0,88 / 0,87). No encontré futuro en la señal ni en el universo; sólo sale 2 días antes de cada baja de Bybit con la fecha real, que suele anunciarse antes (supuesto sin medir).
- Su "10 pb" es ida y vuelta: 5 pb por lado, menos que la comisión taker de Bybit (5,5). Con 10 pb por lado y deriva real de pesos: 1,04 / 1,18.
- Depende del horario. Su índice decide a las 04/12/20 UTC, no a las 00/08/16 que dice el informe. En 00/08/16, con esos costos, da 0,73 / 0,18. Congelarla como está escrita sería congelar la fase mala.
- No es neutral: el tope de 12,5 % por corto deja una exposición neta comprada de +6 %.
- Calienta los indicadores con precios de REP/HOLDOUT y así cruza bloques.
- En esos mismos días CRIPTO_COMBO tiene Sharpe 1,63: el 4H/8H de 7 días no mejora a la original.

## Candidato FC84 (elegido después de ver sus vecinos)
Puntaje 0,35 CM4 + 0,35 XSMOM + 0,30 OFI con ventana de 84 velas de 4H (14 días) + 0,5·z(−funding del día anterior). Seis tramos que rotan cada 24 h, uno cada 4 h: saca la suerte del horario.
- Sharpe bruto 2,40, neto 2,10 a 20 pb ida y vuelta, 1,81 a 40 pb. Anual a 1x 35,8 %: precio +33,8, funding +7,0, costo −5,0. Caída máxima −10,9 %.
- Años (%): 2022 +11,2; 2023 +13,9; 2024 +21,1; 2025 +11,4; 2026 +7,9. Sin los 3 mejores meses 1,67. Las 6 fases entre 1,86 y 2,14.
- Ejecutar 1, 2 o 4 horas tarde: 2,13, 2,13 y 2,12.
- 27 vecinos (L 70-98, K 5-7, funding 0,25-1): todos positivos, media 1,61, mínimo 0,96. Esa media es mejor expectativa que 2,10.
- Universo amplio 2021+: 1,92, pero 2026 sólo +0,7 %.
- p 0,00027, q 0,026 (244 pruebas); Bonferroni 0,066.
- Placebos: puntaje de ruido con igual persistencia, media −0,38 y p95 0,71 (60 sorteos). Funding barajado entre monedas, media 1,36 y máximo 1,76.
- Contra CRIPTO_COMBO en los mismos días (1,73): no se demuestra superioridad (p 0,31). Mezcla 50/50: 2,21 (p de no mejorar 0,09). Correlación diaria 0,50. IBS10 mensual −0,23.

## Cuenta HyroTrader (un paso, ventaja a la mitad, mínimos con velas 1H)
| Volatilidad | P(cobrar en 12 m) | Neto 12 m | Sin ventaja: P / neto | Peor caso simultáneo: P / neto |
|---|---|---|---|---|
| 15 % | 0,66 | 4.880 | 0,31 / −37 | 0,34 / −2.741 |
| 15 % + freno al −3 % | 0,70 | 6.546 | 0,31 / 671 | 0,34 / −1.954 |
| 20 % + freno al −3 % | 0,85 | 10.788 | 0,52 / 2.361 | 0,46 / −6.827 |

Freno: si la cuenta va −3 % en el día al cierre de una hora, cerrar todo hasta 00 UTC. Saltó en 0,2-0,4 % de los días: muy pocos casos para medirlo. Cumple el criterio con velas 1H, no en el peor caso simultáneo.

## Qué queda y qué se descarta
- Queda FC84 para una lectura congelada, y la mezcla 50/50 con CRIPTO_COMBO para capital propio (no es un segundo hallazgo).
- Advertencia: REP ya se leyó para la familia. CFC3 (momentum filtrado por funding, 2026-11-27) dio 1,24 en DESC y −1,03 en REP, y el funding de 14 días −0,05 y −0,64. FC84 usa funding de un día, pero es pariente. Potencia en REP: 83 %, y 44 % con medio efecto.
- Descartado: ventanas de 3,5 días (el costo se come el bruto), 8H con una sola fase, funding solo como pata única (0,38-1,05, t ≤ 1,6).

Reproducir, en orden: `panel.py`, `auditar.py`, `explorar1.py`, `explorar2.py`, `candidato.py`, `cierre.py`, `bajas.py` (la carpeta `_cache` se borra y `panel.py` la rehace).
