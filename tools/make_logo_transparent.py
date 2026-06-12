from collections import deque
from pathlib import Path

from PIL import Image, ImageFilter


ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets" / "ui" / "branding" / "rookgaard-logo.png"
OUTPUT = ROOT / "assets" / "ui" / "branding" / "rookgaard-logo-transparent.png"


def is_background(pixel):
    red, green, blue = pixel
    brightness = max(pixel)
    chroma = brightness - min(pixel)
    return brightness <= 42 and chroma <= 18


def main():
    source = Image.open(SOURCE).convert("RGB")
    width, height = source.size
    visited = bytearray(width * height)
    queue = deque()

    def enqueue(x, y):
        index = y * width + x
        if not visited[index] and is_background(source.getpixel((x, y))):
            visited[index] = 1
            queue.append((x, y))

    for x in range(width):
        enqueue(x, 0)
        enqueue(x, height - 1)
    for y in range(height):
        enqueue(0, y)
        enqueue(width - 1, y)

    while queue:
        x, y = queue.popleft()
        if x > 0:
            enqueue(x - 1, y)
        if x + 1 < width:
            enqueue(x + 1, y)
        if y > 0:
            enqueue(x, y - 1)
        if y + 1 < height:
            enqueue(x, y + 1)

    background = Image.new("L", source.size)
    background.putdata([255 if value else 0 for value in visited])
    background = background.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.65))
    alpha = background.point(lambda value: 255 - value)

    result = source.convert("RGBA")
    result.putalpha(alpha)
    result.save(OUTPUT)
    print(OUTPUT)


if __name__ == "__main__":
    main()
