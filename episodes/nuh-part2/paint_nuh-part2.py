"""Nuh Part 2, illustrated: The Ark (Hud 11:36-44). No people drawn; Nuh (AS) is a glowing light only.
The chiefs are passing lanterns; the son is a small lamp on a far hill; the animals go aboard in plain pairs.
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import P, lin, radial, text, light, motes, stars, star_orn, cam, clamp, ease, palm, column, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS

TIM = json.loads((ROOT / "audio/timing.json").read_text())
SEG = TIM["segments"]; DUR = TIM["total_duration"]
L = {s["id"]: s["start"] for s in SEG}; E = {s["id"]: s["end"] for s in SEG}


def wt(i, word):
    s = next(x for x in SEG if x["id"] == i)
    ws = s["vo"].split(); tot = sum(len(w) for w in ws); acc = 0
    for w in ws:
        if w.lower().strip(".,:!?'\"“”").startswith(word.lower()):
            return s["start"] + (s["end"] - s["start"]) * acc / tot
        acc += len(w)
    return s["start"]



B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 5, 6, 8, 9, 10)] + [DUR]
XF = 0.45
lab = K.label
HZ = 1080  # horizon
# ------------------------------------------------------------- pieces
def sky(c, top, mid, bot, y1=HZ):
    c.drawRect(skia.Rect.MakeWH(W, H), P(bot))
    lin(c, (0, 0, W, y1 + 40), [(0, top), (0.65, mid), (1, bot)])


def hills(c, y0, rgb, amp=60, ph=0.0, a=1.0):
    p = skia.Path(); p.moveTo(-60, H + 40); p.lineTo(-60, y0)
    for j in range(13):
        x = -60 + j * 100
        p.lineTo(x, y0 - amp * (0.5 + 0.5 * math.sin(j * 0.9 + ph)))
    p.lineTo(W + 60, H + 40); p.close()
    c.drawPath(p, P(rgb, a))


def ground(c, y0, top, bot):
    lin(c, (0, y0, W, H), [(0, top), (1, bot)])


def tent(c, x, base, w, h, rgb=(150, 104, 70), a=1.0, glow=0.0):
    """A goat-hair tent: a low pitched roof on poles with an open front."""
    p = skia.Path(); p.moveTo(x - w / 2, base); p.lineTo(x - w * 0.42, base - h * 0.75)
    p.quadTo(x, base - h * 1.12, x + w * 0.42, base - h * 0.75); p.lineTo(x + w / 2, base); p.close()
    c.drawPath(p, P(rgb, a))
    for k in range(5):
        xx = x - w * 0.36 + k * w * 0.18
        c.drawLine(xx, base - h * 0.85, xx + (k - 2) * 6, base, P((max(0, rgb[0] - 50), max(0, rgb[1] - 40), max(0, rgb[2] - 30)), 0.5 * a, stroke=4))
    door = skia.Path(); door.moveTo(x - w * 0.12, base); door.lineTo(x - w * 0.08, base - h * 0.6); door.lineTo(x + w * 0.08, base - h * 0.6); door.lineTo(x + w * 0.12, base); door.close()
    c.drawPath(door, P((30, 20, 16), a))
    if glow > 0:
        c.drawPath(door, P((255, 196, 120), 0.8 * glow * a))
        radial(c, x, base - h * 0.3, w * 0.6, (255, 200, 130), 0.35 * glow * a)
    c.drawLine(x - w / 2 - 30, base + 4, x + w / 2 + 30, base + 4, P((0, 0, 0), 0.25 * a, stroke=10, blur=8))


def staffs(c, x, base, n, a=1.0, sp=34, rgb=(96, 64, 40)):
    """A row of shepherd staffs leaning on a pole: the brothers, never drawn themselves."""
    c.drawLine(x - 20, base - 300, x + n * sp + 20, base - 300, P((70, 50, 34), a, stroke=8))
    for k in range(n):
        xx = x + k * sp
        c.save(); c.translate(xx, base); c.rotate(-8 + (k % 3) * 3)
        pth = skia.Path(); pth.moveTo(0, 0); pth.lineTo(4, -330); pth.quadTo(30, -362, 38, -330)
        c.drawPath(pth, P(rgb, a, stroke=8)); c.restore()


def sun(c, x, y, r, a=1.0):
    radial(c, x, y, r * 4, (255, 200, 110), 0.45 * a)
    c.drawCircle(x, y, r, P((255, 222, 140), a))
    c.drawCircle(x, y, r * 0.7, P((255, 244, 200), 0.8 * a))


def moon(c, x, y, r, bg, a=1.0):
    radial(c, x, y, r * 3, (210, 220, 255), 0.35 * a)
    c.drawCircle(x, y, r, P((232, 236, 255), a))
    c.drawCircle(x + r * 0.42, y - r * 0.2, r * 0.86, P(bg, a))


def heavens(c, t, cx, cy, rx, ry, g, bow, bg, scale=1.0):
    """Eleven stars, the sun and the moon in an arc; bow (0..1) dips them toward the light below."""
    for k in range(11):
        gk = clamp(g * 1.6 - k * 0.05)
        if gk <= 0:
            continue
        ang = math.pi * (0.08 + 0.84 * k / 10)
        x = cx - math.cos(ang) * rx; y = cy - math.sin(ang) * ry
        y += bow * (60 + 40 * math.sin(ang)) ; x += bow * (cx - x) * 0.08
        radial(c, x, y, 70 * scale, (255, 240, 200), 0.55 * gk)
        c.save(); c.translate(x, y); c.rotate(bow * 25 * (1 if x < cx else -1)); c.translate(-x, -y)
        star_orn(c, x, y, 18 * scale, t, gk)
        c.restore()
    sun(c, cx - rx * 0.32, cy - ry * 0.55 + bow * 90, 46 * scale, g)
    moon(c, cx + rx * 0.32, cy - ry * 0.55 + bow * 90, 40 * scale, bg, g)


def well(c, x, base, s, a=1.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-130, -30, 260, 60), P((0, 0, 0), 0.3 * a, blur=10))
    c.drawRect(skia.Rect.MakeXYWH(-110, -120, 220, 120), P((150, 120, 92), a))
    for r in range(3):
        for k in range(4):
            off = 27 if r % 2 else 0
            c.drawRect(skia.Rect.MakeXYWH(-110 + k * 55 + off - 27, -120 + r * 40, 52, 36), P((100, 76, 56), 0.8 * a, stroke=3))
    c.drawOval(skia.Rect.MakeXYWH(-112, -138, 224, 40), P((40, 30, 24), a))
    for xx in (-96, 96):
        c.drawLine(xx, -120, xx, -300, P((92, 64, 40), a, stroke=12))
    c.drawLine(-110, -300, 110, -300, P((92, 64, 40), a, stroke=12))
    c.drawLine(0, -300, 0, -170, P((200, 180, 140), 0.8 * a, stroke=3))
    c.drawRect(skia.Rect.MakeXYWH(-18, -176, 36, 30), P((120, 84, 52), a))
    c.restore()


def lamp(c, x, y, s, t, a=1.0, glow=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    radial(c, 0, -40, 240, (255, 200, 120), 0.5 * a * glow)
    b = skia.Path(); b.moveTo(-60, 0); b.cubicTo(-60, -40, 50, -40, 70, -16); b.lineTo(90, -24); b.lineTo(70, 0); b.cubicTo(40, 20, -40, 20, -60, 0); b.close()
    c.drawPath(b, P((150, 96, 56), a))
    fl = skia.Path(); fy = -34 + math.sin(t * 7 + x) * 2
    fl.moveTo(84, -24); fl.cubicTo(70, -50, 86, -70, 90, fy - 50); fl.cubicTo(98, -60, 100, -40, 84, -24); fl.close()
    c.drawPath(fl, P((255, 214, 120), a * glow))
    c.restore()


def smoke(c, t, g, y0=1500):
    """Dark creeping wisps: the whisper of Satan, shown only as shadow."""
    for k in range(7):
        ph = k * 0.9
        p = skia.Path(); x0 = -100 + k * 190; p.moveTo(x0, H + 50)
        for j in range(12):
            yy = H + 50 - j * 70 * g
            p.lineTo(x0 + math.sin(t * 1.1 + j * 0.6 + ph) * 60, yy)
        c.drawPath(p, P((10, 6, 16), 0.5 * g, stroke=70, blur=30))


def rays(c, x, y, g, t, rgb=(255, 236, 180)):
    for k in range(11):
        ang = math.pi / 2 + (k - 5) * 0.1 + math.sin(t * 0.5 + k) * 0.02
        c.drawLine(x, y - 1500, x + math.cos(ang) * 320, y, P(rgb, 0.09 * g, stroke=54, blur=14))
    radial(c, x, y, 380, rgb, 0.3 * g)


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    a = clamp((t - t0) / 0.4) * clamp((t1 - t) / 0.4)
    if a > 0:
        lin(c, (0, 260, W, 690), [(0, (6, 8, 16, 0)), (0.4, (6, 8, 16, int(120 * a))), (1, (6, 8, 16, 0))])
        if l1:
            text(c, l1, 540, 400, s1, TF_COND, c1, a, 0.06)
        text(c, l2, 540, 520 if l1 else 470, s2, TF_COND, c2, a, 0.08)



def shirt(c, x, y, s, a=1.0, stain=0.0):
    """A plain tunic hung on a peg, with an optional small muted stain."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(-150, -10, 150, -10, P((90, 62, 40), a, stroke=10))
    p = skia.Path(); p.moveTo(-60, 0); p.lineTo(-140, 40); p.lineTo(-110, 110); p.lineTo(-70, 90); p.lineTo(-70, 330)
    p.lineTo(70, 330); p.lineTo(70, 90); p.lineTo(110, 110); p.lineTo(140, 40); p.lineTo(60, 0); p.quadTo(0, 30, -60, 0); p.close()
    c.drawPath(p, P((214, 196, 160), a))
    c.drawPath(p, P((120, 100, 76), 0.6 * a, stroke=4))
    for k in range(4):
        c.drawLine(-50 + k * 30, 120, -46 + k * 30, 320, P((180, 160, 126), 0.5 * a, stroke=3))
    if stain > 0:
        c.drawOval(skia.Rect.MakeXYWH(-30, 170, 70, 46), P((112, 40, 36), 0.7 * a * stain, blur=6))
    c.restore()


