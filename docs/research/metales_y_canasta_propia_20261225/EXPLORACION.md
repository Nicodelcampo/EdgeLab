# Metales y canasta propia en cuentas

Estado: EXPLORACION (sólo DESC)
2026-12-25. Miradas: 111 reglas de metales, 38 de índices (`mec.py`), 46 repartos en cuentas.

## Respuesta
1. **En metales no aparece ninguna regla nueva.** La mejor de 111 da t 1,7. Lo elegido en años pares no se sostiene en impares, ni al revés.
2. **Seguir a Shanghái sólo funciona en el oro** y saliendo a las 16:30. En plata y cobre no se sostiene desde 2019. Pedir confirmación de la plata o del euro no mejora con claridad.
3. **El oro de Shanghái suma como complemento**: correlación −0,04 con `ORB_NQ` y gana en promedio los días en que la ruptura pierde. Las reaperturas de metales casi no suman.
4. **Dos cuentas con reglas propias dan parecido a una cuenta con T+R+Z.** Lo que más ayuda es el reparto y las dos reversiones en índices.

## Metales: ideas medidas (oro, plata y cobre; stop 0,75; costo por hora)
| Idea | Lectura |
|---|---|
| Seguir a Asia: 3 umbrales, 3 confirmaciones, 3 salidas | oro hasta 16:30: neto +0,02 a +0,08, t 0,9 a 1,4; desde 2019 +0,03 a +0,16 |
| Asia y Londres para el mismo lado, seguir 08:21 | oro hasta 16:30: +0,043, t 1,3; desde 2019 +0,092, t 1,9. No llega |
| Londres deshizo a Asia, seguir a Londres | pierde: oro −0,105, plata −0,122 |
| Día grande a las 13:30, a favor o en contra | pierde de los dos lados: es costo |
| Bolsa cae fuerte: comprar el metal que sube, vender el que cae | no |

## En cuentas (Lucid Flex 50K, 12 meses, los mismos 636 días para todas)
Con la mitad de la ventaja medida; rango de tres sorteos. Cada pata es un micro. En USD, por conjunto de cuentas.

| Reparto | Ops/mes | Media | Mediana | Pierde |
|---|---:|---:|---:|---:|
| 1 cuenta: T+R+Z (referencia) | 23,6 | 2.120 a 2.198 | 918 a 1.004 | 36-37 % |
| 2 cuentas: `ORB_NQ` / `RUPTURA_PREVIA` | 20,8 | 1.076 a 1.122 | 266 a 362 | 38-40 % |
| Más `DEVUELVE` y `REVERSION_DE_DIA` | 25,3 | 1.750 a 1.851 | 665 a 805 | 34-35 % |
| **Más el oro de Shanghái, en la segunda cuenta** | 29,2 | 2.076 a 2.221 | 857 a 1.175 | 29-33 % |
| Más también la reapertura 0,3 (MGC y MHG) | 31,1 | 2.026 a 2.168 | 977 a 1.069 | 31-33 % |

Reparto: cuenta A `ORB_NQ` + `DEVUELVE` (MES); cuenta B `RUPTURA_PREVIA` + `ORO_MADRUGADA` (MGC) + `REVERSION_DE_DIA` (MYM y M2K). En la última fila el oro está en la cuenta A.
**Poner todo en una sola cuenta empeora** (563 USD, pierde 69 %): los días buenos muy grandes chocan con la regla de consistencia y los malos se juntan.

## En contra
- El reparto se eligió mirando estas filas y con los mismos días que eligieron las reglas. Es una pista.
- Sin ventaja, el mismo esquema pierde plata en cerca del 75 al 80 % de los casos.
- Los años impares dan bastante menos que los pares (Sharpe 1,83 contra 3,26). `ORO_MADRUGADA` da 2,2 y 0,4.
- El mínimo del día suma los mínimos de cada pata, aunque no ocurran juntos: es prudente para todas las filas.
- La plata (SIL) queda afuera: un día malo de 1.842 USD no entra en una cuenta de 50K.

## Corrección de una medición previa
La primera canasta contó como días en cero las jornadas sin dato suficiente: 1.053 en vez de 636. Bajaba la frecuencia y la ganancia de lo propio, y no se podía comparar con T+R+Z. Además cobraba de noche el costo del día. Acá está corregido.

## Revisión de `mec.py`
Otro motor rehízo sus 49.256 operaciones y coinciden. Tenía tres defectos: no ajustaba la víspera por empalme, usaba el VIX para los cuatro índices y algunas ventanas cruzaban huecos. Corregidos, 0 de 40 variantes ganan: la conclusión no cambia (`../auditoria_descartes_20261225`).

## Sigue
Papel con las cinco reglas en el reparto A/B, junto con `ORB_NQ`. No gastar REP.
Las cuentas usan `docs/research/canon_props_intradia_20261225/rotacion.py`. La fila de T+R+Z sale de operaciones con licencia que no se publican.
