"""Build the GitHub profile banner and section dividers.

Run: python tools/build_banner.py
Inputs are the ray-traced PNGs in assets/render_src/. Output goes to assets/.
"""
import random
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "assets" / "render_src"
OUT = ROOT / "assets"
FONT_BOLD = Path("C:/Windows/Fonts/arialbd.ttf")
FONT_REG = Path("C:/Windows/Fonts/segoeui.ttf")
FONT_MONO = Path("C:/Windows/Fonts/consolab.ttf")

CYAN = (94, 231, 255)
MAGENTA = (255, 79, 216)


def space(width, height, seed=7):
    random.seed(seed)
    base = Image.new("RGBA", (width, height), (4, 6, 12, 255))

    glow = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-180, -260, width * 0.62, height * 0.95], fill=(*CYAN, 62))
    gd.ellipse([width * 0.42, -160, width + 200, height * 0.85], fill=(*MAGENTA, 54))
    gd.ellipse([width * 0.18, height * 0.55, width * 0.88, height + 220], fill=(46, 96, 190, 44))
    base = Image.alpha_composite(base, glow.filter(ImageFilter.GaussianBlur(110)))

    stars = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(340):
        x = random.randrange(width)
        y = random.randrange(height)
        r = random.choice([0.5, 0.6, 0.8, 1.0, 1.3])
        a = random.randrange(35, 175)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(210, 235, 255, a))
    base = Image.alpha_composite(base, stars.filter(ImageFilter.GaussianBlur(0.35)))
    return base


def protein(name, width, alpha=1.0, blur=0.0, tint=None):
    image = Image.open(SRC / name).convert("RGB")
    bbox = ImageChops.difference(image, Image.new("RGB", image.size, (0, 0, 0))).getbbox()
    if bbox:
        image = image.crop(bbox)
    ratio = width / image.width
    image = image.resize((width, max(1, int(image.height * ratio))), Image.Resampling.LANCZOS)
    if tint:
        wash = Image.new("RGB", image.size, tint)
        image = Image.blend(image, wash, 0.22)
    mask = image.convert("L").point(lambda v: min(255, int(v * 1.75)))
    layer = image.convert("RGBA")
    layer.putalpha(mask)
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    if alpha != 1.0:
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    return layer


def glow_under(canvas, layer, xy, strength=0.55, radius=26, color=CYAN):
    halo = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    halo.paste(Image.new("RGBA", layer.size, (*color, 255)), xy, layer.getchannel("A"))
    halo = halo.filter(ImageFilter.GaussianBlur(radius))
    halo.putalpha(halo.getchannel("A").point(lambda v: int(v * strength)))
    return Image.alpha_composite(canvas, halo)


def gradient_text(canvas, text, xy, font, stops, mask_height_extra=8):
    x, y = xy
    box = canvas.draw.textbbox((x, y), text, font=font)
    w = max(1, box[2] - box[0])
    h = max(1, box[3] - box[1])
    grad = Image.new("RGB", (w, h + mask_height_extra), (255, 255, 255))
    gp = grad.load()
    segments = len(stops) - 1
    for px in range(w):
        t = px / max(1, w - 1) * segments
        i = min(segments - 1, int(t))
        f = t - i
        a, b = stops[i], stops[i + 1]
        c = tuple(int(a[k] + (b[k] - a[k]) * f) for k in range(3))
        for py in range(grad.height):
            gp[px, py] = c
    # draw at local origin; mask top is box[1] relative to the text anchor
    mask = Image.new("L", (w, h + mask_height_extra), 0)
    ImageDraw.Draw(mask).text((0, -box[1]), text, font=font, fill=255)
    canvas.paste(grad, (x, y), mask)


def draw_text(canvas, text, xy, font, fill):
    canvas.draw.text(xy, text, font=font, fill=fill)


def place(canvas, layer, xy):
    canvas.alpha_composite(layer, xy)