def eyes(c, x, y, a):
    for dx in (-16, 16):
        radial(c, x + dx, y, 26, (255, 190, 80), 0.5 * a)
        c.drawCircle(x + dx, y, 5, P((255, 214, 120), a))


def shaft(c, t, depth, g):
    """Cross-section of a stone well shaft from the rim down."""
    lin(c, (0, 0, W, H), [(0, (40, 30, 24)), (1, (8, 6, 6))])
    for r in range(26):
        for k in range(8):
            off = 70 if r % 2 else 0
            c.drawRect(skia.Rect.MakeXYWH(-70 + k * 160 + off, r * 76, 150, 68), P((70 + 20 * (r % 3), 54, 40), 0.35, stroke=4))
    c.drawRect(skia.Rect.MakeLTRB(300, 0, 780, H), P((4, 4, 6), 0.75))
    lin(c, (300, 0, 780, 700), [(0, (255, 220, 160, int(90 * g))), (1, (255, 220, 160, 0))])
    c.drawOval(skia.Rect.MakeXYWH(320, 1640, 440, 90), P((40, 60, 80), 0.8))
    c.drawOval(skia.Rect.MakeXYWH(320, 1640, 440, 90), P((120, 160, 190), 0.3, stroke=4))


DUSK = (22, 18, 40)

def camel(c, x, base, s, rgb=(70, 46, 34), a=1.0, t=0.0, ph=0.0, pack=None):
    """A simple camel silhouette, facing left; pack = (rgb) draws bundles on its back."""
    c.save(); c.translate(x, base); c.scale(s, s)
    step = math.sin(t * 3 + ph) * 8
    for lx, sg in ((-70, 1), (-40, -1), (60, 1), (90, -1)):
        c.drawLine(lx, -150, lx + sg * step * 0.4, 0, P(rgb, a, stroke=14))
    b = skia.Path(); b.moveTo(-110, -150); b.cubicTo(-110, -230, -60, -250, -20, -290); b.cubicTo(10, -320, 40, -300, 50, -260)
    b.cubicTo(70, -230, 120, -240, 130, -190); b.cubicTo(140, -150, 110, -130, 80, -135); b.lineTo(-90, -135); b.close()
    c.drawPath(b, P(rgb, a))
    nk = skia.Path(); nk.moveTo(-100, -170); nk.cubicTo(-150, -200, -160, -260, -175, -300)
    c.drawPath(nk, P(rgb, a, stroke=30))
    c.drawOval(skia.Rect.MakeXYWH(-215, -325, 60, 34), P(rgb, a))
    if pack:
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-60, -350, 100, 80), 18, 18), P(pack, a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(30, -320, 80, 70), 16, 16), P(tuple(max(0, v - 30) for v in pack), a))
        c.drawLine(-60, -310, 40, -310, P((60, 40, 26), 0.7 * a, stroke=5))
    c.restore()


def dunes(c, y0, rgb, ph=0.0, amp=50, a=1.0):
    p = skia.Path(); p.moveTo(-60, H + 40); p.lineTo(-60, y0)
    for j in range(7):
        x = -60 + j * 200
        p.quadTo(x + 100, y0 - amp * (0.6 + 0.4 * math.sin(j * 1.3 + ph)), x + 200, y0)
    p.lineTo(W + 60, H + 40); p.close()
    c.drawPath(p, P(rgb, a))


def lantern(c, x, y, s, t, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    radial(c, 0, 0, 200, (255, 196, 110), 0.45 * a)
    c.drawLine(0, -70, 0, -40, P((60, 40, 26), a, stroke=4))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-24, -40, 48, 70), 10, 10), P((255, 206, 130), (0.85 + 0.1 * math.sin(t * 6)) * a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-24, -40, 48, 70), 10, 10), P((90, 60, 36), a, stroke=5))
    c.restore()


def bucket(c, x, y, a=1.0):
    bk = skia.Path(); bk.moveTo(x - 40, y); bk.lineTo(x + 40, y); bk.lineTo(x + 30, y + 70); bk.lineTo(x - 30, y + 70); bk.close()
    c.drawPath(bk, P((120, 84, 52), a))
    c.drawLine(x - 40, y, x, y - 40, P((90, 64, 40), a, stroke=3)); c.drawLine(x + 40, y, x, y - 40, P((90, 64, 40), a, stroke=3))


def coin(c, x, y, r, a=1.0, rot=0.0):
    sx = max(0.15, abs(math.cos(rot)))
    c.save(); c.translate(x, y); c.scale(sx, 1)
    radial(c, 0, 0, r * 2.2, (255, 220, 140), 0.3 * a)
    c.drawCircle(0, 0, r, P((214, 178, 104), a)); c.drawCircle(0, 0, r * 0.72, P((150, 116, 60), 0.8 * a, stroke=3))
    c.restore()


def house(c, cx, base, s, t, glow=1.0, door_open=1.0, a=1.0):
    """An Egyptian house front: columns, lintel, a warm doorway, lamps either side."""
    c.save(); c.translate(cx, base); c.scale(s, s); c.translate(-540, -1700)
    c.drawRect(skia.Rect.MakeLTRB(150, 900, 930, 1700), P((176, 136, 96), a))
    lin(c, (150, 900, 930, 1700), [(0, (210, 170, 120, int(120 * a))), (1, (90, 64, 44, int(160 * a)))])
    c.drawRect(skia.Rect.MakeLTRB(120, 840, 960, 920), P((140, 104, 70), a))
    for k in range(7):
        c.drawRect(skia.Rect.MakeXYWH(140 + k * 118, 856, 80, 18), P(GOLD, 0.5 * a))
    for x in (240, 840):
        column(c, x, 950, 1700, 90, t, 0.95)
    dw = 120 * door_open
    c.drawRect(skia.Rect.MakeLTRB(420, 1180, 660, 1700), P((40, 26, 18), a))
    c.drawRect(skia.Rect.MakeLTRB(540 - dw, 1180, 540 + dw, 1700), P((255, 206, 140), 0.85 * glow * a))
    radial(c, 540, 1500, 360, (255, 200, 130), 0.35 * glow * a)
    c.drawRect(skia.Rect.MakeLTRB(410, 1160, 670, 1190), P((120, 86, 56), a))
    c.restore()


def scroll(c, x, y, s, g, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    radial(c, 0, 0, 300, (255, 236, 180), 0.35 * g * a)
    c.drawRect(skia.Rect.MakeXYWH(-160, -90, 320, 180), P((236, 218, 176), a))
    for k in range(6):
        c.drawLine(-120, -60 + k * 26, 120 - (k % 3) * 30, -60 + k * 26, P((150, 120, 80), 0.6 * a * g, stroke=4))
    for xx in (-170, 170):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx - 18, -110, 36, 220), 16, 16), P((150, 104, 64), a))
    c.restore()


def river(c, y0, y1, t, rgb=(70, 110, 150), a=1.0):
    lin(c, (0, y0, W, y1), [(0, (*rgb, int(255 * a))), (1, (int(rgb[0] * 0.6), int(rgb[1] * 0.6), int(rgb[2] * 0.7), int(255 * a)))])
    for k in range(18):
        yy = y0 + 10 + k * (y1 - y0) / 18
        xx = (k * 173 + t * 30) % (W + 200) - 100
        c.drawLine(xx, yy, xx + 120, yy, P((255, 236, 200), 0.25 * a, stroke=3))


SAND = (214, 168, 118)


# ------------------------------------------------------------- new pieces (Part 4)
WOOD = (112, 70, 42)
WALL = (150, 112, 80)


