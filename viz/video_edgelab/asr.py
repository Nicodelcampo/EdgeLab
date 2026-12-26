import soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
x,_=sf.read("aud/mezcla.wav");s,_=WhisperModel("small",device="cpu",compute_type="int8",cpu_threads=2).transcribe(resample_poly(x.mean(1),1,3).astype("float32"),language="es")
for g in s: print(f"{g.start:5.1f} {g.text}")
