#!/usr/bin/env python3
"""THE WORLD TODAY - Sunday, 29 November 2026.

Pure-stdlib poster renderer for the make.fun news-image-20261129
competition. Draws a dense one-day news poster (41 dated stories,
10 regions, world map, UTC timeline, date-check audit) at 1024x1024
and writes it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).

No third-party code: the PNG encoder, the bitmap font and every
drawing primitive below are written here from scratch.
"""
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font, all caps. Each glyph is 7 rows of 5 cells ('#' on).
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01111", "10000", "10000", "10000", "10000", "10000", "01111"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01111", "10000", "10000", "10111", "10001", "10001", "01110"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "11001", "10101", "10011", "10011", "10001"),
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
    '2': ("01110", "10001", "00001", "00010", "00100", "01000", "11111"),
    '3': ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "00100", "00100", "00100"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "01100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "01100", "01000"),
    '-': ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
    '(': ("00010", "00100", "00100", "00100", "00100", "00100", "00010"),
    ')': ("01000", "00100", "00100", "00100", "00100", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "10000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '?': ("01110", "10001", "00001", "00010", "00100", "00000", "00100"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '$': ("00100", "01110", "10100", "01110", "00101", "01110", "00100"),
    '#': ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    '*': ("00000", "01010", "00100", "11111", "00100", "01010", "00000"),
    '_': ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "'": ("00100", "00100", "00000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- png
def _chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, w, h, rgb):
    raw = b"".join(b"\x00" + bytes(rgb[y * w * 3:(y + 1) * w * 3])
                   for y in range(h))
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    png = (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
           + _chunk(b"IDAT", zlib.compress(raw, 9)) + _chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)


# ---------------------------------------------------------------- canvas
BG = (11, 22, 38)
PANEL = (18, 35, 58)
PANEL2 = (23, 45, 74)
BORDER = (42, 63, 92)
LAND = (31, 60, 96)
YELLOW = (245, 197, 24)
WHITE = (240, 244, 248)
MUTED = (159, 179, 204)
DARKTXT = (11, 22, 38)


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def fill_rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            for xx in range(max(0, x), min(self.w, x + w)):
                self.set(xx, yy, c)

    def rect(self, x, y, w, h, c, t=1):
        self.fill_rect(x, y, w, t, c)
        self.fill_rect(x, y + h - t, w, t, c)
        self.fill_rect(x, y, t, h, c)
        self.fill_rect(x + w - t, y, t, h, c)

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d2 = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - t) ** 2 < d2 <= (r + t) ** 2:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # scanline fill of a simple polygon (pts = [(x, y), ...])
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    xs.append(int(x1 + (y - y1) * (x2 - x1) / (y2 - y1)))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                for x in range(xs[i], xs[i + 1] + 1):
                    self.set(x, y, c)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(cv, x, y, s, scale, color, align="left"):
    s = "".join(ch if ch in FONT else " " for ch in s.upper())
    w = text_w(s, scale)
    if align == "center":
        x -= w // 2
    elif align == "right":
        x -= w
    for ci, ch in enumerate(s):
        g = FONT[ch]
        ox = x + ci * 6 * scale
        for r in range(7):
            for cc in range(5):
                if g[r][cc] == "1":
                    cv.fill_rect(ox + cc * scale, y + r * scale,
                                 scale, scale, color)
    return w


def wrap(s, max_chars):
    words, lines, cur = s.split(), [], ""
    for wd in words:
        nxt = (cur + " " + wd).strip()
        if len(nxt) <= max_chars:
            cur = nxt
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines

