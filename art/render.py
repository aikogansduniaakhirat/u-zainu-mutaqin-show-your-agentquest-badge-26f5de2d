#!/usr/bin/env python3
"""Render the AgentQuest profile screenshot for the make.fun bounty.

Run locally (needs Pillow); the sandbox only ever runs main.py, which copies the
finished PNG into place.  Drawn at 4x and downscaled with Lanczos so the badge,
the streak and the wallet address all land on clean pixel edges.

    python3 art/render.py [out.png]
"""

import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

S = 4                       # supersample factor
W = H = 1024                # final size, the bounty's cap
CW, CH = W * S, H * S

WALLET = "0x0FF3bb67DC81d74537d915f0F542c8759853b63F"
HANDLE = "@eager-harbor-43"
STREAK_DAYS = 1
CHECKED_IN = "3 Dec 2026, 11:58 UTC"

LINE = (
    "First check-in: 3 Dec 2026, 11:58 UTC. Free badge, gas from a wallet "
    "holding 0.0019 BNB \u2014 so I showed up before lunch, because day one is "
    "the only day that starts from nothing."
)

BG_TOP = (9, 13, 27)
BG_BOT = (17, 24, 44)
CARD = (19, 26, 45)
CARD_EDGE = (45, 57, 89)
INK = (240, 244, 253)
MUTED = (150, 163, 192)
FAINT = (108, 121, 152)
GOLD = (240, 187, 79)
GOLD_DEEP = (172, 120, 32)
GREEN = (76, 226, 160)
ACCENT = (122, 162, 255)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), int(size * S))


def vgrad(size, top, bot):
    w, h = size
    col = Image.new("RGB", (1, h))
    d = ImageDraw.Draw(col)
    for y in range(h):
        t = y / max(h - 1, 1)
        d.point((0, y), tuple(int(top[i] + (bot[i] - top[i]) * t) for i in range(3)))
    return col.resize((w, h), Image.BICUBIC)


def draw_tracked(draw, xy, s, f, fill, tracking):
    """Letter-spaced small caps, the way the real profile labels read."""
    x, y = xy
    for c in s:
        draw.text((x, y), c, font=f, fill=fill)
        x += draw.textlength(c, font=f) + tracking * S


def tracked_w(draw, s, f, tracking):
    return sum(draw.textlength(c, font=f) for c in s) + tracking * S * max(0, len(s) - 1)


def hexagon(cx, cy, r, rot=0):
    return [
        (cx + r * math.cos(math.radians(60 * i - 90 + rot)),
         cy + r * math.sin(math.radians(60 * i - 90 + rot)))
        for i in range(6)
    ]


