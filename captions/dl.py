import os
os.environ["U2NET_HOME"]=os.path.abspath("models/rembg")
os.environ["HF_HOME"]=os.path.abspath("models/hf")
from rembg import new_session
new_session("birefnet-portrait"); print("rembg ok")
from faster_whisper import WhisperModel
WhisperModel("small", device="cpu", compute_type="int8", download_root="models/whisper"); print("whisper ok")
