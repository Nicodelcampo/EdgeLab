# Oro en la referencia swing

Sólo DESC desde 2020. Las señales ya se conocían en el repositorio. La novedad es su admisión junto a Espera38 y RUPTURA_PREVIA con una única pata adicional. Se preservaron horarios, stops, contratos originales y selección de fechas. Se contó un lugar desde cada señal swing hasta su salida, incluso si la compra esperaba, y se reservó otro para ruptura. Se verificó el pico de exposición neta por activo al minuto. La reserva debe implementarse también para nuevas señales futuras si hay posiciones simultáneas. El euro 6E es un contrato estándar, su riesgo difiere de un micro.

| Configuración | Extras | Aporte USD | Neto USD | Caída M1 USD | Sharpe mensual anualizado | Meses rojos |
|---|---:|---:|---:|---:|---:|---:|
| Referencia | 0 | 0 | 26.308 | 3.235 | 2,11 | 11 |
| Oro tras Shanghái | 198 | 11.606 | 37.914 | 3.144 | 2,58 | 8 |
| Reversión petróleo | 69 | −1.057 | 25.251 | 3.315 | 1,93 | 13 |
| Oro tras Fed | 21 | 1.647 | 27.955 | 3.316 | 2,09 | 10 |
| Euro tras BCE | 15 | 2.053 | 28.361 | 3.854 | 2,16 | 11 |
| Tres micros | 271 | 11.471 | 37.779 | 3.115 | 2,47 | 8 |
| Cuatro patas elegibles | 285 | 13.306 | 39.614 | 3.847 | 2,55 | 11 |

La primera opción para seguir en papel es [ORO_MADRUGADA](../../estrategias/ORO_MADRUGADA.md). Usa GC como precio y costes de MGC. Sigue la dirección asiática si supera 0,3 rangos, entra 15:05 Shanghái y sale 16:30 NY o por stop de 0,75 rangos. Se admitieron 198 de 209 operaciones, unas 4,3 por mes de la referencia. Aportó USD 3.854 hasta 2022 y 7.752 desde 2023. Con fricción adversa conservó 11.210 y quitando los cinco mejores días dejó 6.521. Correlación diaria −0,021 y mensual −0,005 con la base. Aportó −136 en los diez peores días. La caída de cierre subió de 2.176 a 2.412, aunque la caída medida a cada cierre M1 bajó 90. La caída dentro de una vela puede ser mayor.

Fed y BCE dependen de menos de cinco días positivos y tienen poca muestra. El petróleo perdió en ambos tramos. Se compararon seis alternativas y se eligió después de ver DESC. Son resultados de exploración. El historial de la ficha de oro ya se estudió en otra cartera que no concluyó. Aquí no se consultaron muestras reservadas.

Al tamaño original, en 10.000 caminos de bloques de diez ruedas del simulador de la tanda 40, FTMO Swing de USD 100.000 no registró retiros con caja positiva a 90 ruedas. A 252, 4,23 % histórico y 0,14 % en estrés (media bruta positiva reducida a la mitad y fricción adversa). El costo supuesto de evaluación fue USD 580. Los futuros no reproducen los CFD, los swaps o la ejecución del proveedor. Mantener en papel.

Reproducir con `M1_DIR=/ruta/m1 python patas41.py` en esta carpeta. Hace falta el histórico M1 no ajustado de ES, NQ, RTY, YM, GC, CL y 6E. APORTE41 registra las seis carteras y DIAS41 el aporte de oro diario en fechas de Praga.
