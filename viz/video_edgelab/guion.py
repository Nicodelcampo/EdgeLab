# id, texto en pantalla (también el que se espera oír)
L=[
("a1","Mirá esta curva. Sube, sin parar. Es hermosa."),
("a2","Y es mentira."),
("b1","La hicimos tirando monedas. Veinte mil veces. Y te mostramos solamente la más linda."),
("b2","Con suficientes intentos, el azar siempre encuentra la forma de parecer un genio."),
("c1","EdgeLab nació para lo contrario. No busca curvas lindas: busca las que resisten."),
("d1","Cada idea entra con una explicación, escrita antes de mirar el resultado. Y después hacemos todo lo posible por destruirla."),
("d2","Le cobramos los costos reales."),
("d3","La enfrentamos contra el azar."),
("d4","La soltamos en años que nunca vio."),
("e1","Y si todavía sigue en pie, la espera una bóveda. Datos bajo llave, que se abren una sola vez. Sin segunda oportunidad."),
("f1","Ya van más de 538 millones de pruebas. Todas anotadas. Sobre todo, las que fallaron."),
("g1","Unos agentes de inteligencia artificial proponen. Otros, distintos, intentan refutarlos. Y cada error que encontramos se convierte en una guarda para que no vuelva a pasar."),
("j1","Encontrar una estrategia que gane de verdad es rarísimo. De casi mil campañas, apenas diez llegaron a nuestro nivel más alto: ventaja probable, con costos, y en datos que nunca habían visto."),
("j2","Ninguna es perfecta. Sola, cualquiera tiene meses malos."),
("j3","Pero juntas, es otra cosa. Cuando una afloja, otra sostiene. Eso es una canasta."),
("j4","En la bóveda, la canasta de tres cerró en positivo doce de dieciséis meses. Pocas, buenas, y distintas entre sí."),
("h1","Por eso somos tan exigentes: si una idea va a fallar, que falle acá adentro. No allá afuera."),
("i1","Esto es EdgeLab."),
]
# cómo se le escribe al motor para que pronuncie en rioplatense
D=dict(EdgeLab="Edch Lab",fallaron="fasharon",fallar="fashar",falle="fashe",allá="ashá",llave="shave",Ya="Sha",millones="mishones",sellados="seshados",llegaron="shegaron",**{"538":"quinientos treinta y ocho"})
import re
def dicho(s): return re.sub(r"[\wáéíóúñ]+",lambda m:D.get(m[0],m[0]),s)
L=[(i,dicho(c),c) for i,c in L]
if __name__=="__main__":
    print(sum(len(t.split()) for _,t,_ in L),"palabras")
    for x in L: print(x[0],x[1])
