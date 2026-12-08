"""Создать четыре оригинальные текстуры стен без внешних изображений."""

from pathlib import Path
from random import Random
from struct import pack
from zlib import compress, crc32

PALETTE = {
    "north": (51, 104, 119),
    "south": (132, 85, 52),
    "west": (85, 99, 118),
    "east": (65, 110, 93),
}


def chunk(kind: bytes, data: bytes) -> bytes:
    return pack(">I", len(data)) + kind + data + pack(">I", crc32(kind + data))


def main() -> None:
    root = Path(__file__).resolve().parents[1] / "textures"
    root.mkdir(exist_ok=True)
    for name, base in PALETTE.items():
        noise = Random(name)
        pixels = bytearray()
        for y in range(64):
            pixels.append(0)
            for x in range(64):
                seam = (x + (y // 16 % 2) * 16) % 32
                change = noise.randrange(-7, 8)
                if seam in (0, 31) or y % 16 in (0, 15):
                    change -= 31
                elif seam == 1 or y % 16 == 1:
                    change += 23
                elif seam in (4, 5) and y % 16 in (4, 5):
                    change += 42
                pixels.extend(max(0, min(255, component + change)) for component in base)
        header = pack(">IIBBBBB", 64, 64, 8, 2, 0, 0, 0)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
        png += chunk(b"IDAT", compress(pixels)) + chunk(b"IEND", b"")
        (root / f"{name}.png").write_bytes(png)


if __name__ == "__main__":
    main()
