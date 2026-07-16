"""Generate branded square quote cards for Thursday Truths posts."""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
MEDIA_DIR = ROOT / "content" / "media"

# Warm forest / wellness palette (not generic purple AI look)
BG_TOP = (22, 48, 43)
BG_BOTTOM = (45, 90, 72)
ACCENT = (212, 175, 106)
TEXT = (248, 245, 240)
MUTED = (200, 210, 205)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibri.ttf",
    ]
    bold_candidates = [
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/calibrib.ttf",
    ]
    paths = bold_candidates if bold else candidates
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def _gradient(size: tuple[int, int]) -> Image.Image:
    width, height = size
    img = Image.new("RGB", size)
    for y in range(height):
        ratio = y / max(height - 1, 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * ratio)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * ratio)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * ratio)
        for x in range(width):
            img.putpixel((x, y), (r, g, b))
    return img


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.ImageFont, max_width: int) -> list[str]:
    lines: list[str] = []
    for paragraph in text.split("\n"):
        if not paragraph.strip():
            lines.append("")
            continue
        words = paragraph.split()
        current = ""
        for word in words:
            trial = f"{current} {word}".strip()
            if draw.textlength(trial, font=font) <= max_width:
                current = trial
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
    return lines


def create_quote_card(
    quote: str,
    subtitle: str,
    brand: str = "@hnfathima",
    series: str = "Thursday Truths",
    outfile: Path | None = None,
) -> Path:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    size = (1080, 1080)
    img = _gradient(size)
    draw = ImageDraw.Draw(img)

    title_font = _font(36, bold=True)
    quote_font = _font(64, bold=True)
    sub_font = _font(34)
    brand_font = _font(28)

    # Accent bar
    draw.rectangle((80, 120, 220, 128), fill=ACCENT)
    draw.text((80, 150), series.upper(), font=title_font, fill=ACCENT)

    max_width = size[0] - 160
    quote_lines = _wrap(draw, quote, quote_font, max_width)
    y = 280
    for line in quote_lines:
        draw.text((80, y), line, font=quote_font, fill=TEXT)
        y += 78

    y += 30
    draw.rectangle((80, y, 160, y + 4), fill=ACCENT)
    y += 30
    for line in _wrap(draw, subtitle, sub_font, max_width):
        draw.text((80, y), line, font=sub_font, fill=MUTED)
        y += 44

    draw.text((80, size[1] - 100), brand, font=brand_font, fill=ACCENT)

    if outfile is None:
        safe = "".join(c if c.isalnum() else "-" for c in quote[:40].lower()).strip("-")
        outfile = MEDIA_DIR / f"{safe or 'thursday-truth'}.png"

    img.save(outfile, "PNG")
    return outfile


if __name__ == "__main__":
    from content_engine import next_post

    post = next_post(mark_used=False)
    path = create_quote_card(
        quote=post["image_quote"],
        subtitle=post["image_sub"],
        brand=post["brand"],
        series=post["series_name"],
        outfile=MEDIA_DIR / f"{post['id']}.png",
    )
    print(f"Created: {path}")