def build_banner():
    W, H = 1600, 420
    canvas = space(W, H)
    canvas.draw = ImageDraw.Draw(canvas)

    # distant complexes, small and dim for depth
    far_t4 = protein("7vs5_t4_capsid.png", 300, alpha=0.34, blur=1.8, tint=CYAN)
    place(canvas, far_t4, (-40, 150))
    far_t7 = protein("3j7v_t7_capsid.png", 250, alpha=0.26, blur=2.4, tint=MAGENTA)
    place(canvas, far_t7, (1380, 20))

    # mid ground chaperonin
    mid_groel = protein("1aon_groel_groes.png", 420, alpha=0.62, blur=0.9, tint=CYAN)
    canvas = glow_under(canvas, mid_groel, (1080, 175), strength=0.4, radius=30)
    canvas.draw = ImageDraw.Draw(canvas)
    place(canvas, mid_groel, (1080, 175))

    # hero complex: ATP synthase, large and sharp
    atp = protein("5ara_atp_synthase.png", 700, alpha=1.0, blur=0.0, tint=CYAN)
    halo = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    halo.paste(Image.new("RGBA", atp.size, (*CYAN, 255)), (610, -95), atp.getchannel("A"))
    canvas = Image.alpha_composite(canvas, halo.filter(ImageFilter.GaussianBlur(46)))
    canvas.draw = ImageDraw.Draw(canvas)
    place(canvas, atp, (610, -95))

    # left scrim so the title stays legible over the proteins
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for i in range(820):
        sd.line([(i, 0), (i, H)], fill=(4, 6, 12, int(220 * (1 - i / 820) ** 1.6)))
    canvas = Image.alpha_composite(canvas, scrim)
    canvas.draw = ImageDraw.Draw(canvas)

    # orbital accents around the ATP synthase
    orbit = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(orbit)
    od.ellipse([610, -70, 1310, 630], outline=(*CYAN, 55), width=2)
    od.ellipse([690, -30, 1230, 510], outline=(*MAGENTA, 38), width=2)
    canvas = Image.alpha_composite(canvas, orbit.filter(ImageFilter.GaussianBlur(0.4)))
    canvas.draw = ImageDraw.Draw(canvas)

    title_font = ImageFont.truetype(str(FONT_BOLD), 96)
    sub_font = ImageFont.truetype(str(FONT_REG), 24)
    mono_font = ImageFont.truetype(str(FONT_MONO), 17)

    gradient_text(canvas, "VIHAAN PATEL", (74, 118), title_font,
                  [(232, 248, 255), CYAN, (245, 250, 255), MAGENTA])
    canvas.draw = ImageDraw.Draw(canvas)
    draw_text(canvas, "COMPUTATIONAL BIOLOGY  /  MOLECULAR VISUALIZATION  /  MACHINE LEARNING",
              (78, 232), sub_font, (176, 205, 226, 255))
    canvas.draw.line([(78, 276), (430, 276)], fill=(*CYAN, 180), width=2)
    draw_text(canvas, "PROTEIN FOLDING MODELS  ·  NEURAL NETWORKS  ·  STRUCTURAL DATA",
              (78, 298), mono_font, (128, 158, 186, 255))

    bottom = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(bottom)
    for i in range(90):
        bd.line([(0, H - 90 + i), (W, H - 90 + i)], fill=(4, 6, 12, int(i / 90 * 150)))
    canvas = Image.alpha_composite(canvas, bottom)

    path = OUT / "profile-banner.png"
    canvas.convert("RGB").save(path, optimize=True)
    print(f"wrote {path.name} ({path.stat().st_size} bytes)")


def build_divider(name, label, protein_file, tint):
    W, H = 1600, 130
    canvas = space(W, H, seed=len(label))
    canvas.draw = ImageDraw.Draw(canvas)
    ghost = protein(protein_file, 460, alpha=0.30, blur=2.0, tint=tint)
    place(canvas, ghost, (1130, -150))

    font = ImageFont.truetype(str(FONT_BOLD), 42)
    mono = ImageFont.truetype(str(FONT_MONO), 18)
    canvas.draw.line([(70, 96), (1530, 96)], fill=(*tint, 90), width=1)
    canvas.draw.text((70, 30), label, font=font, fill=(226, 241, 252, 255))
    canvas.draw.text((72, 82), "VIHAAN PATEL  /  SELECTED WORK", font=mono, fill=(*tint, 180))

    path = OUT / name
    canvas.convert("RGB").save(path, optimize=True)
    print(f"wrote {path.name} ({path.stat().st_size} bytes)")


if __name__ == "__main__":
    build_banner()
    build_divider("divider-visualization.png", "MOLECULAR VISUALIZATION", "6n7h_zinc_site.png", CYAN)
    build_divider("divider-learning.png", "CURRENTLY LEARNING", "1l2y_trp_cage.png", MAGENTA)
    build_divider("divider-machine-learning.png", "MACHINE LEARNING", "1aon_groel_groes.png", CYAN)
