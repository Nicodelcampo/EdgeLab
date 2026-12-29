"""Panel autónomo sin datos brutos de proveedores."""
import sys
from pathlib import Path
import pandas as pd
from evaluar import DIR

def generar():
    m=pd.read_csv(DIR/"MATRIZ14.csv")
    s=pd.read_csv(DIR/"TAMANO14.csv")
    t=s[(s.grupo=="base")|(s.extra==s.ret)].groupby(["firma","ret","h","grupo","tam"],as_index=False)[["cobro","caja","mediana","pierde","quemadas"]].mean()
    return (DIR/"panel14.html").read_text().replace("/*MATRIZ*/",m.to_json(orient="records")).replace("/*PLANES*/",t.to_json(orient="records"))


if __name__=="__main__":
    Path(sys.argv[1]).write_text(generar())
