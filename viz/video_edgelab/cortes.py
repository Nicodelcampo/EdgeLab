# dónde están los cortes bruscos y cómo son: hueco corto dentro de una palabra (malo) o pausa normal
import sys,numpy as np,soundfile as sf
def cortes(f):
    x,s=sf.read(f);x=x.mean(1) if x.ndim>1 else x;h=int(.005*s);n=len(x)//h;r=20*np.log10(np.sqrt((x[:n*h].reshape(n,h)**2).mean(1))+1e-6);M=np.percentile(r,95);o=[]
    for i in range(1,n):
        if r[i-1]>M-25 and r[i]-r[i-1]<-12:
            j=i
            while j<n and r[j]<r[i-1]-8: j+=1
            o.append((round(i*.005,2),int(r[i-1]-M),int(r[i:max(j,i+1)].min()-M),int((j-i)*5)))
    return o,n*.005,np.percentile(r,2)-M
if __name__=="__main__":
    for f in sys.argv[1:]: o,d,p=cortes(f);print(f.split('/')[-1],"dur",round(d,1),"piso",int(p),"| t, antes, fondo, hueco_ms:",o)
