#!/usr/bin/env python3
"""World news of Saturday 28 November 2026, summed up in one 1024x1024 image.

Pure Python 3 standard library, no network, no randomness, no clock: the
program draws a newspaper front page with an embedded 5x7 bitmap font and
writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png). Two runs write
byte-identical files.

News facts (28 Nov 2026, as reported by AP / Reuters / NPR that day):
- Kunar, Afghanistan: a depot blast beside a school in Asadabad killed 7
  pupils and wounded up to 99.
- Russia said it shot down 1,246 Ukrainian drones overnight (a record claim
  it could not be verified); Kyiv proposed a Black Sea ceasefire.
- Saudi air defences intercepted a Houthi cruise missile aimed at Riyadh,
  the third weapon fired at the kingdom in 72 hours.
- Taiwan voted in local elections and a nuclear-power referendum while China
  sent 33 warplanes and 8 warships around the island.
- Australia's conservatives won a landslide in Victoria, ending 12 years
  of Labor government.
- US Black Friday online sales hit a record $13.1bn, up 11% (Adobe).
- Germany's Bundestag passed a record 556bn euro budget for 2027.
- Kenya: doomsday cult leader Paul Mackenzie was found guilty over the
  deaths of 123 followers at Shakahola.
- US regulators seized $5.9bn United Fidelity Bank, the biggest US bank
  failure since 2024.
- Myanmar military airstrikes killed dozens, about 20 of them at a wedding.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font -----
# Hand-drawn 5x7 bitmap font, uppercase + digits + punctuation.
# Each glyph is 7 rows of 5 pixels ('#' = on). All text is upper-cased.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "01010", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}

# -------------------------------------------------------------- canvas -----
PAPER = (247, 243, 234)   # warm newsprint
INK = (20, 20, 22)        # near-black
NAVY = (20, 33, 61)       # masthead band
GOLD = (201, 162, 39)     # masthead accent
RED = (178, 34, 34)       # kicker red
TEAL = (15, 118, 110)
ORANGE = (234, 88, 12)
SLATE = (71, 85, 105)
LIGHT = (233, 228, 218)   # panel background
WHITE = (255, 255, 255)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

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

    def frame(self, x, y, w, h, c, t=2):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            for a in range(t):
                for b in range(t):
                    self.set(x0 + a, y0 + b, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d2 <= r * r:
                        self.set(xx, yy, c)
                elif abs(d2 - r * r) <= r:
                    self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
        miny, maxy = min(y0, y1, y2), max(y0, y1, y2)

        def sign(ax, ay, bx, by, cx, cy):
            return (ax - cx) * (by - cy) - (bx - cx) * (ay - cy)

        d = sign(x0, y0, x1, y1, x2, y2)
        if d == 0:
            return
        for yy in range(miny, maxy + 1):
            for xx in range(minx, maxx + 1):
                s1 = sign(xx, yy, x0, y0, x1, y1)
                s2 = sign(xx, yy, x1, y1, x2, y2)
                s3 = sign(xx, yy, x2, y2, x0, y0)
                if (d > 0 and s1 >= 0 and s2 >= 0 and s3 >= 0) or \
                   (d < 0 and s1 <= 0 and s2 <= 0 and s3 <= 0):
                    self.set(xx, yy, c)

    def starburst(self, cx, cy, r_out, r_in, points, c):
        import math
        verts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = math.pi * i / points - math.pi / 2
            verts.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        for i in range(1, len(verts) - 1):
            self.triangle((verts[0], verts[i], verts[i + 1]), c)


# ----------------------------------------------------------- text ----------
def text_w(s, scale):
    return len(s) * 6 * scale


def draw_text(cv, x, y, s, scale, color):
    """Draw upper-cased text; returns the x after the last glyph."""
    s = s.upper()
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    cv.rect(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def wrap(s, scale, max_w):
    """Greedy word wrap; returns a list of lines that fit max_w pixels."""
    words, lines, cur = s.upper().split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_block(cv, x, y, s, scale, color, max_w, lh=None):
    """Draw wrapped text; returns the y after the last line."""
    lh = lh if lh is not None else 9 * scale
    for line in wrap(s, scale, max_w):
        draw_text(cv, x, y, line, scale, color)
        y += lh
    return y


# ------------------------------------------------------------ icons --------
def icon_blast(cv, x, y, s):
    """School building under an explosion burst, in a square panel."""
    cv.rect(x, y, s, s, NAVY)
    # burst
    cv.starburst(x + s // 2, y + int(s * 0.30), int(s * 0.26), int(s * 0.11), 10, (255, 176, 32))
    cv.starburst(x + s // 2, y + int(s * 0.30), int(s * 0.15), int(s * 0.06), 8, (255, 220, 120))
    # school
    bx, by, bw, bh = x + int(s * 0.20), y + int(s * 0.52), int(s * 0.60), int(s * 0.36)
    cv.rect(bx, by, bw, bh, (240, 234, 220))
    cv.triangle(((bx - 6, by), (bx + bw // 2, by - int(s * 0.12)), (bx + bw + 6, by)), RED)
    for wx in range(3):
        cv.rect(bx + 8 + wx * (bw // 3), by + 10, bw // 6, bh // 3, NAVY)
    cv.rect(bx + bw // 2 - 6, by + bh - 22, 12, 22, NAVY)


def icon_drone(cv, x, y, s):
    cv.rect(x, y, s, s, SLATE)
    cx, cy = x + s // 2, y + s // 2
    cv.line(cx - 34, cy - 26, cx + 34, cy + 26, WHITE, 4)
    cv.line(cx + 34, cy - 26, cx - 34, cy + 26, WHITE, 4)
    for px_, py_ in ((cx - 38, cy - 30), (cx + 38, cy - 30), (cx - 38, cy + 30), (cx + 38, cy + 30)):
        cv.line(px_ - 12, py_, px_ + 12, py_, WHITE, 3)
    cv.rect(cx - 16, cy - 10, 32, 20, GOLD)
    cv.circle(cx, cy, 5, NAVY)


def icon_ballot(cv, x, y, s, accent):
    cv.rect(x, y, s, s, accent)
    bx, by, bw, bh = x + int(s * 0.22), y + int(s * 0.34), int(s * 0.56), int(s * 0.44)
    cv.rect(bx, by, bw, bh, WHITE)
    cv.rect(bx + 6, by + 6, bw - 12, 8, NAVY)
    cv.line(bx + 10, by + bh // 2 + 2, bx + bw // 2 - 6, by + bh - 10, RED, 5)
    cv.line(bx + bw // 2 - 6, by + bh - 10, bx + bw - 8, by + 12, RED, 5)
    cv.line(bx, by - 16, bx + bw, by - 16, GOLD, 4)


def icon_bars(cv, x, y, s):
    """Rising bars with an upward arrow: a landslide win."""
    cv.rect(x, y, s, s, (46, 125, 50))
    bx, bw = x + int(s * 0.18), int(s * 0.16)
    base = y + int(s * 0.78)
    for i, h in enumerate((34, 56, 82)):
        cv.rect(bx + i * (bw + 10), base - h, bw, h, WHITE)
    cv.line(bx - 6, base - 92, bx + 3 * bw + 26, base - 108, GOLD, 5)
    cv.line(bx + 3 * bw + 26, base - 108, bx + 3 * bw + 8, base - 104, GOLD, 5)
    cv.line(bx + 3 * bw + 26, base - 108, bx + 3 * bw + 22, base - 92, GOLD, 5)


def icon_missile(cv, x, y, s):
    cv.rect(x, y, s, s, TEAL)
    cx, cy = x + s // 2, y + s // 2
    cv.line(x + 14, y + s - 14, cx + 6, cy - 6, WHITE, 5)
    cv.line(x + s - 14, y + 14, cx + 6, cy - 6, (255, 176, 32), 5)
    cv.starburst(cx + 6, cy - 6, 26, 12, 8, (255, 220, 120))
    cv.circle(cx + 6, cy - 6, 8, RED)


# ----------------------------------------------------------- png ----------
def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


# ---------------------------------------------------------- layout ---------
def center_x(s, scale):
    return (W - text_w(s, scale)) // 2


def story_block(cv, x, y, w, icon, accent, kicker, headline, summary):
    """One secondary story: square icon left, kicker + headline + summary."""
    icon(cv, x, y + 8, 132)
    tx = x + 148
    tw = w - 148
    draw_text(cv, tx, y, kicker, 2, RED)
    y2 = draw_block(cv, tx, y + 24, headline, 3, INK, tw, lh=27)
    draw_block(cv, tx, y2 + 6, summary, 2, SLATE, tw, lh=18)


def draw_page(cv):
    # ---- masthead ----
    cv.rect(0, 0, W, 112, NAVY)
    draw_text(cv, center_x("THE WORLD IN ONE DAY", 2), 14,
              "THE WORLD IN ONE DAY", 2, GOLD)
    draw_text(cv, center_x("28 NOVEMBER 2026", 7), 32,
              "28 NOVEMBER 2026", 7, WHITE)
    cv.rect(312, 88, 400, 3, GOLD)
    draw_text(cv, center_x("SATURDAY: THE DAY'S WORLD NEWS IN ONE IMAGE", 2), 95,
              "SATURDAY: THE DAY'S WORLD NEWS IN ONE IMAGE", 2, (200, 205, 220))

    # ---- lead story: Afghanistan ----
    draw_text(cv, 252, 136, "AFGHANISTAN - KUNAR", 3, RED)
    draw_block(cv, 252, 168, "BLAST BESIDE SCHOOL KILLS 7 PUPILS",
               4, INK, 756, lh=36)
    draw_block(cv, 252, 250,
               "A depot explosion beside a school in Asadabad wounded 99. "
               "Officials say the toll may still rise.",
               3, SLATE, 756, lh=27)
    icon_blast(cv, 16, 132, 216)
    cv.rect(16, 366, 992, 2, INK)

    # ---- row 2: Ukraine + Taiwan ----
    story_block(cv, 16, 384, 488, icon_drone, SLATE,
                "UKRAINE - DRONE WAR",
                "RUSSIA SAYS IT DOWNED 1,246 DRONES IN A NIGHT",
                "Kyiv proposes a Black Sea ceasefire to let grain ships "
                "sail. Moscow has not replied.")
    story_block(cv, 520, 384, 488, lambda c, x, y, s: icon_ballot(c, x, y, s, TEAL),
                TEAL,
                "TAIWAN - ELECTION DAY",
                "TAIWAN VOTES AS CHINA SENDS 33 WARPLANES",
                "Islanders vote in local polls and a referendum on "
                "nuclear power.")
    cv.line(512, 384, 512, 596, LIGHT, 2)
    cv.rect(16, 606, 992, 2, INK)

    # ---- row 3: Saudi Arabia + Australia ----
    story_block(cv, 16, 622, 488, icon_missile, TEAL,
                "SAUDI ARABIA - RIYADH",
                "SAUDIS STOP HOUTHI MISSILE AIMED AT RIYADH",
                "A Houthi cruise missile is destroyed. The third weapon "
                "type fired at the kingdom in 72 hours.")
    story_block(cv, 520, 622, 488, icon_bars, (46, 125, 50),
                "AUSTRALIA - VICTORIA",
                "CONSERVATIVES WIN VICTORIA IN A LANDSLIDE",
                "Labor's 12 years running the state come to an end.")
    cv.line(512, 622, 512, 834, LIGHT, 2)
    cv.rect(16, 844, 992, 2, INK)

    # ---- bottom strip: also on 28 November ----
    cv.rect(0, 856, W, 168, NAVY)
    draw_text(cv, 16, 868, "ALSO ON 28 NOVEMBER  -  AS REPORTED BY AP AND REUTERS",
              2, GOLD)
    also = [
        "BLACK FRIDAY: US ONLINE SALES HIT A RECORD $13.1BN, UP 11%",
        "GERMANY PASSES A RECORD 556BN EURO BUDGET FOR 2027",
        "KENYA CULT LEADER GUILTY OVER THE DEATHS OF 123 FOLLOWERS",
        "US SEIZES $5.9BN BANK, ITS BIGGEST FAILURE SINCE 2024",
        "MYANMAR STRIKE KILLS DOZENS, ABOUT 20 AT A WEDDING",
    ]
    y = 896
    for line in also:
        cv.rect(16, y + 4, 8, 8, GOLD)
        draw_text(cv, 32, y, line, 2, WHITE)
        y += 22


def main():
    cv = Canvas(W, H, PAPER)
    draw_page(cv)
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    data = encode_png(cv)
    path = os.path.join(out, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    print(f"wrote {path}: {len(data)} bytes, {W}x{H}")


if __name__ == "__main__":
    main()
