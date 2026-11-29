#!/usr/bin/env python3
"""news-image-20261129-v1: The World Today - Sunday 29 November 2026.

Draws a newspaper-style front page summing up the world news of
Sunday 29 November 2026 and writes it to /output/entry.png.

51 stories in all: one lead story, 10 featured stories with a
summary and a printed source, and 40 more one-line stories in an
"ALSO TODAY" index, each with its source. Every story happened or
was first reported on 29 November 2026 (in some time zone); nothing
in here is older than the previous day. CLAIM marks a claim that
has not been independently confirmed; CONFIRMED marks established
fact as reported.

Pure standard library: the image is drawn pixel by pixel with an
embedded 5x7 bitmap font and encoded as PNG with zlib + struct.
No network, no randomness, no timestamps in the output - two runs
produce byte-identical files.
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('1' = ink).
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "*": ("00000", "10101", "01110", "11111", "01110", "10101", "00000"),
}
BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def char_width(scale):
    return 6 * scale


def text_width(text, scale):
    return len(text) * char_width(scale) - scale


# ------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.pix = bytearray(bg * (w * h))

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            row = color * (x1 - x0)
            self.pix[base:base + len(row)] = row

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def draw_char(self, ch, x, y, scale, color):
        glyph = FONT.get(ch, BLANK)
        for r in range(7):
            row = glyph[r]
            for c in range(5):
                if row[c] == "1":
                    self.rect(x + c * scale, y + r * scale, scale, scale, color)

    def text(self, s, x, y, scale, color):
        s = s.upper()
        cx = x
        for ch in s:
            self.draw_char(ch, cx, y, scale, color)
            cx += char_width(scale)
        return cx

    def text_centered(self, s, cx, y, scale, color):
        self.text(s, cx - text_width(s, scale) // 2, y, scale, color)

    def wrap(self, s, max_width, scale):
        """Greedy word wrap; returns list of lines that fit max_width."""
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = word if not cur else cur + " " + word
            if text_width(trial, scale) <= max_width:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)  # filter: none
        raw += canvas.pix[y * stride:(y + 1) * stride]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF)

    out = b"\x89PNG\r\n\x1a\n"
    out += chunk(b"IHDR", struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0))
    out += chunk(b"IDAT", comp)
    out += chunk(b"IEND", b"")
    return out

# ------------------------------------------------------------- colours
PAPER = bytes((248, 244, 232))
WHITE = bytes((255, 255, 255))
INK = bytes((26, 26, 26))
NAVY = bytes((20, 33, 61))
RED = bytes((185, 28, 28))
GREY = bytes((90, 90, 90))
GREEN = bytes((22, 101, 52))
AMBER = bytes((146, 64, 14))
LEADBG = bytes((255, 255, 255))
STEEL = bytes((180, 200, 230))

# ------------------------------------------------------------- stories
# Every story happened or was first reported on Sunday 29 Nov 2026
# (in some time zone). Tag: CONFIRMED = reported as established
# fact; CLAIM = a party's claim, reported as such, not confirmed.
LEAD = {
    "kicker": "SPAIN - MADRID",
    "headline": "SPAIN VOTES IN SNAP ELECTION TODAY",
    "summary": (
        "Spain votes in a snap election: 38.7m eligible, 350 "
        "seats at stake. Polls point to a right-wing win and a first "
        "far-right government since Franco."
    ),
    "source": "REUTERS",
    "tag": "CONFIRMED",
}

# (kicker, headline, summary, source, tag) - 10 featured stories
FEATURED = [
    ("TAIWAN - TAIPEI", "KMT WINS TAIWAN VOTE; NUCLEAR VOTE PASSES",
     "KMT takes 11 of 22 local posts; DPP takes 10. Nuclear "
     "referendum passes 7.43m to 4.56m.",
     "THE ECONOMIST", "CONFIRMED"),
    ("MYANMAR - MOE BYE", "MYANMAR STRIKES KILL 21 AT WEDDING",
     "Airstrike hits a wedding in Moe Bye on Saturday; 10 more die "
     "in Mrauk-U. Tolls from rescuers.",
     "BBC", "CLAIM"),
    ("ISRAEL - JERUSALEM", "NETANYAHU OFFERS UNITY DEAL TO RIVAL",
     "Netanyahu offers to let Eisenkot serve first as PM in a unity "
     "government. Talks due today.",
     "BBC", "CONFIRMED"),
    ("AFGHANISTAN - KUNAR", "BLAST AT SCHOOL DEPOT KILLS 10 CHILDREN",
     "Explosion at a mining-explosives depot beside a school in "
     "Kunar kills 10 and wounds 110.",
     "BBC", "CONFIRMED"),
    ("HORMUZ - KHASAB", "IRGC SAYS TWO MORE TANKERS HIT MINES",
     "IRGC says two tankers exploded and burned near Khasab after "
     "hitting mines. No independent proof.",
     "IRNA", "CLAIM"),
    ("DAVIS CUP - BOLOGNA", "SPAIN INTO DAVIS CUP FINAL TODAY",
     "Alcaraz and Jodar beat Britain 2-0 in Bologna. Spain faces "
     "holders Italy in the final today.",
     "REUTERS", "CONFIRMED"),
    ("CHESS - GENEVA", "GUKESH, SINDAROV DRAW; MATCH LEVEL 2-2",
     "Game 4 of the World Championship ends in a 34-move draw in "
     "Geneva. Game 5 is today.",
     "CHESS.COM", "CONFIRMED"),
    ("CALIFORNIA - LOS ANGELES", "MAGNITUDE 5 QUAKE SHAKES LOS ANGELES",
     "A magnitude 5 earthquake hits the Los Angeles area, shaking "
     "homes and setting off aftershocks.",
     "USGS", "CONFIRMED"),
    ("UK - LONDON", "CYBER ATTACK HITS UK BENEFITS SYSTEMS",
     "The DWP confirms a cyber attack forced pension and benefits "
     "systems offline.",
     "BBC", "CONFIRMED"),
    ("GAZA - GAZA CITY", "FUNERALS FOR TWO MSF STAFF KILLED IN GAZA",
     "Funerals held in Gaza City for two MSF watchmen killed outside "
     "a clinic on Friday. MSF toll now 17.",
     "AL JAZEERA", "CONFIRMED"),
]

# 40 more stories, one line each: "HEADLINE - SOURCE".
# "(CLAIM)" marks an unconfirmed claim.
INDEX = [
    "BLACK FRIDAY ONLINE SPEND HITS $13.1BN, UP 11% - REUTERS",
    "TRUMP-LINKED WORLD LIBERTY TOKEN FALLS 50% OVERNIGHT - REUTERS",
    "MAN UTD THRASHED 4-0 BY BRENTFORD ON POCHETTINO DEBUT - REUTERS",
    "FRENCH MARCHES DRAW 44,500 AS TURNOUT FALLS SHARPLY - REUTERS",
    "EU DELAYS PLUG-IN HYBRID EMISSIONS UPDATE TO 2030 - REUTERS",
    "OPENAI COUNTER-SUES APPLE OVER TRADE SECRETS - BBC",
    "COURT REJECTS ARGENTINA BID TO STOP FALKLANDS DRILLING - REUTERS",
    "WHO FLAGS MEASLES GAPS AS SE ASIA HOLDS 47% OF CASES - ANI",
    "EPA: NO LEAD IN WATER AFTER IOWA BLAST - REUTERS",
    "TURKEY FLAGS BRAHMOS SALE TO CYPRUS AT UNSC - TIMES OF INDIA",
    "UN RAPPORTEUR ALBANESE REACHES MEXICO AFTER COSTA RICA BAR - DW",
    "REPORT: IRAN USED STARLINK TO HIT US FORCES (CLAIM) - THE HINDU",
    "FREED FROM SYRIAN PRISON, STILL TRAPPED BY ITS TERROR - NYT",
    "RANGERS GO TOP AS NADERI PENALTY RETAKE DOWNS FALKIRK - BBC",
    "ALL BLACKS BEAT ENGLAND IN NATIONS CHAMPIONSHIP - BBC",
    "ACTOR PJ GALLAGHER DIES AGED 51 - BBC",
    "HARRY MAKES SECRET VISIT TO KING, SUNDAY PAPERS SAY - BBC",
    "DUTERTE TRIAL REOPENS DRUG-WAR MEMORIES - BBC",
    "50 LABOUR MPS BACK NEW ASSISTED DYING LAW - BBC",
    "AAP: DELIMITATION BILL BID TO KEEP BJP IN POWER 25 YEARS - THE HINDU",
    "TWO AMERICAN AIRLINES PLANES CLIP WINGS AT REAGAN - BBC",
    "SATELLITES SHOW HOW FAST AFRICAN CITIES ARE SINKING - BBC",
    "TURKEY 'DESTROYED' OPPOSITION TV CHANNEL, OWNER SAYS - BBC",
    "WWE WARGAMES RESULTS: SURVIVOR SERIES 2026 - WWE",
    "WRESTLER BRONSON REED DIES AGED 38 - WWE",
    "SELBY AND WILLIAMS WIN ON UK CHAMPIONSHIP DAY ONE - BBC",
    "HUMPHRIES KNOCKED OUT OF PLAYERS CHAMPIONSHIP - BBC",
    "LEEDS CLIMB TO SIXTH; IPSWICH AND VILLA DRAW - BBC",
    "EIGHT KILLED IN PERU MILITARY HELICOPTER CRASH - TIMES OF INDIA",
    "EIGHT MIGRANTS DEAD AFTER BOAT RESCUED OFF CANARIES - TIMES OF INDIA",
    "ITALY: KUWAIT DRONE WAS MADE IN IRAN - AL JAZEERA",
    "IRAQ COURT: STATE CAN TAKE OVER KURDISH OIL FIELDS - AL JAZEERA",
    "IRAQ ORDERS TAKEOVER OF KURDISH OILFIELDS - AL JAZEERA",
    "IRAN RATIONS POWER AS SANCTIONS AND BLOCKADE BITE - AL JAZEERA",
    "AI MATHS RUMOURS COULD BREAK BANK ENCRYPTION (CLAIM) - THE GUARDIAN",
    "MACY'S 100TH PARADE STEPS OFF AFTER STORM DELAY - BBC",
    "MINISTERS WEIGH NEW FUNDING FOR TERROR VICTIMS - BBC",
    "SAUDI CIVIL DEFENCE ISSUES SECOND ALERT FOR JIZAN - AL JAZEERA",
    "UK GUIDANCE: JURIES MUST HEAR RAPE MYTH DIRECTIONS - BBC",
    "CHINA PUFFER JACKET PUSH MEETS CONSUMER RESISTANCE - REUTERS",
]

TIMELINE_HOURS = ["00:00", "04:00", "08:00", "12:00", "16:00", "20:00", "24:00"]
TIMELINE_ZONES = ["ASIA WAKES", "EUROPE MIDDAY", "AMERICAS EVENING"]


def tag_box(cv, x, y, tag):
    color = GREEN if tag == "CONFIRMED" else AMBER
    w = text_width(tag, 1) + 10
    cv.rect(x, y, w, 13, color)
    cv.text(tag, x + 5, y + 3, 1, WHITE)
    return w


def draw_featured(cv, x, y, w, story):
    kicker, headline, summary, source, tag = story
    cv.text(kicker, x, y, 1, RED)
    tag_box(cv, x + w - (text_width(tag, 1) + 10), y - 1, tag)
    y += 12
    for ln in cv.wrap(headline, w, 2)[:2]:
        cv.text(ln, x, y, 2, INK)
        y += 7 * 2 + 3
    for ln in cv.wrap(summary, w, 1)[:2]:
        cv.text(ln, x, y, 1, INK)
        y += 7 + 2
    cv.text("SOURCE: " + source, x, y, 1, GREY)
    return y + 11


def main():
    cv = Canvas(W, H, PAPER)
    mx = 28  # page margin
    cw = W - 2 * mx  # content width

    # ---- masthead
    y = 16
    cv.text_centered("THE WORLD TODAY", W // 2, y, 6, NAVY)
    y += 7 * 6 + 8
    cv.hline(mx, y, cw, RED, 4)
    y += 10
    cv.text_centered("SUNDAY 29 NOVEMBER 2026", W // 2, y, 3, RED)
    y += 7 * 3 + 6
    cv.text_centered("THE DAY'S WORLD NEWS - IN ONE PAGE", W // 2, y, 2, GREY)
    y += 7 * 2 + 10

    # ---- UTC timeline strip
    strip_y = y
    cv.rect(mx, strip_y, cw, 44, NAVY)
    cv.text("UTC", mx + 8, strip_y + 6, 2, WHITE)
    for i, hr in enumerate(TIMELINE_HOURS):
        hx = mx + 70 + i * (cw - 90) // 6
        cv.vline(hx, strip_y + 6, 32, WHITE, 1)
        cv.text(hr, hx - text_width(hr, 1) // 2, strip_y + 24, 1, WHITE)
    zone_w = (cw - 70) // 3
    for i, zn in enumerate(TIMELINE_ZONES):
        cv.text(zn, mx + 70 + i * zone_w + 8, strip_y + 6, 1, STEEL)
    y = strip_y + 44 + 8

    # ---- lead story
    lead_y = y
    cv.rect(mx, lead_y, cw, 124, LEADBG)
    cv.rect(mx, lead_y, cw, 124, INK)  # border: overwritten below
    cv.rect(mx + 1, lead_y + 1, cw - 2, 122, LEADBG)
    lx = mx + 14
    ly = lead_y + 10
    cv.text(LEAD["kicker"], lx, ly, 2, RED)
    tag_box(cv, lx + cw - 28 - (text_width(LEAD["tag"], 1) + 10), ly - 2,
            LEAD["tag"])
    ly += 7 * 2 + 4
    for ln in cv.wrap(LEAD["headline"], cw - 28, 3)[:2]:
        cv.text(ln, lx, ly, 3, NAVY)
        ly += 7 * 3 + 3
    ly += 2
    for ln in cv.wrap(LEAD["summary"], cw - 28, 2)[:3]:
        cv.text(ln, lx, ly, 2, INK)
        ly += 7 * 2 + 2
    cv.text("SOURCE: " + LEAD["source"], lx, ly + 2, 2, GREY)
    y = lead_y + 124 + 8

    # ---- featured grid: 2 columns, 5 rows
    col_w = (cw - 16) // 2
    row_h = 76
    for col_i, col in enumerate((FEATURED[:5], FEATURED[5:])):
        col_x = mx + col_i * (col_w + 16)
        slot_y = y
        for st in col:
            draw_featured(cv, col_x, slot_y, col_w, st)
            slot_y += row_h
    y = y + 5 * row_h + 8

    # ---- "also today" index: 2 columns, 20 rows
    cv.text("ALSO TODAY - 40 MORE STORIES", mx, y, 2, NAVY)
    cv.text("(CLAIM) = UNCONFIRMED CLAIM", mx + cw -
            text_width("(CLAIM) = UNCONFIRMED CLAIM", 1), y + 3, 1, GREY)
    y += 7 * 2 + 4
    cv.hline(mx, y, cw, NAVY, 2)
    y += 8
    idx_y = y
    for col_i in range(2):
        col_x = mx + col_i * (col_w + 16)
        for row_i in range(20):
            line = INDEX[col_i * 20 + row_i]
            # Headline in ink, source in grey so the source reads apart.
            head, _, src = line.rpartition(" - ")
            hx = cv.text(head, col_x, idx_y + row_i * 13, 1, INK)
            cv.text(" - " + src, hx, idx_y + row_i * 13, 1, GREY)
    y = idx_y + 20 * 13 + 8

    # ---- footer
    cv.hline(mx, y, cw, NAVY, 2)
    cv.text("ALL STORIES HAPPENED OR WERE FIRST REPORTED ON SUNDAY "
            "29 NOVEMBER 2026 - SOURCES AS SHOWN", mx, y + 7, 1, GREY)
    cv.text("MAKE.FUN NEWS-IMAGE-20261129", mx + cw -
            text_width("MAKE.FUN NEWS-IMAGE-20261129", 1), y + 7, 1, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes(cv))
    print("wrote", path)


if __name__ == "__main__":
    main()
