"""Sirah Shorts Special: The Queen Who Asked for a House in Paradise (Qur'an 28:7-9, 66:11; Sahih al-Bukhari 3411).
No person is drawn. The wife of Pharaoh is shown only as a lit window and a small lamp; Prophet Musa (AS), as a baby,
only as the glowing light in the basket; Pharaoh only as the dark palace. Her dua is shown as a house of light.
  python3 paint_special-asiya-house.py --probe 2,7,...      python3 paint_special-asiya-house.py --out out/paint.mp4
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import (palm, P, lin, radial, text, motes, stars, star_orn, cam, clamp, ease, light, basket, reeds, water,
                   column, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS)

TIM = json.loads((ROOT / "audio/timing.json").read_text())
SEG = TIM["segments"]; DUR = TIM["total_duration"]
L = {s["id"]: s["start"] for s in SEG}; E = {s["id"]: s["end"] for s in SEG}


def wt(i, word):
    s = next(x for x in SEG if x["id"] == i)
    ws = s["vo"].split(); tot = sum(len(w) for w in ws); acc = 0
    for w in ws:
        if w.lower().strip(".,:!?'\"").startswith(word.lower()):
            return s["start"] + (s["end"] - s["start"]) * acc / tot
        acc += len(w)
    return s["start"]


def sh(rgb, k):
    return tuple(int(max(0, min(255, v * k))) for v in rgb)


# ------------------------------------------------------------- pieces
def palace(c, t, base=1250, sil=(16, 12, 26), lit=1.0, win_glow=0.0, win=(690, 900)):
    """Pharaoh's palace as a dark silhouette: two pylons, a gate, obelisks, small fire-lit windows."""
    pyl = skia.Path()
    pyl.moveTo(140, base); pyl.lineTo(200, base - 610); pyl.lineTo(440, base - 610); pyl.lineTo(470, base)
    pyl.moveTo(610, base); pyl.lineTo(640, base - 610); pyl.lineTo(880, base - 610); pyl.lineTo(940, base)
    c.drawPath(pyl, P(sil))
    c.drawRect(skia.Rect.MakeLTRB(470, base - 430, 610, base), P(sil))
    for ox in (60, 1010):
        ob = skia.Path(); ob.moveTo(ox - 26, base); ob.lineTo(ox - 16, base - 690); ob.lineTo(ox, base - 730); ob.lineTo(ox + 16, base - 690); ob.lineTo(ox + 26, base); ob.close()
        c.drawPath(ob, P(sil))
    for k in range(4):
        fl = 0.7 + 0.3 * math.sin(t * 5 + k * 2)
        for wx in (250 + k * 45, 690 + k * 45):
            wy = base - 350 + (k % 2) * 140
            if (wx, wy) == (win[0], base - 350):
                continue
            c.drawRect(skia.Rect.MakeXYWH(wx, wy, 18, 30), P((255, 170, 80), 0.8 * fl * lit))
            radial(c, wx + 9, wy + 15, 50, (255, 150, 70), 0.3 * fl * lit)
    if win_glow > 0:          # her window: a warm, steady light
        wx, wy = win[0], base - 350
        radial(c, wx + 9, wy + 15, 160 * (0.6 + win_glow), (255, 226, 160), 0.6 * win_glow)
        c.drawRect(skia.Rect.MakeXYWH(wx - 4, wy - 6, 26, 42), P((255, 240, 200), min(1, 0.4 + win_glow)))


