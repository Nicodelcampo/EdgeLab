# TESOROS_FIN_DE_MES: la regla FXF3 no se sostiene en 2002–2004 (Sharpe 0,02), pero la suba de los últimos dos días del mes se replica en los tres ETF (t 2,0–3,1) (resultado, 2026-11-30)

Estado: RESULTADO — EF3, pre-registrado en [PREREGISTRO.md](PREREGISTRO.md) (1 prueba, `TESOROS_FIN_DE_MES`).
- Datos de Yahoo de 2002-07-30 a 2004-12-31, sha256 en `PROCEDENCIA.json`. Nadie había usado esos años.
- Herramienta: `python tools/tesoros_fin_de_mes_20261130.py` → `RESULTADO.json`.

## Primario: la regla FXF3 congelada
| Medida | Valor |
|---|---|
| Meses | 29 |
| Sharpe en exceso de caja | **0,02** (t 0,03; IC95 −1,24 a 1,28; efecto mínimo detectable con potencia 0,8: 1,60) |
| Meses positivos | 55 % |
| Costo ×2 | −0,26 |
| Veredicto | **NO_CONCLUYENTE** (potencia previa 0,17) |

## Descriptivo pre-declarado: últimos dos días hábiles contra el resto del mes
| ETF | pb/día en los últimos 2 | pb/día en el resto | t |
|---|---|---|---|
| TLT | +21,8 | +1,7 | 2,00 |
| IEF | +15,2 | +1,5 | 2,31 |
| SHY | +4,6 | +0,5 | 3,12 |

## Lectura
- **El mecanismo (compra de fin de mes por la extensión de los índices) aparece en una época que nadie usó.** El efecto es del mismo signo y
  orden de magnitud en los tres plazos, y crece con la duración. Coincide con 2005–2025 (SHY 2,8 contra 0,5 pb).
- **La regla FXF3 lo diluye:** compra 3 días, y en la práctica el tercero ya no tiene efecto, y además vende los primeros 3 días, donde no hay
  efecto en contra. La pata vendida suma costo y ruido.
- **Lo que no se puede concluir:** una regla «sólo compradora los últimos 2 días» elegida mirando este descriptivo no está confirmada. El
  HOLDOUT A5 de FXF3 quedó contaminado para este mecanismo (`PREREGISTRO.md`), así que **su confirmación es el forward**, pre-registrada
  desde hoy sin cambios: comprar TLT/IEF (o ZN/ZF) al cierre del antepenúltimo día hábil y cerrar al cierre del último.
- **En el libro de evidencia:** FXF3 suma su muestra limpia (Sharpe 0,02, 29 m, h 0,15). La regla sólo compradora entra como candidata nueva
  con prior declarado: mecanismo documentado, réplica descriptiva limpia y la misma señal en 2005–2025. Su nivel lo decide el libro.

Diagnóstico de grilla: sin grilla. Regla única congelada; el descriptivo estaba pre-declarado (últimos 2 días contra el resto).
Episodios: 29 meses; positivos 55 %; el efecto de los últimos días es del mismo signo en los tres ETF.

Aporte al referente: separa una regla que no funciona (FXF3 con pata vendida) de un mecanismo que sí reaparece en datos limpios (compra de fin
de mes en Tesoros), y lo deja en forward con la regla congelada.
