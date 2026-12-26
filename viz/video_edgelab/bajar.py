"""Baja los modelos que usan las voces (sólo hace falta para regenerar o medir tomas)."""
import os
from huggingface_hub import hf_hub_download
LATAM, BASE = "ResembleAI/Chatterbox-Multilingual-es-mx-latam", "ResembleAI/chatterbox"
A = [(LATAM, "t3_es_mx_latam.safetensors", "cb_latam/t3_mtl23ls_v2.safetensors"), (LATAM, "grapheme_mtl_merged_expanded_v1.json", None),
     (BASE, "s3gen.pt", None), (BASE, "ve.pt", None), (BASE, "conds.pt", None), (BASE, "Cangjie5_TC.json", None),
     ("OpenVoiceOS-Model-Exports/utmos-onnx", "utmos22_strong.onnx", "utmos/u.onnx")]
for repo, archivo, destino in A:
    q = destino or f"cb_latam/{archivo}"
    os.makedirs(os.path.dirname(q), exist_ok=True)
    if not os.path.lexists(q):
        os.symlink(os.path.realpath(hf_hub_download(repo, archivo)), q)