def house_light(c, x, y, s, t, a=1.0):
    """A simple house shape made of light (the house in Paradise she asked for)."""
    if a <= 0:
        return
    pulse = 1 + 0.04 * math.sin(t * 2.3)
    radial(c, x, y - 60 * s, 520 * s * pulse, (255, 226, 160), 0.55 * a)
    radial(c, x, y - 60 * s, 240 * s, (255, 246, 214), 0.6 * a)
    body = skia.Path()
    body.moveTo(x - 150 * s, y + 90 * s); body.lineTo(x - 150 * s, y - 70 * s); body.lineTo(x, y - 200 * s)
    body.lineTo(x + 150 * s, y - 70 * s); body.lineTo(x + 150 * s, y + 90 * s); body.close()
    c.drawPath(body, P((255, 236, 190), 0.30 * a))
    c.drawPath(body, P((255, 246, 220), 0.95 * a, stroke=7 * s))
    door = skia.Path(); door.moveTo(x - 40 * s, y + 90 * s); door.lineTo(x - 40 * s, y - 5 * s)
    door.quadTo(x, y - 55 * s, x + 40 * s, y - 5 * s); door.lineTo(x + 40 * s, y + 90 * s)
    c.drawPath(door, P((255, 250, 235), 0.85 * a))
    for k in range(10):
        ang = t * 0.5 + k * 0.63
        rr = 230 * s * (1 + 0.1 * math.sin(t * 1.4 + k))
        px, py = x + math.cos(ang) * rr, y - 50 * s + math.sin(ang) * rr * 0.6
        tw = 0.5 + 0.5 * math.sin(t * 3.4 + k * 1.3)
        c.drawCircle(px, py, 3 + 3 * tw, P((255, 244, 210), a * 0.8 * tw, blend=skia.BlendMode.kScreen))


def oil_lamp(c, x, y, s, t, a=1.0):
    """A small clay oil lamp with a flame."""
    if a <= 0:
        return
    radial(c, x, y - 70 * s, 300 * s, (255, 190, 110), 0.5 * a)
    b = skia.Path(); b.moveTo(x - 110 * s, y - 20 * s); b.quadTo(x - 100 * s, y + 40 * s, x, y + 40 * s)
    b.quadTo(x + 90 * s, y + 40 * s, x + 150 * s, y - 30 * s); b.lineTo(x + 60 * s, y - 40 * s)
    b.quadTo(x - 40 * s, y - 60 * s, x - 110 * s, y - 20 * s); b.close()
    c.drawPath(b, P((168, 100, 58), a))
    c.drawOval(skia.Rect.MakeLTRB(x - 50 * s, y - 52 * s, x + 30 * s, y - 30 * s), P((70, 36, 20), a))
    fl = 1 + 0.12 * math.sin(t * 11) + 0.06 * math.sin(t * 17)
    f = skia.Path(); fx, fy = x + 140 * s, y - 34 * s
    f.moveTo(fx - 18 * s, fy); f.quadTo(fx - 20 * s, fy - 50 * s * fl, fx + 4 * s * math.sin(t * 6), fy - 95 * s * fl)
    f.quadTo(fx + 22 * s, fy - 50 * s * fl, fx + 18 * s, fy); f.close()
    c.drawPath(f, P((255, 160, 70), 0.95 * a))
    g = skia.Path(); g.moveTo(fx - 8 * s, fy); g.quadTo(fx - 8 * s, fy - 30 * s, fx, fy - 55 * s * fl); g.quadTo(fx + 8 * s, fy - 30 * s, fx + 8 * s, fy); g.close()
    c.drawPath(g, P((255, 240, 190), a))


def window_room(c, t, u, night=1.0, lamp=1.0, sky_house=0.0):
    """Inside the palace: an arched window open to the night sky, a lamp on the sill."""
    lin(c, (0, 0, W, H), [(0, sh((52, 30, 26), 0.8)), (0.6, sh((92, 56, 40), 0.85)), (1, sh((40, 24, 18), 0.8))])
    K.TEX.draw(c)
    wl, wt_, wr, wb = 250, 330, 830, 1290
    arch = skia.Path(); arch.moveTo(wl, wb); arch.lineTo(wl, wt_ + 290); arch.quadTo(wl, wt_, 540, wt_)
    arch.quadTo(wr, wt_, wr, wt_ + 290); arch.lineTo(wr, wb); arch.close()
    c.save(); c.clipPath(arch, doAntiAlias=True)
    lin(c, (wl, wt_, wr, wb), [(0, (10, 12, 40)), (0.7, (34, 30, 74)), (1, (80, 50, 80))])
    stars(c, t, 0.9 * night, ymax=1300)
    c.drawCircle(700, 520, 46, P((250, 244, 220), 0.9 * night))
    house_light(c, 540, 700, 0.75, t, sky_house)
    c.restore()
    c.drawPath(arch, P((60, 34, 22), 1, stroke=34))
    c.drawPath(arch, P((200, 150, 96), 0.5, stroke=6))
    c.drawRect(skia.Rect.MakeLTRB(200, 1290, 880, 1350), P((150, 106, 70)))
    c.drawRect(skia.Rect.MakeLTRB(200, 1290, 880, 1302), P((210, 164, 110)))
    lin(c, (0, 1350, W, H), [(0, (70, 44, 30)), (1, (30, 18, 12))])
    oil_lamp(c, 440, 1270, 1.0, t, lamp)