def double_door(c, cx, base, w, h, t, shut=1.0, bolt=1.0, a=1.0, glow=0.0, rgb=WOOD):
    """A tall carved double door in a stone frame. shut 0 = wide open (warm light), 1 = closed. bolt slides across."""
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 50, base - h - 60, cx + w / 2 + 50, base), P((96, 70, 50), a))
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 50, base - h - 60, cx + w / 2 + 50, base - h - 20), P(GOLD, 0.35 * a))
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, base - h, cx + w / 2, base), P((255, 206, 140), (0.25 + 0.6 * glow) * a))
    lw = (w / 2) * (0.15 + 0.85 * shut)
    for sgn in (-1, 1):
        x0 = cx + sgn * (w / 2); x1 = x0 - sgn * lw
        L_, R_ = min(x0, x1), max(x0, x1)
        c.drawRect(skia.Rect.MakeLTRB(L_, base - h, R_, base), P(rgb, a))
        pw = R_ - L_
        if pw > 40:
            for k in range(3):
                yy = base - h + 40 + k * (h - 80) / 3
                c.drawRect(skia.Rect.MakeLTRB(L_ + pw * 0.16, yy, R_ - pw * 0.16, yy + (h - 80) / 3 - 30), P((70, 42, 24), 0.7 * a, stroke=6))
            for k in range(4):
                c.drawCircle(L_ + pw * 0.5, base - h + 60 + k * (h - 120) / 3, 7, P(GOLD, 0.7 * a))
    if shut > 0.97:
        c.drawLine(cx, base - h, cx, base, P((30, 18, 10), a, stroke=5))
        bx = cx - 130 + 130 * bolt
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx - 70, base - h * 0.5 - 14, 140 + 130 * (1 - bolt) * 0, 28), 8, 8), P((176, 140, 80), a))
        c.drawRect(skia.Rect.MakeXYWH(cx + 40, base - h * 0.5 - 24, 26, 48), P((120, 96, 60), a))


def corridor(c, t, g=1.0):
    """A stone corridor seen head on, walls in perspective, warm floor."""
    lin(c, (0, 0, W, H), [(0, (40, 28, 26)), (1, (16, 10, 10))])
    for sgn in (-1, 1):
        p = skia.Path(); x0 = 540 + sgn * 560; x1 = 540 + sgn * 250
        p.moveTo(x0, -40); p.lineTo(x1, 600); p.lineTo(x1, 1500); p.lineTo(x0, H + 40); p.close()
        c.drawPath(p, P((70, 50, 40)))
        for k in range(7):
            f = k / 7; xx = x0 + (x1 - x0) * f
            c.drawLine(xx, -40 + 640 * f, xx, H + 40 - 420 * f, P((40, 28, 22), 0.5, stroke=6))
    p = skia.Path(); p.moveTo(-60, H + 40); p.lineTo(290, 1500); p.lineTo(790, 1500); p.lineTo(W + 60, H + 40); p.close()
    c.drawPath(p, P((90, 62, 44)))
    for k in range(8):
        f = (k / 8) ** 1.5; yy = 1500 + f * 460
        c.drawLine(290 - 350 * f, yy, 790 + 350 * f, yy, P((60, 40, 30), 0.5, stroke=4))


def torn_shirt(c, x, y, s, a=1.0, tear=1.0, glow=0.0, side_label=None, t=0.0):
    """A plain tunic hung on a peg; tear = how far a ragged tear runs down its middle."""
    shirt(c, x, y, s, a)
    if glow > 0:
        radial(c, x, y + 160 * s, 260 * s, (255, 230, 160), 0.35 * glow * a)
    if tear > 0:
        c.save(); c.translate(x, y); c.scale(s, s)
        p = skia.Path(); p.moveTo(0, 110); n = 9
        for k in range(1, n + 1):
            yy = 110 + 210 * tear * k / n
            p.lineTo((14 if k % 2 else -12) * (0.6 + 0.4 * math.sin(k * 2.1)), yy)
        c.drawPath(p, P((50, 34, 24), a, stroke=7))
        c.drawPath(p, P((255, 236, 180), 0.45 * glow * a, stroke=14, blur=8))
        c.restore()
    if side_label:
        text(c, side_label, x, y + 380 * s, 40, TF_SANS, CREAM, a, 0.22)


def balance(c, cx, top, t, tilt, a=1.0):
    c.drawLine(cx, top + 360, cx, top, P((150, 112, 60), a, stroke=10))
    lx, ly = cx - 190 * math.cos(tilt), top + 190 * math.sin(tilt); rx, ry = cx + 190 * math.cos(tilt), top - 190 * math.sin(tilt)
    c.drawLine(lx, ly, rx, ry, P((190, 150, 80), a, stroke=8))
    for (px, py) in ((lx, ly), (rx, ry)):
        c.drawLine(px, py, px - 60, py + 130, P((170, 140, 90), 0.8 * a, stroke=3)); c.drawLine(px, py, px + 60, py + 130, P((170, 140, 90), 0.8 * a, stroke=3))
        c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(px - 80, py + 90, 160, 80), 0, 180), P((190, 150, 80), a))
    c.drawRect(skia.Rect.MakeXYWH(cx - 70, top + 350, 140, 24), P((120, 90, 50), a))



# ------------------------------------------------------------- new pieces (Part 5)
STONE = (78, 62, 52)


def cell(c, t, warm=1.0):
    """A stone prison cell seen head on: block wall, a high barred window, a straw floor."""
    lin(c, (0, 0, W, H), [(0, (44, 36, 34)), (1, (18, 14, 14))])
    for r in range(22):
        off = 80 if r % 2 else 0
        for k in range(8):
            c.drawRect(skia.Rect.MakeXYWH(-80 + k * 170 + off, r * 90, 162, 82), P((62 + 10 * ((r + k) % 3), 50, 42), 0.55, stroke=5))
    lin(c, (0, 1560, W, H), [(0, (70, 56, 40)), (1, (36, 28, 22))])
    for k in range(40):
        x = (k * 97) % W; y = 1590 + (k * 53) % 320
        c.drawLine(x, y, x + 40, y - 6, P((150, 120, 70), 0.25, stroke=3))


def window_bars(c, cx, cy, w, h, t, g=1.0, sky_rgb=(40, 50, 90)):
    c.drawRect(skia.Rect.MakeXYWH(cx - w / 2 - 24, cy - h / 2 - 24, w + 48, h + 48), P((40, 30, 26)))
    c.drawRect(skia.Rect.MakeXYWH(cx - w / 2, cy - h / 2, w, h), P(sky_rgb))
    radial(c, cx, cy, w, (200, 210, 255), 0.25 * g)
    for k in range(1, 5):
        x = cx - w / 2 + k * w / 5
        c.drawLine(x, cy - h / 2, x, cy + h / 2, P((30, 24, 22), 1.0, stroke=12))
    # beam of moonlight falling into the cell
    p = skia.Path(); p.moveTo(cx - w / 2, cy + h / 2); p.lineTo(cx + w / 2, cy + h / 2); p.lineTo(cx + w * 1.6, 1900); p.lineTo(cx - w * 0.4, 1900); p.close()
    c.drawPath(p, P((200, 214, 255), 0.07 * g, blur=20))


def cell_door(c, cx, base, w, h, t, shut=1.0, a=1.0, glow=0.0):
    """An iron-banded wooden prison door with a small barred grille; shut 0 = open (light beyond)."""
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 40, base - h - 40, cx + w / 2 + 40, base), P((54, 42, 36), a))
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, base - h, cx + w / 2, base), P((255, 214, 150), (0.2 + 0.7 * glow) * a))
    lw = w * (0.12 + 0.88 * shut)
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, base - h, cx - w / 2 + lw, base), P((84, 56, 36), a))
    for k in range(3):
        yy = base - h + 60 + k * (h - 120) / 2
        c.drawRect(skia.Rect.MakeLTRB(cx - w / 2, yy, cx - w / 2 + lw, yy + 22), P((50, 46, 44), a))
    if lw > w * 0.6:
        gx = cx - w / 2 + lw * 0.5
        c.drawRect(skia.Rect.MakeXYWH(gx - 60, base - h + 110, 120, 90), P((20, 16, 14), a))
        for k in range(1, 4):
            c.drawLine(gx - 60 + k * 30, base - h + 110, gx - 60 + k * 30, base - h + 200, P((70, 66, 60), a, stroke=6))


