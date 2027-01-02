# Kalshi en S&P, Nasdaq y petróleo: los precios están bien puestos

Estado: CERRADO, sólo DESC
Frecuencia: de 1 a 3 contratos por día operado; 1.530.668 operaciones reales, 28.289 contratos, mayo de 2022 a noviembre de 2025
Lectura en dos preguntas:
- **Pregunta 1 (¿gana neto?):** no. Ninguna de las ocho pruebas pasa; la mejor tiene t de 0,68.
- **Pregunta 2 (¿de dónde sale lo poco que hay?):** de que comprar el SÍ en los contratos de rango sale un poco caro: el NO gana de 1,5 a 2,2 centavos brutos, y la comisión se lleva 1,4.

Ocho pruebas fijadas antes y una cuenta descriptiva pensada después.

| Regla | 1 hora antes: bruto / neto (t) | 4 horas antes: bruto / neto (t) |
|---|---|---|
| `BARATO`: vender el boleto barato | −0,09 / −0,43 (−0,6) | −0,23 / −0,62 (−0,8) |
| `CARO`: comprar el favorito | −0,49 / −0,94 (−0,7) | +1,24 / +0,76 (+0,4) |
| `RANGO`: comprar el NO | +2,16 / +0,80 (+0,7) | +1,45 / +0,05 (+0,1) |
| `CENTRO`: comprar el NO | +2,24 / +0,69 (+0,2) | +1,50 / −0,10 (0,0) |

Centavos por contrato de un dólar. El precio acierta: lo que se pagaba 5,9 centavos salió 5,7 % de las veces, y lo que se pagaba 92,3 salió 91,7 %. El motivo («el aficionado paga de más por el boleto barato») es falso acá.

**¿Y esperar del otro lado, sin comisión?** Tampoco. En las últimas 4 horas el que dejó la orden perdió 0,41 centavos por operación contra el que cruzó (t −3,7), y eso suponiendo que le tocan todas. El que cruza sabe algo, pero menos que la comisión. En petróleo es peor: −2,21.

**Límites:** muchos avisos quedaron sin una compra real de nuestro lado en media hora y no se miden: de 51 a 65 % en `BARATO` y `CARO`, de 22 a 36 % en `RANGO`, de 4 a 27 % en `CENTRO`. Petróleo tiene pocos días. Comisión de hoy, no la rebajada que tuvieron los índices.

**Sigue:** nada con estos contratos ni con un filtro de hora o precio sobre lo mismo. Datos: `tools/kalshi_operaciones.py`.
