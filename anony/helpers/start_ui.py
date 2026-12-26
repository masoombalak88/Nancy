from PIL import Image, ImageDraw, ImageFont, ImageFilter
from io import BytesIO
import math
import os

W, H = 1200, 1450

BG = (10, 10, 15)
CARD = (19, 18, 27)
PURPLE = (112, 45, 155)
LIGHT = (220, 190, 255)
WHITE = (248, 245, 255)
MUTED = (170, 165, 185)


def font(size, bold=False):
    path = (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        if bold else
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    )
    return ImageFont.truetype(path, size)


def center(draw, xy, text, fnt, color):
    box = draw.textbbox((0, 0), text, font=fnt)
    tw = box[2] - box[0]
    th = box[3] - box[1]
    draw.text(
        (xy[0] - tw / 2, xy[1] - th / 2 - box[1]),
        text,
        font=fnt,
        fill=color,
    )


def rounded_gradient(size, top, bottom, radius=25):
    w, h = size
    image = Image.new("RGB", size)
    pixels = image.load()

    for y in range(h):
        t = y / max(1, h - 1)
        color = tuple(
            int(top[i] * (1 - t) + bottom[i] * t)
            for i in range(3)
        )
        for x in range(w):
            pixels[x, y] = color

    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=radius,
        fill=255,
    )
    return image, mask


def make_banner():
    w, h = 1080, 390

    banner = Image.new("RGB", (w, h), (12, 8, 26))
    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)

    # Purple and blue neon glow
    gd.ellipse(
        (270, -130, 810, 440),
        fill=(115, 30, 210, 110),
    )
    gd.ellipse(
        (350, -70, 730, 370),
        fill=(35, 50, 180, 90),
    )

    glow = glow.filter(ImageFilter.GaussianBlur(65))
    banner = Image.alpha_composite(
        banner.convert("RGBA"), glow
    )

    d = ImageDraw.Draw(banner)

    # Audio waveform
    for i in range(65):
        x = 25 + i * 16
        amplitude = (
            12
            + abs(math.sin(i * 0.48)) * 75
            + abs(math.sin(i * 0.17)) * 25
        )

        color = (
            (155, 75, 255, 220)
            if i % 2 else
            (30, 145, 255, 220)
        )

        d.rounded_rectangle(
            (
                x,
                195 - amplitude,
                x + 7,
                195 + amplitude,
            ),
            radius=5,
            fill=color,
        )

    # Headphone arch
    d.arc(
        (385, 30, 695, 350),
        185,
        355,
        fill=(195, 135, 255, 255),
        width=24,
    )

    # Ear cups
    d.rounded_rectangle(
        (385, 165, 445, 285),
        radius=22,
        fill=(65, 45, 100, 255),
        outline=(205, 145, 255, 255),
        width=6,
    )

    d.rounded_rectangle(
        (635, 165, 695, 285),
        radius=22,
        fill=(65, 45, 100, 255),
        outline=(205, 145, 255, 255),
        width=6,
    )

    center(
        d,
        (540, 170),
        "NANCY",
        font(52, True),
        (255, 255, 255, 255),
    )

    center(
        d,
        (540, 230),
        "M U S I C",
        font(28, True),
        (210, 165, 255, 255),
    )

    center(
        d,
        (540, 310),
        "PREMIUM VOICE CHAT MUSIC",
        font(17, True),
        (190, 175, 220, 255),
    )

    return banner.convert("RGB")


def generate_start_image(user_name="Music Lover"):

    image = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(image)

    # Main card
    draw.rounded_rectangle(
        (35, 30, 1165, 1420),
        radius=45,
        fill=CARD,
        outline=(48, 37, 65),
        width=3,
    )

    # Header
    draw.text(
        (85, 70),
        "NANCY MUSIC",
        font=font(47, True),
        fill=WHITE,
    )

    draw.rounded_rectangle(
        (920, 78, 1090, 135),
        radius=25,
        fill=(22, 65, 42),
    )

    center(
        draw,
        (1005, 106),
        "ONLINE",
        font(23, True),
        (85, 240, 145),
    )

    # Banner
    banner = make_banner()
    image.paste(banner, (60, 165))
    draw.rounded_rectangle(
        (60, 165, 1140, 555),
        radius=28,
        outline=(65, 43, 90),
        width=3,
    )

    # Welcome
    draw.text(
        (85, 600),
        f"Hey, {user_name}!",
        font=font(43, True),
        fill=WHITE,
    )

    draw.text(
        (85, 680),
        "Welcome to Nancy Music.",
        font=font(36),
        fill=WHITE,
    )

    draw.text(
        (85, 750),
        "Your ultimate Telegram voice chat",
        font=font(31),
        fill=WHITE,
    )

    draw.text(
        (85, 795),
        "music companion.",
        font=font(31),
        fill=WHITE,
    )

    # Feature text
    draw.text(
        (85, 875),
        "HIGH QUALITY AUDIO",
        font=font(23, True),
        fill=LIGHT,
    )

    draw.text(
        (85, 915),
        "FAST PLAYBACK  |  PREMIUM EXPERIENCE",
        font=font(21, True),
        fill=MUTED,
    )

    # Button-like visual decorations
    # Actual clickable buttons will be Telegram keyboard buttons.
    draw.rounded_rectangle(
        (85, 990, 1115, 1105),
        radius=25,
        fill=(65, 30, 91),
        outline=(105, 60, 145),
        width=2,
    )

    center(
        draw,
        (600, 1048),
        "ADD NANCY TO YOUR GROUP",
        font(32, True),
        WHITE,
    )

    # Two-column visual grid
    items = [
        ("HELP", "SUPPORT"),
        ("UPDATES", "OWNER"),
    ]

    y = 1130

    for left, right in items:
        for col, label in enumerate((left, right)):
            x = 85 + col * 520

            draw.rounded_rectangle(
                (x, y, x + 495, y + 85),
                radius=20,
                fill=(65, 30, 91),
                outline=(95, 55, 130),
                width=2,
            )

            center(
                draw,
                (x + 247, y + 42),
                label,
                font(25, True),
                WHITE,
            )

        y += 100

    # Footer
    center(
        draw,
        (600, 1370),
        "POWERED BY NANCY MUSIC",
        font(21, True),
        MUTED,
    )

    output = BytesIO()
    output.name = "nancy_start.png"

    image.save(output, "PNG", optimize=True)
    output.seek(0)

    return output
