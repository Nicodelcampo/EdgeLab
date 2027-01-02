# ¿Kalshi cobra de más o de menos en S&P, Nasdaq y petróleo? (plan, 2027-01-02)

Estado: PLAN escrito antes de medir. Sólo DESC. Nadie lo midió: Antigravity probó Polymarket en general y Codex el bitcoin de 15 minutos en Kalshi.

**Motivo:** el aficionado compra boletos baratos («¿y si sube mucho hoy?») y paga de más por ellos; quien se los vende cobra por quedarse con el susto. Si es verdad, vender lo barato gana, el contrato caro queda barato y pasa en los tres mercados a la vez. En contra: Polymarket no mostró ese error y la comisión de Kalshi es alta cerca de 50 centavos.

**Datos:** contratos diarios de las series KXINX, KXNASDAQ100 y KXWTI, con sus nombres viejos. Precio de compra y de venta por minuto de la API pública.

**Momentos:** 4 horas y 1 hora antes del cierre del contrato. Se decide con el precio de ese minuto y se compra al de un minuto después, cruzando la punta. Se guarda hasta la liquidación. Sólo contratos con 100 o más abiertos en ese momento (dato que ya se conocía) y con las dos puntas.

**Cuatro reglas fijas, según el punto medio del SÍ:**
1. `BARATO`: hasta 15 centavos, comprar el NO. Es la principal.
2. `CARO`: 85 centavos o más, comprar el SÍ.
3. `RANGO`: contratos «entre tal y tal» de 15 a 50 centavos, comprar el NO.
4. `CENTRO`: contratos «por encima» o «por debajo» de 35 a 65 centavos, comprar el NO (el aficionado prefiere decir que sí).

Son 8 pruebas con los tres mercados juntos. **Control:** comprar el lado contrario en los mismos contratos.

**Costo:** comisión general de hoy, 0,07 × precio × (1 − precio), aunque antes los índices pagaban menos. Castigo: 1 centavo más.

**Pasa si** los tres mercados juntos ganan neto con t de 2,5 o más (agrupado por día, ocho pruebas), en dos de tres mercados, en las dos mitades de los años y también con el centavo de castigo. Si no, se cierra. No se ve cuánta cantidad había a cada precio: aun pasando sería una pista.

## Cambio de fuente, antes de ver ningún resultado (2027-01-02)

La API rechaza la mitad de los pedidos desde la nube. Se usan las operaciones reales del archivo público `TrevorJS/kalshi-trades` (Hugging Face, junio de 2021 a enero de 2026), que dice a qué precio y de qué lado compró el que cruzó. Cambia esto y nada más:
- **Contratos:** además de los diarios, los de «por encima de» por hora (KXINXU y KXNASDAQ100U), porque `CENTRO` los necesita. Se juntan S&P con S&P y Nasdaq con Nasdaq.
- **Precio para decidir:** la última operación antes del momento, de hasta 60 minutos. **Entrada:** la primera compra real de nuestro lado en los 30 minutos siguientes, a ese precio. Se informa cuántos avisos quedan sin entrada.
- **Actividad:** 100 o más contratos negociados antes del momento, en vez de abiertos.
- Un contrato que abrió hace menos de 4 horas entra sólo en la medición de 1 hora.
