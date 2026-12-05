# GEN-SESION2: resultado DESC (2026-12-01)

Estado: RESULTADO — exploración EF3 pre-registrada en [PREREGISTRO.md](PREREGISTRO.md) (11 pruebas, familia `GEN_SESION2`).
- **Datos:** M1 de futuros de NT8 en Kaggle, NQ/ES/YM 2008–2025-07 y RTY 2017–2025-07; sólo DESC.
- **REP individual:** `SIN_POTENCIA_PREVIA` (declarado). HOLDOUT ni calculado.
- **Calibración contra ticks:** 6/10, correlación 0,99–1,00.
  - VCS, VIE y VIS no calibran: tienen pocas sesiones en los 8 meses de ticks (VIS 13 comunes) o signo distinto con medias ≈ 0 (VCS 0,8).
  - VIS calibró recién después de corregir la guarda K54 (§10 de la auditoría).

## Veredicto: 0 nominadas de 9 (BH q 0,10)
| Mecanismo-celda | n DESC | R bruto | MDE (≈ 2,8 ee) | R neto | años + | calibra | por instrumento (bruto NQ / ES / YM / RTY) |
|---|---|---|---|---|---|---|---|
| AFS falso quiebre de la mañana → cierre | 6.523 | −0,007 | 0,024 | −0,032 | 0,44 | sí | +0,000 / −0,009 / −0,006 / −0,022 |
| NDR u0,4 noche → día, reversión | 2.083 | −0,026 | 0,058 | −0,052 | 0,39 | sí | −0,016 / −0,038 / −0,046 / +0,036 |
| NDR u0,7 | 544 | −0,052 | 0,123 | −0,076 | 0,50 | sí | −0,011 / −0,088 / −0,074 / +0,027 |
| LNR Londres → NY, reversión | 766 | −0,026 | 0,101 | −0,052 | 0,33 | sí | −0,033 / −0,030 / −0,039 / +0,033 |
| AER Asia → sesión, reversión | 594 | −0,014 | 0,152 | −0,037 | 0,44 | sí | −0,048 / −0,002 / −0,010 / +0,014 |
| VCS u0,8 compresión → sesión comprada | 1.501 | +0,010 | 0,055 | −0,016 | 0,50 | no | +0,014 / +0,015 / +0,019 / −0,044 |
| VCS u0,7 | 610 | +0,005 | 0,077 | −0,021 | 0,56 | no | −0,008 / +0,015 / +0,029 / −0,086 |
| VIE viernes, reversión | 288 | −0,091 | 0,117 | −0,117 | 0,33 | no | −0,094 / −0,083 / −0,090 / −0,104 |
| VIS víspera de feriado | 300 | **+0,071** | 0,143 | **+0,045** | **0,72** | no | +0,098 / +0,081 / +0,043 / +0,049 |

- **Contraste VCS contra SES_SIEMPRE** (compra de la sesión entera): −0,027 (p 0,84) y −0,022 (p 0,88). La compresión de volatilidad medida
  en el precio NO agrega nada sobre estar comprado.
- **Dos canales:**
  - Los mecanismos de REVERSIÓN dan negativo en los 3 índices grandes; sólo RTY va al revés.
  - VIE es el caso fuerte: la reversión del viernes pierde −0,091 R (p 0,986, los 4 índices negativos). El canal opuesto (continuación de
    un movimiento grande de la mañana del viernes hasta el cierre) tendría t ≈ +2,2.
    - Esa continuación es justamente lo que F-DIA-TENDENCIA-NO-ANTICIPABLE declara NO_REPETIR.
    - Este dato es posterior y no pre-registrado: sólo se anota como observación que cuestiona el alcance de ese factor para el viernes.
      No se nomina.
- **VIS** (víspera de feriado, comprada desde la reapertura de Globex hasta las 12:55):
  - bruto +0,071 en los 4 índices, neto +0,045, 72 % de años positivos, p 0,082;
  - no pasa BH, no calibra (pocas vísperas en la ventana de ticks) y tiene sólo ≈ 17 vísperas por año;
  - es consistente con la literatura (Ariel 1990) y con la H05 de la tanda 4 de la fábrica.
  - **PISTA, no hallazgo:** su confirmación necesita la canasta o una prueba propia con más N (más índices o más años).
- **Potencia:** AFS (MDE 0,024) descarta cualquier ventaja ≥ 0,024 R, y su neto necesita > 0,026. Las demás tienen MDE de 0,06–0,15: nulos
  sin potencia para efectos chicos.
- **Diagnóstico de grilla:** dos celdas de umbral (NDR, VCS), sin dosis-respuesta a favor. **Episodios:** 33–72 % de años positivos;
  ninguna regla de reversión es consistente.

## Alcance
- **Muere** (con potencia sólo AFS; las demás sin potencia): «reversión intradía de sesión entera tras noche, Londres, Asia, falso quiebre o
  viernes en NQ/ES/YM con stop 1·ATR», y «compresión en precio como señal de compra de sesión».
- **Vivo:** VIS (pre-feriado) como pista para la canasta.
- **Lección para el generador:** los mecanismos de reversión intradía en índices ya venían débiles en EdgeLab. La próxima biblioteca
  debería priorizar mecanismos con evidencia previa de dirección (calendario/flujo), no simetrías.

Aporte al referente: el generador v2 llevó 9 ideas aptas para prop de cero a DESC en una tarde, con potencia publicada. Quedó una pista de
calendario (pre-feriado, +0,045 R neto en los 4 índices) y se cerraron con alcance preciso cinco formas de reversión intradía.
