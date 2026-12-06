"""Yusuf Part 5, illustrated: Prison (12:33-42). No people drawn; Yusuf (AS) is a glowing light only.
The two young men are only two small oil lamps; dreams are grapes, a cup, bread and birds; the king is never shown.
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



B = [0.0, L[2] - 0.15, L[4] - 0.15, L[5] - 0.15, L[7] - 0.15, L[8] - 0.15, L[10] - 0.15, L[12] - 0.15, DUR]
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


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    cell(c, t)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    window_bars(c, 540, 760, 360, 300, t)
    motes(c, t, (220, 220, 255), a=0.35)
    light(c, 540, 1420, 44, t, 1.0)                               # Yusuf (AS)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUSUF  ·  PART 5", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.0, B[1] + 0.2, "HE CHOSE PRISON", "OVER SIN", s1=110, s2=170)
    lab(c, "YUSUF 12:33-34", t, 3.1, B[1] + 0.2)


def s2_prayer(c, t, u):
    lin(c, (0, 0, W, H), [(0, (14, 14, 36)), (1, (40, 30, 44))])
    stars(c, t, 0.7, ymax=1200)
    g = ease(clamp((t - L[3]) / 1.6))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 30 * u, 1.0)
    for x in (130, 950):
        column(c, x, 800, 1900, 110, t, 0.55)
    smoke(c, t, 0.7 * (1 - g))
    rays(c, 540, 1450, 0.25 + 0.75 * g, t)
    motes(c, t, (255, 236, 190), a=0.3 + 0.4 * g)
    light(c, 540, 1420, 44 + 12 * g, t, 1.0 + 0.3 * g)            # Yusuf (AS), praying
    c.restore()
    bigtext(c, t, B[1] + 0.2, wt(2, "prison") - 0.05, "“MY LORD,”", "", s1=110, s2=170)
    bigtext(c, t, wt(2, "prison"), L[3] - 0.1, "“PRISON IS", "DEARER TO ME”", s1=110, s2=150)
    bigtext(c, t, L[3] + 0.05, B[2] + 0.2, "HIS LORD", "ANSWERED HIM", s1=110, s2=160, c2=GOLD)
    lab(c, "YUSUF 12:33-34", t, B[1] + 0.3, B[2] + 0.2)


def s3_door(c, t, u):
    cell(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    sh = ease(clamp((t - B[2] - 0.6) / 1.6))
    cell_door(c, 540, 1600, 440, 820, t, shut=sh, glow=1 - sh)
    light(c, 540, 1420, 40, t, 0.95)                              # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[2] + 0.2, B[3] + 0.2, "IMPRISONED", "FOR A TIME", s1=110, s2=160, c2=(230, 170, 110))
    lab(c, "YUSUF 12:35", t, B[2] + 0.3, B[3] + 0.2)


def s4_dreams(c, t, u):
    cell(c, t)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 30 * u, 1.0)
    window_bars(c, 540, 700, 300, 240, t, 0.7)
    a1 = ease(clamp((t - B[3] - 0.3) / 0.8))
    small_light(c, 230, 1620, t, a1); small_light(c, 850, 1620, t, a1)
    light(c, 540, 1500, 38, t, 0.95)                              # Yusuf (AS)
    d1 = ease(clamp((t - L[6] + 0.1) / 0.8)); d2 = ease(clamp((t - wt(6, "The") + 0.1) / 0.8))
    if d1 > 0:
        radial(c, 260, 1130, 250, (140, 120, 200), 0.25 * d1)
        grapes(c, 210, 1120, 0.9, d1); cup(c, 340, 1240, 0.7, d1)
    if d2 > 0:
        radial(c, 820, 1130, 250, (140, 120, 200), 0.25 * d2)
        bread(c, 820, 1220, 0.8, d2)
        for k in range(3):
            bird(c, 740 + k * 80, 1060 - 30 * math.sin(t * 2 + k), 0.9, t, k, d2 * clamp((t - wt(6, "birds")) / 0.5 + 0.3))
    c.restore()
    bigtext(c, t, B[3] + 0.2, L[6] - 0.1, "TWO YOUNG MEN,", "TWO DREAMS", s1=110, s2=150)
    bigtext(c, t, L[6] + 0.05, wt(6, "The") - 0.05, "PRESSING GRAPES", "FOR WINE", s1=104, s2=140, c2=(200, 150, 220))
    bigtext(c, t, wt(6, "The"), B[4] + 0.2, "BREAD, AND BIRDS", "EATING FROM IT", s1=104, s2=130, c2=(230, 190, 130))
    lab(c, "YUSUF 12:36", t, B[3] + 0.3, B[4] + 0.2)


def s5_tawhid(c, t, u):
    lin(c, (0, 0, W, H), [(0, (10, 10, 28)), (1, (36, 26, 40))])
    stars(c, t, 0.8, ymax=1400)
    g = ease(clamp((t - wt(7, "Allah,") + 0.2) / 1.4))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 30 * u, 1.0)
    for k in range(9):
        ang = k / 9 * math.tau + t * 0.15
        x = 540 + math.cos(ang) * 330; y = 1150 + math.sin(ang) * 260
        c.drawCircle(x, y, 14, P((170, 150, 130), 0.6 * (1 - g)))
    rays(c, 540, 1150, 0.3 + 0.7 * g, t)
    star_orn(c, 540, 1150, 60 + 30 * g, t, 0.6 + 0.4 * g)
    light(c, 540, 1640, 40, t, 1.0)                               # Yusuf (AS)
    small_light(c, 260, 1760, t, 0.8); small_light(c, 820, 1760, t, 0.8)
    c.restore()
    bigtext(c, t, B[4] + 0.2, wt(7, "Are") - 0.05, "FIRST, HE CALLED", "THEM TO ALLAH", s1=104, s2=140)
    bigtext(c, t, wt(7, "Are"), wt(7, "Allah,") - 0.05, "SEPARATE LORDS?", "", s1=110, s2=150, c2=(180, 160, 140))
    bigtext(c, t, wt(7, "Allah,"), B[5] + 0.2, "OR ALLAH, THE ONE,", "THE PREVAILING", s1=100, s2=150, c2=GOLD)
    lab(c, "YUSUF 12:37-40", t, B[4] + 0.3, B[5] + 0.2)


def s6_meaning(c, t, u):
    cell(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    window_bars(c, 540, 700, 300, 240, t, 0.6)
    g = ease(clamp((t - B[5] - 0.3) / 1.0))
    f = ease(clamp((t - L[9] + 0.1) / 1.4))
    cup(c, 250, 1300, 0.9, 1.0, glow=g)
    small_light(c, 250, 1640, t, 1.0)
    small_light(c, 830, 1640, t, 1.0 - 0.85 * f)
    light(c, 540, 1500, 38, t, 0.95)                              # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[5] + 0.2, L[9] - 0.1, "ONE WILL POUR", "WINE FOR HIS MASTER", s1=104, s2=120, c2=GOLD)
    bigtext(c, t, L[9] + 0.05, wt(9, "matter") - 0.05, "THE OTHER WILL", "BE PUT TO DEATH", s1=104, s2=130, c2=(200, 150, 130))
    bigtext(c, t, wt(9, "matter"), B[6] + 0.2, "THE MATTER", "IS DECREED", s1=110, s2=160)
    lab(c, "YUSUF 12:41", t, B[5] + 0.3, B[6] + 0.2)


def s7_forgot(c, t, u):
    cell(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    op = ease(clamp((t - B[6] - 0.2) / 1.0)) * (1 - ease(clamp((t - L[11] + 0.3) / 1.0)))
    cell_door(c, 780, 1620, 340, 700, t, shut=1 - 0.85 * op, glow=op)
    mv = ease(clamp((t - wt(10, "Mention")) / 1.8))
    if mv < 1:
        small_light(c, 560 + 220 * mv, 1640, t, 1 - mv)           # the freed man, leaving
    yrs = clamp((t - wt(11, "stayed")) / 2.6)
    window_bars(c, 300, 640, 260, 210, t, 0.6)
    radial(c, 300, 1040, 260, (255, 220, 160), 0.25 * clamp(yrs * 3))
    tally(c, 110, 960, int(1 + 11 * yrs), clamp(yrs * 3))
    for k in range(int(1 + 5 * yrs)):
        moon(c, 120 + k * 120, 1200, 30, (60, 48, 42), clamp(yrs * 3))
    light(c, 360, 1450, 38, t, 0.9)                               # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[6] + 0.2, L[11] - 0.1, "“MENTION ME TO", "YOUR MASTER”", s1=104, s2=150)
    bigtext(c, t, L[11] + 0.05, wt(11, "stayed") - 0.05, "BUT SATAN MADE", "HIM FORGET", s1=104, s2=150, c2=(200, 150, 130))
    bigtext(c, t, wt(11, "stayed"), B[7] + 0.2, "SEVERAL YEARS", "IN PRISON", s1=110, s2=150)
    lab(c, "YUSUF 12:42", t, B[6] + 0.3, B[7] + 0.2)


def s8_next(c, t, u):
    sky(c, (6, 8, 24), DUSK, (40, 34, 60))
    stars(c, t, 0.6, ymax=900)
    moon(c, 880, 600, 44, (14, 12, 34), 0.9)
    c.save(); cam(c, 1.04 + 0.08 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1680, (60, 46, 44), (20, 16, 18))
    house(c, 540, 1760, 1.0, t, glow=0.5, door_open=0.4)
    c.restore()
    tf = wt(12, "Follow")
    a = clamp((t - B[7] - 0.2) / 0.4) * clamp((tf - 0.6 - t) / 0.4)
    if a > 0:
        text(c, "THEN THE KING", 540, 400, 120, TF_COND, CREAM, a, 0.06)
        text(c, "SAW A DREAM", 540, 520, 120, TF_COND, GOLD, a, 0.06)
    d = ease(clamp((t - tf + 0.6) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 940, 70, t, d)
        text(c, "PART 6", 540, 1170 + 30 * (1 - d), 200, TF_COND, GOLD, d, 0.04)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "THE KING'S DREAM  ·  COMING NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.4) / 0.4), 0.2)
    else:
        lab(c, "NEXT: YUSUF 12:43", t, B[7] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_prayer, s3_door, s4_dreams, s5_tawhid, s6_meaning, s7_forgot, s8_next]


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

