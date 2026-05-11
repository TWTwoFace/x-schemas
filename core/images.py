import uuid
from pathlib import Path

from PIL import Image
import os

from settings.configs import settings, OUTPUT_DIR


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


def fill_save_transparency(
    image: Image.Image, fill_color: tuple[int, int, int, int]
) -> Image.Image:
    original = image.convert("RGBA")
    filled_image = Image.new("RGBA", original.size, fill_color)
    filled_image.paste(original, (0, 0), original)
    return filled_image


def fill_opaque_areas(
    image: Image.Image, fill_color: tuple[int, int, int, int]
) -> Image.Image:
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


def fill_by_grid(image: Image.Image) -> None:
    small_grid = Image.new("RGBA", image.size, (0, 0, 0, 0))

    with Image.open("assets/cell_small.png").convert("RGBA") as small_grid_tile:
        small_grid_tile = small_grid_tile.resize(
            (settings.PIXEL_WIDTH, settings.PIXEL_WIDTH)
        )
        for x in range(0, image.width, settings.PIXEL_WIDTH):
            for y in range(0, image.height, settings.PIXEL_WIDTH):
                small_grid.paste(small_grid_tile, (x, y))

    big_grid = Image.new("RGBA", image.size, (0, 0, 0, 0))

    if not (
        image.width < settings.GRID_WIDTH * 2 or image.height < settings.GRID_WIDTH * 2
    ):
        with Image.open("assets/cell_large.png").convert("RGBA") as grid_tile:
            grid_tile = grid_tile.resize((settings.GRID_WIDTH, settings.GRID_WIDTH))
            for x in range(0, image.width, settings.GRID_WIDTH):
                for y in range(0, image.height, settings.GRID_WIDTH):
                    big_grid.paste(grid_tile, (x, y))

    image.alpha_composite(small_grid)
    image.alpha_composite(big_grid)


def create_schema(image_path: str, quantize: int = 16) -> Path:

    output: Path

    with Image.open(image_path) as img:
        quantized = img.convert("RGBA").quantize(quantize)

        tiles = load_tiles("assets", (settings.PIXEL_WIDTH, settings.PIXEL_WIDTH))
        mosaic_image = Image.new(
            "RGBA",
            (
                quantized.width * settings.PIXEL_WIDTH,
                quantized.height * settings.PIXEL_WIDTH,
            ),
            "white",
        )
        colored = quantized.convert("RGBA")

        for x in range(quantized.width):
            for y in range(quantized.height):
                r, g, b, a = colored.getpixel((x, y))

                if a == 0:
                    image = Image.new(
                        "RGBA", (settings.PIXEL_WIDTH, settings.PIXEL_WIDTH), "white"
                    )
                    mosaic_image.paste(
                        image, (x * settings.PIXEL_WIDTH, y * settings.PIXEL_WIDTH)
                    )
                    continue

                pixel = quantized.getpixel((x, y))
                tile: Image.Image = tiles[pixel]
                color = (255 - r, 255 - g, 255 - b, 255)
                tile = fill_opaque_areas(tile, color)
                tile = fill_save_transparency(tile, colored.getpixel((x, y)))

                mosaic_image.paste(
                    tile, (x * settings.PIXEL_WIDTH, y * settings.PIXEL_WIDTH)
                )
                tile.close()

        fill_by_grid(mosaic_image)

        output = OUTPUT_DIR / f"{uuid.uuid4().hex}.png"
        mosaic_image.save(output)

    return output
