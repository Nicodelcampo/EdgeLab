# Tendencia de varios días operada en rebanadas de una sesión

Escrito antes de medir. Sólo DESC; los precios de los otros bloques entran como pasado del indicador, nunca como resultado.

**Quién está obligado:** los fondos de tendencia y los que controlan riesgo ajustan su posición durante semanas, no en un minuto. **Por qué ahora:** una cuenta Lucid puede tener posición de 18:05 a 16:35; repetir la entrada cada día cuesta hoy entre 0,5 y 2 % del recorrido diario en los micros. Con costos viejos no pagaba.

- **Mercados:** los ocho con contrato chico: ES, NQ, YM, RTY, GC, SI, HG, CL.
- **Principal:** ir a favor cuando los retornos de 20, 60 y 250 sesiones tienen el mismo signo, hasta ayer 16:00; 18:05→16:35; los ocho juntos, mismo riesgo.
- **Señales (8):** los tres de acuerdo; sólo 20; sólo 60; sólo 250; 60 fuerte (más de 1 desvío); los tres de acuerdo y ayer en contra (retroceso); los tres de acuerdo y ayer a favor; canal de 20 cierres (nuevo extremo en los últimos 10 días).
- **Ventanas (3):** 18:05→16:35, 09:31→15:55, 18:05→09:25. Son 24 celdas en los ocho juntos y 24 por cada grupo (índices, metales, petróleo).
- **Costo de hoy** contra el recorrido de cada época; también al costo en puntos de siempre.
- **Contra qué se compara:** estar siempre del lado medio de la señal (si la tendencia sólo es estar comprado, no suma) y 300 corridas con las señales movidas de fecha, todos los mercados juntos.
- **Vara:** principal con neto y exceso de t mayor que 2 y mismo signo antes y después de 2016 y en años pares e impares; o la mejor de las 24 por encima del 95 % del azar.
- **Segunda parte, en la cuenta:** «paraguas» de índices. Las reglas del catálogo que compran índices de 18:05 en adelante, juntas en **un solo contrato M2K** (no uno por regla): se compra si avisa cualquiera. Un M2K arriesga la mitad que un MES. Se mide en DESC desde 2020 y en la cuenta con la proporción que conservaron fuera de DESC. También con MYM.

**Agregado después de ver las dos primeras partes:** la canasta de seis reglas de momentum con motivo (`momentum_con_motivo_20261226`), que opera 10 días por mes y nunca pasó por la cuenta. Se usa su serie diaria tal cual, a costo de hoy, con 240 USD por ATR, y a DESC, mitad, cuarto y cero.

**Versión con contratos enteros, fijada antes de medirla:** sólo contratos con stop de 240 USD o menos a precio de hoy (0,5 ATR: M2K, MYM, MES, MHG y MCL; quedan afuera MNQ, MGC, SIL y los contratos grandes). Un contrato por aviso; si una regla avisa en varios índices el mismo día, sólo uno, en el orden MES, MYM, M2K; como mucho dos operaciones por día, las dos primeras por hora.
