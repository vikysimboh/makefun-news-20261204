#!/usr/bin/env python3
"""Draw the Friday 4 December 2026 world-news front page as a 1024x1024 PNG.

Everything here is written for this day only: the forty headlines below are
fresh summaries of events reported on 4 December 2026. Deterministic output:
fixed fonts, fixed geometry, no clock, no random numbers.
"""
import hashlib
import os
from PIL import Image, ImageDraw, ImageFont

CANVAS_W, CANVAS_H = 1024, 1024
PAPER = (250, 246, 235)
INK = (20, 20, 20)
GREY = (95, 89, 74)
RED = (170, 30, 45)
NAVY = (28, 52, 88)
LINE = (130, 122, 105)
PALE = (228, 221, 202)

SERIF_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SANS_PLAIN = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def load(path, size):
    return ImageFont.truetype(path, size)


def shrink_one(draw, text, path, start_size, max_w, floor=9):
    """Largest size <= start_size at which text fits max_w on one line."""
    size = start_size
    while size > floor:
        f = load(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f, text
        size -= 1
    f = load(path, floor)
    clipped = text
    while draw.textlength(clipped + "...", font=f) > max_w and len(clipped) > 8:
        clipped = clipped[:-1]
    return f, clipped + "..."


def wrap_lines(draw, text, fnt, max_w, limit=2):
    """Greedy word wrap, at most `limit` lines, ellipsis on the last."""
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
            if len(lines) == limit:
                break
    if current and len(lines) < limit:
        lines.append(current)
    joined = " ".join(lines)
    if len(joined) < len(text) and lines:
        last = lines[-1]
        while draw.textlength(last + "...", font=fnt) > max_w and len(last) > 4:
            last = last[:-1]
        lines[-1] = last + "..."
    return lines


def globe_mark(draw, cx, cy, r):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=NAVY, width=2)
    draw.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
                 outline=NAVY, width=1)
    draw.line([cx - r, cy, cx + r, cy], fill=NAVY, width=1)
    draw.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 0, 360,
             fill=NAVY, width=1)


# The three stories leading the day: (rank, headline, deck).
LEAD = [
    ("1", "Senate grills Nvidia chief over smuggled chips",
     "Huang admits chips reached China as senators from both parties press him on export controls."),
    ("2", "Houthi strike kills Syrian navy chief in Saudi Arabia",
     "Missile hits a Saudi base; four Syrian officers dead as Gulf shipping attacks mount."),
    ("3", "Exiled leader returns as Venezuela turns a page",
     "Edmundo González lands in Caracas after two years away, greeted by crowds and Machado."),
]

