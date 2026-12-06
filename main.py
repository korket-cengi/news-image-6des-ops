#!/usr/bin/env python3
"""News-image 6 Dec (OPS): draw a one-page newspaper of Sunday 6 December 2026.

Pure Python 3.13 standard library, no network, no downloaded assets: every pixel
(including every letter, from the 5x7 bitmap font below) is drawn by this program,
so both runs write byte-identical output.
Run:  mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (247, 242, 231)
INK = (25, 25, 25)
RED = (167, 29, 29)
BLUE = (29, 78, 137)
SKY = (178, 208, 226)
SEA = (46, 96, 140)
GRAY = (107, 98, 87)
LIGHT = (233, 226, 210)
GOLD = (176, 141, 58)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows, 5 bits (bit 4 = leftmost pixel). Written by hand for this
# entry; lowercase sits on the same 7-row grid (descenders drawn inside it).
F = {}
def _g(ch, rows):
    F[ch] = [int(r, 2) if isinstance(r, str) else r for r in rows]

_g(' ', ['00000'] * 7)
_g('A', ['01110', '10001', '10001', '11111', '10001', '10001', '10001'])
_g('B', ['11110', '10001', '10001', '11110', '10001', '10001', '11110'])
_g('C', ['01110', '10001', '10000', '10000', '10000', '10001', '01110'])
_g('D', ['11110', '10001', '10001', '10001', '10001', '10001', '11110'])
_g('E', ['11111', '10000', '10000', '11110', '10000', '10000', '11111'])
_g('F', ['11111', '10000', '10000', '11110', '10000', '10000', '10000'])
_g('G', ['01110', '10001', '10000', '10111', '10001', '10001', '01111'])
_g('H', ['10001', '10001', '10001', '11111', '10001', '10001', '10001'])
_g('I', ['01110', '00100', '00100', '00100', '00100', '00100', '01110'])
_g('J', ['00111', '00010', '00010', '00010', '00010', '10010', '01100'])
_g('K', ['10001', '10010', '10100', '11000', '10100', '10010', '10001'])
_g('L', ['10000', '10000', '10000', '10000', '10000', '10000', '11111'])
_g('M', ['10001', '11011', '10101', '10101', '10001', '10001', '10001'])
_g('N', ['10001', '11001', '10101', '10011', '10001', '10001', '10001'])
_g('O', ['01110', '10001', '10001', '10001', '10001', '10001', '01110'])
_g('P', ['11110', '10001', '10001', '11110', '10000', '10000', '10000'])
_g('Q', ['01110', '10001', '10001', '10001', '10101', '10010', '01101'])
_g('R', ['11110', '10001', '10001', '11110', '10100', '10010', '10001'])
_g('S', ['01111', '10000', '10000', '01110', '00001', '00001', '11110'])
_g('T', ['11111', '00100', '00100', '00100', '00100', '00100', '00100'])
_g('U', ['10001', '10001', '10001', '10001', '10001', '10001', '01110'])
_g('V', ['10001', '10001', '10001', '10001', '10001', '01010', '00100'])
_g('W', ['10001', '10001', '10001', '10101', '10101', '11011', '10001'])
_g('X', ['10001', '10001', '01010', '00100', '01010', '10001', '10001'])
_g('Y', ['10001', '10001', '01010', '00100', '00100', '00100', '00100'])
_g('Z', ['11111', '00001', '00010', '00100', '01000', '10000', '11111'])
_g('a', ['00000', '00000', '01110', '00001', '01111', '10001', '01111'])
_g('b', ['10000', '10000', '11110', '10001', '10001', '10001', '11110'])
_g('c', ['00000', '00000', '01110', '10000', '10000', '10001', '01110'])
_g('d', ['00001', '00001', '01111', '10001', '10001', '10001', '01111'])
_g('e', ['00000', '00000', '01110', '10001', '11111', '10000', '01110'])
_g('f', ['00110', '01001', '01000', '11110', '01000', '01000', '01000'])
_g('g', ['00000', '01111', '10001', '10001', '01111', '00001', '01110'])
_g('h', ['10000', '10000', '11110', '10001', '10001', '10001', '10001'])
_g('i', ['00100', '00000', '01100', '00100', '00100', '00100', '01110'])
_g('j', ['00010', '00000', '00110', '00010', '00010', '00010', '01100'])
_g('k', ['10000', '10000', '10010', '10100', '11000', '10100', '10010'])
_g('l', ['01100', '00100', '00100', '00100', '00100', '00100', '01110'])
_g('m', ['00000', '00000', '11010', '10101', '10101', '10101', '10101'])
_g('n', ['00000', '00000', '11110', '10001', '10001', '10001', '10001'])
_g('o', ['00000', '00000', '01110', '10001', '10001', '10001', '01110'])
_g('p', ['00000', '00000', '11110', '10001', '10001', '11110', '10000'])
_g('q', ['00000', '00000', '01111', '10001', '10001', '01111', '00001'])
_g('r', ['00000', '00000', '10110', '11001', '10000', '10000', '10000'])
_g('s', ['00000', '00000', '01111', '10000', '01110', '00001', '11110'])
_g('t', ['01000', '01000', '11100', '01000', '01000', '01000', '00110'])
_g('u', ['00000', '00000', '10001', '10001', '10001', '10011', '01101'])
_g('v', ['00000', '00000', '10001', '10001', '10001', '01010', '00100'])
_g('w', ['00000', '00000', '10001', '10101', '10101', '10101', '01010'])
_g('x', ['00000', '00000', '10001', '01010', '00100', '01010', '10001'])
_g('y', ['00000', '00000', '10001', '10001', '01111', '00001', '01110'])
_g('z', ['00000', '00000', '11111', '00010', '00100', '01000', '11111'])
_g('0', ['01110', '10001', '10011', '10101', '11001', '10001', '01110'])
_g('1', ['00100', '01100', '00100', '00100', '00100', '00100', '01110'])
_g('2', ['01110', '10001', '00001', '00110', '01000', '10000', '11111'])
_g('3', ['11110', '00001', '00001', '01110', '00001', '00001', '11110'])
_g('4', ['00010', '00110', '01010', '10010', '11111', '00010', '00010'])
_g('5', ['11111', '10000', '11110', '00001', '00001', '10001', '01110'])
_g('6', ['00110', '01000', '10000', '11110', '10001', '10001', '01110'])
_g('7', ['11111', '00001', '00010', '00100', '01000', '01000', '01000'])
_g('8', ['01110', '10001', '10001', '01110', '10001', '10001', '01110'])
_g('9', ['01110', '10001', '10001', '01111', '00001', '00010', '01100'])
_g('.', ['00000', '00000', '00000', '00000', '00000', '01100', '01100'])
_g(',', ['00000', '00000', '00000', '00000', '01100', '00100', '01000'])
_g(':', ['00000', '01100', '01100', '00000', '01100', '01100', '00000'])
_g(';', ['00000', '01100', '01100', '00000', '01100', '00100', '01000'])
_g('!', ['00100', '00100', '00100', '00100', '00100', '00000', '00100'])
_g('?', ['01110', '10001', '00001', '00110', '00100', '00000', '00100'])
_g("'", ['00100', '00100', '01000', '00000', '00000', '00000', '00000'])
_g('"', ['01010', '01010', '00000', '00000', '00000', '00000', '00000'])
_g('-', ['00000', '00000', '00000', '01110', '00000', '00000', '00000'])
_g('(', ['00010', '00100', '01000', '01000', '01000', '00100', '00010'])
_g(')', ['01000', '00100', '00010', '00010', '00010', '00100', '01000'])
_g('/', ['00001', '00010', '00010', '00100', '01000', '01000', '10000'])
_g('%', ['11001', '11010', '00010', '00100', '01000', '01011', '10011'])
_g('$', ['00100', '01111', '10100', '01110', '00101', '11110', '00100'])
_g('&', ['01100', '10010', '10100', '01000', '10101', '10010', '01101'])
_g('+', ['00000', '00100', '00100', '11111', '00100', '00100', '00000'])
_g('=', ['00000', '00000', '11111', '00000', '11111', '00000', '00000'])
_g('*', ['00000', '10101', '01110', '10101', '00000', '00000', '00000'])
_g('#', ['01010', '01010', '11111', '01010', '11111', '01010', '01010'])
_g('_', ['00000', '00000', '00000', '00000', '00000', '00000', '11111'])
_g('@', ['01110', '10001', '10111', '10101', '10110', '10000', '01110'])
_g('~', ['00000', '00000', '01001', '10110', '00000', '00000', '00000'])

# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg) * (w * h)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px[base:base + 3] = bytes(c)
                base += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def box(self, x, y, w, h, c, t=1):
        self.hline(x, y, w, c, t)
        self.hline(x, y + h - t, w, c, t)
        self.vline(x, y, h, c, t)
        self.vline(x + w - t, y, h, c, t)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        r = t // 2
        while True:
            self.rect(x - r, y - r, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            dx = int(rx * (t ** 0.5))
            self.rect(cx - dx, yy, dx * 2 + 1, 1, c)

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    # ---- text ----
    def text_w(self, s, sc):
        return len(s) * 6 * sc - sc

    def text(self, s, x, y, sc, c, bold=False):
        dx = max(1, sc // 2) if bold else 0
        for ox in ((0, dx) if bold else (0,)):
            cx = x + ox
            for ch in s:
                g = F.get(ch)
                if g:
                    for r in range(7):
                        row = g[r]
                        for col in range(5):
                            if row >> (4 - col) & 1:
                                self.rect(cx + col * sc, y + r * sc, sc, sc, c)
                cx += 6 * sc
        return x + self.text_w(s, sc)

    def text_c(self, s, cx, y, sc, c, bold=False):
        return self.text(s, cx - self.text_w(s, sc) // 2, y, sc, c, bold)

    def wrap(self, s, maxw, sc):
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            t = (cur + ' ' + wd).strip()
            if self.text_w(t, sc) <= maxw or not cur:
                cur = t
            else:
                lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, s, x, y, maxw, sc, c, lh=None, bold=False):
        lh = lh or int(9 * sc)
        for ln in self.wrap(s, maxw, sc):
            self.text(ln, x, y, sc, c, bold)
            y += lh
        return y

# ---------------------------------------------------------------- PNG writer
def write_png(path, cv):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 6)

    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        return out + struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    png = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
           + chunk(b'IDAT', comp) + chunk(b'IEND', b''))
    with open(path, 'wb') as f:
        f.write(png)

# ---------------------------------------------------------------- scenes
def draw_flag(cv, x, y, w, h):
    sh = h // 13
    for i in range(13):
        cv.rect(x, y + i * sh, w, sh, (178, 34, 52) if i % 2 == 0 else (255, 255, 255))
    cv.rect(x, y, w * 2 // 5, sh * 7, (60, 59, 110))
    for r in range(4):
        for c in range(5):
            cv.rect(x + 4 + c * 8, y + 3 + r * 6, 2, 2, (255, 255, 255))

def draw_scales(cv, x, y, s):
    """Scales of justice: pillar, beam, two pans. s = unit px."""
    cv.rect(x + 4 * s, y, 2 * s, 12 * s, INK)          # pillar
    cv.rect(x + 2 * s, y + 12 * s, 6 * s, 2 * s, INK)  # base
    cv.rect(x, y + 1 * s, 10 * s, 2 * s, INK)          # beam
    cv.ellipse(x + 5 * s - s, y, s, s, GOLD)           # finial
    for cx in (x, x + 8 * s):
        cv.line(cx + s, y + 3 * s, cx, y + 8 * s, INK, 1)
        cv.line(cx + s, y + 3 * s, cx + 2 * s, y + 8 * s, INK, 1)
        cv.ellipse(cx + s, y + 8 * s, 3 * s, s, GOLD)

NAVY = (30, 45, 75)

# (kicker, headline, body, source) — body wraps to at most 3 lines.
CARDS = [
    ('PAKISTAN', '8 HOSTAGES DEAD AT REKO DIQ',
     "Militants storm Barrick's mine camp in Balochistan. All seven gunmen "
     'are killed; Barrick halts all work.',
     'CNN, REUTERS - 6 DEC 2026'),
    ('UKRAINE', "PUTIN 'UNLIKELY TO TALK'",
     'CIA chief Ratcliffe says Putin is unlikely to weigh a deal to end the '
     'Ukraine war until next spring.',
     'REUTERS - 6 DEC 2026'),
    ('AFRICA', 'GAMBIA COUNTS THE VOTES',
     "Barrow leads early after Saturday's marble-ballot vote; the result is "
     'expected on Sunday night.',
     'REUTERS, AP - 6 DEC 2026'),
    ('CHINA', 'FUJIAN TUNNEL FIRE KILLS 26',
     'A truck catches fire in the Jikeng tunnel in Ningde on Friday night; '
     '26 people die. The driver is held.',
     'CCTV VIA REUTERS - 5 DEC 2026'),
    ('NEW ZEALAND', 'LABOUR WINS SECOND RECOUNT',
     "Labour wins a recount in Wairarapa, a setback for caretaker PM Luxon's "
     'bid to form a National government.',
     'REUTERS - 6 DEC 2026'),
    ('BRAZIL', 'BOLSONARO LEAVES HOSPITAL',
     'The ex-president, 71, is discharged in Brasilia and will recover at '
     'home, still under house arrest.',
     'REUTERS - 6 DEC 2026'),
]

NUMBERS = [
    ('15,000', 'AT BONDI BEACH,', 'SYDNEY'),
    ('26', 'DEAD IN FUJIAN', 'TUNNEL FIRE'),
    ('$1.5tn', 'PENTAGON ASK', 'FOR 2027'),
    ('1.1m', 'VOTERS IN', 'GAMBIA'),
]

def build():
    cv = Canvas(W, H, PAPER)
    cv.box(8, 8, W - 16, H - 16, INK, 3)
    cv.box(14, 14, W - 28, H - 28, INK, 1)

    # ---- masthead band ----
    cv.rect(24, 24, W - 48, 88, NAVY)
    cv.text_c('ONE DAY IN THE WORLD', W // 2, 38, 5, (255, 255, 255), bold=True)
    cv.text_c('SUNDAY, 6 DECEMBER 2026', W // 2, 80, 3, GOLD, bold=True)

    # ---- lead story ----
    cv.text('LEAD STORY - UNITED STATES - CNN, AP, WSJ, 5-6 DEC 2026',
            24, 126, 2, RED, bold=True)
    cv.text('FIRING SQUAD AT FORT HOOD', 24, 148, 4, INK, bold=True)
    cv.para('Nidal Hasan, who killed 13 soldiers in the 2009 Fort Hood '
            'shooting, is executed by a 14-man firing squad on Saturday '
            '5 December, the first U.S. military execution since 1961. The '
            'Supreme Court rejects a second stay less than an hour before.',
            24, 196, 620, 2, INK)
    # illustration: flag + scales + time of death
    ix, iy, iw, ih = 664, 148, 336, 152
    cv.box(ix, iy, iw, ih, INK, 2)
    cv.rect(ix + 2, iy + 2, iw - 4, ih - 4, (233, 226, 210))
    draw_flag(cv, ix + 18, iy + 16, 120, 52)
    draw_scales(cv, ix + 200, iy + 16, 4)
    cv.text('PRONOUNCED DEAD', ix + 18, iy + 92, 2, INK, bold=True)
    cv.text('1.17 P.M. CT, SAT 5 DEC', ix + 18, iy + 112, 2, RED, bold=True)
    cv.text('FIRST BY FIRING SQUAD', ix + 18, iy + 132, 2, GRAY)
    cv.hline(24, 316, W - 48, INK, 2)

    # ---- story cards: 2 cols x 3 rows ----
    colw, gapx = 472, 32
    rowh, gapy = 140, 12
    for i, (kick, head, body, src) in enumerate(CARDS):
        col = i % 2
        row = i // 2
        x = 24 + col * (colw + gapx)
        y = 332 + row * (rowh + gapy)
        cv.box(x, y, colw, rowh, INK, 1)
        cv.text(kick, x + 14, y + 10, 2, RED, bold=True)
        cv.text(head, x + 14, y + 28, 2, INK, bold=True)
        cv.para(body, x + 14, y + 48, colw - 28, 2, INK, lh=16)
        cv.hline(x + 14, y + 106, colw - 28, LIGHT, 1)
        cv.text('SOURCE: ' + src, x + 14, y + 116, 2, GRAY, bold=True)

    # ---- the day in numbers ----
    ny = 800
    cv.text('THE DAY IN NUMBERS', 24, ny, 2, RED, bold=True)
    cv.text('EACH FIGURE REPORTED TODAY', W - 24 - cv.text_w('EACH FIGURE REPORTED TODAY', 2),
            ny, 2, GRAY)
    bw, bgap = 232, 16
    for i, (num, lab1, lab2) in enumerate(NUMBERS):
        x = 24 + i * (bw + bgap)
        y = ny + 24
        cv.box(x, y, bw, 110, INK, 1)
        cv.text_c(num, x + bw // 2, y + 14, 4, INK, bold=True)
        cv.text_c(lab1, x + bw // 2, y + 56, 2, INK)
        cv.text_c(lab2, x + bw // 2, y + 74, 2, INK)

    # ---- footer ----
    fy = 956
    cv.hline(24, fy, W - 48, INK, 2)
    cv.text_c('SUNDAY, 6 DECEMBER 2026 - EVERY STORY SOURCED AND DATED ABOVE',
              W // 2, fy + 12, 2, INK, bold=True)
    cv.text_c('SOURCES: REUTERS, AP, CNN, WSJ, BBC, CCTV',
              W // 2, fy + 32, 2, GRAY)
    return cv

def main():
    out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, 'entry.png'), build())

if __name__ == '__main__':
    main()
