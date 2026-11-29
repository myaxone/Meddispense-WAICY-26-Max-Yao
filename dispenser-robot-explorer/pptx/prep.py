# Prepares the static images build.js needs, next to the stills from capture.mjs:
# hero photo (16:9, darkened on the left for text), the two prototype photos cropped to their boxes,
# and the left-side fade that sits over the AI drawing (same stops as the site: solid to 27%, clear at 54%).
from pathlib import Path
from PIL import Image, ImageOps
HERE = Path(__file__).parent; IMG = HERE / "img"; A = HERE / "../site/assets"

def cover(src, w, h, cy=.45):
    im = Image.open(src).convert("RGB"); return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(.5, cy))

def left_fade(w, h, solid, clear, alpha_max=255):
    m = Image.new("L", (w, 1))
    for x in range(w):
        f = x / w; a = 1 if f <= solid else 0 if f >= clear else 1 - (f - solid) / (clear - solid)
        m.putpixel((x, 0), round(alpha_max * (a * a * (3 - 2 * a))))
    return m.resize((w, h))

hero = cover(A / "prototype-front.jpg", 2400, 1350)
black = Image.new("RGB", hero.size, "black")
hero = Image.composite(black, hero, left_fade(*hero.size, .3, .7, 245))
hero = Image.blend(hero, black, .3); hero.save(IMG / "hero-photo.jpg", quality=86)
cover(A / "prototype-front.jpg", 1066, 1120).save(IMG / "photo-front.jpg", quality=86)
cover(A / "prototype-side.jpg", 996, 1100).save(IMG / "photo-side.jpg", quality=86)
fade = Image.new("RGBA", (2400, 1350), (0, 0, 0, 0)); fade.putalpha(left_fade(2400, 1350, .27, .54)); fade.save(IMG / "ai-fade.png")
print("prep ok")
