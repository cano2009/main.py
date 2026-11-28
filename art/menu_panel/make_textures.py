#!/usr/bin/env python3
"""
Generate the UI screen textures for the Canopy VR menu panel.
Original "field terminal" identity: dark panels, dashed-outline sections,
bioluminescent green + amber mono readout. Inspired by (not copied from)
the reference's multi-panel pixel-terminal direction.

Outputs 3 emissive screen textures -> art/menu_panel/out/
  screen_left.png   (navigation)
  screen_center.png (home dashboard)
  screen_right.png  (system status rail)
"""
import os
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.path.dirname(__file__), "out")
os.makedirs(OUT, exist_ok=True)

# ---- palette (original Canopy identity) -------------------------------------
BG        = (10, 13, 11)      # near-black, faint green bias
PANEL     = (18, 24, 20)      # raised panel
PANEL2    = (23, 31, 26)      # inset well
LINE      = (54, 86, 68)      # dim green outline
LINE_HOT  = (72, 222, 138)    # live green outline
GREEN     = (108, 240, 154)   # primary bioluminescent green
GREEN_DK  = (58, 150, 100)
AMBER     = (255, 183, 71)    # values / currency
MUTE      = (122, 150, 134)   # muted greenish grey
TEXT      = (214, 236, 224)   # near-white readout
SEL_FILL  = (24, 46, 34)      # selected nav chip fill
SEL_EDGE  = (96, 236, 150)

FONTDIR = "/usr/share/fonts/truetype/jetbrains-mono"
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTDIR, name), size)

# cached faces
def F(size, bold=False):
    return font("JetBrainsMono-Bold.ttf" if bold else "JetBrainsMono-Regular.ttf", size)

# ---- drawing helpers --------------------------------------------------------
def dashed_rect(d, box, color, dash=14, gap=10, width=3, radius=0):
    """Dashed rectangle outline (sharp corners)."""
    x0, y0, x1, y1 = box
    def seg(x0, y0, x1, y1):
        length = ((x1-x0)**2 + (y1-y0)**2) ** 0.5
        if length == 0:
            return
        steps = int(length // (dash + gap)) + 1
        dx, dy = (x1-x0)/length, (y1-y0)/length
        pos = 0.0
        while pos < length:
            a = pos
            b = min(pos + dash, length)
            d.line([(x0+dx*a, y0+dy*a), (x0+dx*b, y0+dy*b)], fill=color, width=width)
            pos += dash + gap
    seg(x0, y0, x1, y0); seg(x1, y0, x1, y1)
    seg(x1, y1, x0, y1); seg(x0, y1, x0, y0)

def panel(d, box, fill=PANEL, edge=LINE, r=10, w=2):
    d.rounded_rectangle(box, radius=r, fill=fill, outline=edge, width=w)

def text(d, xy, s, f, fill=TEXT, ls=0, anchor="la"):
    if ls == 0:
        d.text(xy, s, font=f, fill=fill, anchor=anchor)
        return
    # letter-spaced path that still honours horizontal anchor (l/m/r)
    h, v = anchor[0], anchor[1]
    widths = [d.textlength(ch, font=f) for ch in s]
    total = sum(widths) + ls * max(len(s) - 1, 0)
    x, y = xy
    if h == "m":
        x -= total / 2
    elif h == "r":
        x -= total
    per = "l" + v
    for ch, w in zip(s, widths):
        d.text((x, y), ch, font=f, fill=fill, anchor=per)
        x += w + ls

def scanlines(img, step=3, alpha=16):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    for y in range(0, img.size[1], step):
        od.line([(0, y), (img.size[0], y)], fill=(0, 0, 0, alpha), width=1)
    return Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")

def vignette(img, strength=0.35):
    w, h = img.size
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-w*0.25, -h*0.25, w*1.25, h*1.25], fill=255)
    mask = mask.point(lambda v: int(v * (1 - strength) + 255 * strength))
    dark = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(img, dark, mask)

def finish(img):
    return vignette(scanlines(img))

