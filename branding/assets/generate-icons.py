#!/usr/bin/env python3
# SPDX-License-Identifier: AGPL-3.0-or-later
# Genera gli asset grafici brandizzati di MailProfessionale Cloud per l'app Android.
#
# Sorgenti (in questa cartella):
#   - fonts/Inter-Variable.ttf  (Inter, licenza SIL OFL 1.1 - ridistribuibile)
#   - mark.svg / wordmark.svg   (asset brand, qui solo come riferimento visivo)
#
# Output (overlay/, struttura res/ di Android, pronto per apply-branding.sh):
#   - mipmap-*/ic_launcher.png, ic_launcher_round.png   (icona legacy)
#   - drawable-*/ic_launcher_foreground.png             (foreground icona adattiva)
#   - drawable/ic_launcher_background.xml               (background gradiente, vettoriale)
#   - drawable/logo.png (nodpi)                         (wordmark login, sostituisce il logo NC)
#
# I PNG generati sono committati come SORGENTE (come fa upstream con le proprie mipmap):
# ri-eseguire lo script solo se cambiano colori/mark/nome.
#
# Uso:  python generate-icons.py
# Dipendenze:  Pillow (PIL)

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.normpath(os.path.join(HERE, "..", "overlay", "app", "src", "main", "res"))
FONT = os.path.join(HERE, "fonts", "Inter-Variable.ttf")

# ---- Brand (fonte: tema del server calendario.mailprofessionale.com) ----
GRAD_TOP = (0x7C, 0x3A, 0xED)      # #7C3AED viola
GRAD_BOT = (0x4F, 0x46, 0xE5)      # #4F46E5 indigo (= colore primario)
WHITE    = (0xFF, 0xFF, 0xFF)
INK      = (0x0F, 0x17, 0x2A)      # #0F172A (sfondo scuro brand)
MARK_LETTER = "M"
WORDMARK = "MailProfessionale"

# densita' Android: fattore di scala rispetto a mdpi (1x)
DENSITIES = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
MASTER = 1024  # si disegna grande e si riduce con LANCZOS

def load_font(px, weight=800):
    f = ImageFont.truetype(FONT, px)
    # Inter variabile: seleziona il peso ExtraBold (800)
    try:
        f.set_variation_by_axes([14, weight])   # assi: opsz, wght
    except Exception:
        try:
            f.set_variation_by_name("Extra Bold")
        except Exception:
            pass
    return f

def diagonal_gradient(size, c0, c1):
    """Gradiente lineare diagonale alto-sx -> basso-dx."""
    w = h = size
    base = Image.new("RGB", (w, h))
    px = base.load()
    denom = float((w - 1) + (h - 1))
    for y in range(h):
        for x in range(w):
            t = (x + y) / denom
            px[x, y] = (
                int(c0[0] + (c1[0] - c0[0]) * t),
                int(c0[1] + (c1[1] - c0[1]) * t),
                int(c0[2] + (c1[2] - c0[2]) * t),
            )
    return base

def draw_centered_letter(img, letter, color, box_frac=0.62):
    """Disegna una lettera centrata, scalata a box_frac del lato."""
    W, H = img.size
    draw = ImageDraw.Draw(img)
    target = int(min(W, H) * box_frac)
    size = target
    for _ in range(40):
        font = load_font(size)
        l, t, r, b = draw.textbbox((0, 0), letter, font=font)
        gw, gh = r - l, b - t
        if max(gw, gh) <= target or size <= 8:
            break
        size = int(size * target / max(gw, gh))
    font = load_font(size)
    l, t, r, b = draw.textbbox((0, 0), letter, font=font)
    gw, gh = r - l, b - t
    x = (W - gw) / 2 - l
    y = (H - gh) / 2 - t
    draw.text((x, y), letter, font=font, fill=color)

def rounded_mask(size, radius_frac):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, size - 1, size - 1], radius=int(size * radius_frac), fill=255)
    return m

