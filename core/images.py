import uuid
from pathlib import Path

from PIL import Image
import os

OUTPUT_DIR = Path("outputs")
OUTPUT_DIR.mkdir(exist_ok=True)

def load_tiles(tile_folder, target_size) -> list[Image.Image]:
    tiles = []

    for i in range(16):
        tile_path = os.path.join(tile_folder, f"{i+1}.png")

        if os.path.exists(tile_path):
            with Image.open(tile_path) as tile:
                image = tile.resize(target_size, Image.Resampling.LANCZOS)
                tiles.append(image)
        else:
            print(f"Внимание: тайл {i} не найден")

    return tiles

def fill_save_transparency(image: Image.Image, fill_color: tuple[int, int, int, int]) -> Image.Image:
    original = image.convert("RGBA")
    filled_image = Image.new("RGBA", original.size, fill_color)
    filled_image.paste(original, (0, 0), original)
    return filled_image


def fill_opaque_areas(image: Image.Image, fill_color: tuple[int, int, int, int]) -> Image.Image:
    original = image.convert("RGBA")

    r, g, b, a = original.split()

    if len(fill_color) == 3:  # Если передан RGB
        color_image = Image.new("RGB", original.size, fill_color)
    else:
        color_image = Image.new("RGBA", original.size, fill_color)

    color_image_rgba = color_image.convert("RGBA")

    result = Image.new("RGBA", original.size)
    result.paste(color_image_rgba, (0, 0))
    result.putalpha(a)

    return result

def create_schema(image_path: str, quantize: int = 16) -> Path:

    output: Path

    with Image.open(image_path) as img:
        quantized = img.convert("RGBA").quantize(quantize)

        tiles = load_tiles("assets", (50, 50))
        print(tiles)
        mosaic_image = Image.new("RGBA", (quantized.width * 50, quantized.height * 50), "white")
        colored = quantized.convert("RGBA")

        for x in range(quantized.width):
            for y in range(quantized.height):
                *_, a = colored.getpixel((x, y))

                if a == 0:
                    image = Image.new("RGBA", (50, 50), "white")
                    mosaic_image.paste(image, (x * 50, y * 50))
                    continue

                pixel = quantized.getpixel((x, y))
                tile: Image.Image = tiles[pixel]

                tile = fill_save_transparency(tile, colored.getpixel((x, y)))

                mosaic_image.paste(tile, (x * 50, y * 50))
                tile.close()



        output = OUTPUT_DIR / f"{uuid.uuid4().hex}.png"
        mosaic_image.save(output)

    return output

