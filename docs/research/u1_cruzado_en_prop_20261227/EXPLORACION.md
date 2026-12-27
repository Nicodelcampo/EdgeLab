# U1 cruzado en una cuenta prop: se puede operar; depende de que siga funcionando (2026-12-27)

Estado: EXPLORACION (usa las operaciones ya publicadas de la regla congelada; no lee precios nuevos).

Frecuencia: 109 días con señal entre agosto de 2025 y la primera semana de diciembre de 2026, unas 2 operaciones por día de señal.
Lectura en dos preguntas: Pregunta 1, gana neto desde agosto de 2025 (+25,1 puntos por operación en 144, y +16,4 en las 79 del tramo sellado) y perdía antes (−4,1 en 157 operaciones del CFD entre 2023 y julio de 2025). Pregunta 2, no se midió acá de dónde sale; sigue sin decidir en su propio seguimiento.

| 1 MNQ en Lucid Flex 50K, 12 meses, bolsillo de 500 USD | Neto, caso duro | Pierde | Neto, caso blando | Pierde |
|---|---|---|---|---|
| Sigue todo como desde agosto de 2025 | +857 | 22 % | +1.881 | 9 % |
| Queda la mitad | −37 | 86 % | +215 | 67 % |
| Queda el 30 %, el promedio del repo | −134 | 97 % | −31 | 90 % |

- **Duro**: cada operación toca su stop entero antes de resolverse. **Blando**: sólo cuenta lo realizado. La verdad está en el medio y no se puede saber: los archivos no guardan el peor momento de cada operación. Con 2 o más micros el caso duro pierde casi siempre; el blando muestra números lindos que no son creíbles.
- Las reglas lo permiten: es futuro, admite robots y puede cerrar antes de las 16:45. Falta un corte de entradas a las 12:45, porque dura hasta 4 horas: el 15 % de las operaciones entra después.
- El stop pesa: 240 USD por micro en la mediana, 522 en el decil alto, 1.313 el mayor, contra 2.000 de caída permitida.
- No se parece a lo que hay: correlación −0,09 con ORB_NQ y 0,01 con T, sobre 119 días comunes.
- Falta operar con el precio del CFD de Dukascopy en vivo, que es el que dibuja la zona; la paridad sigue pendiente.

**Actualizado el mismo día:** el peor momento se recuperó con los minutos del NQ (`docs/research/mejorar_todas_20261227/EXPLORACION.md`). Las ganadoras tocan el 22 % de su stop en la mediana. Si queda la mitad de la ventaja: +195 USD con un micro (pierde 67 %) y +1.107 con dos (pierde 26 %). Esto reemplaza al caso duro de la tabla.