def grapes(c, x, y, s, a=1.0, glow=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    radial(c, 0, 40, 200, (220, 160, 255), 0.3 * glow * a)
    c.drawLine(0, -70, 10, -20, P((90, 70, 40), a, stroke=8))
    leaf = skia.Path(); leaf.moveTo(10, -50); leaf.cubicTo(60, -90, 100, -50, 70, -20); leaf.cubicTo(50, -10, 30, -30, 10, -50); leaf.close()
    c.drawPath(leaf, P((90, 130, 60), a))
    rows = [4, 4, 3, 3, 2, 1]
    for r, n in enumerate(rows):
        for k in range(n):
            gx = (k - (n - 1) / 2) * 30; gy = -10 + r * 27
            c.drawCircle(gx, gy, 16, P((110, 50, 120), a))
            c.drawCircle(gx - 5, gy - 5, 5, P((220, 170, 230), 0.6 * a))
    c.restore()


def cup(c, x, y, s, a=1.0, glow=0.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    radial(c, 0, -40, 260, (255, 220, 140), 0.4 * glow * a)
    p = skia.Path(); p.moveTo(-70, -120); p.lineTo(70, -120); p.cubicTo(66, -40, 30, -10, 10, -6); p.lineTo(10, 60)
    p.lineTo(50, 80); p.lineTo(-50, 80); p.lineTo(-10, 60); p.lineTo(-10, -6); p.cubicTo(-30, -10, -66, -40, -70, -120); p.close()
    c.drawPath(p, P((214, 178, 104), a)); c.drawPath(p, P((150, 116, 60), a, stroke=4))
    c.drawOval(skia.Rect.MakeXYWH(-70, -132, 140, 24), P((120, 40, 60), a))
    c.restore()


def bread(c, x, y, s, a=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-150, -10, 300, 50), P((120, 84, 52), a))
    for k, (bx, by) in enumerate(((-80, -20), (0, -34), (80, -20), (-40, -58), (40, -58))):
        c.drawOval(skia.Rect.MakeXYWH(bx - 52, by - 26, 104, 52), P((206, 150, 84), a))
        c.drawLine(bx - 24, by - 6, bx + 24, by - 6, P((150, 96, 50), 0.7 * a, stroke=4))
    c.restore()


def bird(c, x, y, s, t, ph=0.0, a=1.0, rgb=(232, 216, 184)):
    f = math.sin(t * 9 + ph) * 22
    p = skia.Path(); p.moveTo(x - 46 * s, y - f * s); p.quadTo(x - 20 * s, y - 22 * s, x, y); p.quadTo(x + 20 * s, y - 22 * s, x + 46 * s, y - f * s)
    c.drawPath(p, P(rgb, a, stroke=7 * s))


def small_light(c, x, y, t, a=1.0):
    """A small oil lamp standing for one of the two young men (never drawn)."""
    lamp(c, x, y, 0.55, t, a=a, glow=a)


def tally(c, x, y, n, a=1.0):
    for k in range(n):
        g = k // 5; i = k % 5
        xx = x + g * 120 + i * 18
        if i < 4:
            c.drawLine(xx, y, xx + 4, y + 80, P((236, 214, 170), 0.9 * a, stroke=8))
        else:
            c.drawLine(x + g * 120 - 10, y + 60, x + g * 120 + 80, y + 20, P((236, 214, 170), 0.9 * a, stroke=8))


def cow(c, x, base, s, rgb, a=1.0, lean=0.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    bw = 200 - 70 * lean; bh = 110 - 40 * lean
    for lx in (-bw * 0.35, -bw * 0.2, bw * 0.25, bw * 0.38):
        c.drawLine(lx, -60, lx, 60, P(rgb, a, stroke=14))
    c.drawOval(skia.Rect.MakeXYWH(-bw / 2, -60 - bh, bw, bh), P(rgb, a))
    c.drawOval(skia.Rect.MakeXYWH(-bw / 2 - 70, -60 - bh - 10, 80, 56), P(rgb, a))
    c.drawLine(-bw / 2 - 60, -60 - bh - 4, -bw / 2 - 80, -60 - bh - 30, P(rgb, a, stroke=6))
    c.restore()




# ------------------------------------------------------------- new pieces (Part 6)
GREEN = (120, 170, 70)
DRY = (196, 160, 96)


def ear(c, x, base, h, rgb, t, ph=0.0, a=1.0, droop=0.0):
    """One stalk of grain with its ear; droop bends a dry ear over."""
    sw = math.sin(t * 1.3 + ph) * 6
    c.save(); c.translate(x, base)
    p = skia.Path(); p.moveTo(0, 0); p.quadTo(sw, -h * 0.5, sw * 1.5 + droop * 40, -h)
    c.drawPath(p, P(tuple(int(v * 0.8) for v in rgb), a, stroke=6))
    c.translate(sw * 1.5 + droop * 40, -h); c.rotate(droop * 70 + sw * 0.5)
    for k in range(6):
        for sg in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(sg * 9 - 9, -k * 20 - 30, 18, 30), P(rgb, a))
    c.drawLine(0, -140, 0, -175, P(rgb, 0.7 * a, stroke=3))
    c.restore()


def field(c, t, y0, rgb, n=22, h=260, a=1.0, droop=0.0, grow=1.0):
    for k in range(n):
        x = 30 + k * (W - 60) / (n - 1)
        ear(c, x + 10 * math.sin(k * 3.1), y0 + 20 * (k % 3), h * grow * (0.85 + 0.15 * math.sin(k * 1.7)), rgb, t, k * 0.7, a, droop)


def sheaf(c, x, base, s, a=1.0, rgb=(220, 186, 110)):
    """A bound bundle of grain still in its ears."""
    c.save(); c.translate(x, base); c.scale(s, s)
    for k in range(9):
        ang = (k - 4) * 0.08
        c.save(); c.rotate(math.degrees(ang))
        c.drawLine(0, 0, 0, -230, P((176, 140, 80), a, stroke=7))
        c.drawOval(skia.Rect.MakeXYWH(-12, -300, 24, 80), P(rgb, a))
        c.restore()
    c.drawRect(skia.Rect.MakeXYWH(-40, -120, 80, 22), P((150, 96, 50), a))
    c.restore()


def granary(c, cx, base, s, fill, t, a=1.0):
    """A domed mud-brick storehouse, cut open to show how full it is."""
    c.save(); c.translate(cx, base); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-260, -40, 520, 80), P((0, 0, 0), 0.3 * a, blur=12))
    body = skia.Path(); body.moveTo(-220, 0); body.lineTo(-220, -360); body.quadTo(-220, -560, 0, -580); body.quadTo(220, -560, 220, -360); body.lineTo(220, 0); body.close()
    c.drawPath(body, P((170, 126, 84), a))
    c.drawRect(skia.Rect.MakeLTRB(-170, -480, 170, -20), P((60, 42, 30), a))
    fh = 460 * clamp(fill)
    if fh > 2:
        c.drawRect(skia.Rect.MakeLTRB(-170, -20 - fh, 170, -20), P((222, 186, 110), a))
        for k in range(int(fh / 24)):
            yy = -32 - k * 24
            for j in range(7):
                c.drawOval(skia.Rect.MakeXYWH(-160 + j * 48 + (k % 2) * 20, yy - 8, 30, 14), P((190, 150, 80), 0.7 * a))
    c.drawPath(body, P((110, 80, 54), a, stroke=8))
    c.restore()


def throne(c, cx, base, s, a=1.0):
    """An empty carved throne on a dais; the king is never shown."""
    c.save(); c.translate(cx, base); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-320, -40, 640, 40), P((120, 88, 56), a))
    c.drawRect(skia.Rect.MakeXYWH(-260, -80, 520, 40), P((140, 104, 66), a))
    c.drawRect(skia.Rect.MakeXYWH(-150, -500, 300, 420), P((150, 110, 60), a))
    c.drawRect(skia.Rect.MakeXYWH(-120, -470, 240, 260), P((110, 70, 40), a))
    c.drawRect(skia.Rect.MakeXYWH(-190, -230, 380, 50), P(GOLD, 0.8 * a))
    for sx in (-1, 1):
        c.drawRect(skia.Rect.MakeXYWH(sx * 190 - 25, -320, 50, 240), P((170, 130, 70), a))
        c.drawCircle(sx * 190, -330, 30, P(GOLD, a))
    c.drawCircle(0, -540, 40, P(GOLD, 0.9 * a))
    c.restore()


def rain(c, t, g):
    for k in range(120):
        x = (k * 97.3 + t * 40) % (W + 200) - 100
        y = (k * 211.7 + t * 1300) % (H + 300) - 200
        c.drawLine(x, y, x - 14, y + 70, P((200, 220, 255), 0.35 * g, stroke=3))


def cracks(c, y0, a):
    for k in range(14):
        x = 40 + k * 76; y = y0 + (k * 37) % 300
        p = skia.Path(); p.moveTo(x, y)
        for j in range(4):
            p.lineTo(x + (j + 1) * 30 * (1 if k % 2 else -1), y + (j + 1) * 34 + 10 * math.sin(k + j))
        c.drawPath(p, P((70, 46, 30), a, stroke=4))


def press(c, cx, base, s, t, a=1.0, turn=0.0):
    """A stone press with a jar, juice running into it."""
    c.save(); c.translate(cx, base); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-200, -60, 400, 100), P((120, 110, 100), a))
    c.drawRect(skia.Rect.MakeXYWH(-200, -100, 400, 70), P((140, 128, 116), a))
    c.drawOval(skia.Rect.MakeXYWH(-200, -130, 400, 70), P((90, 50, 80), a))
    c.save(); c.translate(0, -180); c.rotate(math.sin(turn) * 8)
    c.drawRect(skia.Rect.MakeXYWH(-170, -30, 340, 50), P((112, 70, 42), a))
    c.restore()
    c.drawLine(0, -400, 0, -200, P((96, 64, 40), a, stroke=18))
    c.drawRect(skia.Rect.MakeXYWH(190, -70, 50, 20), P((140, 128, 116), a))
    c.drawLine(235, -55, 245, 30, P((140, 50, 90), 0.8 * a, stroke=8))
    jar = skia.Path(); jar.moveTo(210, 120); jar.cubicTo(180, 60, 200, 20, 220, 20); jar.lineTo(280, 20); jar.cubicTo(300, 20, 320, 60, 290, 120); jar.close()
    c.drawPath(jar, P((176, 110, 70), a))
    c.restore()