# ---------------------------------------------------------------- map
# Coarse continent outlines in (lon, lat). Schematic only: the numbered
# dots and the region blocks carry the meaning at 300 px.
CONTINENTS = [
    # North America
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 62), (-60, 47), (-70, 42), (-75, 35), (-80, 32), (-90, 21),
     (-97, 16), (-105, 20), (-115, 28), (-125, 40), (-140, 60),
     (-155, 58), (-165, 60)],
    # Greenland
    [(-58, 64), (-45, 60), (-30, 68), (-40, 76), (-58, 76)],
    # South America
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-50, -30), (-60, -40), (-70, -50), (-75, -35), (-80, -20), (-85, -5)],
    # Europe
    [(-10, 36), (-5, 44), (0, 50), (5, 58), (10, 60), (20, 65), (30, 70),
     (40, 68), (35, 60), (28, 50), (20, 45), (12, 44), (5, 38), (-2, 36)],
    # Africa
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (32, 31), (35, 28),
     (43, 12), (51, 10), (48, 0), (40, -15), (35, -25), (28, -33), (18, -35),
     (12, -18), (8, 4), (-8, 5), (-15, 10)],
    # Asia
    [(40, 68), (55, 72), (70, 73), (90, 75), (110, 76), (130, 72),
     (150, 70), (170, 66), (178, 65), (170, 60), (162, 55), (158, 50),
     (150, 45), (140, 40), (135, 35), (127, 33), (120, 30), (110, 20),
     (105, 10), (100, 8), (95, 15), (90, 22), (80, 15), (75, 8),
     (70, 20), (60, 25), (55, 28), (48, 30), (42, 38), (38, 42),
     (35, 45), (40, 55)],
    # Australia
    [(114, -22), (122, -14), (132, -12), (142, -11), (150, -22),
     (153, -27), (150, -37), (140, -38), (130, -32), (122, -34),
     (115, -35), (114, -30)],
]


def project(lon, lat, box):
    x0, y0, w, h = box
    x = x0 + int((lon + 170) / 360.0 * w)
    y = y0 + int((75 - lat) / 130.0 * h)
    return x, y


# ---------------------------------------------------------------- stories
# All 41 stories were first reported, or happened, on 29 Nov 2026.
# Titles are kept short (<=45 chars) so each fits 3 lines at 14 px.
LEAD = {
    "tag": "LEAD - SPAIN VOTES",
    "title": "SPAIN VOTES",
    "body": ("General election day: the PP leads the polls and Vox eyes "
             "a first place in government. Polls close 20:00 local; "
             "first results around 21:00."),
    "src": "REUTERS - 29 NOV",
}