B = [0.0, L[2] - 0.15, L[3] - 0.15, L[4] - 0.15, L[6] - 0.15, L[7] - 0.15, L[9] - 0.15, L[12] - 0.15, DUR]
XF = 0.45
lab = K.label


# ------------------------------------------------------------- scenes
def night_sky(c, t, glow=1.0):
    lin(c, (0, 0, W, 1250), [(0, (12, 12, 40)), (0.6, (60, 40, 84)), (1, (190, 100, 80))])
    stars(c, t, 0.9, ymax=900)


def s1_hook(c, t, u):
    night_sky(c, t)
    hl = 0.55 + 0.45 * ease(clamp((t - wt(1, "house")) / 1.0))
    house_light(c, 540, 700 - 30 * ease(u), 1.0, t, hl)
    c.save(); cam(c, 1.04 + 0.12 * ease(u), 0, 40 * u, 0.8)
    radial(c, 540, 1240, 600, (255, 150, 80), 0.35, sy=0.5)
    palace(c, t, win_glow=0.8)
    c.restore()
    lin(c, (0, 1250, W, H), [(0, (120, 64, 70)), (0.3, (46, 28, 48)), (1, (8, 8, 18))])
    water(c, 1260, t, 0.7, (255, 190, 130), speed=22)
    motes(c, t, (255, 230, 180), a=0.4)
    a = clamp((3.2 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 270, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 380, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "THE QUEEN WHO ASKED FOR PARADISE", 540, 465, 60, TF_COND, CREAM, a, 0.05)
    b = clamp((t - 3.3) / 0.4)
    if b > 0:
        text(c, "A PALACE ON EARTH", 540, 390, 100, TF_COND, CREAM, b, 0.06)
        text(c, "A HOUSE IN PARADISE", 540, 525, 110, TF_COND, GOLD, b, 0.06)
    lab(c, "AT-TAHRIM 66:11", t, 3.3, B[1] + 0.2)


def s2_palace(c, t, u):
    lin(c, (0, 0, W, 1250), [(0, (20, 16, 48)), (0.6, (110, 56, 80)), (1, (236, 120, 70))])
    stars(c, t, 0.6, ymax=600)
    c.save(); cam(c, 1.0 + 0.16 * ease(u), 0, 60 * u, 0.8)
    radial(c, 540, 1240, 600, (255, 150, 80), 0.45, sy=0.5)
    palace(c, t, win_glow=0.5 + 0.4 * ease(clamp((t - wt(2, "wife")) / 0.8)))
    c.restore()
    lin(c, (0, 1250, W, H), [(0, (140, 70, 70)), (0.3, (50, 30, 50)), (1, (8, 8, 18))])
    water(c, 1260, t, 0.8, (255, 170, 110), speed=25)
    c.save(); cam(c, 1 + 0.12 * ease(u), 0, 0, 1.3)
    reeds(c, t, -1, 9, 31, rgb=(10, 8, 16), hmin=350, hmax=700); reeds(c, t, 1, 9, 32, rgb=(10, 8, 16), hmin=350, hmax=700)
    c.restore()
    a = clamp((t - wt(2, "wife")) / 0.4)
    if a > 0:
        text(c, "THE WIFE", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "OF PHARAOH", 540, 525, 130, TF_COND, GOLD, a * clamp((t - wt(2, "Pharaoh")) / 0.3), 0.06)
    lab(c, "AT-TAHRIM 66:11", t, B[1] + 0.3, B[2] + 0.2)


def s3_river(c, t, u):
    lin(c, (0, 0, W, 930), [(0, (36, 44, 92)), (0.55, (196, 120, 116)), (0.85, (250, 170, 120)), (1, (255, 210, 150))])
    c.save(); cam(c, 1 + 0.06 * u, 20 * u, 0, 0.3)
    radial(c, 700, 920, 420, (255, 200, 120), 0.6)
    c.drawCircle(700, 930, 95, P((255, 226, 170)))
    c.restore()
    c.save(); cam(c, 1 + 0.06 * u, 20 * u, 0, 0.5)
    c.drawRect(skia.Rect.MakeLTRB(-100, 905, W + 100, 950), P((70, 40, 48)))
    for k, x in enumerate((60, 150, 230, 860, 930, 1010)):
        palm(c, x, 935, 170 + 40 * (k % 3), (58, 32, 42), t, k)
    c.restore()
    lin(c, (0, 945, W, H), [(0, (232, 150, 120)), (0.25, (150, 96, 110)), (1, (22, 30, 58))])
    for k in range(40):
        y = 960 + k * 22; wob = math.sin(t * 4 + k * 0.9) * 30
        w_ = 180 * (1 - k / 45)
        c.drawLine(700 - w_ / 2 + wob, y, 700 + w_ / 2 + wob, y, P((255, 220, 160), 0.45 * (1 - k / 40), stroke=6))
    water(c, 960, t, 1.0, (255, 214, 170), speed=40)
    v = ease(u)
    bx, by, br = 330 + 220 * v, 1560 - 220 * v, 210 - 40 * v
    for k in range(3):
        ph = ((t * 0.6 + k / 3) % 1)
        rr = br * (1.1 + ph * 1.2)
        c.drawOval(skia.Rect.MakeLTRB(bx - rr, by - rr * 0.25 + br * 0.15, bx + rr, by + rr * 0.25 + br * 0.15), P((255, 230, 190), 0.35 * (1 - ph), stroke=3))
    basket(c, bx, by + math.sin(t * 2) * 6, br, t, 1.1, s_light=br * 0.28)
    c.save(); cam(c, 1 + 0.06 * u, -40 * u, 0, 1.4)
    reeds(c, t, -1, 14, 21); reeds(c, t, 1, 14, 22)
    c.restore()
    a = clamp((t - wt(3, "picked")) / 0.4)
    if a > 0:
        text(c, "PICKED FROM", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "THE RIVER", 540, 525, 130, TF_COND, GOLD, a * clamp((t - wt(3, "river")) / 0.3), 0.06)
    lab(c, "AL-QASAS 28:7-8", t, B[2] + 0.3, B[3] + 0.2)


def s4_bank(c, t, u):
    lin(c, (0, 0, W, 1300), [(0, (246, 200, 140)), (1, (255, 232, 196))])
    radial(c, 820, 240, 520, (255, 236, 190), 0.5)
    v = ease(u)
    c.save(); cam(c, 1.08 - 0.08 * v, 0, 120 - 160 * v, 0.6)
    c.drawRect(skia.Rect.MakeLTRB(-100, 180, 900, 290), P((176, 132, 86)))
    c.drawRect(skia.Rect.MakeLTRB(-100, 280, 900, 300), P((120, 86, 56)))
    for k, x in enumerate((60, 330, 600)):
        column(c, x, 300, 1290, 150, t, 0.95)
    c.restore()
    c.save(); cam(c, 1.08 - 0.08 * v, 0, 120 - 160 * v, 1.0)
    for k in range(6):
        y = 1290 + k * 42
        c.drawRect(skia.Rect.MakeLTRB(-60 + k * 20, y, W + 60, y + 42), P((206 - k * 14, 168 - k * 12, 118 - k * 10)))
        c.drawLine(-60, y, W + 60, y, P((120, 86, 56), 0.6, stroke=3))
    lin(c, (0, 1540, W, H), [(0, (88, 140, 140)), (1, (26, 52, 66))])
    water(c, 1550, t, 0.9, (240, 250, 240), speed=20, rows=40)
    warm = ease(clamp((t - wt(4, "comfort")) / 1.2))
    basket(c, 560, 1560 + math.sin(t * 1.8) * 5, 230, t, 1.1 + 0.4 * warm, s_light=66)
    c.restore()
    cur = skia.Path(); cur.moveTo(W, 0); cur.lineTo(W - 150, 0)
    for k in range(21):
        y = k * H / 20; x = W - 150 - 50 * math.sin(t * 1.6 + k * 0.5) - 20 * k / 20
        cur.lineTo(x, y)
    cur.lineTo(W, H); cur.close()
    c.drawPath(cur, P((255, 248, 236), 0.38))
    bd = clamp((t - wt(4, "comfort")) / 0.4)
    if bd > 0:
        lin(c, (0, 260, W, 640), [(0, (255, 244, 222, 0)), (0.25, (255, 244, 222, int(200 * bd))), (0.75, (255, 244, 222, int(200 * bd))), (1, (255, 244, 222, 0))])
    a = clamp((t - wt(4, "comfort")) / 0.4) * clamp((wt(4, "Do") - t) / 0.3)
    if a > 0:
        text(c, "“A COMFORT", 540, 390, 110, TF_COND, (60, 36, 20), a, 0.06)
        text(c, "OF THE EYE”", 540, 525, 130, TF_COND, (150, 90, 30), a, 0.06)
    b = clamp((t - wt(4, "Do")) / 0.3) * clamp((L[5] - 0.05 - t) / 0.3)
    if b > 0:
        text(c, "“DO NOT", 540, 390, 120, TF_COND, (60, 36, 20), b, 0.06)
        text(c, "KILL HIM”", 540, 525, 140, TF_COND, (150, 90, 30), b, 0.06)
    d = clamp((t - wt(5, "adopt")) / 0.4)
    if d > 0:
        text(c, "“WE MAY ADOPT", 540, 390, 105, TF_COND, (60, 36, 20), d, 0.06)
        text(c, "HIM AS A SON”", 540, 525, 125, TF_COND, (150, 90, 30), d * clamp((t - wt(5, "son")) / 0.3), 0.06)
    lab(c, "AL-QASAS 28:9", t, B[3] + 0.3, B[4] + 0.2)


def s5_example(c, t, u):
    c.save(); cam(c, 1.02 + 0.12 * ease(u), 0, 40 * u, 1.0)
    window_room(c, t, u, night=1.0, lamp=1.0)
    c.restore()
    motes(c, t, (255, 220, 160), a=0.45)
    a = clamp((t - wt(6, "example")) / 0.4)
    if a > 0:
        text(c, "AN EXAMPLE", 540, 1530, 120, TF_COND, CREAM, a, 0.06)
        text(c, "FOR ALL WHO BELIEVE", 540, 1660, 90, TF_COND, GOLD, a * clamp((t - wt(6, "believe")) / 0.3), 0.06)
    lab(c, "AT-TAHRIM 66:11", t, B[4] + 0.3, B[5] + 0.2)


def s6_dua(c, t, u):
    hs = ease(clamp((t - wt(7, "house")) / 1.4))
    c.save(); cam(c, 1.04 + 0.16 * ease(u), 0, 80 * u, 1.0)
    window_room(c, t, u, night=1.0, lamp=1.0, sky_house=hs)
    c.restore()
    motes(c, t, (255, 230, 180), a=0.5)
    a = clamp((t - wt(7, "build")) / 0.4) * clamp((L[8] - 0.05 - t) / 0.3)
    if a > 0:
        text(c, "“BUILD FOR ME", 540, 1530, 110, TF_COND, CREAM, a, 0.06)
        text(c, "A HOUSE IN PARADISE”", 540, 1660, 100, TF_COND, GOLD, a * clamp((t - wt(7, "house")) / 0.3), 0.06)
    b = clamp((t - wt(8, "save")) / 0.4)
    if b > 0:
        text(c, "“SAVE ME", 540, 1530, 120, TF_COND, CREAM, b, 0.06)
        text(c, "FROM PHARAOH”", 540, 1660, 120, TF_COND, GOLD, b * clamp((t - wt(8, "Pharaoh")) / 0.3), 0.06)
    lab(c, "AT-TAHRIM 66:11", t, B[5] + 0.3, B[6] + 0.2)


def s7_chose(c, t, u):
    night_sky(c, t)
    rise = ease(clamp((t - L[9]) / 2.0))
    hl = 0.7 + 0.3 * rise + 0.25 * ease(clamp((t - wt(10, "Aasiya")) / 1.0))
    house_light(c, 540, 720 - 80 * rise, 1.05 + 0.15 * rise, t, hl)
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 60 * u, 0.8)
    palace(c, t, sil=(10, 8, 18), lit=0.6 - 0.4 * rise, win_glow=0.9)
    c.restore()
    lin(c, (0, 1250, W, H), [(0, (90, 50, 64)), (0.3, (36, 22, 40)), (1, (6, 6, 14))])
    water(c, 1260, t, 0.6, (255, 220, 170), speed=18)
    motes(c, t, (255, 236, 190), a=0.5)
    a = clamp((t - wt(9, "house")) / 0.4) * clamp((L[10] - 0.05 - t) / 0.3)
    if a > 0:
        text(c, "A HOUSE NEAR ALLAH", 540, 1530, 100, TF_COND, GOLD, a, 0.06)
        text(c, "OVER A PALACE", 540, 1660, 100, TF_COND, CREAM, a * clamp((t - wt(9, "palace")) / 0.3), 0.06)
    b = clamp((t - wt(10, "Aasiya")) / 0.3) * clamp((L[11] - 0.05 - t) / 0.3)
    if b > 0:
        text(c, "ASIYA", 540, 1590, 220, TF_COND, GOLD, b, 0.08)
    d = clamp((t - wt(11, "perfection")) / 0.4)
    if d > 0:
        text(c, "SHE REACHED", 540, 1530, 110, TF_COND, CREAM, d, 0.06)
        text(c, "PERFECTION", 540, 1660, 130, TF_COND, GOLD, d, 0.06)
    lab(c, "AT-TAHRIM 66:11", t, B[6] + 0.3, L[10])
    lab(c, "SAHIH AL-BUKHARI 3411", t, L[10] + 0.1, B[7] + 0.2)


