"""Yusuf Part 7, illustrated: Over the Treasures (12:50-58). No people drawn; Yusuf (AS) is a glowing light only.
The king is an empty throne; the women are seven small lamps by a dish of citrons with knives laid down; the wife of al-Aziz is one lamp;
the messenger is a lantern; the brothers are staffs and laden camels at the storehouse gate.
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



B = [0.0, L[2] - 0.15, L[4] - 0.15, L[6] - 0.15, L[8] - 0.15, L[10] - 0.15, L[11] - 0.15, L[12] - 0.15, DUR]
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


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    cell(c, t)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    window_bars(c, 380, 700, 300, 240, t, 0.8)
    op = ease(clamp((t - 0.2) / 1.2))
    cell_door(c, 820, 1620, 300, 640, t, shut=1 - 0.8 * op, glow=op)
    lantern(c, 820, 1330, 1.15, t, op)                               # the king's messenger
    motes(c, t, (220, 220, 255), a=0.3)
    light(c, 380, 1430, 44, t, 1.0)                                  # Yusuf (AS), staying put
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUSUF  ·  PART 7", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.0, B[1] + 0.2, "HE WOULD NOT", "LEAVE. NOT YET", s1=110, s2=140)
    lab(c, "YUSUF 12:50", t, 3.1, B[1] + 0.2)


def s2_ask(c, t, u):
    hall(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    throne(c, 540, 1700, 0.8, 0.9)
    lamp(c, 230, 1560, 0.8, t); lamp(c, 850, 1560, 0.8, t)
    g = ease(clamp((t - wt(2, "women") + 0.3) / 1.0))
    citron_dish(c, 540, 1080, 1.3, g, glow=g)
    mv = ease(clamp((t - B[1]) / 2.4))
    lantern(c, -80 + 360 * mv, 1420, 1.1, t, 1.0)                    # the messenger returns
    c.restore()
    bigtext(c, t, B[1] + 0.2, L[3] - 0.1, "ASK ABOUT", "THE WOMEN", s1=110, s2=160)
    bigtext(c, t, L[3] + 0.05, B[2] + 0.2, "“MY LORD KNOWS", "THEIR PLAN”", s1=104, s2=150)
    lab(c, "YUSUF 12:50", t, B[1] + 0.3, B[2] + 0.2)


def s3_women(c, t, u):
    hall(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    throne(c, 540, 1300, 0.7, 0.85)
    for k in range(7):                                               # the women, never drawn
        x = 150 + k * 130
        g = ease(clamp((t - B[2] - 0.2 - k * 0.12) / 0.6))
        lamp(c, x - 30, 1560 + 30 * math.sin(k * 1.3), 0.8, t, a=g, glow=g)
    c.restore()
    bigtext(c, t, B[2] + 0.2, L[5] - 0.1, "“WHAT", "HAPPENED?”", s1=110, s2=170)
    bigtext(c, t, L[5] + 0.05, B[3] + 0.2, "“WE KNOW NO", "EVIL ABOUT HIM”", s1=104, s2=130)
    lab(c, "YUSUF 12:51", t, B[2] + 0.3, B[3] + 0.2)


def s4_truth(c, t, u):
    lin(c, (0, 0, W, H), [(0, (20, 16, 30)), (1, (60, 42, 40))])
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    for x in (140, 940):
        column(c, x, 600, 1900, 110, t, 0.6)
    lin(c, (0, 1560, W, H), [(0, (96, 70, 48)), (1, (40, 30, 22))])
    rv = ease(clamp((t - wt(6, "truth")) / 1.6))
    rays(c, 540, 1500, rv, t)
    tilt = 0.35 * (1 - rv)
    balance(c, 540, 820, t, tilt, 1.0)
    lamp(c, 230, 1640, 0.8, t)                                       # the wife of al-Aziz, one lamp
    lt = ease(clamp((t - L[7] + 0.3) / 0.8))
    if lt > 0:
        light(c, 800, 1500, 40, t, lt)                               # Yusuf (AS), cleared
    c.restore()
    bigtext(c, t, B[3] + 0.2, L[7] - 0.1, "“THE TRUTH IS", "CLEAR NOW”", s1=104, s2=160)
    bigtext(c, t, L[7] + 0.05, B[4] + 0.2, "“AND HE IS", "TRUTHFUL”", s1=110, s2=170)
    lab(c, "YUSUF 12:51", t, B[3] + 0.3, B[4] + 0.2)


def s5_king(c, t, u):
    hall(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    throne(c, 540, 1520, 0.75, 0.9)
    lamp(c, 200, 1600, 0.8, t); lamp(c, 880, 1600, 0.8, t)
    mv = ease(clamp((t - B[4] - 0.2) / 2.6))
    light(c, 540, 1950 - 250 * mv, 44, t, 0.4 + 0.6 * mv)            # Yusuf (AS) brought before the throne
    g = ease(clamp((t - L[9]) / 0.8))
    radial(c, 540, 1700, 520, (255, 220, 150), 0.3 * g)
    motes(c, t, (255, 220, 160), a=0.4 * g)
    c.restore()
    bigtext(c, t, B[4] + 0.2, L[9] - 0.1, "“BRING HIM", "TO ME”", s1=110, s2=170)
    bigtext(c, t, L[9] + 0.05, B[5] + 0.2, "ESTABLISHED", "AND TRUSTED", s1=110, s2=150)
    lab(c, "YUSUF 12:54", t, B[4] + 0.3, B[5] + 0.2)


def s6_stores(c, t, u):
    sky(c, (110, 160, 210), (230, 210, 160), (236, 196, 136), y1=1000)
    sun(c, 860, 820, 60, 1.0)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    hills(c, 1060, (170, 140, 96), 40, 0.8)
    ground(c, 1100, (200, 160, 110), (140, 100, 66))
    fill = ease(clamp((t - B[5] - 0.3) / 3.6))
    for k, x in enumerate((210, 540, 870)):
        granary(c, x, 1640 + (k % 2) * 60, 0.55, 0.1 + 0.85 * clamp(fill * 1.3 - k * 0.15), t)
    for x in (120, 380, 700, 960):
        sheaf(c, x, 1880, 0.6, 1.0)
    light(c, 540, 1090, 40, t, 1.0)                                  # Yusuf (AS) over the stores
    c.restore()
    lin(c, (0, 180, W, 820), [(0, (6, 8, 16, 0)), (0.45, (6, 8, 16, 150)), (1, (6, 8, 16, 0))])
    bigtext(c, t, B[5] + 0.2, wt(10, "knowing") - 0.1, "OVER THE", "STOREHOUSES", s1=110, s2=160)
    bigtext(c, t, wt(10, "knowing"), B[6] + 0.2, "A KNOWING", "GUARDIAN", s1=110, s2=170)
    lab(c, "YUSUF 12:55", t, B[5] + 0.3, B[6] + 0.2)


def s7_land(c, t, u):
    sky(c, (60, 80, 140), (240, 170, 110), (250, 200, 140), y1=1050)
    sun(c, 540, 1000 - 120 * ease(u), 70, 1.0)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    hills(c, 1100, (130, 100, 80), 40, 1.6, 0.9)
    river(c, 1260, 1400, t, (90, 130, 160))
    ground(c, 1400, (150, 150, 80), (80, 90, 50))
    for x, hh in ((90, 520), (230, 440), (860, 480), (990, 540)):
        palm(c, x, 1700, hh, (40, 54, 36), t, x * 0.01)
    granary(c, 540, 1760, 0.5, 0.9, t)
    light(c, 540, 1380, 38, t, 1.0)
    coins_pile(c, 330, 1860, 0.8, ease(clamp((t - wt(11, "reward")) / 0.8)), t)
    sheaf(c, 760, 1880, 0.7, ease(clamp((t - wt(11, "reward")) / 0.8)))
    c.restore()
    lin(c, (0, 120, W, 860), [(0, (10, 8, 20, 0)), (0.45, (10, 8, 20, 215)), (1, (10, 8, 20, 0))])
    bigtext(c, t, B[6] + 0.2, wt(11, "reward") - 0.1, "ESTABLISHED", "IN THE LAND", s1=110, s2=160)
    bigtext(c, t, wt(11, "reward"), B[7] + 0.2, "THE GOOD ARE", "NEVER LOST", s1=110, s2=160, c2=(255, 232, 180))
    lab(c, "YUSUF 12:56", t, B[6] + 0.3, B[7] + 0.2)


def s8_next(c, t, u):
    sky(c, (20, 18, 50), (120, 70, 70), (200, 120, 80))
    sun(c, 860, 1060, 50, 0.6)
    c.save(); cam(c, 1.04 + 0.08 * ease(u), 0, 30 * u, 1.0)
    dunes(c, 1150, (150, 100, 70), 0.3, 50)
    ground(c, 1300, (140, 96, 64), (60, 40, 30))
    granary(c, 790, 1720, 0.6, 0.9, t)
    light(c, 790, 1420, 36, t, 1.0)                                  # Yusuf (AS) who knows them
    mv = ease(clamp((t - B[7]) / 3.2))
    for k in range(3):
        camel(c, -300 + 520 * mv + k * 170, 1800 + k * 20, 0.85, (132, 92, 62), 1.0, t, k, pack=(150, 112, 70))
    staffs(c, 120, 1920, 6, ease(clamp((t - wt(12, "brothers")) / 0.6)) * 0.9)
    c.restore()
    tf = wt(12, "Follow")
    a = clamp((t - B[7] - 0.2) / 0.4) * clamp((wt(12, "They") - t) / 0.4)
    if a > 0:
        text(c, "HIS OWN", 540, 400, 120, TF_COND, CREAM, a, 0.06)
        text(c, "BROTHERS", 540, 530, 150, TF_COND, GOLD, a, 0.06)
    a2 = clamp((t - wt(12, "They") - 0.05) / 0.4) * clamp((tf - 0.6 - t) / 0.4)
    if a2 > 0:
        text(c, "THEY DID NOT", 540, 400, 110, TF_COND, CREAM, a2, 0.06)
        text(c, "KNOW HIM", 540, 530, 150, TF_COND, GOLD, a2, 0.06)
    d = ease(clamp((t - tf + 0.6) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 940, 70, t, d)
        text(c, "PART 8", 540, 1170 + 30 * (1 - d), 200, TF_COND, GOLD, d, 0.04)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "THE BROTHERS RETURN  ·  COMING NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.4) / 0.4), 0.2)
    else:
        lab(c, "YUSUF 12:58", t, B[7] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_ask, s3_women, s4_truth, s5_king, s6_stores, s7_land, s8_next]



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

