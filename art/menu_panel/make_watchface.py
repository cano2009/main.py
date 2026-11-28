#!/usr/bin/env python3
"""Small watch-face texture for the closed wrist device."""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from make_textures import (F, BG, PANEL, PANEL2, LINE, LINE_HOT, GREEN, GREEN_DK,
                           AMBER, MUTE, TEXT, text, panel, finish, dashed_rect)
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(__file__), "out")

def make_watchface():
    W, H = 520, 620
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, W-10, H-10), radius=70, fill=PANEL, outline=LINE_HOT, width=4)
    # header
    text(d, (W//2, 54), "CANOPY", F(34, True), fill=GREEN, anchor="mm", ls=5)
    text(d, (W//2, 92), "FIELD TERMINAL", F(16, True), fill=MUTE, anchor="mm", ls=4)
    # big clock
    text(d, (W//2, 190), "06:12", F(120, True), fill=TEXT, anchor="mm", ls=2)
    text(d, (W//2, 260), "SEASON 06:12:44", F(18, True), fill=AMBER, anchor="mm", ls=2)
    # level + xp mini bar
    d.rounded_rectangle((44, 310, W-44, 404), radius=16, fill=PANEL2, outline=LINE, width=2)
    text(d, (66, 330), "LVL 39", F(26, True), fill=GREEN, ls=1)
    text(d, (W-66, 334), "CLIMBER_041", F(18, True), fill=MUTE, anchor="ra", ls=1)
    bx0, bx1, by0, by1 = 66, W-66, 366, 388
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=11, fill=(14,20,16), outline=LINE, width=2)
    d.rounded_rectangle((bx0+3, by0+3, bx0+3+(bx1-bx0-6)*0.38, by1-3), radius=9, fill=GREEN)
    # notifications pips
    text(d, (66, 430), "SAP 3,510", F(22, True), fill=AMBER, ls=1)
    text(d, (W-66, 430), "2 FRIENDS ON", F(20, True), fill=GREEN, anchor="ra", ls=1)
    # menu prompt (pulses in the animation)
    d.rounded_rectangle((70, 500, W-70, 576), radius=20, fill=(20,40,30), outline=GREEN, width=3)
    text(d, (W//2, 538), "≡  OPEN MENU", F(30, True), fill=GREEN, anchor="mm", ls=2)
    return finish(img)

if __name__ == "__main__":
    make_watchface().save(os.path.join(OUT, "watch_face.png"))
    print("wrote", os.path.join(OUT, "watch_face.png"))