def s8_end(c, t, u):
    night_sky(c, t)
    house_light(c, 540, 600, 0.9, t, 0.9)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 0, 20 * u, 0.8)
    palace(c, t, sil=(10, 8, 18), lit=0.2, win_glow=0.9)
    c.restore()
    lin(c, (0, 1250, W, H), [(0, (90, 50, 64)), (0.3, (36, 22, 40)), (1, (6, 6, 14))])
    motes(c, t, (255, 236, 190), a=0.45)
    tf = wt(12, "Follow")
    d = ease(clamp((t - L[12] + 0.2) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 6", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "YUSUF  ·  THE KING'S DREAM  ·  NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)


SCENES = [s1_hook, s2_palace, s3_river, s4_bank, s5_example, s6_dua, s7_chose, s8_end]


def scene_img(i, t):
    surf = skia.Surface(W, H)
    with surf as c:
        c.clear(skia.Color(0, 0, 0))
        SCENES[i](c, t, clamp((t - B[i]) / (B[i + 1] - B[i])))
    return surf.makeImageSnapshot().toarray(colorType=skia.ColorType.kRGBA_8888_ColorType)[..., :3].astype(np.float32)


def frame(t):
    n = len(SCENES)
    i = max(k for k in range(n) if B[k] <= t) if t < DUR else n - 1
    img = scene_img(i, t)
    if i < n - 1 and t > B[i + 1] - XF:
        a = ease((t - (B[i + 1] - XF)) / XF)
        img = img * (1 - a) + scene_img(i + 1, t) * a
    k = min(clamp(t / 0.3 + 0.4), clamp((DUR - t) / 0.6))
    img = img * K.VIG * k + K.GRAIN[int(t * FPS) % 6]
    return np.clip(img, 0, 255).astype(np.uint8)


def render_range(f0, f1, out):
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for n in range(f0, f1):
        enc.stdin.write(frame(n / FPS).tobytes())
    enc.stdin.close(); enc.wait()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--probe", default=""); ap.add_argument("--out", default=""); ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    from PIL import Image
    if a.probe:
        d = ROOT / "out/probe"; d.mkdir(parents=True, exist_ok=True)
        for ts in a.probe.split(","):
            Image.fromarray(frame(float(ts))).save(d / f"p{float(ts):06.2f}.png")
        print("probes done", [round(b, 2) for b in B])
    if a.out:
        from multiprocessing import Process
        N = int(math.ceil(DUR * FPS)); k = a.workers
        cuts = [N * i // k for i in range(k + 1)]
        parts = [str(ROOT / f"out/part{i}.mp4") for i in range(k)]
        ps = [Process(target=render_range, args=(cuts[i], cuts[i + 1], parts[i])) for i in range(k)]
        t0 = time.time(); [p.start() for p in ps]; [p.join() for p in ps]
        lst = ROOT / "out/parts.txt"; lst.write_text("".join(f"file '{p}'\n" for p in parts))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(ROOT / a.out)], check=True)
        print(f"wrote {a.out} ({N} frames, {time.time() - t0:.0f}s)")