# (number, region name, map anchor lon/lat, [(title, source), ...])
REGIONS = [
    (1, "W. EUROPE", (-3.7, 40.4), [
        ("UK BENEFITS HIT BY CYBERATTACK", "BBC"),
        ("US REPELS DRONES OVER UK AIRBASE", "FT"),
        ("EU BUDGET TALKS END EARLY", "EU SOURCES"),
        ("KATE MIDDLETON ON CANCER FIGHT", "BBC"),
    ]),
    (2, "UKRAINE WAR", (30.5, 50.5), [
        ("RUSSIA DOWNS 1,000+ DRONES AGAIN", "AP"),
        ("ZELENSKYY WARNS OF NEW GRID STRIKE", "AP"),
        ("RUSSIA LOSES 2,479 TROOPS IN A DAY", "KYIV"),
        ("RUSSIA HITS ODESA DEPOT, SHIP", "MOSCOW"),
    ]),
    (3, "MIDDLE EAST", (34.5, 31.5), [
        ("TWO KILLED IN GAZA AS TRUCE BREACHED", "QNA"),
        ("UN CHIEF CONDEMNS MSF CLINIC STRIKE", "UN"),
        ("JORDAN CHURCH ATTACK TOLL HITS 10", "REPORTS"),
        ("NETANYAHU OFFERS EISENKOT PM JOB", "FT"),
    ]),
    (4, "AFRICA", (31.2, 30.0), [
        ("EGYPT HOLDS DRIVER, 31 DEAD", "REPORTS"),
        ("ALGERIA POLLS CLOSE, VOTES COUNTED", "APS"),
        ("NIGERIA EYES $8TN GLOBAL HALAL MARKET", "MINISTER"),
        ("UGANDA GOLD EXPORTS DOUBLE TO $8.9BN", "MINISTRY"),
    ]),
    (5, "SOUTH ASIA", (69.2, 34.5), [
        ("KUNAR SCHOOL BLAST TOLL RISES TO 10", "REPORTS"),
        ("BANGLADESH GARMENT PROTESTS DAY 3", "AL JAZEERA"),
        ("MAMATA RUSHES TO DELHI ON BLOC CALL", "TOI"),
        ("ADB GIVES PAKISTAN $468M FOR FARMS", "ADB"),
    ]),
    (6, "EAST ASIA", (121.6, 25.0), [
        ("TAIWAN VOTES: KMT HOLDS TAIPEI", "REPORTS"),
        ("CHINA PRESSES REUNIFICATION AFTER GAINS", "AL JAZEERA"),
        ("CHINA OPENS GREEN POWER MARKET", "FT"),
        ("WOMAN TIED TO NVIDIA CHIP SMUGGLING", "REPORTS"),
    ]),
    (7, "SE ASIA", (96.2, 20.0), [
        ("MYANMAR STRIKES KILL 70+ CIVILIANS", "REUTERS"),
        ("PHILIPPINES STARTS WIND PORT", "REPORTS"),
        ("MOODY'S LIFTS VIETNAM RATING TO BA1", "MOODY'S"),
        ("COALITION WINS VICTORIA LANDSLIDE", "ABC"),
    ]),
    (8, "N. AMERICA", (-99.1, 19.4), [
        ("US CARTEL TIP LINE ANGERS MEXICO", "CBS / AFP"),
        ("49ERS DOMINATE VIKINGS IN MEXICO CITY", "NFL"),
        ("PUERTO RICO MARCHES OVER COST OF LIVING", "REPORTS"),
        ("US FIELDS FIRST DARK EAGLE UNIT", "US ARMY"),
    ]),
    (9, "LATIN AMERICA", (-77.0, -12.0), [
        ("HONDURAS BUS CRASH KILLS AT LEAST 9", "REPORTS"),
        ("EL NINO FLOODS HIT PERU AND ECUADOR", "REPORTS"),
        ("ARGENTINA BUYS ISRAELI HOWITZERS", "REPORTS"),
        ("BRAZIL SCIENCE WEEK ENDS IN BRASILIA", "REPORTS"),
    ]),
    (10, "TECH+CULTURE", (-74.0, 40.7), [
        ("OPENAI SUES APPLE OVER VENDORS", "TECHCRUNCH"),
        ("SPACEX SETS $44BN FOR NVIDIA CHIPS", "REPORTS"),
        ("BEACH BOYS' MIKE LOVE DIES AT 85", "REPORTS"),
        ("MAN UTD THRASHED 4-0 BY BRENTFORD", "AFP"),
    ]),
]

# (UTC time, label) - every time is sourced from a 29 Nov report.
TIMELINE = [
    ("05:40", "US FORCES REPEL DRONES OVER RAF LAKENHEATH"),
    ("08:00", "SPAIN POLLS OPEN - 09:00 LOCAL"),
    ("10:30", "GAZA: TWO KILLED IN SUNDAY STRIKES"),
    ("19:00", "SPAIN POLLS CLOSE - 20:00 LOCAL"),
]

# Stories considered and dropped by the date check. The blast in Kunar
# happened 28 Nov (only its toll update is 29 Nov); the Myanmar strikes
# happened 26-28 Nov but were first reported 29 Nov, so they stay.
AUDIT_DROPPED = ("DATE CHECK - DROPPED, NOT 29 NOV: MACY'S 100TH PARADE "
                 "(28 NOV) - FRANCE RECESSION (27 NOV) - KENYA CULT "
                 "VERDICT (27 NOV) - CPTPP TALKS (28 NOV) - PALESTINIAN "
                 "ELECTION CALL (28 NOV) - ITALY-UKRAINE LIBYA ROW "
                 "(28 NOV) - SAAB RADAR ORDER (28 NOV) - UKRAINE OIL "
                 "STRIKES (NIGHT OF 28 NOV). KEPT AS 29 NOV REPORTS: "
                 "MYANMAR STRIKES (FIRST REPORTED 29 NOV) - KUNAR TOLL "
                 "UPDATE (10 DEAD, 29 NOV).")
SOURCES_LINE = ("SOURCES: REUTERS - AP - BBC - AL JAZEERA - AFP - QNA - "
                "FT - ABC - TECHCRUNCH - ALL STORIES FIRST REPORTED OR "
                "OCCURRING 29 NOV 2026.")

