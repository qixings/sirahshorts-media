"""Yusuf Part 3, illustrated: Sold in Egypt. No people drawn; Yusuf (AS) is a small glowing light only.
The travelers are camels, packs and a lantern; the buyer and his wife are never shown (a house, a doorway, lamps).
  python3 paint_yusuf-part3.py --probe 2,7,...      python3 paint_yusuf-part3.py --out out/paint.mp4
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


B = [0.0, L[2] - 0.15, L[4] - 0.15, L[5] - 0.15, L[6] - 0.15, L[8] - 0.15, L[10] - 0.15, L[12] - 0.15, DUR]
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


def s1_well(c, t, u):
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, -40 * u, 1.0)
    shaft(c, t, 1.0, 0.7)
    light(c, 540, 1560, 40, t, 0.95)                          # Yusuf (AS)
    dn = ease(clamp((t - 1.6) / 2.8))
    ry = -80 + 1250 * dn
    c.drawLine(540, -10, 540, ry, P((220, 200, 160), 0.9, stroke=4))
    bucket(c, 540, ry)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUSUF  ·  PART 3", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.0, B[1] + 0.2, "ALONE IN A WELL,", "A BUCKET CAME DOWN", s1=104, s2=116)
    lab(c, "YUSUF 12:19", t, 3.1, B[1] + 0.2)


def s2_caravan(c, t, u):
    sky(c, (70, 110, 170), (232, 196, 150), (250, 214, 160))
    sun(c, 860, 820, 50, 0.9)
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    dunes(c, HZ + 40, (196, 150, 104), 1.0, 60)
    for k in range(3):
        camel(c, 760 + k * 120 - 40 * u, HZ + 70, 0.32, (120, 84, 60), 0.9, t, k)
    c.restore()
    c.save(); cam(c, 1.06 + 0.14 * ease(u), -20 * u, 50 * u, 1.0)
    ground(c, HZ + 120, SAND, (130, 92, 64))
    camel(c, 900, 1760, 0.85, (92, 62, 44), 1.0, 0, 0, pack=(170, 120, 80))
    well(c, 400, 1640, 1.35)
    up = ease(clamp((t - L[3] - 0.2) / 2.5))
    ry = 1320 - 160 * up
    c.drawLine(400, 1240, 400, ry, P((220, 200, 160), 0.9, stroke=4))
    if t > L[3] - 0.5:
        bucket(c, 400, ry - 40, clamp((t - L[3] + 0.5) / 0.4))
        light(c, 400, ry - 120, 34, t, 0.4 + 0.6 * up)          # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[1] + 0.2, L[3] - 0.1, "TRAVELERS", "STOPPED NEARBY", s1=110, s2=140)
    bigtext(c, t, L[3] + 0.05, wt(3, "Good") - 0.05, "HE LET DOWN", "HIS BUCKET", s1=110, s2=150)
    bigtext(c, t, wt(3, "Good"), B[2] + 0.2, "“GOOD NEWS!", "HERE IS A BOY!”", s1=120, s2=140)
    lab(c, "YUSUF 12:19", t, B[1] + 0.3, B[2] + 0.2)


def s3_hidden(c, t, u):
    sky(c, (24, 22, 54), (150, 80, 80), (230, 140, 90))
    sun(c, 300, HZ + 20, 56, 0.7)
    stars(c, t, 0.3, ymax=600)
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    dunes(c, HZ + 60, (110, 66, 60), 2.0, 70)
    c.restore()
    c.save(); cam(c, 1.06 + 0.1 * ease(u), 0, 30 * u, 1.0)
    dunes(c, 1420, (150, 96, 74), 3.1, 80)
    ground(c, 1500, (130, 84, 64), (50, 32, 28))
    for k, (x, s) in enumerate(((980, 0.75), (620, 0.85), (240, 0.8))):
        camel(c, x - 140 * u, 1720, s, (54, 34, 28), 1.0, t, k * 1.3, pack=(120, 80, 56))
    light(c, 620 - 140 * u - 5, 1720 - 0.85 * 300, 22, t, 0.55, sparkle=False)   # Yusuf (AS), hidden among the packs
    lantern(c, 160 - 140 * u, 1380, 1.0, t)
    c.restore()
    bigtext(c, t, B[2] + 0.2, wt(4, "Allah") - 0.05, "HIDDEN AWAY", "AS MERCHANDISE", s1=110, s2=140, c2=(230, 170, 110))
    bigtext(c, t, wt(4, "Allah"), B[3] + 0.2, "AND ALLAH KNEW", "WHAT THEY DID", s1=110, s2=140)
    lab(c, "YUSUF 12:19", t, B[2] + 0.3, B[3] + 0.2)


def s4_sold(c, t, u):
    lin(c, (0, 0, W, H), [(0, (60, 40, 30)), (1, (22, 14, 12))])
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    for k in range(6):
        x = 90 + k * 180
        c.drawRect(skia.Rect.MakeLTRB(x, 300, x + 120, 1100), P((80, 54, 38), 0.5))
        c.drawPath(skia.Path().addRect(skia.Rect.MakeLTRB(x - 20, 260, x + 140, 320)), P((120, 80, 50), 0.6))
    c.restore()
    c.save(); cam(c, 1.05 + 0.12 * ease(u), 0, 30 * u, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(80, 1380, 1000, 1460), P((120, 82, 54)))
    c.drawRect(skia.Rect.MakeLTRB(120, 1460, 160, 1900), P((90, 60, 40))); c.drawRect(skia.Rect.MakeLTRB(920, 1460, 960, 1900), P((90, 60, 40)))
    # balance scale
    c.drawLine(640, 1380, 640, 1040, P((150, 112, 60), 1, stroke=10))
    tilt = 0.12 * ease(clamp((t - B[3] - 0.6) / 1.5))
    lx, ly = 640 - 170 * math.cos(tilt), 1040 + 170 * math.sin(tilt); rx, ry = 640 + 170 * math.cos(tilt), 1040 - 170 * math.sin(tilt)
    c.drawLine(lx, ly, rx, ry, P((190, 150, 80), 1, stroke=8))
    for (px, py) in ((lx, ly), (rx, ry)):
        c.drawLine(px, py, px - 50, py + 120, P((170, 140, 90), 0.8, stroke=3)); c.drawLine(px, py, px + 50, py + 120, P((170, 140, 90), 0.8, stroke=3))
        c.drawPath(skia.Path().addArc(skia.Rect.MakeXYWH(px - 70, py + 80, 140, 80), 0, 180), P((190, 150, 80), 1))
    for k in range(3):
        tk = B[3] + 0.5 + k * 0.7
        f = ease(clamp((t - tk) / 0.6))
        if f > 0:
            coin(c, lx - 30 + k * 30, ly + 100 - 260 * (1 - f), 22, 1.0, t * 4 * (1 - f) + k)
    light(c, 300, 1290, 34, t, 0.75)                              # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[3] + 0.2, B[4] + 0.2, "SOLD FOR", "A FEW DIRHAMS", s1=120, s2=150, c2=GOLD)
    lab(c, "YUSUF 12:20", t, B[3] + 0.3, B[4] + 0.2)


def s5_house(c, t, u):
    sky(c, (90, 140, 190), (236, 210, 170), (250, 222, 176))
    sun(c, 860, 560, 46, 0.8)
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    river(c, HZ + 40, HZ + 130, t)
    for k, x in enumerate((60, 180, 960, 1040)):
        palm(c, x, HZ + 150, 380 + 40 * (k % 2), (60, 70, 44), t, k)
    c.restore()
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 40 * u, 1.0)
    ground(c, 1680, (200, 160, 112), (120, 88, 60))
    g = ease(clamp((t - L[7]) / 1.5))
    house(c, 540, 1760, 1.0, t, glow=0.5 + 0.5 * g)
    for x in (330, 750):
        lamp(c, x, 1660, 0.7, t, glow=0.6 + 0.4 * g)
    mv = ease(clamp((t - B[4] - 0.3) / 4.0))
    light(c, 540, 1760 - 120 * mv - 120, 40, t, 1.0)              # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[4] + 0.2, L[7] - 0.1, "THE MAN FROM EGYPT", "WHO BOUGHT HIM", s1=100, s2=130)
    bigtext(c, t, L[7] + 0.05, wt(7, "Perhaps") - 0.05, "“MAKE HIS STAY", "COMFORTABLE”", s1=110, s2=140)
    bigtext(c, t, wt(7, "Perhaps"), B[5] + 0.2, "“WE MAY ADOPT HIM", "AS A SON”", s1=100, s2=150)
    lab(c, "YUSUF 12:21", t, B[4] + 0.3, B[5] + 0.2)


def s6_land(c, t, u):
    sky(c, (8, 10, 30), (30, 30, 70), (70, 60, 90))
    stars(c, t, 0.8, ymax=1050)
    g = ease(clamp((t - B[5]) / 2.0))
    for k in range(7):
        x = 200 + k * 115; y = 820 + 60 * math.sin(k * 1.1)
        star_orn(c, x, y, 14 + 4 * g, t, 0.4 + 0.5 * g)
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    river(c, HZ + 30, HZ + 150, t, (40, 60, 100), 0.9)
    for k, x in enumerate((90, 260, 830, 1000)):
        palm(c, x, HZ + 170, 340, (20, 24, 30), t, k)
    c.restore()
    c.save(); cam(c, 1.05 + 0.12 * ease(u), 0, 40 * u, 1.0)
    c.drawRect(skia.Rect.MakeLTRB(0, 1500, W, H), P((60, 46, 50)))
    lin(c, (0, 1500, W, H), [(0, (90, 70, 70, 255)), (1, (30, 22, 26, 255))])
    for x in (120, 960):
        column(c, x, 900, 1500, 90, t, 0.55)
    motes(c, t, (255, 236, 190), a=0.45 * g)
    light(c, 540, 1360, 46, t, 1.0 + 0.2 * g)                    # Yusuf (AS)
    c.restore()
    bigtext(c, t, B[5] + 0.2, wt(8, "to") - 0.05, "ALLAH SETTLED HIM", "IN THE LAND", s1=100, s2=150)
    bigtext(c, t, wt(8, "to"), L[9] - 0.1, "TO TEACH HIM THE", "MEANING OF DREAMS", s1=96, s2=120, c2=GOLD)
    bigtext(c, t, L[9] + 0.05, B[6] + 0.2, "MOST PEOPLE", "DO NOT KNOW", s1=110, s2=150)
    lab(c, "YUSUF 12:21", t, B[5] + 0.3, B[6] + 0.2)


def s7_wisdom(c, t, u):
    lin(c, (0, 0, W, H), [(0, (30, 24, 44)), (1, (70, 50, 40))])
    g = ease(clamp((t - B[6]) / 2.5))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 30 * u, 1.0)
    for x in (130, 950):
        column(c, x, 700, 1800, 110, t, 0.75)
    rays(c, 540, 1380, g, t)
    motes(c, t, (255, 236, 190), a=0.5 * g)
    scroll(c, 540, 1660, 0.9, g)
    light(c, 540, 1300, 40 + 24 * g, t, 1.0 + 0.3 * g)           # Yusuf (AS), grown
    c.restore()
    bigtext(c, t, B[6] + 0.2, L[11] - 0.1, "WISDOM AND", "KNOWLEDGE", s1=110, s2=160, c2=GOLD)
    bigtext(c, t, L[11] + 0.05, B[7] + 0.2, "THUS ALLAH REWARDS", "THOSE WHO DO GOOD", s1=96, s2=110)
    lab(c, "YUSUF 12:22", t, B[6] + 0.3, B[7] + 0.2)


def s8_next(c, t, u):
    sky(c, (6, 8, 24), DUSK, (40, 34, 60))
    stars(c, t, 0.6, ymax=900)
    moon(c, 880, 760, 44, (14, 12, 34), 0.9)
    c.save(); cam(c, 1.04 + 0.08 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1680, (60, 46, 44), (20, 16, 18))
    cl = ease(clamp((t - B[7] - 0.3) / 2.0))
    house(c, 540, 1760, 1.0, t, glow=0.6, door_open=1.0 - 0.9 * cl)
    c.restore()
    tf = wt(12, "Follow")
    a = clamp((t - B[7] - 0.2) / 0.4) * clamp((tf - 0.6 - t) / 0.4)
    if a > 0:
        text(c, "IN THAT HOUSE,", 540, 400, 110, TF_COND, CREAM, a, 0.06)
        text(c, "A HARD TEST WAS WAITING", 540, 520, 104, TF_COND, (230, 170, 110), a, 0.06)
    d = ease(clamp((t - tf + 0.6) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 940, 70, t, d)
        text(c, "PART 4", 540, 1170 + 30 * (1 - d), 200, TF_COND, GOLD, d, 0.04)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "THE TEST  ·  COMING NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.4) / 0.4), 0.2)
    else:
        lab(c, "NEXT: YUSUF 12:23", t, B[7] + 0.3, tf - 0.5)


SCENES = [s1_well, s2_caravan, s3_hidden, s4_sold, s5_house, s6_land, s7_wisdom, s8_next]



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

