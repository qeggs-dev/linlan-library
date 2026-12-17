from PIL import Image
from pathlib import Path
root=Path(__file__).resolve().parent.parent/"planes"/"img"
raw=root/"raw"; raw.mkdir(exist_ok=True)
for name in ["stair-landing","stair-lamp","stair-hand","stair-gauge"]:
    png=root/(name+".png")
    if not png.exists(): print("missing",name); continue
    im=Image.open(png).convert("RGB")
    im.save(raw/(name+".png"),"PNG",optimize=True)
    im.save(root/(name+".jpg"),"JPEG",quality=82,optimize=True,progressive=True)
    print(name, im.size, (root/(name+".jpg")).stat().st_size)
