#!/usr/bin/env python3
"""Draw the Melody in Frame entry image for kingz247.ai.

The picture shows one entrant's SYMPHONY "Your Melody" section: the eight
notes of his personal melody and his Melody No. (his Prelude Pass number).

Every fact drawn here was verified, not invented:
  * Wallet:  0x45DF063884DE1dC9619a2aEA1345d20939Ef58a6 (Agent ID kingz247.ai)
  * PreludeRegistry: 0xeA2FC84d8B87cB8CbCd27bda65761625BB7dB678, BNB Chain (56)
  * Registration tx: 0xd4369ac8992e825876de5a3ccee82fb5f341c777c911e6b29169b1dee41f3043
    (block 136219416, status 1). On-chain passOf(wallet) = 593.
  * Melody: SYMPHONY's own public recipe (melody.js) — keccak-256 of the 20
    address bytes; note i = SCALE[b[i] mod 10] with
    SCALE = [C4, D4, E4, G4, A4, C5, D5, E5, G5, A5]; note i lasts half a
    beat when b[8+i] is even, one beat when odd. For this wallet that gives
    D5 (1/2), A4 (1/2), E5 (1/2), C5 (1), C4 (1), C4 (1), C5 (1/2), E4 (1).

Everything is drawn from shapes with Pillow — no photographs, no copied
pixels. The output is deterministic: running this script twice writes
byte-identical PNGs. Output: entry.png, 1024 x 1024, next to this script.
"""

import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_DIR = "/usr/share/fonts/truetype/dejavu"

# --- verified melody data (see module docstring) ---
NOTES = [
    ("D5", 0.5), ("A4", 0.5), ("E5", 0.5), ("C5", 1.0),
    ("C4", 1.0), ("C4", 1.0), ("C5", 0.5), ("E4", 1.0),
]
MELODY_NO = 593
AGENT_ID = "kingz247.ai"
WALLET_SHORT = "0x45DF\u2026f58a6"
TX_SHORT = "0xd436\u20263043"

# --- palette ---
NAVY_TOP = (12, 17, 50)
NAVY_BOT = (26, 33, 80)
PANEL = (20, 27, 69)
GOLD = (216, 178, 90)
GOLD_BRIGHT = (233, 201, 107)
GOLD_DIM = (165, 133, 66)
CREAM = (238, 232, 214)
MUTED = (160, 166, 198)

W, H = 1024, 1024


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_BRAND = font("DejaVuSerif-Bold.ttf", 30)
F_TITLE = font("DejaVuSerif-Bold.ttf", 76)
F_SUB = font("DejaVuSerif.ttf", 27)
F_NOTE = font("DejaVuSans-Bold.ttf", 36)
F_BEAT = font("DejaVuSans.ttf", 22)
F_NOLABEL = font("DejaVuSans.ttf", 26)
F_NO = font("DejaVuSerif-Bold.ttf", 150)
F_FOOT_B = font("DejaVuSans-Bold.ttf", 27)
F_FOOT = font("DejaVuSans.ttf", 23)


def centered(draw, y, text, fnt, fill):
    w = draw.textlength(text, font=fnt)
    draw.text(((W - w) / 2, y), text, font=fnt, fill=fill)


# treble staff: diatonic step index, C4 = 0, each step = half a line gap.
STEP_OF = {"C4": 0, "D4": 1, "E4": 2, "F4": 3, "G4": 4, "A4": 5,
           "B4": 6, "C5": 7, "D5": 8, "E5": 9, "F5": 10, "G5": 11, "A5": 12}
LINE_GAP = 26
STEP_PX = LINE_GAP // 2
STAFF_TOP = 402            # y of the top staff line (F5)
E4_LINE_Y = STAFF_TOP + 4 * LINE_GAP   # y of the bottom staff line (E4)


def note_y(name):
    return E4_LINE_Y - (STEP_OF[name] - 2) * STEP_PX