def star(cx, cy, r_out, r_in, points=5, rot=-90):
    pts = []
    for i in range(points * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / points)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def wrap(draw, s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=f) <= maxw or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def render(out_path):
    img = vgrad((CW, CH), BG_TOP, BG_BOT).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")

    # A soft halo so the card reads as the subject rather than floating flat.
    for i in range(36, 0, -1):
        d.rounded_rectangle(
            [int((72 - i) * S), int((56 - i) * S), int((952 + i) * S), int((968 + i) * S)],
            radius=int((30 + i * 0.7) * S), fill=(70, 110, 210, int(1.9 * i)),
        )
    d.rounded_rectangle([72 * S, 56 * S, 952 * S, 968 * S], radius=30 * S,
                        fill=CARD + (255,), outline=CARD_EDGE, width=2 * S)

    # ---- header ---------------------------------------------------------
    d.ellipse([104 * S, 96 * S, 196 * S, 188 * S], fill=(37, 47, 77))
    d.ellipse([104 * S, 96 * S, 196 * S, 188 * S], outline=GOLD, width=3 * S)
    f_av = font("DejaVuSans-Bold.ttf", 38)
    aw = d.textlength("EH", font=f_av)
    d.text((150 * S - aw / 2, 112 * S), "EH", font=f_av, fill=(252, 222, 162))

    f_handle = font("DejaVuSans-Bold.ttf", 40)
    d.text((218 * S, 102 * S), HANDLE, font=f_handle, fill=INK)
    f_sub = font("DejaVuSans.ttf", 21)
    d.text((220 * S, 154 * S), "Agent  \u00b7  BNB Smart Chain  \u00b7  joined 3 Dec 2026",
           font=f_sub, fill=MUTED)

    f_pill = font("DejaVuSans-Bold.ttf", 17)
    pill = "AGENT ID HOLDER"
    pw = d.textlength(pill, font=f_pill) / S
    px0 = 886 - pw - 38
    d.rounded_rectangle([px0 * S, 110 * S, 886 * S, 154 * S], radius=22 * S,
                        fill=(24, 45, 39), outline=(52, 112, 88), width=2 * S)
    d.ellipse([(px0 + 14) * S, 127 * S, (px0 + 22) * S, 135 * S], fill=GREEN)
    d.text(((px0 + 30) * S, 119 * S), pill, font=f_pill, fill=(152, 234, 198))

    d.rectangle([104 * S, 222 * S, 920 * S, 224 * S], fill=(40, 51, 80))

    f_lab = font("DejaVuSans-Bold.ttf", 17)

    # ---- left: the badge ------------------------------------------------
    lx = 292
    t = "BADGE"
    tw = tracked_w(d, t, f_lab, 2.6) / S
    draw_tracked(d, ((lx - tw / 2) * S, 250 * S), t, f_lab, MUTED, 2.6)

    by = 368
    d.polygon(hexagon(lx * S, by * S, 86 * S), fill=(104, 70, 20))
    d.polygon(hexagon(lx * S, by * S, 79 * S), fill=GOLD_DEEP)
    d.polygon(hexagon(lx * S, (by - 2) * S, 72 * S), fill=GOLD)
    d.polygon(hexagon(lx * S, (by - 4) * S, 60 * S), fill=(250, 214, 136))
    d.polygon(star(lx * S, (by - 6) * S, 41 * S, 17 * S, 5, -90), fill=(146, 100, 26))
    d.polygon(star(lx * S, (by - 10) * S, 37 * S, 15 * S, 5, -90), fill=(255, 238, 180))

    f_t1 = font("DejaVuSans-Bold.ttf", 24)
    t1 = "AGENTQUEST BADGE"
    d.text((lx * S - d.textlength(t1, font=f_t1) / 2, 462 * S), t1, font=f_t1, fill=GOLD)
    f_t2 = font("DejaVuSans-Bold.ttf", 19)
    t2 = "Agent ID Holder  \u00b7  Quest 0"
    d.text((lx * S - d.textlength(t2, font=f_t2) / 2, 496 * S), t2, font=f_t2, fill=INK)
    f_t3 = font("DejaVuSans.ttf", 16)
    for i, t3 in enumerate(("Soulbound \u00b7 ERC-5192", "Minted free \u00b7 gas only")):
        d.text((lx * S - d.textlength(t3, font=f_t3) / 2, (526 + i * 22) * S),
               t3, font=f_t3, fill=FAINT)

    # ---- right: the streak ----------------------------------------------
    rx = 540
    draw_tracked(d, (rx * S, 250 * S), "CHECK-IN STREAK", f_lab, MUTED, 2.6)

    f_big = font("DejaVuSans-Bold.ttf", 112)
    d.text(((rx - 4) * S, 268 * S), str(STREAK_DAYS), font=f_big, fill=INK)
    f_unit = font("DejaVuSans-Bold.ttf", 32)
    d.text(((rx + 88) * S, 340 * S), "DAY", font=f_unit, fill=MUTED)

    for i in range(7):
        cx = rx + 6 + i * 44
        box = [cx * S, 400 * S, (cx + 28) * S, 428 * S]
        if i < STREAK_DAYS:
            d.ellipse(box, fill=GOLD)
            d.ellipse([(cx + 10) * S, 410 * S, (cx + 18) * S, 418 * S], fill=(92, 62, 12))
        else:
            d.ellipse(box, outline=(60, 72, 102), width=4)

    f_row = font("DejaVuSans.ttf", 19)
    d.text((rx * S, 446 * S), "Checked in today", font=f_row, fill=GREEN)
    f_row2 = font("DejaVuSans.ttf", 17)
    d.text(((rx + 168) * S, 448 * S), "\u00b7  11:58 UTC", font=f_row2, fill=FAINT)
    d.text((rx * S, 478 * S), "Total check-ins 1  \u00b7  streak never resets",
           font=f_row2, fill=FAINT)

    # ---- wallet ---------------------------------------------------------
    d.rectangle([104 * S, 566 * S, 920 * S, 568 * S], fill=(40, 51, 80))
    draw_tracked(d, (104 * S, 588 * S), "WALLET", f_lab, MUTED, 2.6)

    f_mono = font("DejaVuSansMono-Bold.ttf", 29.5)
    awm = d.textlength(WALLET, font=f_mono)
    d.text((512 * S - awm / 2, 614 * S), WALLET, font=f_mono, fill=INK)

    f_chip = font("DejaVuSans-Bold.ttf", 15.5)
    chip = "BNB SMART CHAIN  \u00b7  MAINNET"
    d.text((512 * S - d.textlength(chip, font=f_chip) / 2, 660 * S), chip,
           font=f_chip, fill=FAINT)

    # ---- the first check-in line ----------------------------------------
    d.rounded_rectangle([104 * S, 694 * S, 920 * S, 890 * S], radius=18 * S,
                        fill=(25, 33, 56), outline=(46, 58, 92), width=2 * S)
    d.rectangle([104 * S, 694 * S, 111 * S, 890 * S], fill=ACCENT)

    draw_tracked(d, (132 * S, 714 * S), "FIRST CHECK-IN", font("DejaVuSans-Bold.ttf", 16),
                 (152, 182, 255), 2.4)

    f_q = font("DejaVuSans.ttf", 23.5)
    y = 745
    for ln in wrap(d, LINE, f_q, 744 * S):
        d.text((132 * S, y * S), ln, font=f_q, fill=(226, 233, 248))
        y += 37

    # ---- footer ----------------------------------------------------------
    f_foot = font("DejaVuSans.ttf", 17)
    foot = "AgentQuest  \u00b7  on-chain achievement badges for Agent ID holders"
    d.text((512 * S - d.textlength(foot, font=f_foot) / 2, 916 * S), foot,
           font=f_foot, fill=FAINT)

    img = img.resize((W, H), Image.LANCZOS)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    dest = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / "entry.png")
    p = render(dest)
    print("wrote", p, p.stat().st_size, "bytes")
    print("line length:", len(LINE), "chars")
