import os, sys, time
os.environ["U2NET_HOME"]=os.path.abspath("models/rembg")
from rembg import new_session, remove
from PIL import Image
model = os.environ.get("MODEL", "birefnet-portrait")
s = new_session(model)
start, end = int(sys.argv[1]), int(sys.argv[2])
d = f"work/masks_{model}"; os.makedirs(d, exist_ok=True)
for i in range(start, end+1):
    out = f"{d}/{i:04d}.png"
    if os.path.exists(out): continue
    t=time.time()
    remove(Image.open(f"work/frames/{i:04d}.png"), session=s, only_mask=True).save(out)
    print(i, round(time.time()-t,1), flush=True)
