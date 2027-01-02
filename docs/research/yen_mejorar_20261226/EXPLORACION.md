# ¿Se puede mejorar la regla del yen?
Estado: EXPLORACION, sólo días DESC. Pista, no confirmada. REP y HOLDOUT sin leer. 2026-12-26.

**Respuesta: en ganancia, no de forma demostrable. En riesgo, sí:** la peor operación pasa de −1,62 a −0,57 rangos. Se congela con dos cambios que tienen motivo propio.

**Regla (`FICHA.json`):** el 25 (o el hábil anterior **en Japón**) y el último hábil japonés del mes, comprar 6J a las 09:55 de Tokio, salir 02:00 de Nueva York, **stop de 0,5 rangos**.

| En rangos medios de 20 sesiones | Ops | Neto | t | Peor | Desde 2020 |
|---|---:|---:|---:|---:|---:|
| Publicada | 221 | +0,084 | 3,3 | −1,62 | +0,065 |
| Calendario bancario japonés | 224 | +0,087 | 3,5 | −1,62 | +0,066 |
| **Las dos cosas (congelada)** | 224 | **+0,092** | 3,9 | −0,57 | +0,072 |

- **Calendario japonés:** si el banco está cerrado no hay pago. Cambia 8 días por 11. Los que saca también ganaban (+0,108): se adopta por el motivo, no por el número.
- **Stop:** de 0,25 a 1,0 rangos da entre +0,086 y +0,092, así que no hay un punto elegido con suerte. Contra no tener stop suma +0,005 (entre −0,004 y +0,017): no está probado que gane más. Toca el 5 % de las veces.

## Lo que no mejora
- **Dólar subiendo antes del fix, o la noche previa:** +0,076 y +0,089 contra +0,087 y +0,085 sin eso.
- **Volatilidad baja y yen ya débil en el mes:** +0,101 y +0,130, pero desde 2020 la segunda da +0,025. No se usan.
- **Otra hora:** entrar 09:30, 09:45, 10:00 o 10:15 da +0,062, +0,064, +0,067 y +0,038. Salir 00:00, 01:00 o 03:00, +0,081, +0,089 y +0,085.
- **Otros días de pago (5, 10, 15, 20):** −0,009, −0,044, +0,013, +0,049. Sólo sirven el 25 y el último.

## Potencia para leer REP
41 meses, unas 67 operaciones: 76 % con el efecto medido, **26 % con la mitad**. Si el efecto real fuera la mitad, lo más probable es que salga positiva sin concluir.

**No se leyó.** `bloquear` rechaza toda regla con menos de 4 operaciones por mes (`config/necesidades.json`) y ésta hace 1,6. Es un mínimo de Nico: pasarlo pide su visto bueno explícito, no un número distinto.

Miradas: 39 cortes o variantes. Reproducir: `mejorar.py`, `elegida.py`.

Frecuencia: 1,6 operaciones por mes.
