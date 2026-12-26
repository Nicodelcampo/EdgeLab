import sys;from cortes import cortes;from mos import mos
def malos(f): o,d,p=cortes(f);return sum(1 for t,a,b,h in o if a>-9 and h<=15)/d
if __name__=="__main__":
    for f in sys.argv[1:]: print(f.split('/')[-1],"mos",round(mos(f),2),"microcortes/s",round(malos(f),2))