def circle_mask(size):
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    d.ellipse([0, 0, size - 1, size - 1], fill=255)
    return m

def save_png(img, relpath):
    p = os.path.join(OUT, relpath)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    img.save(p, "PNG")
    print("  ->", os.path.relpath(p, OUT))

def build_full_mark(size, mask):
    """Icona legacy completa: gradiente + mark, mascherata (rounded/round)."""
    grad = diagonal_gradient(size, GRAD_TOP, GRAD_BOT).convert("RGBA")
    draw_centered_letter(grad, MARK_LETTER, WHITE, box_frac=0.60)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(grad, (0, 0), mask)
    return out

def main():
    print("Output:", OUT)

    # 1) Mipmap legacy (quadrate con angoli arrotondati + tonde)
    print("mipmap legacy:")
    for dens, scale in DENSITIES.items():
        px = int(48 * scale)
        full = build_full_mark(MASTER, rounded_mask(MASTER, 0.22))
        save_png(full.resize((px, px), Image.LANCZOS), f"mipmap-{dens}/ic_launcher.png")
        rnd = build_full_mark(MASTER, circle_mask(MASTER))
        save_png(rnd.resize((px, px), Image.LANCZOS), f"mipmap-{dens}/ic_launcher_round.png")

    # 2) Foreground icona adattiva: SOLO il mark bianco, su trasparente,
    #    dentro la "safe zone" (il lanciatore ritaglia ~il 33% esterno).
    print("foreground adattivo (108dp):")
    for dens, scale in DENSITIES.items():
        px = int(108 * scale)
        fg = Image.new("RGBA", (MASTER, MASTER), (0, 0, 0, 0))
        # la lettera occupa ~0.40 del canvas 108dp => sta comodamente nei 72dp visibili
        draw_centered_letter(fg, MARK_LETTER, WHITE, box_frac=0.40)
        save_png(fg.resize((px, px), Image.LANCZOS), f"drawable-{dens}/ic_launcher_foreground.png")

    # 3) Background icona adattiva: gradiente come vector drawable (nitido, minuscolo)
    print("background adattivo (vector):")
    bg_xml = f"""<?xml version="1.0" encoding="utf-8"?>
<!-- SPDX-License-Identifier: AGPL-3.0-or-later -->
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:aapt="http://schemas.android.com/aapt"
    android:width="108dp"
    android:height="108dp"
    android:viewportWidth="108"
    android:viewportHeight="108">
    <path android:pathData="M0,0h108v108h-108z">
        <aapt:attr name="android:fillColor">
            <gradient
                android:type="linear"
                android:startX="0" android:startY="0"
                android:endX="108" android:endY="108">
                <item android:offset="0.0" android:color="#FF7C3AED"/>
                <item android:offset="1.0" android:color="#FF4F46E5"/>
            </gradient>
        </aapt:attr>
    </path>
</vector>
"""
    p = os.path.join(OUT, "drawable", "ic_launcher_background.xml")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(bg_xml)
    print("  -> drawable/ic_launcher_background.xml")

    # 4) Logo in-app (login): wordmark bianco su trasparente (va su sfondo brand)
    print("logo login (wordmark):")
    W, H = 1600, 320
    logo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(logo)
    size = 220
    for _ in range(40):
        font = load_font(size)
        l, t, r, b = draw.textbbox((0, 0), WORDMARK, font=font)
        if (r - l) <= int(W * 0.92) or size <= 10:
            break
        size = int(size * (W * 0.92) / (r - l))
    font = load_font(size)
    l, t, r, b = draw.textbbox((0, 0), WORDMARK, font=font)
    x = (W - (r - l)) / 2 - l
    y = (H - (b - t)) / 2 - t
    draw.text((x, y), WORDMARK, font=font, fill=WHITE)
    save_png(logo, "drawable-nodpi/logo.png")

    print("Fatto.")

if __name__ == "__main__":
    main()