# The rest of the day: (region, headline, deck). 37 here + 3 leads = 40.
DAY = [
    ("EUROPE", "Kremlin airs 'fake' call of Macron and Burnham",
     "Moscow reads out a bogus transcript; London and Paris denounce it as fabricated."),
    ("EUROPE", "Fire at Russia's Sarov nuclear site kills five",
     "Blaze erupts at the top-secret weapons centre; officials say radiation is normal."),
    ("EUROPE", "Rubio: Moscow is not serious about peace",
     "US secretary of state tells NATO allies Russia is stalling on Ukraine talks."),
    ("EUROPE", "Berlin summons envoy, pledges more missiles",
     "Germany sends IRIS-T air defences after a drone strike damages its Kyiv embassy."),
    ("EUROPE", "EU trims asylum relocation pool to 30,000",
     "States agree a smaller solidarity pool for 2027, below the Commission's plan."),
    ("EUROPE", "Serbia's ruling party boycotts presidential vote",
     "Vučić's party pulls out, clearing the way for the Student List candidate."),
    ("MIDDLE EAST", "500-strong force set for Gaza within two months",
     "International stabilisation troops to deploy under the new peace framework."),
    ("MIDDLE EAST", "Storms flood Gaza tents as aid stalls",
     "Winter rain swamps shelters while the UN says Israeli curbs hamper relief."),
    ("MIDDLE EAST", "Saudi Arabia signs defence pact with Qatar",
     "Riyadh and Doha agree closer military coordination."),
    ("MIDDLE EAST", "Pakistan to send troops to defend Saudi Arabia",
     "Islamabad commits forces under the MECCA defence pact."),
    ("MIDDLE EAST", "UAE quits Sudan mediation Quad",
     "Abu Dhabi walks out of the US-led group; Khartoum welcomes the move."),
    ("MIDDLE EAST", "Gulf shipping attacks surge near Hormuz",
     "Tankers face gunfire off Oman as 150 incidents are mapped in the strait."),
    ("NORTH AMERICA", "Trump signs permitting overhaul, touts Keystone XL",
     "Bipartisan bill clears the way for energy projects stalled for years."),
    ("NORTH AMERICA", "US sheds 6,000 jobs in November",
     "Payrolls shrink against forecasts; jobless rate edges down to about 4%."),
    ("NORTH AMERICA", "Jobless claims hit lowest since 1969",
     "Weekly claims fall to 181,000 as the Fed weighs a December rate rise."),
    ("NORTH AMERICA", "Trump issues 63 pardons and commutations",
     "White House confirms a new batch of clemency on Thursday."),
    ("NORTH AMERICA", "Green files impeachment articles over Iran war",
     "Texas Democrat moves against Trump as the Iran campaign drags on."),
    ("NORTH AMERICA", "Kushner sues over 'Princes and Thieves' claims",
     "Defamation suit targets the author and publisher, not Vanity Fair."),
    ("NORTH AMERICA", "OpenAI sales stall; AI stocks slide",
     "Revenue misses target as chip and cloud shares fall; Nvidia off 4%."),
    ("ASIA-PACIFIC", "Papua riots kill at least 62, police say",
     "Days of unrest leave dozens dead; hundreds flee burning homes in Sorong."),
    ("ASIA-PACIFIC", "New Asia Forum closes with $194bn pipeline",
     "Bali gathering draws 2,500 delegates and 30 deals in two days."),
    ("ASIA-PACIFIC", "Prabowo unveils $50bn smart-city plan",
     "Five new cities promised for Java, the first breaking ground in March."),
    ("ASIA-PACIFIC", "Seoul court cuts Yoon's sentence to 23 years",
     "Appeals judges trim the ex-president's term in the drone case."),
    ("ASIA-PACIFIC", "South Korea seeks UNESCO nod for taekwondo",
     "Seoul applies to list the martial art after the North's inscription."),
    ("ASIA-PACIFIC", "Japan court recognises overseas same-sex marriage",
     "Landmark ruling is the first of its kind, lawyers say."),
    ("ASIA-PACIFIC", "India's central bank delivers jumbo rate hike",
     "Policymakers move hard against inflation as the rupee strains."),
    ("ASIA-PACIFIC", "TVS Motor to invest $50m in Indonesia plant",
     "Indian two-wheeler maker doubles capacity to half a million units."),
    ("AFRICA", "Ethiopia adopts constitutional reforms",
     "Parliament backs changes as the government reshapes the state."),
    ("AFRICA", "DR Congo welcomes US sanctions on Rwanda",
     "Kinshasa says Kigali arms M23 rebels; sanctions land on Kigali."),
    ("AFRICA", "Young Africans less keen to emigrate, study finds",
     "More plan to return home as the continent's youth rethink migration."),
    ("LATIN AMERICA", "Troops retake power plant in gang-held Haiti",
     "Salvadoran and Haitian forces secure a key site near Port-au-Prince."),
    ("LATIN AMERICA", "Venezuela grants BP offshore gas licence",
     "Energy major wins exploration rights as Caracas courts investors."),
    ("LATIN AMERICA", "Two intact Maya royal tombs found in Guatemala",
     "Archaeologists uncover the burial chambers with human remains."),
    ("THE WORLD", "Bitcoin slides toward $50,000 in sharp sell-off",
     "Crypto plunges on AI encryption fears; market cap drops below $2tn."),
    ("THE WORLD", "Oil falls as Brent drops to $92.94",
     "Brent and WTI slide on rising stocks and record US output."),
    ("THE WORLD", "Gaia maps 2.8bn stars, finds 26 black holes",
     "ESA releases its most detailed Milky Way catalogue yet."),
    ("THE WORLD", "Woods shoots 77 in return after 867 days",
     "Tiger finishes last at the Hero World Challenge; Fitzpatrick leads."),
]

REGION_ORDER = ["EUROPE", "MIDDLE EAST", "NORTH AMERICA", "ASIA-PACIFIC",
                "AFRICA", "LATIN AMERICA", "THE WORLD"]


