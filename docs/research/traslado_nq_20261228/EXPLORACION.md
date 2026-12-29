# Lo que falló en NQ, trasladado a los otros 15 futuros

Estado: NO PASA. Sólo DESC; REP y HOLDOUT sin tocar.
Frecuencia: la misma que en NQ (mediana entre 0,995 y 1,034 según el mercado).
Lectura en dos preguntas: ¿gana neto? No, ninguna. ¿De dónde sale lo que queda positivo? De los otros índices, que son casi el mismo negocio que NQ.

**Se miró:** 484 reglas (450 fichas del repo y 34 disparadores mecánicos) y 15 módulos. En NQ se pudieron medir 414; fallaron 333, más 13 módulos. Dieron 4.198 celdas de fichas y 194 de módulos.

| Vara (escrita antes) | Resultado | El azar |
|---|---|---|
| Una celda: mayor t | 2,90 | llega a 3,94 |
| Una regla en todos los mercados: mayor t | 2,14 | hacía falta 3 |
| Módulos: mayor t | 1,58 (T en RTY) | llega a 3,36 |
| Celdas que ganan neto | 749 de 4.198 (18 %) | 374, y hasta 517 |
| Elegidas en unos años, medidas en los otros | queda 6 % a 14 % | — |

**Lo que se aprende**
- *Lo que falla en NQ falla en los demás.* Fuera de los índices el bruto medio es +0,024 rangos y el costo 0,169. Ganan 281 celdas de 2.953, contra 264 que puede dar el azar.
- *Las 749 que ganan son sobre todo índices* (468 de 1.245): mismas noches, mismo mercado. No son apuestas nuevas.
- *Contraste:* las 81 reglas que sí ganan en NQ ganan en 99 % de las celdas de los otros índices y sólo en 20 % del resto (dentro del azar). La ventaja de este repo es de índices de acciones, no de futuros en general.
- *Módulos:* T, SOM y Q tienen bruto positivo en el conjunto (t de 2,3 a 2,8), pero es de 0,002 a 0,009 rangos: entre 5 y 20 veces menos que el costo.

**Control del traslado**
- Hacia NQ devuelve la misma regla. En un NQ disfrazado de petróleo, oro o cobre (otras horas, otro precio) opera lo mismo, con el mismo resultado. Los módulos por esta vía dan en NQ las mismas operaciones que ya había, una por una.
- Los umbrales sólo miran el pasado (revisado en datos reales de oro, petróleo y bonos).
- Se encontraron y corrigieron dos errores: Franklin, Z y T quedaban mudos porque cuentan minutos y la sesión del oro es más corta (`sin_hueco`); y un cierre corrido usado como precio en seis señales (K75, `docs/incidents/CIERRE_CORRIDO_COMO_PRECIO_2026-12-28.md`).

**K75 cambió dos descartes, sin salvarlos.** En los cuatro índices, `GAP_DOMINGO` pasa de perder a +0,173 neto, pero con t de 1,5 por día y +0,028 sin sus cinco mejores días. `PRIMA_IV` pasa a +0,080, t 1,6, y desde 2020 deja +0,02.

**No se pudo trasladar**
- 67 fichas que piden opciones de QQQ, la superficie de volatilidad o el COT, que no están en este entorno.
- Lo que usa ticks, zonas o strikes de NQ, y campañas viejas que no son fichas ni módulos (Mini-Builder, filtros web).
- En el Nikkei, Z y T no corren y Franklin casi no opera: faltan minutos con operaciones en horario de Nueva York.
- 783 celdas no aplican, por ejemplo volatilidad implícita propia donde no existe.

**Sigue:** no insistir con llevar reglas de precio de NQ a otros futuros. Queda `python -m edgelab trasladar <lote>` para cuando aparezca una regla nueva con motivo propio.
