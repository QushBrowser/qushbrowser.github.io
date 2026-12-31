#!/usr/bin/env python3
"""Generate localized 1200x630 Open Graph cards for the Qush website."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
SHOTS = OUT / "screenshots"

INK = (26, 26, 26)
MUTED = (107, 107, 107)
ACCENT = (47, 107, 255)
BG = (247, 249, 255)

ARIAL = "/System/Library/Fonts/Supplemental/Arial.ttf"
ARIAL_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
CJK_REGULAR = "/System/Library/Fonts/Hiragino Sans GB.ttc"
CJK_BOLD = "/System/Library/Fonts/Hiragino Sans GB.ttc"

CARDS = {
    "en": {
        "font": "latin", "shot": "en",
        "lines": ["The AI-native", "browser."],
        "tagline": ["Novels, video, and short dramas—your data stays on", "your device."],
        "chips": "MINIMAL  •  FAST  •  PRIVATE  •  CONTENT FIRST",
        "footer": "Android 8.0+  ·  About 560 KB  ·  Free",
    },
    "zh-Hans": {
        "font": "cjk", "shot": "zh-Hans",
        "lines": ["AI 原生的浏览器。"],
        "tagline": ["看小说、刷视频、追短剧，", "数据留在你的设备上。"],
        "chips": "极简  ·  高速  ·  隐私  ·  内容优先",
        "footer": "Android 8.0 及以上 · 免费 · 无需账号",
    },
    "zh-Hant": {
        "font": "cjk", "shot": "zh-Hant",
        "lines": ["AI 原生的瀏覽器。"],
        "tagline": ["看小說、看影片、追短劇，", "資料留在你的裝置上。"],
        "chips": "極簡  ·  高速  ·  隱私  ·  內容優先",
        "footer": "Android 8.0 及以上 · 免費 · 無需帳號",
    },
    "es": {
        "font": "latin", "shot": "es",
        "lines": ["El navegador", "nativo en IA."],
        "tagline": ["Novelas, vídeos y series cortas:", "tus datos se quedan en tu dispositivo."],
        "chips": "MÍNIMO  •  RÁPIDO  •  PRIVADO  •  CONTENIDO PRIMERO",
        "footer": "Android 8.0+ · Gratis · Sin cuenta",
    },
    "pt": {
        "font": "latin", "shot": "pt",
        "lines": ["O navegador", "nativo em IA."],
        "tagline": ["Romances, vídeos e séries curtas:", "os teus dados ficam no teu dispositivo."],
        "chips": "MÍNIMO  •  RÁPIDO  •  PRIVADO  •  CONTEÚDO PRIMEIRO",
        "footer": "Android 8.0+ · Grátis · Sem conta",
    },
    "pt-BR": {
        "font": "latin", "shot": "pt-BR",
        "lines": ["O navegador", "nativo em IA."],
        "tagline": ["Romances, vídeos e séries curtas:", "seus dados ficam no seu dispositivo."],
        "chips": "MÍNIMO  •  RÁPIDO  •  PRIVADO  •  CONTEÚDO PRIMEIRO",
        "footer": "Android 8.0+ · Grátis · Sem conta",
    },
    "ru": {
        "font": "latin", "shot": "ru",
        "lines": ["ИИ-нативный", "браузер."],
        "tagline": ["Романы, видео и короткие сериалы —", "ваши данные остаются на устройстве."],
        "chips": "МИНИМАЛИЗМ  •  СКОРОСТЬ  •  ПРИВАТНОСТЬ  •  КОНТЕНТ",
        "footer": "Android 8.0+ · Бесплатно · Без аккаунта",
    },
    "id": {
        "font": "latin", "shot": "id",
        "lines": ["Browser dengan", "AI bawaan."],
        "tagline": ["Novel, video, dan drama pendek—", "data Anda tetap di perangkat."],
        "chips": "MINIMAL  •  CEPAT  •  PRIVAT  •  KONTEN UTAMA",
        "footer": "Android 8.0+ · Gratis · Tanpa akun",
    },
}

def font_for(kind, size, bold=False):
    if kind == "cjk":
        return ImageFont.truetype(CJK_BOLD if bold else CJK_REGULAR, size, index=2 if bold else 0)
    return ImageFont.truetype(ARIAL_BOLD if bold else ARIAL, size)

def fit_font(kind, lines, start, max_width, bold=False):
    size = start
    while size > 16:
        font = font_for(kind, size, bold)
        if all(font.getlength(line) <= max_width for line in lines):
            return font
        size -= 2
    return font_for(kind, 16, bold)

def make_background():
    img = Image.new("RGB", (1200, 630), "white")
    px = img.load()
    assert px is not None
    # Soft white-to-blue gradient with a faint grid, matching the site.
    for y in range(630):
        for x in range(1200):
            t = (x / 1199 + y / 629) / 2
            r = int(255 - 9 * t)
            g = int(255 - 7 * t)
            b = 255
            if x % 60 == 0 or y % 60 == 0:
                r = max(0, r - 3); g = max(0, g - 3); b = max(0, b - 1)
            px[x, y] = (r, g, b)
    # Soft blue glow behind the phone.
    glow = Image.new("RGBA", (1200, 630), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([690, -40, 1320, 720], fill=(47, 107, 255, 34))
    glow = glow.filter(ImageFilter.GaussianBlur(80))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    return img

def paste_phone(card, shot_name):
    img = card.convert("RGBA")
    # Shadow
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle([806, 74, 1136, 720], radius=52, fill=(17, 19, 24, 70))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img = Image.alpha_composite(img, shadow)
    d = ImageDraw.Draw(img)
    # Phone body and screen
    d.rounded_rectangle([798, 57, 1124, 720], radius=50, fill=(16, 19, 24))
    d.rounded_rectangle([808, 67, 1115, 720], radius=40, fill=(255, 255, 255))
    # Screenshot inside the screen, rounded at the top.
    shot = Image.open(SHOTS / shot_name / "home.png").convert("RGB")
    shot = shot.resize((308, round(shot.height * 308 / shot.width)), Image.Resampling.LANCZOS)
    mask = Image.new("L", shot.size, 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle([0, 0, shot.width, shot.height + 80], radius=40, fill=255)
    img.paste(shot, (808, 67), mask)
    return img.convert("RGB")

def draw_card(lang, spec):
    img = make_background()
    img = paste_phone(img, spec["shot"])
    d = ImageDraw.Draw(img)
    kind = spec["font"]

    # Brand
    d.ellipse([84, 84, 94, 94], fill=ACCENT)
    d.text((104, 70), "Qush", font=font_for("latin", 32, True), fill=INK)

    # Headline with an accent full stop.
    head_font = fit_font(kind, spec["lines"], 68, 640, True)
    y = 168
    for line in spec["lines"]:
        if line.endswith("。"):
            prefix, dot = line[:-1], line[-1]
            d.text((80, y), prefix, font=head_font, fill=INK)
            x = 80 + head_font.getlength(prefix)
            d.text((x, y), dot, font=head_font, fill=ACCENT)
        elif line.endswith("."):
            prefix = line[:-1]
            d.text((80, y), prefix, font=head_font, fill=INK)
            dot_w = head_font.getlength(".")
            bbox = head_font.getbbox(".")
            cx = 80 + head_font.getlength(prefix) + dot_w / 2
            cy = y + (bbox[1] + bbox[3]) / 2
            r = max(4, round(head_font.size * 0.085))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACCENT)
        else:
            d.text((80, y), line, font=head_font, fill=INK)
        y += 82

    # Tagline
    tag_font = fit_font(kind, spec["tagline"], 25, 640, False)
    y = max(342, y + 14)
    for line in spec["tagline"]:
        d.text((82, y), line, font=tag_font, fill=MUTED)
        y += 36

    # Chips
    chip_font = fit_font(kind, [spec["chips"]], 13, 640, True)
    d.text((82, 445), spec["chips"], font=chip_font, fill=MUTED)

    # Footer
    foot_font = fit_font(kind, [spec["footer"]], 15, 640, False)
    d.text((82, 550), spec["footer"], font=foot_font, fill=MUTED)

    out = OUT / ("og-image.png" if lang == "en" else f"og-image-{lang}.png")
    img.save(out, "PNG", optimize=True)
    print(out.name, img.size, out.stat().st_size)

if __name__ == "__main__":
    for lang, spec in CARDS.items():
        draw_card(lang, spec)