def render():
    img = Image.new("RGB", (CANVAS_W, CANVAS_H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 26
    right = CANVAS_W - mx

    # ---- Masthead ----
    d.line([mx, 14, right, 14], fill=INK, width=3)
    d.line([mx, 18, right, 18], fill=INK, width=1)
    globe_mark(d, right - 26, 52, 22)
    d.text((mx + 4, 24), "THE WORLD TODAY",
           font=load(SERIF_BOLD, 46), fill=INK)
    d.text((mx + 6, 82),
           "FRIDAY, 4 DECEMBER 2026  •  ONE DAY, FORTY STORIES, SEVEN REGIONS",
           font=load(SANS_BOLD, 13), fill=RED)
    d.line([mx, 104, right, 104], fill=INK, width=2)
    d.text((mx + 6, 110),
           "Politics  •  Conflict  •  Tech  •  Markets  •  Sport  •  Science  •  Culture  •  Law  •  Diplomacy  •  Energy  •  Migration  •  Humanitarian",
           font=load(SERIF_PLAIN, 12), fill=GREY)

    # ---- Lead stories ----
    y = 138
    d.text((mx, y), "TOP OF THE DAY", font=load(SANS_BOLD, 11), fill=INK)
    d.line([mx + 108, y + 7, right, y + 7], fill=LINE, width=1)
    y += 20
    box_h = 118
    d.rectangle([mx, y, right, y + box_h], outline=LINE, width=1)
    lead_w = (CANVAS_W - 2 * mx - 2 * 14) // 3
    for i, (rank, head, deck) in enumerate(LEAD):
        x0 = mx + i * (lead_w + 14)
        if i:
            d.line([x0 - 7, y + 8, x0 - 7, y + box_h - 8], fill=PALE, width=1)
        d.text((x0 + 8, y + 6), rank, font=load(SERIF_BOLD, 26), fill=RED)
        hf = load(SANS_BOLD, 15)
        ty = y + 38
        for ln in wrap_lines(d, head, hf, lead_w - 16, limit=2):
            d.text((x0 + 8, ty), ln, font=hf, fill=INK)
            ty += 18
        df = load(SANS_PLAIN, 11)
        ty += 2
        for ln in wrap_lines(d, deck, df, lead_w - 16, limit=3):
            d.text((x0 + 8, ty), ln, font=df, fill=GREY)
            ty += 14
    y += box_h + 12

    # ---- Body, grouped by region, two columns per section ----
    col_w = (CANVAS_W - 2 * mx - 16) // 2
    row_h = 26
    for region in REGION_ORDER:
        items = [(h, k) for (r, h, k) in DAY if r == region]
        if not items:
            continue
        d.rectangle([mx, y + 2, mx + 8, y + 16], fill=NAVY)
        d.text((mx + 14, y), region, font=load(SANS_BOLD, 11), fill=NAVY)
        d.text((right - 30, y), str(len(items)),
               font=load(SANS_BOLD, 11), fill=GREY)
        d.line([mx, y + 19, right, y + 19], fill=LINE, width=1)
        y += 22
        for i in range(0, len(items), 2):
            for j, (head, deck) in enumerate(items[i:i + 2]):
                x0 = mx + j * (col_w + 16)
                hf, ht = shrink_one(d, head, SANS_BOLD, 12, col_w)
                d.text((x0, y), ht, font=hf, fill=INK)
                dt = deck
                df = load(SANS_PLAIN, 10)
                while d.textlength(dt, font=df) > col_w and len(dt) > 10:
                    dt = dt[:-1]
                if dt != deck:
                    dt = dt.rstrip(" ,;:.") + "..."
                d.text((x0, y + 14), dt, font=df, fill=GREY)
            y += row_h

    # ---- Footer ----
    d.line([mx, 1002, right, 1002], fill=INK, width=1)
    d.text((mx, 1007),
           "All events reported on Friday 4 December 2026  •  Sources: Reuters, AP, AFP, Investopedia, Just Security and others",
           font=load(SANS_PLAIN, 9), fill=GREY)
    return img


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    render().save(path, format="PNG", optimize=True)
    digest = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("wrote %s sha256=%s" % (path, digest))


if __name__ == "__main__":
    main()