def dream_cows(c, t, cx, y, g, eat=0.0):
    """Seven fat cows in a row; seven lean cows close in on them as eat goes 0..1."""
    for k in range(7):
        x = cx - 390 + k * 130
        cow(c, x, y, 0.6, (214, 170, 120), g * (1 - 0.85 * clamp(eat * 1.4 - k * 0.06)))
    for k in range(7):
        x = cx - 390 + k * 130 + 1100 * (1 - ease(clamp(eat))) + 40
        cow(c, x, y + 220, 0.55, (110, 90, 84), g, lean=1.0)




# ------------------------------------------------------------- new pieces (Part 7)
def citron_dish(c, x, y, s, a=1.0, glow=0.0):
    """A low dish of citrons with small knives laid down beside it (the banquet, 12:31, 12:50)."""
    c.save(); c.translate(x, y); c.scale(s, s)
    radial(c, 0, -30, 300, (255, 220, 140), 0.35 * glow * a)
    c.drawOval(skia.Rect.MakeXYWH(-200, -10, 400, 70), P((0, 0, 0), 0.3 * a, blur=10))
    c.drawOval(skia.Rect.MakeXYWH(-180, -30, 360, 70), P((176, 140, 80), a))
    c.drawOval(skia.Rect.MakeXYWH(-150, -40, 300, 50), P((120, 90, 50), a))
    for k, (fx, fy) in enumerate(((-90, -50), (-20, -60), (60, -52), (20, -88), (-55, -90))):
        c.drawOval(skia.Rect.MakeXYWH(fx - 38, fy - 30, 76, 60), P((236, 200, 70), a))
        c.drawCircle(fx - 12, fy - 10, 10, P((255, 240, 170), 0.6 * a))
    for k, (kx, ang) in enumerate(((-250, -14), (230, 16), (-150, 6), (150, -8))):
        c.save(); c.translate(kx, 70); c.rotate(ang)
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-70, -8, 90, 16), 6, 6), P((200, 206, 214), a))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(20, -11, 50, 22), 8, 8), P((110, 70, 40), a))
        c.restore()
    c.restore()


def hall(c, t, g=1.0):
    """The palace hall: columns, a warm floor and a gold frieze."""
    lin(c, (0, 0, W, H), [(0, (34, 22, 24)), (1, (76, 50, 36))])
    c.drawRect(skia.Rect.MakeXYWH(0, 420, W, 30), P(GOLD, 0.35))
    for x in (110, 970):
        column(c, x, 450, 1900, 120, t, 0.8)
    lin(c, (0, 1560, W, H), [(0, (112, 82, 56)), (1, (50, 36, 26))])


def coins_pile(c, x, base, s, a=1.0, t=0.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    radial(c, 0, -60, 260, (255, 220, 140), 0.35 * a)
    for r in range(5):
        for k in range(6 - r):
            coin(c, -110 + k * 44 + r * 22, -r * 30, 22, a, rot=0.2 * math.sin(t + k + r))
    c.restore()



# ------------------------------------------------------------- new pieces (Part 8)
def sack(c, x, base, s, a=1.0, open_=0.0, rgb=(176, 138, 92), glow=0.0):
    """A tied grain sack / saddlebag. open_ 0..1 loosens the tie and folds the mouth open."""
    c.save(); c.translate(x, base); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-130, -24, 260, 48), P((0, 0, 0), 0.3 * a, blur=10))
    b = skia.Path(); b.moveTo(-110, 0); b.cubicTo(-140, -120, -120, -220, -70, -250)
    b.lineTo(70, -250); b.cubicTo(120, -220, 140, -120, 110, 0); b.close()
    c.drawPath(b, P(rgb, a))
    lin(c, (-120, -250, 120, 0), [(0, (255, 230, 190, int(40 * a))), (1, (40, 26, 16, int(90 * a)))])
    for k in range(4):
        c.drawLine(-80 + k * 50, -220, -70 + k * 48, -20, P(tuple(max(0, v - 40) for v in rgb), 0.35 * a, stroke=3))
    if open_ < 0.5:
        nk = skia.Path(); nk.moveTo(-60, -250); nk.lineTo(-40, -320); nk.lineTo(40, -320); nk.lineTo(60, -250); nk.close()
        c.drawPath(nk, P(tuple(max(0, v - 15) for v in rgb), a * (1 - 2 * open_)))
        c.drawRect(skia.Rect.MakeXYWH(-50, -280, 100, 16), P((110, 70, 40), a * (1 - 2 * open_)))
    o = ease(clamp(open_ * 2 - 1)) if open_ > 0.5 else 0.0
    if open_ >= 0.5:
        c.drawOval(skia.Rect.MakeXYWH(-80, -272, 160, 46), P((40, 26, 16), a))
        for sg in (-1, 1):
            fl = skia.Path(); fl.moveTo(sg * 70, -250); fl.lineTo(sg * (70 + 60 * o), -300 + 20 * o); fl.lineTo(sg * (20 + 40 * o), -280); fl.close()
            c.drawPath(fl, P(tuple(max(0, v - 15) for v in rgb), a))
        c.drawOval(skia.Rect.MakeXYWH(-64, -266, 128, 30), P((214, 180, 110), a * (1 - glow)))
    if glow > 0:
        radial(c, 0, -280, 300, (255, 220, 140), 0.55 * glow * a)
    c.restore()


def gold_cup(c, x, y, s, a=1.0, glow=1.0, t=0.0):
    """The king's measuring cup, glowing gold."""
    if a <= 0:
        return
    radial(c, x, y - 30 * s, 260 * s, (255, 214, 120), 0.5 * glow * a)
    c.save(); c.translate(x, y); c.rotate(4 * math.sin(t * 1.5)); c.translate(-x, -y)
    cup(c, x, y, s, a, glow)
    c.drawOval(skia.Rect.MakeXYWH(x - 70 * s, y - 132 * s, 140 * s, 24 * s), P((236, 200, 110), a))
    c.restore()
    for k in range(6):
        ang = t * 0.9 + k * 1.05
        sx = x + math.cos(ang) * 120 * s; sy = y - 40 * s + math.sin(ang) * 70 * s
        c.drawCircle(sx, sy, 4 * s, P((255, 240, 190), 0.7 * a * glow))


def gate(c, cx, base, w, h, t, a=1.0, glow=0.6):
    """A city gate arch in mud brick with a warm opening."""
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 160, base - h - 160, cx + w / 2 + 160, base), P((150, 112, 78), a))
    for r in range(10):
        for k in range(8):
            off = 40 if r % 2 else 0
            c.drawRect(skia.Rect.MakeXYWH(cx - w / 2 - 160 + k * 90 + off, base - h - 160 + r * (h + 160) / 10, 84, (h + 160) / 10 - 6), P((120, 88, 60), 0.3 * a, stroke=3))
    op = skia.Path(); op.moveTo(cx - w / 2, base); op.lineTo(cx - w / 2, base - h * 0.7); op.quadTo(cx, base - h * 1.15, cx + w / 2, base - h * 0.7); op.lineTo(cx + w / 2, base); op.close()
    c.drawPath(op, P((40, 26, 18), a))
    c.drawPath(op, P((255, 200, 130), 0.55 * glow * a))
    c.drawRect(skia.Rect.MakeLTRB(cx - w / 2 - 170, base - h - 180, cx + w / 2 + 170, base - h - 150), P(GOLD, 0.4 * a))



# ------------------------------------------------------------- new pieces (Part 9)
def tear_drops(c, x, y, t, a=1.0):
    """Slow falling drops of light under the father's light: grief, never a face."""
    for k in range(5):
        ph = (t * 0.45 + k * 0.2) % 1.0
        yy = y + 40 + ph * 360
        c.drawCircle(x - 24 + (k % 2) * 48, yy, 7, P((210, 226, 255), a * (1 - ph) * 0.8))
        radial(c, x - 24 + (k % 2) * 48, yy, 30, (200, 220, 255), 0.25 * a * (1 - ph))


def pale_light(c, x, y, r, t, pale=1.0):
    """The father's light, cooled toward white-blue as grief deepens."""
    radial(c, x, y, r * 4.2, (200, 214, 255), 0.35 * pale)
    light(c, x, y, r, t, 1.0)
    c.drawOval(skia.Rect.MakeXYWH(x - r * 0.9, y - r * 1.3, r * 1.8, r * 2.6), P((226, 234, 255), 0.35 * pale, blur=14))


def lone_staff(c, x, base, a=1.0, glow=0.0):
    """One staff planted upright in the sand: the eldest brother who stayed behind."""
    if glow > 0:
        radial(c, x, base - 200, 220, (255, 220, 150), 0.3 * glow * a)
    pth = skia.Path(); pth.moveTo(x, base); pth.lineTo(x + 4, base - 380); pth.quadTo(x + 34, base - 414, x + 44, base - 380)
    c.drawPath(pth, P((96, 64, 40), a, stroke=10))
    c.drawOval(skia.Rect.MakeXYWH(x - 50, base - 10, 100, 24), P((0, 0, 0), 0.3 * a, blur=8))

# ------------------------------------------------------------- new pieces (Part 10)
def scent(c, t, x0, y0, x1, y1, g):
    """A drifting ribbon of warm motes from the caravan to the father's tent: the scent, never a person."""
    for k in range(26):
        ph = (t * 0.12 + k / 26.0) % 1.0
        x = x0 + (x1 - x0) * ph; y = y0 + (y1 - y0) * ph - math.sin(ph * math.pi) * 160 + math.sin(t * 1.4 + k) * 14
        a = g * math.sin(ph * math.pi)
        radial(c, x, y, 34, (255, 226, 170), 0.35 * a)
        c.drawCircle(x, y, 3.5, P((255, 240, 205), 0.8 * a))


