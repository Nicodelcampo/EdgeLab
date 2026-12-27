# Una segunda pata nueva para ORB_NQ: tendencia en rebanadas, «paraguas» de índices y momentum con contratos enteros

Estado: EXPLORACION (sólo DESC; nada confirmado, no se leyó REP ni HOLDOUT). Celdas miradas: 96 de tendencia, 24 del paraguas y 14 de momentum con contratos enteros, además de las pruebas en la cuenta.

Frecuencia: tendencia, 15 a 20 días por mes; paraguas, 13; dos avisos o más, 4,5; momentum, 8,4.

Lectura en dos preguntas: **¿gana neto?** La tendencia no; el paraguas y el momentum sí en DESC. **¿De dónde sale?** El paraguas, de los días con dos avisos o más; el momentum, de reglas elegidas en esos mismos datos. **Ninguna mejora la cuenta de ORB_NQ si conserva la mitad.**

La vara venía de `segunda_pata_orb_20261227`: unos 10 días por mes, días distintos de los de ORB, unos 240 USD de riesgo por día y 100 USD netos por mes después del recorte.

## 1. Tendencia de varios días, en rebanadas de una sesión: no
Ocho mercados con contrato chico, 8 señales y 3 ventanas, a costo de hoy.

| | Bruto (ATR) | Neto | t | Contra estar siempre del lado medio |
|---|---:|---:|---:|---:|
| **Principal:** 20, 60 y 250 sesiones de acuerdo, 18:05→16:35 | +0,003 | −0,016 | −1,4 | −0,031 (t −2,8) |
| La mejor de las 24 celdas juntas | +0,016 | −0,003 | −0,3 | −0,011 |

- **Las 24 celdas de los ocho juntos pierden neto** y las 24 quedan por debajo de estar siempre del lado medio. La mejor tiene probabilidad de azar 0,87.
- El problema es el bruto, no el costo: es casi cero. NQ da +0,037 (t 2,0), pero comprar NQ todos los días da más en bruto (+0,057 contra +0,045).
- Es otra vía al mismo resultado de `F-FLUJOS-PRIMAS-MULTIDIA-DESC-NO`.

## 2. «Paraguas»: un solo contrato de índice si avisa cualquiera de ocho reglas nocturnas
IBS_SESION, PANICO, SKEW25, PCR30, PRIMA_QQQ, TESTIMONIO, PRE_FOMC y C2VZ. Todas se conocen antes de las 18:30 y todas compran; se compra a las 18:30 y se sale 15:55.

| Desde 2011 | Días por mes | Neto MES (ATR) | t | Neto M2K (ATR) | t |
|---|---:|---:|---:|---:|---:|
| Avisa una o más | 13,0 | +0,046 | 2,3 | +0,009 | 0,3 |
| **Avisan dos o más** | 4,6 | **+0,152** | **4,1** | +0,063 | 1,3 |
| No avisa ninguna | 8,0 | −0,030 | −1,3 | −0,044 | −1,4 |
| Todos los días | 21,0 | +0,017 | 1,1 | −0,012 | −0,6 |

- Los avisos juntos separan bien los días en MES y MYM. Es una pista de tamaño para quien ya opera esas reglas. **No es prueba nueva:** esas reglas se eligieron con estos mismos datos y su REP y HOLDOUT ya se gastaron.
- «Dos o más» no estaba en el plan: se agregó en el código antes de correr.

En la cuenta (Lucid Flex 50K, 500 USD, 12 meses; ORB sola +625 USD y pierde 39 %):

| Se suma, conservando la mitad de lo de DESC | Neto | Pierde |
|---|---:|---:|
| Paraguas en un M2K | +504 | 46 % |
| Dos o más en un M2K | +658 | 38 % |
| Dos o más en un MYM | +577 | 42 % |
| Dos o más en un MES | +589 | 52 % |

Una noche mala de un MES llegó a −3.226 USD y de un M2K a −1.474, a precios de hoy. La cuenta aguanta 2.000.

## 3. Las seis de momentum con motivo: sí en papel, no con contratos enteros
Con el riesgo repartido en fracciones (240 USD por ATR), sumarlas daba +786 USD y 36 % a la mitad. **Esa cuenta no se puede operar:** reparte el riesgo de cada regla entre varios mercados.

Con contratos enteros (MES, MYM, M2K, MHG, MCL; uno por aviso; un solo índice por regla), regla fijada antes de medir:

| | Neto por día | t | Con ORB: DESC entero | Con ORB: la mitad |
|---|---:|---:|---:|---:|
| Una operación por día | +24,6 USD | 3,6 | +755 / 38 % | **+492 / 47 %** |
| Hasta dos por día | +31,0 USD | 3,8 | +322 / 57 % | +95 / 65 % |

- Gana en años pares e impares y sin sus 10 mejores días (+13 y +18 USD). De 2018 a 2024 rinde +15 por día y desde 2025, +63: lo reciente infla el promedio.
- El t está inflado: las seis salieron de una búsqueda de 583 celdas en estos datos.
- **Dos por día es peor que una** aunque gane más dinero: el riesgo por día se acerca al límite de la cuenta.

## V con contexto
No se midió en la cuenta. Su nota (`modulos_otros_mercados_20261223`) ya dice que 2022, 2023, 2025 y 2026 dan cerca de cero o pierden.

## Lección
**La vara de 100 USD por mes no alcanza si la pata tiene mucho desvío.** Las de aquí llegan a 60 a 230 USD por mes a la mitad y no mejoran la cuenta, porque un contrato chico mueve 220 a 500 USD de desvío por día. Lo que falta es ganancia por unidad de riesgo, no más días. En esta cuenta, agregar una pata de +0,05 ATR por día no sirve; hace falta el doble o una pérdida por día mucho más chica.

## Controles
- Señal de tendencia rehecha con otro código en NQ y CL: 2.762 de 2.807 y 2.351 de 2.357 iguales; el bruto cambia menos de 0,003 ATR. No se rastreó cada diferencia; no cambia la conclusión.
- Paraguas en M2K desde el archivo crudo: mismos días (552, 191) y mismo neto (10,85 y 39,71 USD).
- Momentum: 400 operaciones al azar contra las velas: 0 diferencias y ningún stop pasado por alto.
- Las reglas del paraguas entran entre 18:05 y 18:38; comprar a las 18:30 no usa nada posterior.

## Qué sigue
No repetir tendencia diaria en rebanadas ni sumar patas nocturnas de índices a ORB en Lucid Flex 50K. La pista de «dos avisos o más» se leyó después en REP y HOLDOUT y no se sostuvo (`avisos_nocturnos_rep_holdout_20261227`).
