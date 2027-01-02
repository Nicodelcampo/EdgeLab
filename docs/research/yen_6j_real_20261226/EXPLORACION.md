# La regla del yen, medida en el futuro 6J de verdad
Estado: EXPLORACION, sólo días DESC. Pista, no confirmada. 2026-12-26.
Miradas: 1 regla ya fijada, 4 atrasos de entrada, 4 horas de salida y cortes por año. No se eligió nada nuevo.

**Regla:** el día 25 (o el hábil anterior) y el último hábil del mes, comprar 6J a las 09:55 de Tokio y salir a las 02:00 de Nueva York. Sin stop.

## Respuesta
**Aguanta.** En 6J da +0,116 de rango medio bruto y **+0,084 neto (t 3,3)** en 221 operaciones de 2006 a 2026, 1,6 por mes. El número viejo (+0,082) salía del contado; el futuro da lo mismo.

| | Ops | Neto | t |
|---|---:|---:|---:|
| Todo | 221 | +0,084 | 3,3 |
| Hasta 2012 / 2013–2019 / desde 2020 | 70 / 74 / 77 | +0,102 / +0,086 / +0,065 | 3,0 / 1,6 / 1,6 |
| Años pares / impares | 104 / 117 | +0,089 / +0,079 | 2,0 / 3,0 |
| Día 25 / último hábil | 124 / 97 | +0,098 / +0,065 | 3,1 / 1,6 |
| 1 / 5 / 10 / 30 minutos tarde | 221 | +0,068 / +0,064 / +0,054 / +0,027 | 2,8 / 2,7 / 2,5 / 1,2 |
| Costo adverso | 221 | +0,067 | 2,7 |
| Sin los 10 mejores días | 211 | +0,040 | 2,0 |
| Sin la noche del Brexit (24-jun-2016, +3,06 sola) | 220 | +0,070 | 3,3 |
| **Control: los demás días, misma hora** | 2.451 | −0,008 | −1,3 |

- **Contra el azar:** días al azar del mismo mes dan +0,028; en 3.000 sorteos ninguno llegó (p 0,0003).
- **Contado contra futuro, los mismos 221 días:** +0,112 y +0,116, correlación 0,998. **No es otra prueba:** son los mismos días que eligieron la regla, así que valida el precio y el costo, no la idea.
- **Costo:** el usado es 25 USD ida y vuelta (3,9 ticks, con deslizamiento). Spread y comisión solos son unos 12.
- **Lo flojo:** desde 2020 deja 39 USD por contrato, con un desvío de 423 en toda la serie y un peor día de −1.649. Sola no sirve para una cuenta de fondeo.

## Qué suma
`aporte`: **SUMA**, es una apuesta distinta. Parecido por mes con índices +0,08, opciones −0,11, Fed +0,11, calendario +0,12, rupturas 0,00, energía −0,08.
Con metales da −0,39 (−0,16 si se comparan los puestos en vez de los montos): puede ser casualidad, no conviene contar con eso. Al agregarla a las siete familias a riesgo parejo, el Sharpe en DESC pasa de 2,3 a 2,6; las siete se eligieron mirando DESC, así que vale la diferencia, no el nivel.

`potencia`: REP y HOLDOUT juntos, 94 % si la ventaja es completa y 55 % si es la mitad. REP solo, 70 % y 35 %.

## Errores que aparecieron
1. **6J y NKD: el cambio de contrato no se detectaba** y sumaba ganancia falsa a los comprados de noche. Corregido (`docs/incidents/EMPALME_6J_NKD_SIN_PAUSA_2026-12-26.md`).
2. **`aporte` llamaba «más de lo mismo» a lo que se mueve al revés.** Corregido: sólo cuenta el parecido positivo. Entre las auditadas, sólo cambió el yen.
3. Siete sesiones de 2020 con el reloj corrido en todos los futuros: anotado, no cambia ninguna conclusión.

Reproducir: `medir.py` (necesita `6J_M1_nonadj_utc.parquet` de `nicolasbuttaro/edgelab-nt8-m1-6j-nkd` y `USDJPY_M1_dukas-M1-.csv`). Los dos quedan fuera del repo.
