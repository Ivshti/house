"""Contact sheet of the last twelve renders: python3 sheet.py"""
import glob
from PIL import Image
f = sorted(glob.glob("renders/*.jpg"))[-12:]; o = Image.new("RGB", (3 * 480, 4 * 270), "white")
for i, p in enumerate(f): o.paste(Image.open(p).resize((480, 270)), (i % 3 * 480, i // 3 * 270))
o.save("sheet.jpg", quality=85)
