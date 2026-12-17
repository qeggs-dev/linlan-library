from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent / "planes" / "img"
RAW = ROOT / "raw"
NAMES = ["flesh-bite", "flesh-pan", "flesh-tube", "flesh-sew"]
SIZE = (1536, 1024)


def main() -> None:
    for name in NAMES:
        src = RAW / f"{name}.png"
        dst = ROOT / f"{name}.jpg"
        with Image.open(src) as opened:
            im = opened.convert("RGB")
            if im.size != SIZE:
                raise ValueError(f"{src} is {im.size}, expected {SIZE}")
            im.save(dst, "JPEG", quality=82, optimize=True, progressive=True)
        print(name, im.size, dst.stat().st_size)


if __name__ == "__main__":
    main()
