from pathlib import Path
import sys

from PIL import Image


def main() -> int:
    if len(sys.argv) != 5:
        print("usage: rgb_log_to_png.py <input_log> <reference_image> <output_png> <limit_pixels>")
        return 2

    input_log = Path(sys.argv[1])
    reference_image = Path(sys.argv[2])
    output_png = Path(sys.argv[3])
    limit_pixels = int(sys.argv[4])

    if not input_log.exists():
        print(f"input log not found: {input_log}")
        return 1
    if not reference_image.exists():
        print(f"reference image not found: {reference_image}")
        return 1

    ref = Image.open(reference_image).convert("RGB")
    width, height = ref.size
    expected = width * height
    max_pixels = min(expected, limit_pixels)

    pixels = []
    with input_log.open("r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            line = line.strip()
            if "0x" not in line:
                continue
            token = line.split("0x", 1)[1]
            token = token.strip()
            try:
                value = int(token, 16)
            except ValueError:
                continue
            r = (value >> 16) & 0xFF
            g = (value >> 8) & 0xFF
            b = value & 0xFF
            pixels.append((r, g, b))
            if len(pixels) >= max_pixels:
                break

    if not pixels:
        print("no pixel data found in log")
        return 1

    if len(pixels) < expected:
        pixels.extend([(0, 0, 0)] * (expected - len(pixels)))

    out = Image.new("RGB", (width, height))
    out.putdata(pixels[:expected])
    out.save(output_png)
    print(f"wrote {output_png}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
