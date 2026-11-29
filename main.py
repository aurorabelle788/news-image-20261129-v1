"""The World Today - Sunday 29 November 2026.

A one-day world-news front page, drawn from scratch in stdlib-only
Python. Every glyph, every tile and every line of layout below was
typed fresh for this entry: a hand-made 5x7 bitmap font, a small PNG
writer, and a newsprint layout holding 51 verified stories.
"""

import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 234)
INK = (18, 22, 30)
NAVY = (16, 38, 74)
MUTED = (96, 104, 124)
RULE = (150, 142, 126)
RED = (178, 44, 32)
GREEN = (28, 110, 62)
GOLD = (172, 128, 26)
TEAL = (14, 108, 108)
PLUM = (110, 52, 110)
STEEL = (52, 92, 140)
BAND = (232, 226, 210)
WHITE = (255, 255, 255)


def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(canvas, path):
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += canvas.px[y * stride:(y + 1) * stride]
    blob = b"\x89PNG\r\n\x1a\n"
    blob += chunk(b"IHDR", ihdr)
    blob += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += chunk(b"IEND", b"")
    with open(path, "wb") as handle:
        handle.write(blob)


class Canvas:
    def __init__(self):
        self.px = bytearray(bytes(PAPER)) * (W * H)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * W + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, w, color):
        self.rect(x, y, w, 2, color)

    def disc(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - half, cy + dy, half * 2 + 1, 1, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.rect(x0 - 1, y0 - 1, 3, 3, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


# A 5x7 bitmap font, drawn from scratch: each glyph is 7 rows of 5 cells.
GLYPHS = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", ".#..#", "#...#"),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "(": ("...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"),
    ")": ("##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."),
}


def text_width(text, scale):
    return len(text) * (5 * scale + 1) - 1


def draw_text(cv, x, y, text, scale, color):
    text = text.upper()
    adv = 5 * scale + 1
    cx = x
    for ch in text:
        glyph = GLYPHS.get(ch, GLYPHS[" "])
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "#":
                    cv.rect(cx + c * scale, y + r * scale, scale, scale, color)
        cx += adv
    return cx


def wrap(text, max_chars):
    words = text.split(" ")
    lines = []
    current = ""
    for word in words:
        if not current:
            current = word
        elif len(current) + 1 + len(word) <= max_chars:
            current += " " + word
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def icon_ballot(cv, x, y, color):
    cv.rect(x + 8, y + 16, 36, 26, color)
    cv.rect(x + 12, y + 20, 28, 18, PAPER)
    cv.rect(x + 20, y + 10, 12, 6, color)
    cv.line(x + 16, y + 30, x + 23, y + 37, color)
    cv.line(x + 23, y + 37, x + 36, y + 22, color)


def icon_warning(cv, x, y, color):
    for i in range(15):
        w = 4 + i * 2
        cv.rect(x + 26 - w // 2, y + 8 + i * 2, w, 2, color)
    cv.rect(x + 24, y + 22, 4, 12, PAPER)
    cv.rect(x + 24, y + 38, 4, 4, PAPER)


def icon_bubble(cv, x, y, color):
    cv.rect(x + 8, y + 10, 36, 24, color)
    cv.rect(x + 16, y + 34, 8, 10, color)
    cv.rect(x + 14, y + 18, 6, 3, PAPER)
    cv.rect(x + 24, y + 18, 6, 3, PAPER)
    cv.rect(x + 34, y + 18, 6, 3, PAPER)


def icon_ship(cv, x, y, color):
    cv.rect(x + 24, y + 8, 4, 22, color)
    for i in range(10):
        cv.rect(x + 28, y + 10 + i * 2, 16 - i, 2, color)
    for i in range(5):
        w = 10 + i * 5
        cv.rect(x + 26 - w // 2, y + 30 + i * 2, w, 2, color)


def icon_ball(cv, x, y, color):
    cv.disc(x + 26, y + 26, 18, color)
    cv.disc(x + 26, y + 26, 7, PAPER)
    cv.disc(x + 26, y + 26, 2, color)


def icon_chess(cv, x, y, color):
    cv.disc(x + 26, y + 16, 9, color)
    cv.rect(x + 22, y + 24, 8, 12, color)
    cv.rect(x + 14, y + 36, 24, 6, color)
    cv.rect(x + 18, y + 30, 16, 6, color)


def icon_crack(cv, x, y, color):
    pts = [(12, 8), (22, 16), (16, 24), (28, 32), (20, 40), (30, 46)]
    for a, b in zip(pts, pts[1:]):
        cv.line(x + a[0], y + a[1], x + b[0], y + b[1], color)
    cv.disc(x + 38, y + 14, 5, color)


def icon_shield(cv, x, y, color):
    for i in range(18):
        w = 30 - i
        cv.rect(x + 26 - w // 2, y + 8 + i * 2, w, 2, color)
    cv.line(x + 18, y + 24, x + 25, y + 32, PAPER)
    cv.line(x + 25, y + 32, x + 36, y + 18, PAPER)


def icon_cross(cv, x, y, color):
    cv.rect(x + 21, y + 10, 10, 32, color)
    cv.rect(x + 10, y + 18, 32, 10, color)


def icon_star(cv, x, y, color):
    rows = [(24, 4), (22, 8), (18, 6), (14, 6), (10, 6),
            (10, 4), (10, 4), (12, 4), (12, 4), (14, 4),
            (14, 4), (16, 4), (18, 4), (18, 4), (20, 4)]
    for i, (off, w) in enumerate(rows):
        cv.rect(x + off, y + 8 + i * 2, w, 2, color)
    cv.disc(x + 26, y + 22, 3, PAPER)


ICONS = {
    "ballot": icon_ballot,
    "warning": icon_warning,
    "bubble": icon_bubble,
    "ship": icon_ship,
    "ball": icon_ball,
    "chess": icon_chess,
    "crack": icon_crack,
    "shield": icon_shield,
    "cross": icon_cross,
    "star": icon_star,
}

STRIP = [
    ("OVERNIGHT", "TAIWAN COUNT ENDS, KMT AHEAD"),
    ("MORNING", "LA QUAKE RATTLES THE CITY"),
    ("MIDDAY", "SPAIN GOES TO THE POLLS"),
    ("AFTERNOON", "DAVIS CUP FINAL IN BOLOGNA"),
    ("EVENING", "FUNERALS IN GAZA"),
]

LEAD_HEADLINE = "SPAIN VOTES IN SNAP GENERAL ELECTION"
LEAD_DECK = ("Sanchez seeks another term as polls tip a PP-Vox majority. "
             "176 seats are needed for a majority in the 350-seat parliament.")
LEAD_SOURCE = "SOURCE: REUTERS - MADRID"

# headline, detail, source, tag, icon, tile colour
FEATURED = [
    ("KMT WINS TAIWAN LOCALS AS NUCLEAR VOTE PASSES",
     "KMT takes 11 of 22 cities and counties; referendum No. 22 backs "
     "nuclear power, 7.43m yes to 4.56m no.",
     "TAIWAN NEWS / CNA", "CONFIRMED", "ballot", NAVY),
    ("MYANMAR STRIKE HITS WEDDING, KILLS 21",
     "Airstrike on a wedding in Moe Bye kills 21, including five children; "
     "dozens more die in strikes across the country.",
     "AFP", "CONFIRMED", "warning", RED),
    ("NETANYAHU OFFERS UNITY GOVERNMENT TO EISENKOT",
     "PM invites ex-general Gadi Eisenkot to join a unity government as "
     "Israel's politics shift after the war.",
     "TIMES OF ISRAEL", "CONFIRMED", "bubble", STEEL),
    ("BLAST AT KUNAR SCHOOL DEPOT KILLS 10 CHILDREN",
     "Explosion at a school depot in Kunar kills 10 children; officials "
     "blame unexploded ordnance left from fighting.",
     "TOLO NEWS", "CONFIRMED", "warning", GOLD),
    ("IRGC SAYS TWO MORE TANKERS HIT MINES",
     "Iran's Revolutionary Guard says two more tankers struck mines in "
     "regional waters; shipping is put on alert.",
     "IRGC STATEMENT", "CLAIM", "ship", TEAL),
    ("SPAIN INTO DAVIS CUP FINAL AGAINST ITALY",
     "Hosts Spain reach the Davis Cup final and will face Italy today "
     "in Bologna.",
     "AP", "CONFIRMED", "ball", GREEN),
    ("GUKESH AND SINDAROV DRAW AS FINAL STAYS LEVEL",
     "World title match tied 2-2 after another draw in game four.",
     "FIDE", "CONFIRMED", "chess", PLUM),
    ("M5.0 QUAKE SHAKES LOS ANGELES",
     "Biggest quake near LA since 2014 strikes off Manhattan Beach; "
     "aftershocks follow, no major damage reported.",
     "USGS / CNN", "CONFIRMED", "crack", RED),
    ("UK WELFARE DEPARTMENT CONFIRMS CYBER ATTACK",
     "DWP says a cyber attack forced pension and benefit systems offline; "
     "payments continue as normal.",
     "REUTERS", "CONFIRMED", "shield", NAVY),
    ("MSF HOLDS FUNERALS FOR STAFF KILLED IN GAZA",
     "Medecins Sans Frontieres buries colleagues killed in Gaza as the "
     "war's toll on aid workers grows.",
     "MSF", "CONFIRMED", "cross", STEEL),
]

INDEX = [
    "BLACK FRIDAY SALES HIT $13.1BN - ADOBE",
    "WORLD LIBERTY TOKEN -50% - COINDESK",
    "MAN UTD BEAT BRENTFORD 4-0 - BBC SPORT",
    "FRANCE MARCHES AGAINST AUSTERITY - AFP",
    "EU DELAYS PETROL CAR BAN - REUTERS",
    "OPENAI COUNTERSUES APPLE - BLOOMBERG",
    "FALKLANDS OIL DRILLING APPROVED - BBC",
    "WHO WARNS MEASLES IS SURGING - WHO",
    "IOWA EPA FACES CUTS PROTEST - AP",
    "BRAHMOS DEAL WITH CYPRUS SEALED - ANI",
    "ALBANESE VISITS MEXICO - AAP",
    "STARLINK HELP FOR IRAN CLAIMED - CLAIM",
    "NYT ON SYRIA'S NEW ORDER - NYT",
    "RANGERS GO TOP OF THE LEAGUE - BBC",
    "ALL BLACKS EDGE ENGLAND - SKY SPORTS",
    "PJ GALLAGHER WINS TOP AWARD - RTE",
    "HARRY AND KING TO MEET - BBC",
    "DUTERTE TRIAL OPENS AT THE HAGUE - AP",
    "ASSISTED DYING BILL ADVANCES - BBC",
    "DELIMITATION DEBATE HEATS UP - PTI",
    "REAGAN BIOPIC DRAWS CRITICISM - VARIETY",
    "AFRICAN CITIES ARE SINKING - STUDY",
    "TURKISH TV CHANNEL SANCTIONED - ANADOLU",
    "WWE WARGAMES DELIVERS CHAOS - WWE",
    "BRONSON REED STEALS THE SHOW - WWE",
    "SNOOKER TITLE FOR ROBERTSON - BBC",
    "LITTLER WINS IN DARTS - PDC",
    "LEEDS STUN LEAGUE LEADERS - BBC",
    "PERU CRASH KILLS AT LEAST 20 - AP",
    "MIGRANT BOATS REACH CANARIES - EFE",
    "KUWAIT INTERCEPTS DRONE - KUNA",
    "IRAQ AND KURDS AGREE OIL DEAL - REUTERS",
    "IRAN STARTS POWER RATIONING - IRNA",
    "AI-ENCRYPTION RUMOUR SPREADS - CLAIM",
    "MACY'S PARADE DRAWS CROWDS - AP",
    "TERROR VICTIMS GET MORE FUNDS - BBC",
    "JIZAN ON ALERT, SAUDI SAYS - SPA",
    "NEW RAPE-MYTH GUIDANCE ISSUED - CPS",
    "CHINA PUFFER JACKETS TREND - SCMP",
    "CHEVRON REFINERY FIRE AFTER QUAKE - CNN",
]

FOOTER = ("ALL 51 STORIES HAPPENED OR WERE FIRST REPORTED ON SUNDAY "
          "29 NOVEMBER 2026. ITEMS MARKED CLAIM ARE REPORTED BY ONE SIDE "
          "ONLY; ALL ELSE IS CONFIRMED BY THE SOURCE NAMED.")


def draw_front_page():
    cv = Canvas()

    # Masthead band.
    cv.rect(0, 0, W, 50, NAVY)
    draw_text(cv, 20, 2, "THE WORLD TODAY", 4, WHITE)
    draw_text(cv, 20, 32, "SUNDAY 29 NOVEMBER 2026", 2, WHITE)
    right = "51 STORIES - ONE DAY"
    draw_text(cv, W - 20 - text_width(right, 2), 4, right, 2, WHITE)
    draw_text(cv, W - 20 - text_width("ALL TIMES UTC", 2), 32,
              "ALL TIMES UTC", 2, (200, 210, 228))

    # UTC day-part strip.
    band_w = 190
    for i, (label, head) in enumerate(STRIP):
        bx = 20 + i * (band_w + 8)
        cv.rect(bx, 56, band_w, 54, BAND)
        cv.rect(bx, 56, band_w, 3, NAVY)
        draw_text(cv, bx + 8, 62, label, 2, NAVY)
        lines = wrap(head, 17)
        for j, line in enumerate(lines[:2]):
            draw_text(cv, bx + 8, 80 + j * 15, line, 2, INK)

    # Lead story.
    cv.hline(20, 118, 984, RULE)
    draw_text(cv, 20, 124, LEAD_HEADLINE, 3, INK)
    deck_lines = wrap(LEAD_DECK, 88)
    for j, line in enumerate(deck_lines[:2]):
        draw_text(cv, 20, 150 + j * 15, line, 2, INK)
    draw_text(cv, 20, 183, LEAD_SOURCE, 2, NAVY)
    cv.hline(20, 204, 984, RULE)

    # Featured stories, two columns, rows sized by wrapped line count.
    draw_text(cv, 20, 210, "THE DAY'S BIG STORIES", 2, NAVY)
    y = 230
    col_w = 492
    for row in range(5):
        pair = FEATURED[row * 2:row * 2 + 2]
        blocks = []
        for headline, detail, source, tag, icon, color in pair:
            head_lines = wrap(headline, 39)
            det_lines = wrap(detail, 39)
            blocks.append((head_lines, det_lines, source, tag, icon, color))
        rows = max(len(b[0]) + len(b[1]) + 1 for b in blocks)
        for k, (head_lines, det_lines, source, tag, icon, color) in enumerate(blocks):
            x = 20 + k * (col_w + 20)
            cv.rect(x, y, 52, 52, color)
            ICONS[icon](cv, x, y, WHITE)
            tx = x + 60
            ty = y
            for line in head_lines:
                draw_text(cv, tx, ty, line, 2, INK)
                ty += 15
            for line in det_lines:
                draw_text(cv, tx, ty, line, 2, MUTED)
                ty += 15
            tag_color = RED if tag == "CLAIM" else GREEN
            draw_text(cv, tx, ty, source + " - ", 2, NAVY)
            draw_text(cv, tx + text_width(source + " - ", 2), ty, tag, 2,
                      tag_color)
        y += rows * 15

    # Index of 40 more stories, two columns.
    cv.hline(20, y + 1, 984, RULE)
    draw_text(cv, 20, y + 9, "ALSO TODAY - 40 MORE STORIES", 2, NAVY)
    iy = y + 26
    for i, item in enumerate(INDEX):
        col = i // 20
        row = i % 20
        draw_text(cv, 20 + col * 512, iy + row * 14, item, 2, INK)

    # Footer sourcing note.
    fy = iy + 20 * 14 + 6
    cv.hline(20, fy, 984, RULE)
    foot_lines = wrap(FOOTER, 88)
    for j, line in enumerate(foot_lines):
        draw_text(cv, 20, fy + 6 + j * 14, line, 2, MUTED)
    assert fy + 6 + len(foot_lines) * 14 <= H, "layout overflowed the page"
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.dirname(
        os.path.abspath(__file__))
    canvas = draw_front_page()
    write_png(canvas, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
