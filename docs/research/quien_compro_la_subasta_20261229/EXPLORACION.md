# Quién compró la subasta del Tesoro: el precio lo sabe en cinco minutos (2026-12-29)

Estado: EXPLORACION, sólo DESC. Plan previo: [IDEAS.md](IDEAS.md). Números: `TABLA.csv` y `MECANISMO.csv`. Código: `medir.py`.
Frecuencia: 1 a 3 días por mes por regla.
Lectura en dos preguntas: ¿gana? No: las seis pierden. ¿De dónde sale? El efecto existe y es enorme, pero ocurre entero antes de poder entrar.

**Variantes miradas:** 6 reglas, una versión cada una, y 32 celdas descriptivas. Mejor de seis al azar: t 2,40.

| Regla | Días | Bruto | Costo | Neto | t neto | Control (bruto) |
|---|---:|---:|---:|---:|---:|---:|
| LLENOS_VENDEN | 111 | −0,010 | 0,080 | −0,090 | −3,2 | −0,025 |
| VACIOS_COMPRAN | 171 | −0,014 | 0,084 | −0,097 | −4,6 | +0,024 |
| SIGUE_DE_NOCHE | 272 | −0,021 | 0,082 | −0,103 | −5,0 | −0,012 |
| COLA_LARGA | 264 | −0,005 | 0,080 | −0,084 | −4,5 | −0,024 |
| LLEGA_A_LA_BOLSA | 145 | −0,011 | 0,030 | −0,041 | −1,2 | −0,002 |
| TODAVIA_NO_CUBRIERON | 35 | −0,037 | 0,079 | −0,116 | −3,0 | −0,001 |

**Movimiento de ZN según con cuánto se quedaron los operadores, en rangos diarios:**

| Tramo | Llenos | Vacíos | t de la diferencia |
|---|---:|---:|---:|
| La hora previa | −0,015 | −0,003 | −0,8 |
| **Primeros 5 minutos** | **−0,095** | **+0,096** | **−12,6** |
| De 5 a 60 minutos | +0,014 | +0,002 | +0,6 |
| De 5 minutos a las 15:55 | +0,029 | −0,011 | +1,2 |

- **El motivo era correcto y el dato es el que importa,** pero nadie espera a que los operadores vendan de a poco: el precio salta de una vez.
- Antes del resultado no hay aviso en el precio, así que tampoco se puede entrar antes.
- `exige` ya decía EN VANO para ZN como pata de cuenta por su costo; las reglas de bonos se corrieron sólo para ver el mecanismo. La única que podía servir era la de índices.

## Lo que dicen juntas las tres tandas de hoy
Golpes sin aviso, discursos y subastas: **la noticia pública se cobra en minutos y después no hay dirección.** Tener a alguien obligado no alcanza; hace falta que esté obligado a operar **durante horas** o a una hora en que el resto no puede adelantarse. Por eso no conviene seguir con reglas del tipo «sale un dato, seguilo».