def father_light(c, x, y, r, t, heal):
    """Yaqub (AS): pale white-blue while grieving, turning warm gold as his sight returns (heal 0..1)."""
    pale_light(c, x, y, r, t, 1.0 - heal)
    if heal > 0:
        radial(c, x, y, r * 6, (255, 214, 140), 0.45 * heal)
        light(c, x, y, r * (1 + 0.15 * heal), t, heal)


def ark(c, x, base, s, a=1.0):
    """A plain wooden ark on calm water, no figures."""
    c.save(); c.translate(x, base); c.scale(s, s)
    h = skia.Path(); h.moveTo(-300, -90); h.lineTo(300, -90); h.lineTo(240, 30); h.lineTo(-240, 30); h.close()
    c.drawPath(h, P((86, 58, 38), a))
    for k in range(3):
        c.drawLine(-270 + k * 10, -60 + k * 30, 270 - k * 10, -60 + k * 30, P((60, 40, 26), 0.7 * a, stroke=4))
    c.drawRect(skia.Rect.MakeXYWH(-150, -200, 300, 110), P((104, 72, 46), a))
    r = skia.Path(); r.moveTo(-180, -200); r.lineTo(0, -270); r.lineTo(180, -200); r.close()
    c.drawPath(r, P((70, 48, 32), a))
    c.drawRect(skia.Rect.MakeXYWH(-26, -170, 52, 60), P((255, 210, 140), 0.7 * a))
    c.restore()


def sea(c, y0, t, a=1.0):
    lin(c, (0, y0, W, H), [(0, (30, 46, 72)), (1, (8, 14, 24))])
    for r in range(9):
        y = y0 + 30 + r * 52
        p = skia.Path(); p.moveTo(-40, y)
        for j in range(24):
            xx = -40 + j * 50
            p.lineTo(xx, y + math.sin(t * 1.2 + j * 0.7 + r) * (4 + r))
        c.drawPath(p, P((120, 150, 190), 0.12 * a, stroke=3))



# ------------------------------------------------------------- new pieces (Nuh Part 1)
MUD = (150, 112, 82)


def hut(c, x, base, s, t, lit=1.0, shut=0.0, cloth=0.0, a=1.0, rgb=MUD):
    """A flat-roofed mud house; shut (0..1) closes its door, cloth (0..1) drapes a curtain over its window."""
    c.save(); c.translate(x, base); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-170, -20, 340, 40), P((0, 0, 0), 0.3 * a, blur=10))
    c.drawRect(skia.Rect.MakeXYWH(-140, -240, 280, 240), P(rgb, a))
    lin(c, (-140, -240, 140, 0), [(0, (255, 230, 190, int(40 * a))), (1, (40, 26, 18, int(110 * a)))])
    c.drawRect(skia.Rect.MakeXYWH(-160, -262, 320, 28), P(tuple(int(v * 0.75) for v in rgb), a))
    for k in range(5):
        c.drawCircle(-130 + k * 65, -248, 9, P(tuple(int(v * 0.55) for v in rgb), a))
    # window
    c.drawRect(skia.Rect.MakeXYWH(40, -190, 64, 60), P((255, 206, 130), 0.85 * lit * a))
    radial(c, 72, -160, 90, (255, 200, 120), 0.25 * lit * a)
    if cloth > 0:
        cp = skia.Path(); cp.moveTo(34, -196); cp.lineTo(110, -196)
        cp.lineTo(110, -196 + 72 * cloth); cp.quadTo(72, -186 + 80 * cloth, 34, -196 + 72 * cloth); cp.close()
        c.drawPath(cp, P((92, 52, 46), a))
    # door
    c.drawRect(skia.Rect.MakeXYWH(-90, -150, 80, 150), P((255, 200, 120), 0.8 * lit * a))
    dw = 80 * clamp(shut)
    c.drawRect(skia.Rect.MakeXYWH(-90, -150, dw, 150), P((80, 50, 32), a))
    c.restore()


def village(c, t, base, lit=1.0, shut=0.0, cloth=0.0, a=1.0, s=1.0):
    for k, (x, dy, sc) in enumerate([(120, -60, 0.6), (330, -90, 0.55), (560, -70, 0.62), (790, -96, 0.52), (980, -64, 0.6),
                                     (220, 40, 0.85), (520, 60, 0.9), (850, 40, 0.85)]):
        sk = clamp(shut * 1.6 - k * 0.08); ck = clamp(cloth * 1.6 - k * 0.08)
        hut(c, x, base + dy * s, sc * s, t, lit * (1 - 0.6 * sk), sk, ck, a)


def idol(c, x, base, h, w, a=1.0, glow=0.0):
    """A plain carved standing stone: no face, no figure."""
    c.save(); c.translate(x, base)
    c.drawOval(skia.Rect.MakeXYWH(-w, -16, 2 * w, 32), P((0, 0, 0), 0.4 * a, blur=10))
    p = skia.Path(); p.moveTo(-w / 2, 0); p.lineTo(-w * 0.42, -h * 0.9); p.quadTo(0, -h * 1.05, w * 0.42, -h * 0.9); p.lineTo(w / 2, 0); p.close()
    c.drawPath(p, P((92, 80, 74), a))
    lin(c, (-w / 2, -h, w / 2, 0), [(0, (255, 190, 120, int(70 * glow * a))), (1, (20, 14, 12, int(120 * a)))])
    for k in range(3):
        c.drawLine(-w * 0.4, -h * (0.25 + k * 0.2), w * 0.4, -h * (0.25 + k * 0.2), P((60, 50, 46), 0.6 * a, stroke=4))
    c.drawRect(skia.Rect.MakeXYWH(-w * 0.65, -24, w * 1.3, 24), P((70, 60, 56), a))
    c.restore()


def fire(c, x, base, s, t, a=1.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    radial(c, 0, -60, 360, (255, 150, 70), 0.45 * a)
    for k in range(5):
        ph = t * 6 + k * 1.3
        f = skia.Path(); xx = (k - 2) * 22
        f.moveTo(xx - 30, 0); f.cubicTo(xx - 40, -60, xx + 10 * math.sin(ph), -100 - 30 * math.sin(ph * 0.7), xx, -150 - 20 * math.sin(ph))
        f.cubicTo(xx + 20, -90, xx + 40, -50, xx + 30, 0); f.close()
        c.drawPath(f, P((255, 150 + 20 * k, 70), 0.75 * a))
    for k in range(4):
        c.drawLine(-70 + k * 40, 0, -40 + k * 30, -24, P((70, 44, 28), a, stroke=12))
    c.restore()


def planks(c, x, base, s, a=1.0):
    """A stack of cut timber."""
    c.save(); c.translate(x, base); c.scale(s, s)
    for r in range(5):
        for k in range(4 - r % 2):
            xx = -180 + k * 110 + (r % 2) * 55
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx, -40 - r * 36, 104, 32), 8, 8), P((130 - r * 6, 88, 54), a))
            c.drawCircle(xx + 10, -24 - r * 36, 9, P((176, 130, 84), a))
    c.restore()


def hull_frame(c, x, base, s, g, a=1.0):
    """The bare ribs of a ship beginning on land; g (0..1) is how much is built."""
    c.save(); c.translate(x, base); c.scale(s, s)
    c.drawLine(-360, 0, 360, 0, P((96, 64, 40), a, stroke=22))
    n = 9
    for k in range(n):
        gk = clamp(g * (n + 2) / n - k / n)
        if gk <= 0:
            continue
        xx = -320 + k * 80
        hh = 320 - abs(k - 4) * 30
        p = skia.Path(); p.moveTo(xx, 0); p.quadTo(xx - 40, -hh * 0.5 * gk, xx - 20, -hh * gk)
        c.drawPath(p, P((120, 82, 50), a, stroke=14))
    c.restore()


def mountain(c, y0, rgb, a=1.0):
    p = skia.Path(); p.moveTo(-60, H + 40); p.lineTo(-60, y0 + 160); p.lineTo(260, y0 - 60); p.lineTo(420, y0 + 40)
    p.lineTo(700, y0 - 160); p.lineTo(1140, y0 + 180); p.lineTo(1140, H + 40); p.close()
    c.drawPath(p, P(rgb, a))


