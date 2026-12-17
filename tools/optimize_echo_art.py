from PIL import Image
from pathlib import Path
import os, shutil
root=Path(__file__).resolve().parent.parent / "planes" / "img"
raw=root / "raw"; raw.mkdir(exist_ok=True)
for name in ["echo-listen","echo-wire"]:
    png=root/(name+".png")
    if png.exists():
        os.replace(str(png), str(raw/(name+".png")))
    src=raw/(name+".png")
    im=Image.open(src).convert("RGB")
    im.save(root/(name+".jpg"),"JPEG",quality=82,optimize=True,progressive=True)
    print(name, im.size, (root/(name+".jpg")).stat().st_size)
