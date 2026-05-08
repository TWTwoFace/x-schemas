from PIL import Image
import os

def load_tiles(tile_folder, target_size) -> list[Image.Image]:
    tiles = []

    for i in range(16):
        tile_path = os.path.join(tile_folder, f"{i+1}.png")

        if os.path.exists(tile_path):
            tile = Image.open(tile_path)
            tile = tile.resize(target_size, Image.Resampling.LANCZOS)
            tiles.append(tile)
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

def create_schema(image_path: str, quantize: int = 16) -> None:
    with Image.open(image_path).convert("RGBA") as img:
        quantized = img.quantize(quantize)

        tiles = load_tiles("assets", (50, 50))
        print(tiles)
        mosaic_image = Image.new("RGBA", (quantized.width * 50, quantized.height * 50), "white")
        colored = quantized.convert("RGBA")

        for x in range(quantized.width):
            for y in range(quantized.height):
                pixel = quantized.getpixel((x, y))
                tile: Image.Image = tiles[pixel]

                tile = fill_opaque_areas(tile, colored.getpixel((x, y)))
                tile = fill_save_transparency(tile, (0, 0, 0, 255))

                mosaic_image.paste(tile, (x * 50, y * 50))

        mosaic_image.save("test_assets/mosaic.png")