def day_night(c, t, k):
    """k in 0..1 cycles noon to midnight; the sky blends, the sun sets and the moon rises."""
    day = 0.5 + 0.5 * math.cos(k * 2 * math.pi)
    top = tuple(int(14 + (70 - 14) * day) for _ in range(1)) and (int(14 + 56 * day), int(16 + 104 * day), int(40 + 150 * day))
    bot = (int(40 + 200 * day), int(30 + 170 * day), int(50 + 110 * day))
    sky(c, top, ((top[0] + bot[0]) // 2, (top[1] + bot[1]) // 2, (top[2] + bot[2]) // 2), bot)
    stars(c, t, 1 - day, 900)
    ang = k * 2 * math.pi
    sun(c, 540 + 420 * math.sin(ang), 1000 - 620 * math.cos(ang), 56, clamp(day * 1.4))
    moon(c, 540 - 420 * math.sin(ang), 1000 + 620 * math.cos(ang), 44, top, clamp((1 - day) * 1.4))

# ------------------------------------------------------------- new pieces (Nuh Part 2)
FOAM = (226, 236, 244)


def oven(c, x, base, s, t, g, a=1.0):
    """A clay bread oven (tannur); g (0..1) is how hard the water gushes out of it."""
    c.save(); c.translate(x, base); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-200, -24, 400, 48), P((0, 0, 0), 0.35 * a, blur=12))
    p = skia.Path(); p.moveTo(-170, 0); p.cubicTo(-190, -160, -120, -300, -70, -320); p.lineTo(70, -320)
    p.cubicTo(120, -300, 190, -160, 170, 0); p.close()
    c.drawPath(p, P((156, 104, 70), a))
    c.save(); c.clipPath(p, doAntiAlias=True)
    lin(c, (-190, -320, 190, 0), [(0, (255, 210, 160, int(50 * a))), (1, (50, 28, 18, int(120 * a)))])
    c.restore()
    c.drawOval(skia.Rect.MakeXYWH(-80, -340, 160, 44), P((50, 30, 22), a))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(-50, -120, 100, 90), 40, 40), P((40, 24, 16), a))
    if g > 0:
        for k in range(14):                                                  # a fountain of water from the mouth
            ph = k * 0.45 + t * 3
            hgt = (380 + 120 * math.sin(ph)) * g
            sp = (k - 6.5) * 26 * (0.6 + 0.4 * g)
            w = skia.Path(); w.moveTo(0, -330); w.quadTo(sp * 0.4, -330 - hgt, sp * 1.6, -330 - hgt * 0.35 + 340 * g)
            c.drawPath(w, P((150, 190, 225), 0.55 * a * g, stroke=14, blur=2))
        for k in range(30):
            ph = (t * 1.3 + k * 0.137) % 1.0
            dx = (k - 15) * 22 + math.sin(k) * 30
            c.drawCircle(dx * (0.4 + ph), -330 - 420 * g * math.sin(ph * math.pi), 5 + 3 * (k % 3), P(FOAM, 0.6 * a * g))
        radial(c, 0, -360, 300, (170, 210, 240), 0.35 * g * a)
    c.restore()


def flood(c, level, t, a=1.0, rgb=(40, 70, 100)):
    """Water rising across the ground up to y = level."""
    if level >= H:
        return
    lin(c, (0, level, W, H), [(0, rgb), (1, (8, 16, 28))])
    for r in range(8):
        y = level + 10 + r * 46
        p = skia.Path(); p.moveTo(-40, y)
        for j in range(26):
            p.lineTo(-40 + j * 46, y + math.sin(t * 1.6 + j * 0.8 + r) * (5 + r))
        c.drawPath(p, P((150, 180, 210), 0.14 * a, stroke=3))


def big_waves(c, y0, t, amp, a=1.0, ph=0.0, rgb=(26, 44, 70)):
    """Waves like mountains: tall dark swells with pale crests that roll across the frame."""
    for r, (dy, sc, sh) in enumerate([(-80, 0.7, 0.6), (60, 1.0, 0.85), (220, 1.25, 1.0)]):
        p = skia.Path(); p.moveTo(-80, H + 60)
        crest = skia.Path()
        for j in range(0, 1241, 20):
            x = -80 + j
            y = y0 + dy - amp * sc * (0.55 + 0.45 * math.sin(x / 210 + t * 0.9 * (1 + r * 0.2) + ph + r * 1.7)) \
                - amp * 0.25 * sc * math.sin(x / 90 + t * 1.7 + r)
            p.lineTo(x, y)
            (crest.moveTo if j == 0 else crest.lineTo)(x, y)
        p.lineTo(1160, H + 60); p.close()
        col_ = tuple(int(v * sh) for v in rgb)
        c.drawPath(p, P(col_, a))
        c.drawPath(crest, P(FOAM, 0.35 * a * sh, stroke=10, blur=3))
        lin(c, (0, y0 + dy - amp * sc, W, y0 + dy + 200), [(0, (120, 160, 200, int(40 * a))), (1, (0, 0, 0, 0))])


def storm(c, t, g):
    """Heavy dark clouds and slanting rain."""
    for k in range(7):
        x = (k * 210 + t * 22) % 1500 - 200
        radial(c, x, 140 + (k % 3) * 70, 360, (30, 34, 48), 0.65 * g, blend=skia.BlendMode.kSrcOver)
    for k in range(140):
        x = (k * 61.7 + t * 900) % 1300 - 150
        y = (k * 137.3 + t * 1500) % (H + 200) - 100
        c.drawLine(x, y, x - 26, y + 70, P((180, 200, 225), 0.22 * g, stroke=2.5))


def ship(c, x, base, s, t, a=1.0, rock=0.0, glow=0.7):
    """The ark (shared piece), rocking with the sea; its window glows."""
    c.save(); c.translate(x, base); c.rotate(rock * math.sin(t * 1.3)); c.translate(-x, -base)
    ark(c, x, base, s, a)
    radial(c, x, base - 140 * s, 120 * s, (255, 210, 140), glow * a)
    c.restore()


def ramp(c, x0, y0, x1, y1, a=1.0):
    p = skia.Path(); p.moveTo(x0, y0); p.lineTo(x1, y1); p.lineTo(x1, y1 + 22); p.lineTo(x0, y0 + 22); p.close()
    c.drawPath(p, P((110, 76, 48), a))
    for k in range(8):
        u = k / 8
        xx = x0 + (x1 - x0) * u; yy = y0 + (y1 - y0) * u
        c.drawLine(xx, yy, xx + 4, yy + 22, P((70, 48, 30), 0.7 * a, stroke=3))


def sheep(c, x, base, s, a=1.0, rgb=(226, 214, 196)):
    c.save(); c.translate(x, base); c.scale(s, s)
    for lx in (-40, -20, 24, 42):
        c.drawLine(lx, -30, lx, 20, P((60, 46, 40), a, stroke=8))
    for k in range(5):
        c.drawCircle(-44 + k * 22, -60 + (k % 2) * 10, 34, P(rgb, a))
    c.drawOval(skia.Rect.MakeXYWH(52, -86, 46, 34), P((70, 56, 50), a))
    c.restore()


def pair_line(c, t, g, path_pts, a=1.0):
    """Animals going aboard two by two along the ramp; g (0..1) is progress."""
    kinds = [("bird", 0.0), ("sheep", 0.12), ("cow", 0.27), ("camel", 0.44), ("sheep", 0.6)]
    (x0, y0), (x1, y1) = path_pts
    for kind, off in kinds:
        u = clamp(g * 1.6 - off)
        if u <= 0 or u >= 1:
            continue
        xx = x0 + (x1 - x0) * u; yy = y0 + (y1 - y0) * u
        fa = a * clamp((1 - u) / 0.12) * clamp(u / 0.08)
        for d in (0, 1):
            ox = -70 * d; oy = 8 * d
            if kind == "bird":
                bird(c, xx + ox, yy - 140 + oy - 20 * math.sin(t * 2 + d), 1.0, t, d, fa)
            elif kind == "sheep":
                sheep(c, xx + ox, yy + oy, 0.55, fa)
            elif kind == "cow":
                cow(c, xx + ox, yy - 40 + oy, 0.45, (120, 86, 62), fa)
            else:
                camel(c, xx + ox, yy + oy, 0.45, (110, 80, 56), fa, t, d)


def hilltop(c, x, base, w, h, rgb, a=1.0):
    p = skia.Path(); p.moveTo(x - w / 2, base); p.cubicTo(x - w * 0.3, base - h * 0.6, x - w * 0.12, base - h, x, base - h)
    p.cubicTo(x + w * 0.12, base - h, x + w * 0.3, base - h * 0.6, x + w / 2, base); p.close()
    c.drawPath(p, P(rgb, a))


def end_card(c, t, tf, line1, line2):
    d = ease(clamp((t - tf + 0.6) / 0.8))
    if d <= 0:
        return d
    c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
    star_orn(c, 540, 960, 66, t, d)
    text(c, line1, 540, 1170 + 30 * (1 - d), 150, TF_COND, GOLD, d, 0.04)
    f = skia.Font(TF_COND, 96)
    bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
    c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
    text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
    text(c, line2, 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.4) / 0.4), 0.2)
    return d


# ------------------------------------------------------------- scenes
DIM = [(0, (6, 8, 16, 0)), (0.45, (6, 8, 16, 150)), (1, (6, 8, 16, 0))]


def s1_hook(c, t, u):
    sky(c, (40, 34, 70), (190, 120, 90), (236, 176, 120))
    sun(c, 860, 1020, 58, 0.8)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    hills(c, 1160, (110, 80, 68), 60, 0.4, 0.95)
    ground(c, 1280, (170, 124, 86), (70, 50, 38))
    hull_frame(c, 560, 1640, 1.2, 0.55 + 0.25 * ease(u))
    planks(c, 170, 1720, 0.75)
    light(c, 880, 1480, 42, t, 1.0)                                    # Nuh (AS), at work
    rays(c, 880, 1480, 0.4, t)
    for k in range(3):                                                 # the chiefs passing by: only their lanterns
        x = -120 + ((t * 120 + k * 230) % 1400)
        lantern(c, x, 1300 + 18 * math.sin(t * 5 + k), 0.9, t, 0.9)
    motes(c, t, (255, 220, 170), a=0.35)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET NUH  ·  PART 2", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.0, B[1] + 0.2, "THEY MOCKED", "THE SHIP", s1=120, s2=170)
    lab(c, "HUD 11:38", t, 3.1, B[1] + 0.2)


