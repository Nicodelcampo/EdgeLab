# ¿Aceleran el primer cobro las nuevas señales intradiarias?
Estado: EXPLORACION cerrada en DESC. Sin nominaciones, sin usar REP, HOLDOUT ni TERMINAL.
Frecuencia: 16.670 observaciones de señales en 44 pruebas, con días compartidos. No son 16.670 observaciones independientes.

**Decisión.** Mantener la canasta de cuatro sólo en papel. Ninguna adición pasa el criterio de IDEAS_2.md. Entre 18 reglas positivas en bruto, dos cubren costos y ninguna conserva el signo sin sus cinco mejores días. La mejor t mensual fue 0,82 y el menor p unilateral mensual fue superior a 0,10. No hay razón para gastar validación.

## ¿Gana neto? ¿Qué lo explica?

| Familia | Pruebas | Eventos | Mejor media neta USD por operación | Mercado de esa media |
|---|---:|---:|---:|---|
| Reversión tras fijación de Londres | 5 | 5.007 | −4,70 | Oro |
| Señal conjunta de bonos y divisas | 7 | 4.351 | −2,83 | Oro |
| Reversión con aumento de rango y menor volumen | 16 | 4.828 | −2,62 | Dow |
| Retroceso en tendencia de tres sesiones | 16 | 2.484 | +17,47 | Petróleo |

Petróleo tuvo 34 operaciones. Su control de igual lado y año ganó 30,86 USD frente a 17,47. Sin los cinco mejores días, la media baja a −21,39. Oro tuvo 176 operaciones, +3,46 netos, −2,45 antes de 2020 y −9,40 sin sus mejores cinco días. El movimiento reciente no demuestra persistencia.

## Aporte a Lucid Flex 50K

Mismo modelo que EXPLORACION.md, 969 sesiones de calendario desde 2020, dos semillas de 4.000 caminos, USD 500 de reserva con recompras, evaluación al 50 % de consistencia. Escenario que conserva el 50 % de la media positiva por estrategia y deja intactas las medias negativas. No es un pronóstico. La columna de días nuevos cuenta sesiones sin operación de la base. Simulamos el mejor estadístico t mensual por familia como diagnóstico y también la segunda regla positiva. La selección se hizo en los mismos datos. Los porcentajes se redondean.

| Adición individual | Días nuevos | Cobra a 63 sesiones | Cobra a 252 | Pérdida neta a 252 |
|---|---:|---:|---:|---:|
| Base sin cambios | 0 | 5,19 % | 62,48 % | 40,39 % |
| Petróleo, tendencia | 4 | 5,29 % | 62,66 % | 40,25 % |
| Oro, tendencia | 34 | 5,64 % | 63,48 % | 39,89 % |
| Petróleo, señal conjunta | 50 | 5,45 % | 63,18 % | 40,25 % |
| Oro, Londres | 164 | 5,46 % | 61,20 % | 42,62 % |
| Gas, reversión | 44 | 5,96 % | 55,22 % | 49,81 % |

Con retención del 25 %, sumar la tendencia del oro eleva la pérdida anual de 55,13 % a 55,53 %. En gas el retiro temprano crece junto con la pérdida anual. La dispersión puede generar retiros sin rentabilidad. Los ensayos modelan solicitudes, no transferencias efectivas. Un stop de 240 USD presupuestado no limita huecos ni rechazos.

## Reproducción y límites
Configurar M1_DIR con los 16 parquets sin ajustar de NT8 indicados en EXPLORACION.md. Ejecutar desde esta carpeta:

    python sesiones.py
    python cuenta_sesiones.py
    python -m pytest -q test_desc.py

SESIONES.csv resume las 44 reglas. SESIONES_OPS.csv.gz conserva eventos y controles para la matriz, con minutos de Nueva York. SESIONES_CUENTA.csv permite comparar por semilla y retención. El motor usa barras M1 del futuro grande y fricción canónica del contrato elegido, no ejecuciones reales de los micros. El volumen es un indicador indirecto de liquidez. Se excluyen ventanas completas de posible cambio de contrato y se exigen barras de entrada y salida, lo que reduce especialmente CL. La tendencia se reinicia al faltar una rueda hábil. Los extremos de rango individuales no reconstruyen el libro. Los controles emparejan lado y año cuando hay casos disponibles.
