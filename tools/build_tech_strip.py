"""Build the GitHub profile toolkit strip.

Run: python tools/build_tech_strip.py
Uses the local Simple Icons SVGs in assets/icons/ plus a few hand-drawn marks
for tools that do not have an official icon. Output: assets/tech-strip.png
"""
import random
import tempfile
from pathlib import Path

import pymupdf
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from reportlab.graphics import renderPDF
from svglib.svglib import svg2rlg

ROOT = Path(__file__).resolve().parents[1]
ICONS = ROOT / "assets" / "icons"
OUT = ROOT / "assets" / "tech-strip.png"

W, H, S = 1600, 360, 2
FONT_BOLD = Path("C:/Windows/Fonts/arialbd.ttf")
FONT_REG = Path("C:/Windows/Fonts/segoeui.ttf")
CYAN = (94, 231, 255)
MAGENTA = (255, 79, 216)
GREEN = (94, 255, 174)

ITEMS = [
    ("Python", "python", "language", None),
    ("PyTorch", "pytorch", "deep learning", None),
    ("NumPy", "numpy", "arrays", None),
    ("pandas", "pandas", "data frames", None),
    ("scikit-learn", "scikitlearn", "classical ML", None),
    ("Biopython", "python", "structural data", GREEN),
    ("PyMOL", "pymol", "molecular rendering", CYAN),
    ("RCSB PDB", "rcsb", "public structures", CYAN),
    ("py3Dmol", "py3dmol", "interactive 3D", MAGENTA),
    ("Jupyter", "jupyter", "notebooks", None),
    ("Git", "git", "version control", None),
    ("Linux / WSL", "linux", "environment", None),
    ("Streamlit", "streamlit", "dashboards", None),
    ("Neural networks", "neural", "architecture", CYAN),
    ("Protein folding", "folding", "structure models", MAGENTA),
]


def svg_icon(name, size=96):
    path = ICONS / f"{name}.svg"
    drawing = svg2rlg(str(path))
    pdf = Path(tempfile.gettempdir()) / f"{name}_tech_strip.pdf"
    renderPDF.drawToFile(drawing, str(pdf))
    doc = pymupdf.open(str(pdf))
    pix = doc[0].get_pixmap(matrix=pymupdf.Matrix(6, 6), alpha=True)
    raw = Path(tempfile.gettempdir()) / f"{name}_tech_strip_raw.png"
    pix.save(str(raw))
    doc.close()
    image = Image.open(raw).convert("RGBA")
    return image.resize((size, size), Image.Resampling.LANCZOS)


def tinted(image, color):
    solid = Image.new("RGBA", image.size, (*color, 255))
    solid.putalpha(image.getchannel("A"))
    return solid


def custom_icon(kind, size=96):
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    u = size / 96
    if kind == "pymol":
        for i in range(4):
            pts = [
                (16 + i * 13, 78 - i * 5),
                (32 + i * 11, 30 - i * 3),
                (54 + i * 8, 64 - i * 2),
                (78 - i * 6, 24 + i * 5),
            ]
            d.line(pts, fill=(*CYAN, 255 - i * 35), width=max(2, int(7 * u)), joint="curve")
        d.ellipse([66 * u, 12 * u, 86 * u, 32 * u], outline=(*MAGENTA, 230), width=max(1, int(3 * u)))
    elif kind == "rcsb":
        d.ellipse([16 * u, 12 * u, 80 * u, 84 * u], outline=(*CYAN, 210), width=max(1, int(3 * u)))
        for i in range(5):
            y = (28 + i * 10) * u
            d.line([(25 * u, y), (71 * u, y)], fill=(*CYAN, 180), width=max(1, int(2 * u)))
            d.ellipse([(25 + i * 2) * u, y - 4 * u, (33 + i * 2) * u, y + 4 * u], fill=(*MAGENTA, 235))
            d.ellipse([(63 - i * 2) * u, y - 4 * u, (71 - i * 2) * u, y + 4 * u], fill=(*CYAN, 235))
    elif kind == "py3dmol":
        d.line([(48 * u, 12 * u), (84 * u, 32 * u), (84 * u, 72 * u),
                (48 * u, 88 * u), (12 * u, 72 * u), (12 * u, 32 * u), (48 * u, 12 * u)],
               fill=(*CYAN, 220), width=max(1, int(3 * u)))
        d.line([(48 * u, 12 * u), (48 * u, 52 * u), (84 * u, 32 * u)], fill=(*MAGENTA, 210), width=max(1, int(3 * u)))
        d.line([(48 * u, 52 * u), (12 * u, 32 * u)], fill=(*MAGENTA, 210), width=max(1, int(3 * u)))
        d.line([(48 * u, 52 * u), (48 * u, 88 * u)], fill=(*MAGENTA, 210), width=max(1, int(3 * u)))
    elif kind == "neural":
        cols = [(20 * u, 28 * u), (20 * u, 68 * u),
                (48 * u, 20 * u), (48 * u, 48 * u), (48 * u, 76 * u),
                (76 * u, 34 * u), (76 * u, 62 * u)]
        edges = [(0, 2), (0, 3), (1, 3), (1, 4), (2, 5), (3, 5), (3, 6), (4, 6)]
        for a, b in edges:
            d.line([cols[a], cols[b]], fill=(*CYAN, 150), width=max(1, int(2 * u)))
        for i, (x, y) in enumerate(cols):
            r = 6 * u
            node_color = MAGENTA if i in (2, 3, 4) else CYAN
            d.ellipse([x - r, y - r, x + r, y + r], fill=(*node_color, 255))
    elif kind == "folding":
        d.line([(14 * u, 74 * u), (30 * u, 28 * u), (50 * u, 66 * u), (72 * u, 22 * u), (84 * u, 56 * u)],
               fill=(*MAGENTA, 235), width=max(2, int(7 * u)), joint="curve")
        d.line([(18 * u, 82 * u), (36 * u, 44 * u), (58 * u, 78 * u), (80 * u, 38 * u)],
               fill=(*CYAN, 210), width=max(2, int(5 * u)), joint="curve")
    return img


