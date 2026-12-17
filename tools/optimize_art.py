from PIL import Image
from pathlib import Path
root = Path(__file__).resolve().parent.parent / "assets" / "img"
for srcname, outname in [("hero-reading-room", "hero-reading-room"), ("closed-stacks", "closed-stacks")]:
    src = root / "raw" / (srcname + ".png")
    im = Image.open(src).convert("RGB")
    im.save(root / (outname + ".jpg"), "JPEG", quality=82, optimize=True, progressive=True)
    im2 = im.resize((768, round(im.height * 768 / im.width)), Image.LANCZOS)
    im2.save(root / (outname + "-768.jpg"), "JPEG", quality=82, optimize=True, progressive=True)
    print(outname, im.size, im2.size)
for f in ["hero-reading-room.jpg", "hero-reading-room-768.jpg", "closed-stacks.jpg", "closed-stacks-768.jpg"]:
    p = root / f
    print(f, p.stat().st_size if p.exists() else "MISSING")
