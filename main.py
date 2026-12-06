#!/usr/bin/env python3
"""ONE DAY IN THE WORLD - Sunday 6 December 2026.

A single-file, dependency-free front page rendered to a 1024x1024 PNG
using only the Python standard library: a navy masthead band, a
full-width lead story, six story cards and a numbers strip.  Text is
set in a hand-made 5x7 bitmap font and the PNG is encoded by hand, so
every run writes exactly the same bytes.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

# ---------------------------------------------------------------- font
# One glyph = seven rows of five bits, stored as seven integers.
# The leftmost bit of each integer is the leftmost pixel of the row.
FONT = {
    "A": (0b01110, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "B": (0b11110, 0b10001, 0b10001, 0b11110, 0b10001, 0b10001, 0b11110),
    "C": (0b01110, 0b10001, 0b10000, 0b10000, 0b10000, 0b10001, 0b01110),
    "D": (0b11110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b11110),
    "E": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b11111),
    "F": (0b11111, 0b10000, 0b10000, 0b11110, 0b10000, 0b10000, 0b10000),
    "G": (0b01110, 0b10001, 0b10000, 0b10111, 0b10001, 0b10001, 0b01111),
    "H": (0b10001, 0b10001, 0b10001, 0b11111, 0b10001, 0b10001, 0b10001),
    "I": (0b01110, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "J": (0b00111, 0b00010, 0b00010, 0b00010, 0b00010, 0b10010, 0b01100),
    "K": (0b10001, 0b10010, 0b10100, 0b11000, 0b10100, 0b10010, 0b10001),
    "L": (0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b10000, 0b11111),
    "M": (0b10001, 0b11011, 0b10101, 0b10101, 0b10001, 0b10001, 0b10001),
    "N": (0b10001, 0b11001, 0b10101, 0b10011, 0b10001, 0b10001, 0b10001),
    "O": (0b01110, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "P": (0b11110, 0b10001, 0b10001, 0b11110, 0b10000, 0b10000, 0b10000),
    "Q": (0b01110, 0b10001, 0b10001, 0b10001, 0b10101, 0b10010, 0b01101),
    "R": (0b11110, 0b10001, 0b10001, 0b11110, 0b10100, 0b10010, 0b10001),
    "S": (0b01111, 0b10000, 0b10000, 0b01110, 0b00001, 0b00001, 0b11110),
    "T": (0b11111, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0b00100),
    "U": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01110),
    "V": (0b10001, 0b10001, 0b10001, 0b10001, 0b10001, 0b01010, 0b00100),
    "W": (0b10001, 0b10001, 0b10001, 0b10101, 0b10101, 0b11011, 0b10001),
    "X": (0b10001, 0b10001, 0b01010, 0b00100, 0b01010, 0b10001, 0b10001),
    "Y": (0b10001, 0b10001, 0b01010, 0b00100, 0b00100, 0b00100, 0b00100),
    "Z": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b10000, 0b11111),
    "0": (0b01110, 0b10001, 0b10011, 0b10101, 0b11001, 0b10001, 0b01110),
    "1": (0b00100, 0b01100, 0b00100, 0b00100, 0b00100, 0b00100, 0b01110),
    "2": (0b01110, 0b10001, 0b00001, 0b00110, 0b01000, 0b10000, 0b11111),
    "3": (0b11111, 0b00010, 0b00100, 0b00010, 0b00001, 0b10001, 0b01110),
    "4": (0b00010, 0b00110, 0b01010, 0b10010, 0b11111, 0b00010, 0b00010),
    "5": (0b11111, 0b10000, 0b11110, 0b00001, 0b00001, 0b10001, 0b01110),
    "6": (0b00110, 0b01000, 0b10000, 0b11110, 0b10001, 0b10001, 0b01110),
    "7": (0b11111, 0b00001, 0b00010, 0b00100, 0b01000, 0b01000, 0b01000),
    "8": (0b01110, 0b10001, 0b10001, 0b01110, 0b10001, 0b10001, 0b01110),
    "9": (0b01110, 0b10001, 0b10001, 0b01111, 0b00001, 0b00010, 0b01100),
    " ": (0, 0, 0, 0, 0, 0, 0),
    ".": (0, 0, 0, 0, 0, 0b01100, 0b01100),
    ",": (0, 0, 0, 0, 0b01100, 0b00100, 0b01000),
    ":": (0, 0b01100, 0b01100, 0, 0b01100, 0b01100, 0),
    ";": (0, 0b01100, 0b01100, 0, 0b01100, 0b00100, 0b01000),
    "-": (0, 0, 0, 0b01110, 0, 0, 0),
    "'": (0, 0b00100, 0b00100, 0b01000, 0, 0, 0),
    '"': (0, 0b01010, 0b01010, 0, 0, 0, 0),
    "(": (0b00010, 0b00100, 0b01000, 0b01000, 0b01000, 0b00100, 0b00010),
    ")": (0b01000, 0b00100, 0b00010, 0b00010, 0b00010, 0b00100, 0b01000),
    "/": (0b00001, 0b00010, 0b00010, 0b00100, 0b01000, 0b01000, 0b10000),
    "%": (0b11001, 0b11010, 0b00010, 0b00100, 0b01000, 0b01011, 0b10011),
    "$": (0b00100, 0b01111, 0b10100, 0b01110, 0b00101, 0b11110, 0b00100),
    "&": (0b01100, 0b10010, 0b10100, 0b01000, 0b10101, 0b10010, 0b01101),
    "!": (0b00100, 0b00100, 0b00100, 0b00100, 0b00100, 0, 0b00100),
    "?": (0b01110, 0b10001, 0b00001, 0b00110, 0b00100, 0, 0b00100),
    "+": (0, 0b00100, 0b00100, 0b01110, 0b00100, 0b00100, 0),
    "=": (0, 0, 0b11111, 0, 0b11111, 0, 0),
    "*": (0, 0b00100, 0b10101, 0b01110, 0b10101, 0b00100, 0),
    "#": (0b01010, 0b01010, 0b11111, 0b01010, 0b11111, 0b01010, 0b01010),
    "\u2022": (0, 0, 0b01100, 0b01100, 0b01100, 0, 0),
    "<": (0b00010, 0b00100, 0b01000, 0b10000, 0b01000, 0b00100, 0b00010),
    ">": (0b01000, 0b00100, 0b00010, 0b00001, 0b00010, 0b00100, 0b01000),
}

_FIX = {"\u2014": "-", "\u2013": "-", "\u2019": "'", "\u201c": '"',
        "\u201d": '"', "\u00b7": "\u2022", "\u00d7": "X"}

# ------------------------------------------------------------- palette
PAPER = (248, 245, 238)
INK = (20, 20, 20)
NAVY = (14, 28, 58)
STEEL = (58, 86, 130)
SCARLET = (176, 32, 32)
ASH = (102, 102, 96)
SNOW = (255, 255, 255)
MIST = (204, 214, 226)
FAINT = (118, 114, 106)


# -------------------------------------------------------------- page
class Page:
    """RGB buffer plus the few shapes this front page needs."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bytes(bg) * (w * h))

    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def box(self, x, y, w, h, c):
        x0, y0 = max(x, 0), max(y, 0)
        x1, y1 = min(x + w, self.w), min(y + h, self.h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(c) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def border(self, x, y, w, h, c, t=1):
        self.box(x, y, w, t, c)
        self.box(x, y + h - t, w, t, c)
        self.box(x, y, t, h, c)
        self.box(x + w - t, y, t, h, c)

    def blob(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            half = int((r * r - (yy - cy) ** 2) ** 0.5)
            self.box(cx - half, yy, half * 2 + 1, 1, c)

    def to_png(self):
        raw = bytearray()
        stride = self.w * 3
        for yy in range(self.h):
            raw.append(0)
            raw += self.px[yy * stride:(yy + 1) * stride]

        def chunk(kind, data):
            out = struct.pack(">I", len(data)) + kind + data
            out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
            return out

        head = struct.pack(">IIBBBBB", self.w, self.h, 8, 2, 0, 0, 0)
        return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", head)
                + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
                + chunk(b"IEND", b""))

    def write(self, path):
        with open(path, "wb") as fh:
            fh.write(self.to_png())


# ------------------------------------------------------------ lettering
def normalise(text):
    return "".join(_FIX.get(ch, ch) for ch in text.upper())


def glyph_of(ch):
    return FONT.get(ch, FONT[" "])


def measure(text, size):
    return len(normalise(text)) * 6 * size - size


def blit_glyph(pg, ch, x, y, size, colour):
    for r, bits in enumerate(glyph_of(ch)):
        for col in range(5):
            if bits >> (4 - col) & 1:
                pg.box(x + col * size, y + r * size, size, size, colour)


def put_text(pg, text, x, y, size, colour):
    cx = x
    for ch in normalise(text):
        blit_glyph(pg, ch, cx, y, size, colour)
        cx += 6 * size
    return cx


def put_centre(pg, text, cx, y, size, colour):
    put_text(pg, text, cx - measure(text, size) // 2, y, size, colour)


def split_lines(text, limit, size):
    words = normalise(text).split(" ")
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if measure(trial, size) <= limit or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def put_para(pg, text, x, y, limit, size, colour, lead=4):
    yy = y
    for line in split_lines(text, limit, size):
        put_text(pg, line, x, yy, size, colour)
        yy += 7 * size + lead
    return yy


def put_para_centre(pg, text, cx, y, limit, size, colour, lead=4):
    yy = y
    for line in split_lines(text, limit, size):
        put_text(pg, line, cx - measure(line, size) // 2, yy, size, colour)
        yy += 7 * size + lead
    return yy


# ------------------------------------------------------------ the page
SIDE = 36
SPAN = W - 2 * SIDE  # 952

CARDS = [
    ("REKO DIQ, PAKISTAN", "8 HOSTAGES AND 7 ATTACKERS KILLED",
     "GUNMEN STORMED THE REKO DIQ MINE.",
     "SOURCE: CNN - 6 DEC 2026"),
    ("PUTIN / UKRAINE", "PUTIN 'UNLIKELY TO TALK' UNTIL SPRING",
     "CIA ASSESSMENT SEES NO TALKS BEFORE SPRING.",
     "SOURCE: AP - 6 DEC 2026"),
    ("THE GAMBIA", "BARROW LEADS EARLY COUNT",
     "1.1 MILLION VOTERS CAST BALLOTS IN THE GAMBIA.",
     "SOURCE: REUTERS - 6 DEC 2026"),
    ("FUJIAN, CHINA", "TUNNEL FIRE KILLS 26",
     "FIRE SWEPT A HIGHWAY TUNNEL IN FUJIAN.",
     "SOURCE: AP - 6 DEC 2026"),
    ("LABOUR, NEW ZEALAND", "LABOUR WINS NZ RECOUNT",
     "LABOUR TAKES THE SEAT AFTER A RECOUNT.",
     "SOURCE: RNZ - 6 DEC 2026"),
    ("BOLSONARO, BRAZIL", "BOLSONARO LEAVES HOSPITAL",
     "THE FORMER PRESIDENT LEFT HOSPITAL.",
     "SOURCE: AP - 6 DEC 2026"),
]

NUMBERS = [
    ("15,000", "PEOPLE AT THE BONDI VIGIL"),
    ("26", "KILLED IN THE FUJIAN TUNNEL FIRE"),
    ("$1.5TN", "PENTAGON BUDGET SOUGHT"),
    ("1.1M", "VOTERS IN THE GAMBIA"),
]


def band(pg):
    pg.box(0, 0, W, 150, NAVY)
    put_centre(pg, "ONE DAY IN THE WORLD", W // 2, 38, 7, SNOW)
    put_centre(pg, "SUNDAY 6 DECEMBER 2026 - 12 STORIES IN ONE IMAGE",
               W // 2, 104, 2, MIST)
    pg.box(0, 146, W, 4, SCARLET)


def lead(pg):
    pg.box(SIDE, 170, SPAN, 210, SNOW)
    pg.border(SIDE, 170, SPAN, 210, ASH, 1)
    pg.box(SIDE, 170, SPAN, 6, SCARLET)
    put_text(pg, "LEAD - FORT HOOD, TEXAS", SIDE + 24, 192, 2, SCARLET)
    put_text(pg, "FIRST U.S. MILITARY EXECUTION", SIDE + 24, 216, 4, INK)
    put_text(pg, "SINCE 1961", SIDE + 24, 250, 4, INK)
    put_para(pg, "NIDAL HASAN WAS EXECUTED ON SATURDAY 5 DECEMBER. "
                 "PRONOUNCED DEAD 1.17 P.M. CT - THE FIRST U.S. MILITARY "
                 "EXECUTION SINCE 1961.",
             SIDE + 24, 292, 900, 2, INK)
    put_text(pg, "SOURCES: CNN - AP - THE WALL STREET JOURNAL - 5-6 DEC 2026",
             SIDE + 24, 346, 2, ASH)


def cards(pg):
    cw, ch, gap = 304, 170, 20
    for i, (kick, head, body, src) in enumerate(CARDS):
        row, col = divmod(i, 3)
        x = SIDE + col * (cw + gap)
        y = 396 + row * (ch + 16)
        pg.box(x, y, cw, ch, SNOW)
        pg.border(x, y, cw, ch, ASH, 1)
        pg.box(x, y, cw, 5, STEEL)
        put_text(pg, kick, x + 14, y + 16, 1, SCARLET)
        put_para(pg, head, x + 14, y + 36, cw - 28, 3, INK, lead=2)
        put_para(pg, body, x + 14, y + 112, cw - 28, 2, INK, lead=2)
        put_text(pg, src, x + 14, y + ch - 16, 1, ASH)


def strip(pg):
    pg.box(SIDE, 768, SPAN, 170, NAVY)
    put_centre(pg, "THE DAY IN NUMBERS", W // 2, 786, 3, SNOW)
    pg.box(SIDE + 24, 822, SPAN - 48, 2, STEEL)
    col_w = SPAN // 4
    for i, (big, small) in enumerate(NUMBERS):
        cx = SIDE + col_w * i + col_w // 2
        put_centre(pg, big, cx, 838, 5, SNOW)
        put_para_centre(pg, small, cx, 884, col_w - 24, 2, MIST, lead=2)


def render():
    pg = Page(W, H, PAPER)
    band(pg)
    lead(pg)
    cards(pg)
    strip(pg)
    put_centre(pg, "ONE DAY IN THE WORLD - RENDERED 6 DECEMBER 2026",
               W // 2, 956, 1, FAINT)
    return pg


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    render().write(path)
    print("wrote %s 1024x1024" % path)


if __name__ == "__main__":
    main()