# ---- LEFT : navigation ------------------------------------------------------
def make_left():
    W, H = 820, 1360
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    panel(d, (18, 18, W-18, H-18), fill=PANEL, edge=LINE_HOT, r=16, w=3)

    # header / wordmark
    text(d, (52, 54), "CANOPY", F(64, True), fill=GREEN, ls=6)
    text(d, (56, 126), "FIELD  TERMINAL", F(22, True), fill=MUTE, ls=8)
    d.line([(52, 170), (W-52, 170)], fill=LINE, width=2)

    items = [
        ("JOIN LOBBY",     "▸"),  # play
        ("CREATE LOBBY",   "◇"),  # open diamond
        ("SHOP",           "◈"),  # inset diamond
        ("GAME PASSES",    "■"),  # filled square
        ("EVENTS",         "◆"),  # filled diamond
        ("GIVEAWAYS",      "◉"),  # fisheye
        ("FRIENDS",        "○"),  # circle
        ("PLAYER PROFILE", "●"),  # filled circle
        ("SETTINGS",       "⌘"),  # control knot
        ("NEWS & UPDATES", "≡"),  # triple bar
    ]
    y = 196
    ch_h = 92
    for i, (label, glyph) in enumerate(items):
        box = (46, y, W-46, y+ch_h-14)
        sel = (i == 0)
        if sel:
            d.rounded_rectangle(box, radius=10, fill=SEL_FILL, outline=SEL_EDGE, width=3)
            # selection marker bar
            d.rounded_rectangle((box[0]+6, box[1]+10, box[0]+14, box[3]-10), radius=4, fill=GREEN)
        else:
            d.rounded_rectangle(box, radius=10, fill=PANEL2, outline=LINE, width=2)
        gcol = GREEN if sel else GREEN_DK
        lcol = TEXT if sel else (190, 212, 200)
        text(d, (box[0]+40, (box[1]+box[3])//2), glyph, F(34, True), fill=gcol, anchor="lm")
        text(d, (box[0]+96, (box[1]+box[3])//2), label, F(30, True), fill=lcol, anchor="lm", ls=1)
        # right chevron
        text(d, (box[2]-34, (box[1]+box[3])//2), "›", F(34, True),
             fill=(gcol if sel else LINE), anchor="mm")
        y += ch_h

    # player chip
    cy0 = H - 150
    d.rounded_rectangle((46, cy0, W-46, H-40), radius=12, fill=PANEL2, outline=LINE_HOT, width=2)
    d.rounded_rectangle((66, cy0+22, 66+66, cy0+22+66), radius=10, fill=(30, 60, 44), outline=GREEN, width=2)
    text(d, (66+33, cy0+22+33), "▲", F(34, True), fill=GREEN, anchor="mm")
    text(d, (158, cy0+30), "CLIMBER_041", F(30, True), fill=TEXT, ls=1)
    text(d, (158, cy0+70), "LVL 39", F(24, True), fill=AMBER, ls=2)
    text(d, (W-150, cy0+30), "ONLINE", F(22, True), fill=GREEN, ls=2)
    d.ellipse((W-170, cy0+36, W-156, cy0+50), fill=GREEN)
    return finish(img)

# ---- CENTER : home dashboard ------------------------------------------------
def make_center():
    W, H = 1280, 1360
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    panel(d, (18, 18, W-18, H-18), fill=PANEL, edge=LINE_HOT, r=16, w=3)

    # header
    text(d, (52, 48), "HOME", F(60, True), fill=TEXT, ls=4)
    text(d, (W-470, 58), "SEASON ENDS", F(24, True), fill=MUTE, ls=4)
    text(d, (W-470, 92), "06:12:44", F(40, True), fill=AMBER, ls=4)
    d.line([(52, 150), (W-52, 150)], fill=LINE, width=2)

    # level card + XP bar
    lx0, ly0, lx1, ly1 = 52, 176, W-52, 326
    d.rounded_rectangle((lx0, ly0, lx1, ly1), radius=12, fill=PANEL2, outline=LINE, width=2)
    text(d, (lx0+30, ly0+28), "LEVEL 39", F(44, True), fill=GREEN, ls=2)
    text(d, (lx1-30, ly0+34), "1476 / 3900 XP", F(28, True), fill=MUTE, anchor="ra")
    # bar
    bx0, bx1, by0, by1 = lx0+30, lx1-30, ly0+100, ly0+130
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=15, fill=(14, 20, 16), outline=LINE, width=2)
    frac = 1476/3900
    d.rounded_rectangle((bx0+3, by0+3, bx0+3+(bx1-bx0-6)*frac, by1-3), radius=12, fill=GREEN)

    # currencies
    def currency(x, label, val, col):
        w = 360
        d.rounded_rectangle((x, 352, x+w, 452), radius=12, fill=PANEL2, outline=LINE, width=2)
        d.rounded_rectangle((x+18, 372, x+78, 432), radius=10, fill=(30, 46, 36), outline=col, width=2)
        text(d, (x+48, 402), ("◈" if label=="SAP" else "◆"), F(34, True), fill=col, anchor="mm")
        text(d, (x+100, 372), label, F(24, True), fill=MUTE, ls=3)
        text(d, (x+100, 404), val, F(40, True), fill=col, ls=1)
    currency(52, "SAP", "3,510", AMBER)
    currency(452, "AMBER", "128", GREEN)
    # mini party widget
    d.rounded_rectangle((852, 352, W-52, 452), radius=12, fill=PANEL2, outline=LINE_HOT, width=2)
    text(d, (872, 372), "PARTY", F(24, True), fill=MUTE, ls=3)
    text(d, (872, 404), "11 / 16 IN RIDGE", F(32, True), fill=TEXT, ls=1)

    # daily climbs (original tasks, tied to our own mechanics)
    text(d, (52, 486), "DAILY CLIMBS", F(34, True), fill=GREEN, ls=3)
    text(d, (W-52, 492), "RESETS 16:57:13", F(24, True), fill=MUTE, anchor="ra", ls=2)
    tasks = [
        ("REACH THE CANOPY RIDGE",        "+150 XP", "+50 SAP", "0 / 1"),
        ("SWING 500M WITHOUT FALLING",    "+200 XP", "+50 SAP", "0 / 1"),
        ("FIST-BUMP A NEW CLIMBER",       "+125 XP", "+40 SAP", "0 / 3"),
    ]
    ty = 536
    for name, xp, sap, prog in tasks:
        box = (52, ty, W-52, ty+150)
        dashed_rect(d, box, LINE, dash=16, gap=12, width=2)
        text(d, (box[0]+28, ty+28), name, F(32, True), fill=TEXT, ls=1)
        text(d, (box[0]+28, ty+80), xp, F(26, True), fill=GREEN, ls=1)
        text(d, (box[0]+200, ty+80), sap, F(26, True), fill=AMBER, ls=1)
        # progress token box on right
        pb = (box[2]-200, ty+42, box[2]-30, ty+108)
        d.rounded_rectangle(pb, radius=10, fill=(14, 20, 16), outline=LINE_HOT, width=2)
        text(d, ((pb[0]+pb[2])//2, (pb[1]+pb[3])//2), prog, F(34, True), fill=GREEN, anchor="mm", ls=2)
        ty += 170

    # footer status
    d.line([(52, H-96), (W-52, H-96)], fill=LINE, width=2)
    text(d, (52, H-78), "● LINK OK", F(24, True), fill=GREEN, ls=2)
    text(d, (300, H-78), "REGION NA-WEST", F(24, True), fill=MUTE, ls=2)
    text(d, (W-52, H-78), "BUILD 0.1.0  •  CANOPY", F(24, True), fill=MUTE, anchor="ra", ls=1)
    return finish(img)

# ---- RIGHT : system status rail --------------------------------------------
def make_right():
    W, H = 460, 1360
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    panel(d, (16, 18, W-16, H-18), fill=PANEL, edge=LINE_HOT, r=16, w=3)

    text(d, (W//2, 60), "SYSTEM", F(34, True), fill=GREEN, anchor="mm", ls=6)
    d.line([(40, 104), (W-40, 104)], fill=LINE, width=2)

    def stat(y, label, val, col=TEXT):
        text(d, (44, y), label, F(22, True), fill=MUTE, ls=2)
        text(d, (W-44, y), val, F(30, True), fill=col, anchor="ra", ls=1)
    stat(140, "PING", "42 ms", GREEN)
    stat(196, "PLAYERS", "11/16", TEXT)
    stat(252, "REGION", "NA-W", TEXT)
    stat(308, "VOICE", "ON", GREEN)

    # signal bars
    d.rounded_rectangle((40, 360, W-40, 470), radius=12, fill=PANEL2, outline=LINE, width=2)
    text(d, (W//2, 388), "SIGNAL", F(20, True), fill=MUTE, anchor="mm", ls=3)
    bx = 70
    for i in range(6):
        h = 12 + i*8
        col = GREEN if i < 5 else LINE
        d.rounded_rectangle((bx, 452-h, bx+34, 452), radius=4, fill=col)
        bx += 50

    # labels that sit next to the physical 3D buttons (right edge)
    d.line([(40, 512), (W-40, 512)], fill=LINE, width=2)
    text(d, (W//2, 544), "QUICK KEYS", F(22, True), fill=MUTE, anchor="mm", ls=3)
    keys = [("PARTY", GREEN), ("MUTE", AMBER), ("RECENTER", GREEN)]
    ky = 596
    for name, col in keys:
        box = (40, ky, W-40, ky+120)
        d.rounded_rectangle(box, radius=12, fill=PANEL2, outline=col, width=2)
        d.rounded_rectangle((box[0]+16, box[1]+30, box[0]+72, box[1]+86), radius=10,
                            fill=(16, 24, 18), outline=col, width=2)
        text(d, (box[0]+44, box[1]+58), "◉", F(30, True), fill=col, anchor="mm")
        text(d, (box[0]+96, box[1]+60), name, F(30, True), fill=TEXT, anchor="lm", ls=1)
        ky += 140

    # footer tip
    text(d, (W//2, H-120), "MENU", F(22, True), fill=MUTE, anchor="mm", ls=4)
    text(d, (W//2, H-86), "≡ L-GRIP", F(26, True), fill=GREEN, anchor="mm", ls=2)
    return finish(img)

if __name__ == "__main__":
    make_left().save(os.path.join(OUT, "screen_left.png"))
    make_center().save(os.path.join(OUT, "screen_center.png"))
    make_right().save(os.path.join(OUT, "screen_right.png"))
    print("textures written to", OUT)
