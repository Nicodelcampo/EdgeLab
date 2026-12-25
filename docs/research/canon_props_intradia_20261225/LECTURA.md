# LECTURA — props de futuros para estrategias intradía (2026-12-25)

Carril EXPLORAR. Sólo lo que otra gente ya midió o publicó; lo mío está en `EXPLORACION.md`.

## Qué dice cada fuente
| Fuente | Qué aporta | ¿Vigente? |
|---|---|---|
| `config/propfirms/catalogo_20261122_multiprop.json` | catálogo más nuevo, multi-firma | manda sobre los de septiembre y octubre; hoy lo corrige `CANON.json` |
| `catalogo_detallado_50k.json`, `catalogo_lucid_50k.json` | detalle 50K; escalado de contratos de Flex | el escalado sigue igual (página oficial leída hoy); lo demás, vencido |
| `tools/lucid_plan.py`, `tools/cartera_lucid.py` | rotación Lucid con mínimo intradía, límite diario y pase a real | motor de referencia; le faltan el escalado de contratos y los precios de hoy |
| `edgelab/propfirm/ev.py` + `rules.py` | reglas generales de las demás firmas | vigente; una cuenta por vez |
| `edgelab/propfirm/cuenta.py` | cuentas de saldo fijo | es del otro agente |
| `PROPFIRM_EV_DISENO_20260926.md` | teoría: sin ventaja se aprueba 35–44 % antes de costos; valor ligeramente negativo a precio de lista; la prueba premia tamaño y la fondeada lo castiga | vigente. Los trabajos originales (Villahermosa, Hall) NO están en `corpus/`: leído sólo el resumen |
| `lucid_plan` RESULTADO / `PLANES.json` | plan A 150K: +28.239 a 12 meses con ventaja completa; plan B 50K a mitad: P 0,80 | mezcla días que hoy no puedo leer (REP y HOLDOUT-A5): sirve de contexto, no de elección |
| `fundedsync_props_desc_20261222` | lo mismo sólo en DESC | vigente para T/R/Z |
| F-RIESGO-SEGUN-ESTADO-DE-CUENTA-V2 | fuerte en la prueba y suave en la fondeada | se vuelve a medir acá |
| F-SIM-PROP-SOLO-CIERRE-SESGADA | sin mínimo intradía, el simulador miente a favor | regla fija en todo lo mío |
| F-LUCID-CUENTAS-CHICAS | las chicas rinden más por dólar | se vuelve a medir con límite diario y contratos enteros |

## Contradicciones y cuál manda
1. **Riesgo según colchón:** V2 dice que suma 21–27 %; `cartera_nt8` (25-nov) dice que empeora en 150K con 1 micro. No chocan: con 1 micro no hay escalón. Se prueba con más micros.
2. **«Cuenta zombi»:** bajar el riesgo cerca del piso alarga la cuenta sin que cobre. Se incluye como variante.
3. **Bots en TakeProfitTrader:** prohibidos (oct.), condicional (22-nov), prohibidos (DR3). **Resuelto hoy:** la política universal n.º 1 oficial dice «No Trading Bots or Algos». Descartada.
4. **Topstep y Argentina:** DR1 informa Combines bloqueados desde el 2026-12-15. **Confirmado hoy en la página oficial:** altas nuevas de Argentina, sólo Challenges. No se recomienda como primera firma.
5. **Precio Lucid 150K:** 214 (nov.) contra 260 (lista de terceros). Dos listas de diciembre dan 226 y 233 con cupón: se simula con 233.
6. **Repartir T, R y Z entre cuentas:** DR lo propone como diversificación. Lucid (página del 16-nov, leída hoy) prohíbe posiciones opuestas en cuentas separadas **incluso entre activos correlacionados** (largo ES en una y corto NQ en otra), y también **entre firmas**. T y Z se oponen en 56 de 155 días compartidos; T y R en 16 de 178; R y Z en 10 de 13. Manda la firma: se opera la mezcla neta, igual en todas las cuentas.
7. **Tope de retiros:** el catálogo decía 5 y listo. Hoy: tras el 5.º retiro pasan a real todas las fondeadas con al menos un cobro; el resto se cierra (se devuelve el precio si queda ≥50 % de la pérdida máxima). Se puede cobrar la salida en vez de operar en real.

## Lo que está vencido
- Consistencia Flex: 40 % por defecto (50 % pagando un agregado), no 50 %.
- LucidDaily no estaba en el catálogo viejo: colchón obligatorio, sin tope por retiro, noticias rojas prohibidas.
- Precios de octubre y noviembre, todos.

## Lista cerrada de lo que se simula
- **Series (DESC, mínimo del día, micros enteros):** T+R+Z neto; T+R; R+Z; ORB EVENTO; IBS sesión siguiente; mezcla de todo.
- **Planes:** Lucid Flex 25/50/100/150K (con límite diario, 40 %); Lucid Pro 25/50K; Lucid Daily 50K; MFFU, Tradeify y Topstep 50K si las reglas se verifican y aceptan bots.
- **Riesgo:** 4 a 6 escalones, distinto en prueba y fondeada; freno según distancia al piso.
- **Cuentas a la vez:** 1, 2, 3, 5 y 10. **Compra:** junta, escalonada 1/2/4 semanas, sólo tras quemar la anterior.
- **Recompra:** inmediata, con pausa, con presupuesto mensual. **Retiro:** mínimo apenas se puede, o máximo, o dejando colchón. **Cobros:** reinvertir o guardar.
- **Ventaja:** medida, mitad (decide) y cero. **Golpes:** tres primeros meses a mitad; 1 de 5 cobros negado; cierre de la firma al mes 9.
