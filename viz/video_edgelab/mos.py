import sys,numpy as np,soundfile as sf,onnxruntime as ort
from math import gcd
from scipy.signal import resample_poly
S=ort.InferenceSession("utmos/u.onnx",providers=["CPUExecutionProvider"])
def mos(f):
    x,s=sf.read(f);x=x.mean(1) if x.ndim>1 else x;g=gcd(s,16000);x=resample_poly(x,16000//g,s//g).astype("float32");x=x/np.abs(x).max()*.7
    return float(S.run(None,{S.get_inputs()[0].name:x[None]})[0].ravel()[0])
if __name__=="__main__":
    for f in sys.argv[1:]: print(f.split("/")[-1],round(mos(f),2),end="  ")
    print()