def get_icon(name, color):
    if name in {"pymol", "rcsb", "py3dmol", "neural", "folding"}:
        image = custom_icon(name)
    else:
        image = svg_icon(name)
    if color:
        image = tinted(image, color)
    return image


def main():
    random.seed(11)
    canvas = Image.new("RGBA", (W * S, H * S), (4, 7, 13, 255))

    glow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-100 * S, -180 * S, 700 * S, 300 * S], fill=(*CYAN, 42))
    gd.ellipse([1050 * S, -120 * S, W * S + 180 * S, 320 * S], fill=(*MAGENTA, 38))
    canvas = Image.alpha_composite(canvas, glow.filter(ImageFilter.GaussianBlur(70 * S)))

    stars = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(180):
        x = random.randrange(W * S)
        y = random.randrange(H * S)
        r = random.choice([0.5, 0.7, 1.0, 1.3]) * S
        a = random.randrange(30, 120)
        sd.ellipse([x - r, y - r, x + r, y + r], fill=(190, 225, 255, a))
    canvas = Image.alpha_composite(canvas, stars.filter(ImageFilter.GaussianBlur(0.3 * S)))

    d = ImageDraw.Draw(canvas)
    title_font = ImageFont.truetype(str(FONT_BOLD), 34 * S)
    sub_font = ImageFont.truetype(str(FONT_REG), 17 * S)
    label_font = ImageFont.truetype(str(FONT_BOLD), 20 * S)
    small_font = ImageFont.truetype(str(FONT_REG), 13 * S)

    d.text((48 * S, 22 * S), "WHAT I TEND TO WORK WITH", font=title_font, fill=(238, 248, 255, 255))
    d.text((50 * S, 65 * S), "tools, libraries, and ideas that keep showing up", font=sub_font,
           fill=(140, 178, 205, 255))
    d.line([(48 * S, 86 * S), (1552 * S, 86 * S)], fill=(*CYAN, 70), width=S)

    cols, rows = 5, 3
    gap = 14
    margin = 48
    card_w = (W - 2 * margin - (cols - 1) * gap) // cols
    card_h = 74
    start_y = 98

    for index, (label, icon_name, subtitle, color) in enumerate(ITEMS):
        row, col = divmod(index, cols)
        x = margin + col * (card_w + gap)
        y = start_y + row * (card_h + 10)
        d.rounded_rectangle([x * S, y * S, (x + card_w) * S, (y + card_h) * S],
                            radius=12 * S, fill=(11, 17, 28, 236), outline=(42, 78, 106, 170), width=S)
        accent = CYAN if index % 2 == 0 else MAGENTA
        d.rounded_rectangle([x * S, y * S, (x + 5) * S, (y + card_h) * S],
                            radius=3 * S, fill=(*accent, 190))

        icon = get_icon(icon_name, color).resize((48 * S, 48 * S), Image.Resampling.LANCZOS)
        canvas.alpha_composite(icon, ((x + 14) * S, (y + 13) * S))

        d.text(((x + 74) * S, (y + 16) * S), label, font=label_font, fill=(232, 245, 255, 255))
        d.text(((x + 75) * S, (y + 44) * S), subtitle, font=small_font, fill=(130, 170, 198, 255))

    canvas = canvas.resize((W, H), Image.Resampling.LANCZOS)
    canvas.convert("RGB").save(OUT, optimize=True)
    print(f"wrote {OUT.name} ({OUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