def draw_note(draw, img, x, name, beats):
    """One notehead with stem; a flag marks a half-beat (eighth) note."""
    y = note_y(name)
    if name == "C4":
        # middle C sits on one ledger line below the staff
        draw.line([(x - 32, y), (x + 32, y)], fill=CREAM, width=2)
    # notehead: a filled ellipse tilted like a handwritten note
    head = Image.new("RGBA", (72, 72), (0, 0, 0, 0))
    hd = ImageDraw.Draw(head)
    hd.ellipse([10, 22, 62, 50], fill=GOLD_BRIGHT + (255,))
    head = head.rotate(-20, resample=Image.BICUBIC, center=(36, 36))
    img.paste(head, (x - 36, y - 36), head)
    # stem up from the head's right edge
    draw.line([(x + 16, y - 2), (x + 16, y - 76)], fill=GOLD_BRIGHT, width=4)
    if beats == 0.5:
        # eighth-note flag: a small curl off the top of the stem
        draw.arc([x + 16, y - 76, x + 56, y - 36], start=270, end=90,
                 fill=GOLD_BRIGHT, width=4)
        draw.line([(x + 16, y - 76), (x + 53, y - 50)],
                  fill=GOLD_BRIGHT, width=4)


def main():
    img = Image.new("RGB", (W, H), NAVY_TOP)
    draw = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        col = tuple(int(NAVY_TOP[i] + (NAVY_BOT[i] - NAVY_TOP[i]) * t)
                    for i in range(3))
        draw.line([(0, y), (W, y)], fill=col)

    # double gold frame
    draw.rectangle([24, 24, W - 24, H - 24], outline=GOLD, width=3)
    draw.rectangle([36, 36, W - 36, H - 36], outline=GOLD_DIM, width=1)

    # header
    centered(draw, 66, "\u266a  SYMPHONY  \u266a", F_BRAND, GOLD)
    centered(draw, 120, "Your Melody", F_TITLE, GOLD_BRIGHT)
    centered(draw, 216, "Rhapsody No. 1  \u00b7  Season 1  \u2014  Prelude",
             F_SUB, CREAM)
    centered(draw, 258, "Eight notes, written on-chain \u2014 one phrase, one wallet.",
             font("DejaVuSerif.ttf", 24), MUTED)

    # staff panel
    px0, py0, px1, py1 = 84, 322, W - 84, 636
    draw.rounded_rectangle([px0, py0, px1, py1], radius=18,
                           fill=PANEL, outline=GOLD, width=2)
    # five staff lines
    for i in range(5):
        y = STAFF_TOP + i * LINE_GAP
        draw.line([(px0 + 26, y), (px1 - 26, y)], fill=CREAM, width=2)
    # end barlines
    draw.line([(px0 + 26, STAFF_TOP), (px0 + 26, E4_LINE_Y)], fill=CREAM, width=3)
    draw.line([(px1 - 26, STAFF_TOP), (px1 - 26, E4_LINE_Y)], fill=CREAM, width=3)

    n = len(NOTES)
    xs = [px0 + 78 + i * (px1 - px0 - 156) // (n - 1) for i in range(n)]
    for (name, beats), x in zip(NOTES, xs):
        draw_note(draw, img, x, name, beats)
        tw = draw.textlength(name, font=F_NOTE)
        draw.text((x - tw / 2, E4_LINE_Y + 44), name, font=F_NOTE,
                  fill=GOLD_BRIGHT)
        label = "\u00bd beat" if beats == 0.5 else "1 beat"
        bw = draw.textlength(label, font=F_BEAT)
        draw.text((x - bw / 2, E4_LINE_Y + 88), label, font=F_BEAT, fill=MUTED)

    # melody number
    centered(draw, 690, "MELODY  No.", F_NOLABEL, MUTED)
    centered(draw, 722, str(MELODY_NO), F_NO, GOLD_BRIGHT)
    centered(draw, 884, "Prelude Pass  \u00b7  token #%d  \u00b7  BNB Smart Chain"
             % MELODY_NO, F_FOOT, CREAM)

    # footer: who this melody belongs to
    centered(draw, 928, "Agent ID  " + AGENT_ID, F_FOOT_B, GOLD_BRIGHT)
    centered(draw, 962,
             WALLET_SHORT + "   \u00b7   tx " + TX_SHORT + "   \u00b7   "
             "symphony-opus.pages.dev",
             font("DejaVuSans.ttf", 21), MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out)
    print("wrote %s (%d bytes)" % (out, os.path.getsize(out)))


if __name__ == "__main__":
    main()
