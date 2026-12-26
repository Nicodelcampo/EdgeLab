# Caída limpia en índices que no la eligieron

Estado: EXPLORACION, sólo DESC. Nada confirmado.

**Escrito antes de medir.** Prueba principal: DAX, FTSE, Nikkei y Euro Stoxx juntos (promedio de los mercados con señal cada noche). CAC, Suiza y Australia son apoyo, aparte.
Regla sin tocar: en el reloj de Nueva York, comprar en la primera vela con precio desde las 18:00 (hasta las 04:00) si no hay un máximo de 15 minutos sin tocar a menos de 0,5 rangos por
encima y el precio está bajo el más operado de la sesión anterior; salir 15:55. Unidad: rango medio de 20 sesiones.

**La mata** un neto menor o igual a cero en el conjunto. **Se sostiene** si además le gana a todas las noches y a «ayer cayó más de 0,4 sin caída limpia», es positiva en tres de
cuatro mercados y tiene t mayor que 2. En el medio, no concluye. Estos índices se mueven con EE. UU.: se informa aparte qué pasa en las noches en que la regla no avisó allá.

---

## Resultado: no concluye, y apunta a que no se traslada

| Grupo | Noches | Neto | t | Desde 2022 | Sin 5 mejores |
|---|---:|---:|---:|---:|---:|
| **Los cuatro, caída limpia** | 209 | **+0,049** | 0,8 | +0,047 | −0,012 |
| Todas las noches | 1.507 | −0,032 | −2,1 | −0,016 | −0,039 |
| Ayer cayó más de 0,4, sin caída limpia | 246 | −0,042 | −1,0 | −0,055 | −0,072 |
| Zona falsa y bajo el más operado | 376 | +0,030 | 0,8 | +0,099 | −0,003 |
| Limpia, y también avisó en EE. UU. | 99 | +0,213 | 2,8 | +0,107 | +0,114 |
| **Limpia, y no avisó en EE. UU.** | 110 | **−0,098** | −1,1 | −0,008 | −0,196 |
| Los cuatro, 30 minutos más tarde | 303 | −0,008 | −0,2 | +0,018 | −0,043 |
| Apoyo (CAC, Suiza, Australia) | 159 | −0,044 | −0,6 | −0,135 | −0,121 |

Por mercado, neto: FTSE +0,175 (t 2,1), Stoxx +0,106, Nikkei +0,060, DAX +0,059; CAC −0,008, Suiza −0,046, Australia −0,085.

- De lo declarado antes: no la mata (neto positivo), le gana a los dos controles y es positiva en los cuatro. **Falla el t mayor que 2.**
- **Sólo gana las noches en que también avisó en EE. UU.** Esas no suman evidencia: es el mismo rebote. En las otras 110, las independientes, pierde.
- La zona falsa da casi lo mismo, así que afuera el camino libre agrega poco. Entrar media hora más tarde la deja en cero.
- Límite: el error es de ±0,06 por noche. Un efecto de +0,04, lo que se esperaba, no se puede distinguir de cero acá.

**Decisión:** la caída limpia queda como pista sin respaldo de afuera. Sin REP, sin dinero y sin buscar otro umbral. De los índices de EE. UU. sólo queda en pie PÁNICO con
caída limpia, para mirar en papel.

**Datos.** CFD de Dukascopy, precio bid, 1.067 a 1.449 noches por mercado desde 2012 a 2016 según el índice. Reloj controlado contra Yahoo en seis de siete: correlación de cierres de
0,974 a 0,996 en la hora correcta (`reloj.py`); Suiza no se controló. Costos supuestos salvo Nikkei. No todos cotizan a las 18:00: CAC, Stoxx y Suiza suelen empezar cerca de las 02:00 de Nueva York.

Se miraron 7 mercados, 12 grupos, 12 umbrales vecinos y una entrada demorada.
