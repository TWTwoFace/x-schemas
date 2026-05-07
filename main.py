from PIL import Image

img = Image.open("test_assets/test.png").convert("RGBA")

quantized = img.quantize(16)
quantized.save("test_assets/test_4bit.png")