# -*- coding: utf-8 -*-
"""对页馆四张子页图：读取 planes/img/raw/mirror-*.png，转 1536×1024 JPEG q82。"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "planes" / "img"
RAW = IMG / "raw"
NAMES = ["mirror-seats", "mirror-bind", "mirror-proof", "mirror-pupil"]
SIZE = (1536, 1024)


def main():
    for name in NAMES:
        src = RAW / (name + ".png")
        dst = IMG / (name + ".jpg")
        with Image.open(src) as im:
            if im.size != SIZE:
                raise SystemExit(f"{src.name}: unexpected size {im.size}, need {SIZE}")
            rgb = im.convert("RGB")
            rgb.save(dst, "JPEG", quality=82, optimize=True, progressive=True)
        with Image.open(dst) as out:
            if out.size != SIZE:
                raise SystemExit(f"{dst.name}: output size {out.size}, need {SIZE}")
            print(f"{name}.jpg {out.size[0]}x{out.size[1]} {dst.stat().st_size} bytes")


if __name__ == "__main__":
    main()
