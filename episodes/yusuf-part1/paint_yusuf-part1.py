"""Yusuf Part 1, illustrated: The Dream. No people drawn; Yusuf (AS) is a small glowing light, Yaqub (AS) a larger,
warmer light. The brothers are never shown: only their tents and a row of shepherd staffs. Ibrahim and Ishaq are lamps.
  python3 paint_yusuf-part1.py --probe 2,7,...      python3 paint_yusuf-part1.py --out out/paint.mp4
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import P, lin, radial, text, light, motes, stars, star_orn, cam, clamp, ease, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS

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


B = [0.0, L[3] - 0.15, L[4] - 0.15, L[6] - 0.15, L[9] - 0.15, L[11] - 0.15, L[12] - 0.15, DUR]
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


NIGHT = (14, 16, 40)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    sky(c, (6, 8, 26), NIGHT, (60, 50, 90))
    stars(c, t, 0.5, ymax=1000)
    bow = ease(clamp((t - 2.6) / 2.0))
    heavens(c, t, 540, 1000, 440, 420, clamp(t / 0.25 + 0.6), bow, (22, 22, 52))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 0, 0.5)
    hills(c, HZ + 60, (34, 30, 52), 70, 1.0)
    c.restore()
    c.save(); cam(c, 1.06 + 0.14 * ease(u), 0, 40 * u, 1.0)
    ground(c, HZ + 160, (60, 48, 56), (24, 20, 26))
    tent(c, 260, 1560, 380, 260, (70, 52, 46), glow=0.25)
    tent(c, 860, 1520, 300, 210, (62, 46, 42))
    light(c, 560, 1500, 40, t, 1.0)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUSUF  ·  PART 1", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    b = clamp((t - 3.0) / 0.4) * clamp((L[2] - 0.1 - t) / 0.4)
    if b > 0:
        text(c, "ELEVEN STARS, THE SUN", 540, 400, 104, TF_COND, CREAM, b, 0.05)
        text(c, "AND THE MOON", 540, 520, 140, TF_COND, GOLD, b, 0.08)
    bigtext(c, t, wt(2, "best") - 0.3, B[1] + 0.2, "THE BEST", "OF STORIES", s1=120, s2=150)
    lab(c, "YUSUF 12:4", t, 3.1, L[2] - 0.1)
    lab(c, "YUSUF 12:3", t, L[2], B[1] + 0.2)


def s2_father(c, t, u):
    g = ease(clamp((t - B[1]) / 3.0))
    sky(c, (40, 50, 100), (200, 140, 140), (255, 196, 140))
    sun(c, 820, HZ + 20 - 60 * g, 60, 0.9)
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 0, 0.5)
    hills(c, HZ + 40, (130, 92, 90), 60, 2.0)
    c.restore()
    c.save(); cam(c, 1.08 + 0.14 * ease(u), -30 * u, 40 * u, 1.0)
    ground(c, HZ + 140, (196, 150, 108), (110, 80, 60))
    tent(c, 330, 1560, 480, 320, (120, 84, 62), glow=0.4)
    tent(c, 880, 1400, 260, 180, (110, 78, 60))
    staffs(c, 760, 1440, 6, 0.8)
    mv = ease(clamp((t - L[3]) / 2.6))
    light(c, 330, 1420, 64, t, 1.05)                       # Yaqub (AS)
    light(c, 840 - 360 * mv, 1600 - 60 * mv, 38, t, 1.0)    # Yusuf (AS)
    c.restore()
    bigtext(c, t, wt(3, "Yoosuf") - 0.1, B[2] + 0.2, "YUSUF AND HIS", "FATHER YAQUB", s1=104, s2=140)
    lab(c, "YUSUF 12:4", t, B[1] + 0.3, B[2] + 0.2)


def s3_dream(c, t, u):
    bg = (16, 14, 44)
    sky(c, (4, 4, 20), bg, (40, 30, 80), y1=H)
    stars(c, t, 0.6, ymax=1900)
    radial(c, 540, 1300, 700, (120, 90, 200), 0.18)
    bow = ease(clamp((t - wt(5, "bowing") + 0.2) / 1.2))
    c.save(); cam(c, 1.02 + 0.1 * ease(u), 0, 30 * u, 1.0)
    heavens(c, t, 540, 1240, 460, 440, clamp((t - B[2]) / 0.8 + 0.3), bow, bg, 1.2)
    light(c, 540, 1500 + 20 * math.sin(t), 46, t, 1.0)
    c.restore()
    bigtext(c, t, wt(4, "eleven") - 0.1, L[5] - 0.1, "“I SAW ELEVEN STARS,", "THE SUN AND THE MOON”", s1=94, s2=104)
    bigtext(c, t, L[5] + 0.1, B[3] + 0.2, "“BOWING DOWN", "TO ME”", s1=110, s2=140)
    lab(c, "YUSUF 12:4", t, B[2] + 0.3, B[3] + 0.2)


def s4_warning(c, t, u):
    dark = ease(clamp((t - L[7]) / 1.5))
    sat = ease(clamp((t - L[8] + 0.2) / 0.8))
    # inside the tent: warm walls, an opening onto the night camp
    lin(c, (0, 0, W, H), [(0, (60, 36, 26)), (1, (24, 14, 10))])
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    op = skia.Path(); op.moveTo(300, 1380); op.lineTo(380, 760); op.lineTo(700, 760); op.lineTo(780, 1380); op.close()
    c.save(); c.clipPath(op, doAntiAlias=True)
    lin(c, (0, 700, W, 1400), [(0, (14, 16, 40)), (1, (40, 34, 60))])
    stars(c, t, 0.5 * (1 - dark * 0.7), ymax=1100)
    lin(c, (0, 1180, W, 1400), [(0, (40, 32, 36)), (1, (20, 16, 20))])
    tent(c, 540, 1260, 280, 160, (int(70 - 30 * dark), int(52 - 24 * dark), int(46 - 20 * dark)), glow=0.6 * (1 - dark))
    staffs(c, 650, 1300, 5, 0.9 - 0.4 * dark, sp=24)
    c.drawRect(skia.Rect.MakeLTRB(0, 700, W, 1400), P((0, 0, 0), 0.45 * dark))
    c.restore()
    c.drawPath(op, P((90, 60, 40), 1.0, stroke=18))
    c.restore()
    c.save(); cam(c, 1.06 + 0.1 * ease(u), 0, 40 * u, 1.0)
    for k in range(9):
        c.drawLine(k * 140 - 40, 0, k * 140 + 40, H, P((80, 50, 34), 0.25, stroke=6))
    lin(c, (0, 1500, W, H), [(0, (90, 60, 42)), (1, (40, 26, 18))])
    lamp(c, 540, 1660, 1.2, t)
    light(c, 260, 1560, 64, t, 1.05)   # Yaqub (AS)
    light(c, 820, 1600, 38, t, 1.0)    # Yusuf (AS)
    smoke(c, t, sat)
    c.restore()
    bigtext(c, t, wt(6, "do") - 0.2, L[7] - 0.1, "“DO NOT TELL", "YOUR BROTHERS”", s1=110, s2=140)
    bigtext(c, t, L[7] + 0.1, L[8] - 0.1, "“THEY WILL MAKE", "A PLAN AGAINST YOU”", s1=104, s2=110, c2=(220, 150, 120))
    bigtext(c, t, L[8] + 0.05, B[4] + 0.2, "SATAN IS A", "CLEAR ENEMY", s1=110, s2=150, c2=(200, 110, 110))
    lab(c, "YUSUF 12:5", t, B[3] + 0.3, B[4] + 0.2)


def s5_chosen(c, t, u):
    g = ease(clamp((t - B[4]) / 2.0))
    sky(c, (70, 100, 160), (240, 200, 170), (255, 226, 170))
    rays(c, 540, 1380, g, t)
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    hills(c, HZ + 60, (170, 130, 110), 70, 3.0)
    c.restore()
    c.save(); cam(c, 1.06 + 0.12 * ease(u), 0, 40 * u, 1.0)
    hl = skia.Path(); hl.moveTo(-60, H + 40); hl.lineTo(-60, 1560); hl.cubicTo(300, 1400, 780, 1400, W + 60, 1560); hl.lineTo(W + 60, H + 40); hl.close()
    c.save(); c.clipPath(hl, doAntiAlias=True); ground(c, 1380, (200, 160, 112), (120, 90, 62)); c.restore()
    motes(c, t, (255, 236, 190), a=0.5 * g)
    light(c, 540, 1380, 44, t, 1.0 + 0.2 * g)
    lg = clamp((t - wt(10, "Ibraaheem") + 0.3) / 0.6)
    if lg > 0:
        lamp(c, 280, 1600, 1.0, t, lg, glow=lg)
        lamp(c, 800, 1600, 1.0, t, clamp((t - wt(10, "Is-haaq") + 0.2) / 0.6), glow=1.0)
    c.restore()
    bigtext(c, t, L[9] - 0.05, wt(9, "teach") - 0.1, "“YOUR LORD WILL", "CHOOSE YOU”", s1=110, s2=150)
    bigtext(c, t, wt(9, "teach"), L[10] - 0.1, "AND TEACH YOU", "THE MEANING OF DREAMS", s1=104, s2=104)
    bigtext(c, t, L[10] + 0.1, B[5] + 0.2, "AS ON IBRAHIM", "AND ISHAQ", s1=110, s2=150)
    lab(c, "YUSUF 12:6", t, B[4] + 0.3, B[5] + 0.2)


def s6_signs(c, t, u):
    sky(c, (40, 40, 90), (220, 130, 110), (255, 180, 120))
    sun(c, 300, HZ - 10, 70, 0.9)
    stars(c, t, 0.25, ymax=500)
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 0, 0.5)
    hills(c, HZ + 40, (120, 70, 70), 50, 4.0)
    c.restore()
    c.save(); cam(c, 1.06 + 0.16 * ease(u), 30 * u, 50 * u, 1.0)
    ground(c, HZ + 120, (180, 120, 88), (90, 56, 44))
    # a road winding toward the horizon, and a lone well beside it
    rd = skia.Path(); rd.moveTo(380, H + 40); rd.cubicTo(500, 1600, 760, 1400, 600, HZ + 130); rd.lineTo(640, HZ + 130); rd.cubicTo(820, 1400, 640, 1640, 700, H + 40); rd.close()
    c.drawPath(rd, P((210, 160, 116), 0.6))
    well(c, 300, 1500, 0.9)
    light(c, 760, 1560, 38, t, 1.0)
    c.restore()
    bigtext(c, t, L[11] + 0.1, B[6] + 0.2, "SIGNS FOR", "THOSE WHO ASK", s1=110, s2=140)
    lab(c, "YUSUF 12:7", t, B[5] + 0.3, B[6] + 0.2)


def s7_next(c, t, u):
    sky(c, (10, 10, 34), (60, 40, 80), (150, 80, 80))
    stars(c, t, 0.5, ymax=900)
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    hills(c, HZ + 40, (44, 30, 46), 60, 5.0)
    c.restore()
    c.save(); cam(c, 1.05 + 0.08 * ease(u), 0, 30 * u, 1.0)
    ground(c, HZ + 120, (60, 40, 44), (22, 16, 20))
    tent(c, 260, 1640, 360, 240, (60, 42, 40), glow=0.3)
    staffs(c, 520, 1660, 8, 0.85, sp=30)
    well(c, 860, 1360, 0.5, 0.8)
    smoke(c, t, 0.5)
    c.restore()
    tf = wt(12, "Follow")
    a = clamp((t - B[6] - 0.2) / 0.4) * clamp((tf - 0.6 - t) / 0.4)
    if a > 0:
        text(c, "HIS BROTHERS HAD", 540, 400, 110, TF_COND, CREAM, a, 0.06)
        text(c, "BEGUN TO TALK", 540, 520, 140, TF_COND, (220, 150, 120), a, 0.08)
    d = ease(clamp((t - tf + 0.6) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 940, 70, t, d)
        text(c, "PART 2", 540, 1170 + 30 * (1 - d), 200, TF_COND, GOLD, d, 0.04)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "THE WELL  ·  COMING NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.4) / 0.4), 0.2)
    else:
        lab(c, "NEXT: YUSUF 12:8", t, B[6] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_father, s3_dream, s4_warning, s5_chosen, s6_signs, s7_next]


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