# ---------------------------------------------------------------- layout
def draw_header(cv):
    draw_text(cv, 16, 16, "THE WORLD TODAY", 6, WHITE)
    draw_text(cv, 1008, 22, "SUNDAY, 29 NOVEMBER 2026", 3, YELLOW,
              align="right")
    draw_text(cv, 16, 66,
              "41 STORIES - 10 REGIONS - EVERY EVENT DATED 29 NOVEMBER 2026",
              2, MUTED)
    cv.fill_rect(0, 92, W, 3, YELLOW)


def draw_lead(cv):
    x, y, w, h = 16, 100, 544, 144
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, BORDER)
    draw_text(cv, x + 12, y + 10, LEAD["tag"], 2, YELLOW)
    draw_text(cv, x + 12, y + 30, LEAD["title"], 3, WHITE)
    lines = wrap(LEAD["body"], 43)
    yy = y + 58
    for ln in lines:
        draw_text(cv, x + 12, yy, ln, 2, WHITE)
        yy += 15
    draw_text(cv, x + 12, y + h - 18, LEAD["src"], 1, MUTED)


def draw_map(cv):
    x, y, w, h = 576, 100, 432, 144
    cv.fill_rect(x, y, w, h, PANEL)
    cv.rect(x, y, w, h, BORDER)
    box = (x + 8, y + 8, w - 16, h - 16)
    for cont in CONTINENTS:
        cv.poly([project(lon, lat, box) for lon, lat in cont], LAND)
    for num, _name, anchor, _items in REGIONS:
        px, py = project(anchor[0], anchor[1], box)
        cv.ring(px, py, 7, YELLOW, 2)
        cv.disc(px, py, 7, YELLOW)
        draw_text(cv, px, py - 3, str(num), 1, DARKTXT, align="center")
    cv.fill_rect(x, y, 172, 16, YELLOW)
    draw_text(cv, x + 6, y + 5, "10 STORIES PINNED", 1, DARKTXT)


def draw_timeline(cv):
    x, y, w, h = 16, 252, 992, 36
    cv.fill_rect(x, y, w, h, PANEL2)
    cv.rect(x, y, w, h, BORDER)
    draw_text(cv, x + 10, y + 11, "UTC", 2, YELLOW)
    for i, (t, label) in enumerate(TIMELINE):
        sx = x + 64 + i * 232
        draw_text(cv, sx, y + 5, t, 1, YELLOW)
        for j, ln in enumerate(wrap(label, 36)):
            draw_text(cv, sx, y + 15 + j * 9, ln, 1, WHITE)


def draw_region(cv, num, name, items, bx, by):
    bw, bh = 192, 320
    cv.fill_rect(bx, by, bw, bh, PANEL)
    cv.rect(bx, by, bw, bh, BORDER)
    cv.disc(bx + 15, by + 15, 9, YELLOW)
    draw_text(cv, bx + 15, by + 12, str(num), 1, DARKTXT, align="center")
    draw_text(cv, bx + 29, by + 8, name, 2, WHITE)
    cv.fill_rect(bx + 8, by + 28, bw - 16, 2, BORDER)
    yy = by + 38
    for title, src in items:
        lines = wrap(title, 14)[:3]
        for ln in lines:
            draw_text(cv, bx + 10, yy, ln, 2, WHITE)
            yy += 15
        yy += 2
        draw_text(cv, bx + 10, yy, src + " - 29 NOV", 1, MUTED)
        yy += 20


def draw_footer(cv):
    y = 952
    for ln in wrap(AUDIT_DROPPED, 164):
        draw_text(cv, 16, y, ln, 1, MUTED)
        y += 10
    y += 4
    draw_text(cv, 16, y, SOURCES_LINE, 1, YELLOW)


def render():
    cv = Canvas(W, H, BG)
    draw_header(cv)
    draw_lead(cv)
    draw_map(cv)
    draw_timeline(cv)
    for i, (num, name, _anchor, items) in enumerate(REGIONS):
        col, row = i % 5, i // 5
        draw_region(cv, num, name, items,
                    16 + col * 200, 296 + row * 328)
    draw_footer(cv)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = render()
    path = os.path.join(out_dir, "entry.png")
    write_png(path, W, H, cv.px)
    print("wrote", path, os.path.getsize(path), "bytes")


if __name__ == "__main__":
    main()