def s2_none(c, t, u):
    bg = (10, 12, 30)
    sky(c, bg, (30, 30, 60), (60, 46, 56))
    stars(c, t, 0.8, 1000)
    moon(c, 260, 640, 40, bg, 0.8)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 20 * u, 30 * u, 1.0)
    hills(c, 1200, (36, 32, 48), 40, 1.1, 1.0)
    ground(c, 1300, (64, 52, 50), (22, 18, 18))
    village(c, t, 1700, 0.5, 1.0, 0.6, s=1.0)
    hull_frame(c, 540, 1460, 0.6, 0.9, 0.8)
    light(c, 540, 1240, 40, t, 1.0)                                    # Nuh (AS)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[1] + 0.2, B[2] + 0.2, "NO ONE ELSE", "WILL BELIEVE", s1=120, s2=150)
    lab(c, "HUD 11:36", t, B[1] + 0.3, B[2] + 0.2)


def s3_oven(c, t, u):
    g = ease(clamp((t - wt(3, "oven")) / 0.9))
    sky(c, (20, 22, 34), (46, 50, 66), (80, 70, 70))
    storm(c, t, 0.4 + 0.6 * g)
    c.save(); cam(c, 1.05 + 0.12 * ease(u), 0, 40 * u, 1.0)
    ground(c, 1240, (90, 70, 58), (30, 24, 22))
    oven(c, 540, 1660, 1.15, t, g)
    flood(c, 1900 - 160 * g, t, g)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[2] + 0.2, wt(3, "oven") - 0.1, "ALLAH'S", "COMMAND CAME", s1=110, s2=150)
    bigtext(c, t, wt(3, "oven"), B[3] + 0.2, "THE OVEN", "GUSHED OVER", s1=120, s2=160, c2=(190, 220, 245))
    lab(c, "HUD 11:40", t, B[2] + 0.3, B[3] + 0.2)


def s4_pairs(c, t, u):
    sky(c, (24, 28, 44), (70, 70, 86), (110, 96, 92))
    storm(c, t, 0.45)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), -20 * u, 30 * u, 1.0)
    hills(c, 1160, (50, 50, 60), 50, 0.2, 1.0)
    ground(c, 1300, (90, 74, 62), (34, 28, 26))
    ship(c, 700, 1420, 1.05, t, 1.0, 0.0, 0.6)
    ramp(c, 60, 1780, 560, 1440)
    g = clamp((t - B[3]) / (wt(4, "Only") - B[3] + 0.6))
    pair_line(c, t, g, ((80, 1770), (560, 1440)))
    light(c, 880, 1150, 36, t, 1.0)                                    # Nuh (AS), on the deck
    flood(c, 1880, t, 0.8)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[3] + 0.2, wt(4, "Only") - 0.1, "TWO OF", "EVERY KIND", s1=120, s2=170)
    bigtext(c, t, wt(4, "Only"), B[4] + 0.2, "ONLY A FEW", "BELIEVED", s1=120, s2=170, c2=(255, 232, 180))
    lab(c, "HUD 11:40", t, B[3] + 0.3, B[4] + 0.2)


def s5_sail(c, t, u):
    sky(c, (14, 18, 30), (36, 44, 62), (60, 66, 80))
    storm(c, t, 1.0)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    big_waves(c, 1420, t, 260, 1.0, 0.0, (22, 38, 62))
    yb = 1300 - 160 * math.sin(t * 0.9) - 60 * math.sin(t * 1.7)
    ship(c, 540, yb, 0.9, t, 1.0, 9.0, 0.8)
    light(c, 540, yb - 140, 26, t, 0.9, False)                         # Nuh (AS), aboard
    big_waves(c, 1640, t, 200, 0.95, 2.0, (16, 30, 52))
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[4] + 0.2, B[5] + 0.2, "WAVES LIKE", "MOUNTAINS", s1=120, s2=180)
    lab(c, "HUD 11:42", t, B[4] + 0.3, B[5] + 0.2)


def s6_son(c, t, u):
    sky(c, (16, 20, 34), (40, 48, 66), (70, 74, 86))
    storm(c, t, 0.7)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    hilltop(c, 860, 1500, 700, 420, (40, 40, 48))
    small_light(c, 860, 1080, t, 0.95)                                 # the son: a small lamp on the mountain
    big_waves(c, 1500, t, 120, 1.0, 1.0, (24, 40, 62))
    ship(c, 300, 1500, 0.7, t, 1.0, 5.0, 0.8)
    light(c, 300, 1400, 30, t, 1.0, False)                             # Nuh (AS)
    big_waves(c, 1700, t, 90, 0.95, 3.0, (16, 30, 50))
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    ti = L[7]; te = wt(7, "Today")
    bigtext(c, t, B[5] + 0.2, ti - 0.1, "“O MY SON,", "COME ABOARD”", s1=110, s2=150)
    bigtext(c, t, ti, te - 0.1, "“I WILL TAKE REFUGE", "ON A MOUNTAIN”", s1=96, s2=140, c2=(200, 210, 230))
    bigtext(c, t, te, B[6] + 0.2, "“NONE IS SAFE TODAY,", "EXCEPT WHOM HE SHOWS MERCY”", s1=84, s2=74, c2=(255, 232, 180))
    lab(c, "HUD 11:42-43", t, B[5] + 0.3, B[6] + 0.2)


def s7_between(c, t, u):
    sky(c, (12, 14, 24), (30, 36, 52), (50, 56, 70))
    storm(c, t, 0.9)
    g = ease(clamp((t - B[6]) / max(0.5, B[7] - B[6] - 0.3)))
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    hilltop(c, 860, 1500, 700, 420, (36, 36, 44))
    small_light(c, 860, 1080, t, 0.9 * (1 - g))                        # the lamp fades behind the wave
    big_waves(c, 1700 - 640 * g, t, 200, 1.0, 4.0, (20, 34, 56))
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[6] + 0.2, B[7] + 0.2, "THE WAVES CAME", "BETWEEN THEM", s1=104, s2=150)
    lab(c, "HUD 11:43", t, B[6] + 0.3, B[7] + 0.2)


def s8_judi(c, t, u):
    g = ease(clamp((t - B[7]) / (B[8] - B[7])))
    sky(c, (60, 80, 130), (200, 160, 140), (250, 210, 160))
    sun(c, 300, 1000 - 120 * g, 60, 0.4 + 0.6 * g)
    storm(c, t, 0.7 * (1 - g))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    hilltop(c, 600, 1500, 1100, 380, (70, 76, 70))
    ship(c, 600, 1124 + 30 * (1 - g), 0.8, t, 1.0, 1.5 * (1 - g), 0.7)
    light(c, 600, 1000, 28, t, 1.0, False)                             # Nuh (AS)
    flood(c, 1260 + 520 * g, t, 1.0, (50, 80, 110))
    rays(c, 600, 1100, g, t)
    motes(c, t, (255, 230, 180), a=0.4 * g)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    tj = wt(9, "The")
    bigtext(c, t, B[7] + 0.2, tj - 0.1, "“O EARTH,", "SWALLOW YOUR WATER”", s1=110, s2=120)
    bigtext(c, t, tj, B[8] + 0.2, "IT RESTED", "ON AL-JUDI", s1=120, s2=170, c2=(255, 232, 180))
    lab(c, "HUD 11:44", t, B[7] + 0.3, B[8] + 0.2)


def s9_next(c, t, u):
    bg = (10, 12, 30)
    lin(c, (0, 0, W, H), [(0, bg), (1, (40, 40, 60))])
    stars(c, t, 0.9, 1100)
    g = ease(clamp((t - B[8]) / 1.5))
    radial(c, 760, 560, 160, (255, 240, 200), 0.7 * g)
    star_orn(c, 760, 560, 26, t, g)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    dunes(c, 1400, (50, 40, 46), 0.3, 50)
    ground(c, 1500, (60, 48, 46), (20, 16, 16))
    light(c, 420, 1460, 34, t, 1.0)                                    # Ibrahim (AS), looking up
    c.restore()
    tf = wt(10, "Follow")
    a = clamp((t - B[8] - 0.2) / 0.4) * clamp((tf - 0.6 - t) / 0.4)
    if a > 0:
        text(c, "NEXT", 540, 380, 110, TF_COND, CREAM, a, 0.08)
        text(c, "PROPHET IBRAHIM", 540, 520, 140, TF_COND, GOLD, a, 0.06)
    if end_card(c, t, tf, "IBRAHIM", "A NEW STORY  ·  COMING NEXT") <= 0:
        lab(c, "AL-AN'AM 6:76", t, B[8] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_none, s3_oven, s4_pairs, s5_sail, s6_son, s7_between, s8_judi, s9_next]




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
                            "-c:v", "libx264", "-preset", "ultrafast", "-threads", "1", "-crf", "20", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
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

