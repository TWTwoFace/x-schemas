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

    # Разделяем на каналы
    r, g, b, a = original.split()

    # Создаем новое изображение нужного цвета (без прозрачности)
    if len(fill_color) == 3:  # Если передан RGB
        color_image = Image.new("RGB", original.size, fill_color)
    else:  # Если передан RGBA
        color_image = Image.new("RGBA", original.size, fill_color)
        # Если цвет с прозрачностью, нужно правильно объединить

    # Конвертируем цветное изображение в RGBA
    color_image_rgba = color_image.convert("RGBA")

    # Вставляем цветное изображение, используя альфа-канал как маску
    # НО наоборот: там где альфа НЕ равна 0, будет виден цвет
    # Для этого создаем инвертированную маску? Нет, правильнее так:

    # Вариант 1: самый простой - создать новое изображение и применить маску
    result = Image.new("RGBA", original.size)

    # Закрашиваем всё цветом
    result.paste(color_image_rgba, (0, 0))

    # Накладываем оригинальный альфа-канал (прозрачность)
    result.putalpha(a)
    return result

def main() -> None:
    with Image.open("test_assets/test.png").convert("RGBA") as img:
        quantized = img.quantize(16)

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

main()