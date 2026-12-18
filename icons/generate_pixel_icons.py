"""Generate the matching pixel mascot SVG and PWA PNG icons."""

from pathlib import Path
import struct
import zlib


OUT = Path(__file__).parent
COLORS = {
    "b": "#100b08",  # deepest brown
    "o": "#5a3c2a",  # outline
    "d": "#392417",  # dark chocolate
    "c": "#e5a65c",  # caramel
    "s": "#f4e7d8",  # warm skin / highlight
}
SIZE = 32


def rectangle(grid, x, y, width, height, color):
    for yy in range(y, y + height):
        for xx in range(x, x + width):
            if 0 <= xx < SIZE and 0 <= yy < SIZE:
                grid[yy][xx] = color


def mascot():
    grid = [[None for _ in range(SIZE)] for _ in range(SIZE)]

    # Barbell and plates.
    rectangle(grid, 5, 4, 22, 2, "o")
    rectangle(grid, 6, 4, 20, 1, "c")
    rectangle(grid, 3, 1, 4, 9, "o")
    rectangle(grid, 4, 2, 2, 7, "c")
    rectangle(grid, 25, 1, 4, 9, "o")
    rectangle(grid, 26, 2, 2, 7, "c")

    # Raised arms, with block shaped elbows and hands.
    for x, y in [(12, 12), (11, 11), (10, 10), (9, 9), (8, 8), (8, 7),
                 (19, 12), (20, 11), (21, 10), (22, 9), (23, 8), (23, 7)]:
        rectangle(grid, x, y, 2, 2, "o")
    for x, y in [(12, 12), (11, 11), (10, 10), (9, 9), (8, 8),
                 (19, 12), (20, 11), (21, 10), (22, 9), (23, 8)]:
        rectangle(grid, x + (1 if x < 16 else 0), y + 1, 1, 1, "s")
    rectangle(grid, 9, 5, 3, 3, "s")
    rectangle(grid, 20, 5, 3, 3, "s")
    rectangle(grid, 9, 5, 3, 1, "c")
    rectangle(grid, 20, 5, 3, 1, "c")

    # Head, dark hair, and face.
    rectangle(grid, 13, 8, 6, 7, "o")
    rectangle(grid, 14, 9, 4, 5, "s")
    rectangle(grid, 14, 8, 4, 2, "d")
    rectangle(grid, 15, 11, 1, 1, "d")
    rectangle(grid, 17, 11, 1, 1, "d")

    # Shirt, shorts, legs, and shoes.
    rectangle(grid, 11, 14, 10, 7, "o")
    rectangle(grid, 12, 14, 8, 6, "c")
    rectangle(grid, 13, 15, 2, 3, "s")
    rectangle(grid, 12, 20, 8, 3, "d")
    rectangle(grid, 13, 22, 3, 6, "o")
    rectangle(grid, 17, 22, 3, 6, "o")
    rectangle(grid, 14, 23, 1, 4, "s")
    rectangle(grid, 18, 23, 1, 4, "s")
    rectangle(grid, 12, 28, 5, 2, "c")
    rectangle(grid, 16, 28, 5, 2, "c")
    return grid


def horizontal_runs(grid):
    for y, row in enumerate(grid):
        x = 0
        while x < SIZE:
            color = row[x]
            end = x + 1
            while color is not None and end < SIZE and row[end] == color:
                end += 1
            if color is not None:
                yield x, y, end - x, color
            x = end


def write_svg(path, grid, with_background=False):
    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="512" height="512" viewBox="0 0 32 32" shape-rendering="crispEdges">'
    ]
    if with_background:
        parts.append(f'<rect width="32" height="32" fill="{COLORS["b"]}"/>')
        # Pixel stepped frame keeps the icon legible against launcher backgrounds.
        parts.extend([
            f'<path fill="{COLORS["o"]}" d="M2 0h28v1H2zM1 1h1v30H1zM30 1h1v30h-1zM2 31h28v1H2z"/>',
            f'<path fill="{COLORS["d"]}" d="M3 2h26v1H3zM2 3h1v26H2zM29 3h1v26h-1zM3 29h26v1H3z"/>',
        ])
    for x, y, width, color in horizontal_runs(grid):
        parts.append(f'<rect x="{x}" y="{y}" width="{width}" height="1" fill="{COLORS[color]}"/>')
    parts.append('</svg>')
    path.write_text('\n'.join(parts) + '\n', encoding='utf-8')


def png_chunk(kind, data):
    body = kind + data
    return struct.pack('!I', len(data)) + body + struct.pack('!I', zlib.crc32(body) & 0xffffffff)


def write_png(path, grid, size):
    background = (16, 11, 8, 255)
    palette = {
        key: tuple(int(COLORS[key][i:i + 2], 16) for i in (1, 3, 5)) + (255,)
        for key in COLORS
    }
    scale = size // SIZE
    raw = bytearray()
    for y in range(SIZE):
        for _ in range(scale):
            raw.append(0)  # PNG filter: none
            for x in range(SIZE):
                color = palette[grid[y][x]] if grid[y][x] else background
                raw.extend(color * scale)
    data = b'\x89PNG\r\n\x1a\n'
    data += png_chunk(b'IHDR', struct.pack('!2I5B', size, size, 8, 6, 0, 0, 0))
    data += png_chunk(b'IDAT', zlib.compress(bytes(raw), 9))
    data += png_chunk(b'IEND', b'')
    path.write_bytes(data)


art = mascot()
write_svg(OUT / 'mascote-pixel.svg', art)
write_svg(OUT / 'icon-pixel.svg', art, with_background=True)
write_png(OUT / 'icon-192.png', art, 192)
write_png(OUT / 'icon-512.png', art, 512)
