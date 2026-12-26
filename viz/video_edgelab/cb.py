import torch,soundfile as sf,sys,time,json
_l=torch.load;torch.load=lambda *a,**k:_l(*a,**{**k,"map_location":"cpu"})
from chatterbox.mtl_tts import ChatterboxMultilingualTTS as C
def carga(h=4): torch.set_num_threads(h);return C.from_local("cb_latam","cpu")
