from PIL import Image, ImageEnhance, ImageFilter
from pathlib import Path
import shutil
root=Path(__file__).resolve().parent.parent/"planes"/"img"
raw=root/"raw"; raw.mkdir(exist_ok=True)
for name in ["zero","mirror"]:
    src=root/(name+".jpg")
    im=Image.open(src).convert("RGB")
    im.save(raw/(name+".png"), "PNG", optimize=True)
    im.save(root/(name+".jpg"), "JPEG", quality=82, optimize=True, progressive=True)
    print(name, im.size, (root/(name+".jpg")).stat().st_size)
# flesh fallback: deep-crimson grading of the existing closed-stacks photograph
src=Path(__file__).resolve().parent.parent/"assets"/"img"/"closed-stacks.jpg"
im=Image.open(src).convert("RGB").resize((1536, round(Image.open(src).height*1536/Image.open(src).width)), Image.LANCZOS)
r,g,b=im.split()
r=r.point(lambda v:min(255,int(v*1.55+14)))
g=g.point(lambda v:int(v*0.42))
b=b.point(lambda v:int(v*0.34+3))
im=Image.merge("RGB",(r,g,b))
im=ImageEnhance.Contrast(im).enhance(1.12)
im=ImageEnhance.Color(im).enhance(1.25)
im.save(root/"flesh.jpg", "JPEG", quality=82, optimize=True, progressive=True)
print("flesh fallback", im.size, (root/"flesh.jpg").stat().st_size)
