"""Registro verificable de exploraciones DESC. K68: hereda los contratos de origen. Sin acceso a precios nuevos."""
import argparse
import csv
import gzip
import hashlib
import io
from pathlib import Path

D=Path(__file__).resolve().parent
ANTERIOR=D.parent/"regimen_nocturno_20261230"
# Tabla -> dimensiones que identifican una fila, magnitud publicada, unidad.
TABLAS={
    "BINARIAS41":("epoca clase minuto demora plazo","ev90","fraccion_por_apuesta"),
    "BLOQUES41":("plazo demora","diferencia_baja","limite_inferior_diferencia"),
    "MINUTOS41":("par evento grupo demora plazo","ev90","fraccion_por_apuesta"),
    "EUROPA41":("par evento grupo demora plazo","ev90","fraccion_por_apuesta"),
    "APORTE41":("pata","aporte","USD_incrementales"),
    "RETIROS41":("caso plan h","caja","USD_media_simulada"),
    "CONJUNTO42":("base modo oro","neto","USD_netos"),
    "RETIROS42":("base modo oro caso plan h","caja","USD_media_simulada"),
    "EXCESOS42":("base modo oro hora_ny","netos","contratos"),
    "DEMORAS42":("par grupo plazo demora empate pago","ev","fraccion_por_apuesta"),
}
GENERADOS={"REGISTRO42.csv","ARCHIVOS42.csv"}
DETALLES={"MINUTOS41.csv.gz","EUROPA41.csv.gz","TICKS41.csv.gz","OPERACIONES41.csv.gz",
          "DIAS41.csv","DIAS42.csv.gz","ADMISION42.csv.gz"}


def registro():
    vistos=set()
    for nombre,(dimensiones,metrica,unidad) in TABLAS.items():
        f=D/(nombre+".csv")
        with f.open(encoding="utf-8",newline="") as entrada:
            for fila,x in enumerate(csv.DictReader(entrada),2):
                etiqueta=" ".join(k+"="+x[k] for k in dimensiones.split())
                clave=nombre+" "+etiqueta
                if clave in vistos:
                    raise ValueError("Clave duplicada "+clave)
                vistos.add(clave)
                valor=x[metrica]
                estado=x.get("estado","medida")
                if not valor and estado!="excede_tope":
                    raise ValueError("Falta valor "+clave)
                yield (nombre[-2:],"DESC",f.name,fila,etiqueta,estado,metrica,valor,unidad)


def inventario():
    archivos={x.name for x in D.glob("*.csv*") if x.name not in GENERADOS}
    definidos={k+".csv" for k in TABLAS}|DETALLES|{"DEMO41.csv"}
    if archivos!=definidos:
        raise ValueError(f"Actualizar clasificación de tablas: {sorted(archivos^definidos)}")
    for carpeta in (ANTERIOR,D):
        for p in sorted(carpeta.glob("*.csv*")):
            if p.name in GENERADOS:
                continue
            clase=("antecedente" if carpeta==ANTERIOR else "plantilla_sin_resultados" if p.name=="DEMO41.csv"
                   else "detalle" if p.name in DETALLES else "resumen")
            abrir=gzip.open if p.suffix==".gz" else open
            with abrir(p,"rt",encoding="utf-8-sig",newline="") as entrada:
                filas=sum(1 for _ in csv.reader(entrada))-1
            yield (p.relative_to(D.parents[2]).as_posix(),clase,filas,hashlib.sha256(p.read_bytes()).hexdigest())


def emitir(escribir):
    for nombre,titulos,fuente in [
            ("REGISTRO42.csv","tanda bloque tabla linea dimensiones estado metrica valor unidad",registro),
            ("ARCHIVOS42.csv","archivo clase filas sha256",inventario)]:
        buf=io.StringIO(newline="")
        w=csv.writer(buf,lineterminator="\n")
        w.writerow(titulos.split())
        w.writerows(fuente())
        p=D/nombre
        contenido=buf.getvalue().encode()
        if escribir:
            p.write_bytes(contenido)
        elif p.read_bytes()!=contenido:
            raise ValueError(f"Registro desactualizado: {nombre}")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    emitir(cli.parse_args().write)
