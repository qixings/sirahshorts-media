"""Sirah Shorts Special: The Palm Trunk That Cried (Sahih al-Bukhari 3583-3585). No person is drawn, and the Prophet
(peace be upon him) is not shown at all, not even as light. Only places and objects: the mosque of palm trunks, the
pulpit, lamps, sound rings and warm light.
  python3 paint_special-palm-trunk.py --probe 2,7,...      python3 paint_special-palm-trunk.py --out out/paint.mp4
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import palm, P, lin, radial, text, light, motes, stars, star_orn, cam, clamp, ease, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS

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


# ------------------------------------------------------------- pieces
def trunk(c, x, base, h, w, shade=1.0, shake=0.0, t=0.0, glow=0.0, top=None):
    """A date-palm trunk used as a pillar: slightly tapered, with the diamond leaf-scar pattern."""
    dx = shake * 6 * math.sin(t * 38) * math.sin(t * 7)
    x = x + dx
    cl = tuple(int(v * shade) for v in (128, 92, 60))
    dk = tuple(int(v * shade * 0.62) for v in (128, 92, 60))
    tp = top if top is not None else base - h
    p = skia.Path(); p.moveTo(x - w / 2, base); p.lineTo(x - w * 0.42, tp); p.lineTo(x + w * 0.42, tp); p.lineTo(x + w / 2, base); p.close()
    c.drawPath(p, P(cl))
    c.save(); c.clipPath(p, doAntiAlias=True)
    lin(c, (x - w / 2, tp, x + w / 2, base), [(0, (0, 0, 0, 90)), (0.5, (0, 0, 0, 0)), (1, (0, 0, 0, 120))], horizontal=True)
    step = max(18, w * 0.34)
    k = 0; y = base
    while y > tp - step:
        off = (k % 2) * w * 0.25
        for j in range(-2, 3):
            cx = x + j * w * 0.5 + off
            q = skia.Path(); q.moveTo(cx - w * 0.25, y); q.lineTo(cx, y - step * 0.5); q.lineTo(cx + w * 0.25, y)
            c.drawPath(q, P(dk, 0.75, stroke=max(2.5, w * 0.035)))
        y -= step * 0.5; k += 1
    c.restore()
    if glow > 0:
        radial(c, x, base - h * 0.45, w * 3.2, (255, 214, 150), 0.55 * glow, sy=2.2)


def roof(c, y, shade=1.0, t=0.0):
    """A roof of palm-frond beams laid over the trunks, light slipping through the gaps."""
    c.drawRect(skia.Rect.MakeLTRB(-60, y - 120, W + 60, y), P(tuple(int(v * shade) for v in (70, 50, 32))))
    for k in range(14):
        xx = -40 + k * 86
        c.drawLine(xx, y - 120, xx + 40, y, P(tuple(int(v * shade) for v in (110, 82, 50)), 0.9, stroke=10))
    c.drawRect(skia.Rect.MakeLTRB(-60, y - 14, W + 60, y + 12), P(tuple(int(v * shade) for v in (96, 66, 40))))
    for k in range(9):
        xx = 40 + k * 128 + 10 * math.sin(t * 0.4 + k)
        c.drawRect(skia.Rect.MakeLTRB(xx, y - 118, xx + 8, y - 4), P((255, 226, 170), 0.35 * shade))


def floor(c, y, a=(170, 130, 86), b=(70, 50, 34)):
    lin(c, (0, y, W, H), [(0, a), (1, b)])


def beams(c, t, a=1.0, x0=760, spread=1.0):
    """Shafts of sunlight slanting in."""
    for k in range(4):
        x = x0 + k * 90 * spread + 20 * math.sin(t * 0.3 + k)
        p = skia.Path(); p.moveTo(x, 260); p.lineTo(x + 60, 260); p.lineTo(x - 260, 1900); p.lineTo(x - 420, 1900); p.close()
        c.drawPath(p, P((255, 230, 170), 0.07 * a))


def minbar(c, cx, base, s, build=1.0, shade=1.0, glow=0.0):
    """A simple wooden pulpit seen from the side: a short staircase rising to a small seat, with a rail."""
    wood = tuple(int(v * shade) for v in (150, 100, 58)); dk = tuple(int(v * shade * 0.6) for v in (150, 100, 58))
    n = 3; sw = 70 * s; sh = 70 * s; seat_w = 90 * s
    x0 = cx - (n * sw + seat_w) / 2
    if glow > 0:
        radial(c, cx, base - 200 * s, 460 * s, (255, 220, 150), 0.5 * glow)
    a = ease(clamp(build * 1.2))
    if a <= 0:
        return
    c.save(); c.translate(0, (1 - a) * 80)
    p = skia.Path(); p.moveTo(x0, base)
    for k in range(n):
        p.lineTo(x0 + k * sw, base - (k + 1) * sh); p.lineTo(x0 + (k + 1) * sw, base - (k + 1) * sh)
    p.lineTo(x0 + n * sw + seat_w, base - n * sh); p.lineTo(x0 + n * sw + seat_w, base); p.close()
    c.drawPath(p, P(wood, a)); c.drawPath(p, P(dk, a, stroke=5 * s))
    for k in range(n):
        c.drawLine(x0 + k * sw + 6 * s, base - (k + 1) * sh + 12 * s, x0 + (k + 1) * sw, base - (k + 1) * sh + 12 * s, P(dk, a * 0.7, stroke=3 * s))
    # back rest and rail
    bx = x0 + n * sw + seat_w
    c.drawRect(skia.Rect.MakeLTRB(bx - 18 * s, base - n * sh - 150 * s, bx, base - n * sh), P(dk, a))
    rp = skia.Path(); rp.moveTo(x0 - 4 * s, base - 90 * s); rp.lineTo(x0 + n * sw, base - n * sh - 90 * s); rp.lineTo(bx - 10 * s, base - n * sh - 90 * s)
    c.drawPath(rp, P(dk, a, stroke=10 * s))
    for k in range(n + 1):
        xx = x0 + k * sw
        yy = base - min(k + 1, n) * sh if k < n else base - n * sh
        c.drawLine(xx, yy, xx, base - (k * sh if k else 0) - 90 * s, P(dk, a, stroke=6 * s))
    # little lattice in the side panel
    for k in range(4):
        xx = x0 + n * sw + 14 * s + k * 18 * s
        c.drawLine(xx, base - 20 * s, xx, base - n * sh + 20 * s, P(dk, a * 0.6, stroke=3 * s))
    c.restore()


def rings(c, x, y, t, a=1.0, speed=1.0, rgb=(200, 220, 255)):
    """Soft sound rings spreading out from the trunk (its crying, shown without any face)."""
    for k in range(6):
        ph = (t * 0.55 * speed + k / 6) % 1.0
        r = 60 + ph * 520
        al = a * (1 - ph) * 0.55
        c.drawOval(skia.Rect.MakeLTRB(x - r, y - r * 1.25, x + r, y + r * 1.25), P(rgb, al, stroke=6 + 10 * (1 - ph), blur=5))


def planks(c, cx, cy, t, a=1.0, n=5):
    for k in range(n):
        y = cy + k * 44
        c.save(); c.translate(cx + 20 * math.sin(k * 1.7), y); c.rotate(-6 + k * 3)
        c.drawRect(skia.Rect.MakeLTRB(-220, -14, 220, 14), P((160, 110, 64), a)); c.drawRect(skia.Rect.MakeLTRB(-220, -14, 220, 14), P((96, 64, 36), a, stroke=4))
        c.restore()


def oil_lamp(c, x, y, s, t, a=1.0, flame=1.0):
    """A small clay oil lamp with a flickering flame."""
    c.save(); c.translate(x, y); c.scale(s, s)
    p = skia.Path(); p.moveTo(-90, 0); p.quadTo(-80, 50, 0, 52); p.quadTo(90, 50, 110, -6); p.lineTo(150, -22); p.quadTo(110, -30, 60, -20)
    p.quadTo(0, -40, -60, -20); p.close()
    c.drawPath(p, P((150, 92, 52), a)); c.drawPath(p, P((96, 56, 30), a, stroke=4))
    c.drawOval(skia.Rect.MakeLTRB(-30, -34, 30, -14), P((70, 40, 22), a))
    if flame > 0:
        fl = 1 + 0.12 * math.sin(t * 11) + 0.08 * math.sin(t * 17)
        radial(c, 150, -70, 200, (255, 180, 90), 0.55 * a * flame)
        f = skia.Path(); f.moveTo(140, -24); f.quadTo(120, -70 * fl, 150, -120 * fl); f.quadTo(176, -70 * fl, 160, -24); f.close()
        c.drawPath(f, P((255, 200, 110), a * flame))
        g = skia.Path(); g.moveTo(146, -26); g.quadTo(138, -56 * fl, 151, -84 * fl); g.quadTo(164, -56 * fl, 156, -26); g.close()
        c.drawPath(g, P((255, 248, 220), a * flame))
    c.restore()


B = [0.0, L[2] - 0.15, L[3] - 0.15, L[4] - 0.15, L[6] - 0.15, L[7] - 0.15, L[9] - 0.15, L[11] - 0.15, DUR]
XF = 0.45
lab = K.label


def hall(c, t, u, shade=1.0, front=None, dark=0.0, zoom=0.1):
    """Inside the mosque: a roof on rows of palm-trunk pillars, sand floor."""
    top = (int(40 * shade), int(30 * shade), int(26 * shade))
    lin(c, (0, 0, W, 1300), [(0, top), (0.7, (int(120 * shade), int(90 * shade), int(64 * shade))), (1, (int(170 * shade), int(128 * shade), int(84 * shade)))])
    c.save(); cam(c, 1.02 + zoom * 0.5 * ease(u), -20 * u, 0, 0.5)
    for k in range(7):
        trunk(c, 60 + k * 160, 1300, 900, 46, shade * 0.55, t=t)
    roof(c, 420, shade * 0.6, t)
    c.restore()
    lin(c, (0, 300, W, 1300), [(0, (int(150 * shade), int(112 * shade), int(76 * shade), 70)), (1, (int(190 * shade), int(146 * shade), int(100 * shade), 150))])
    floor(c, 1300, (int(176 * shade), int(134 * shade), int(88 * shade)), (int(70 * shade), int(50 * shade), int(34 * shade)))
    if dark > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 22), dark))


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    hall(c, t, u, 0.55, dark=0.35)
    stars_a = 0
    c.save(); cam(c, 1.04 + 0.12 * ease(u), 0, 30 * u, 1.0)
    for x in (150, 930):
        trunk(c, x, 1760, 1500, 120, 0.5, t=t)
    roof(c, 300, 0.45, t)
    trunk(c, 540, 1720, 1500, 170, 0.85, shake=1.0, t=t, glow=0.25)
    c.restore()
    rings(c, 540, 1180, t, 0.9)
    motes(c, t, (220, 230, 255), a=0.4)
    a = clamp((3.2 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 290, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 400, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "THE PALM TRUNK THAT CRIED", 540, 490, 76, TF_COND, CREAM, a, 0.05)
    b = clamp((t - 3.3) / 0.4)
    if b > 0:
        text(c, "THE WHOLE", 540, 390, 100, TF_COND, CREAM, b, 0.06)
        text(c, "MOSQUE HEARD IT", 540, 525, 110, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 3584", t, 3.3, B[1] + 0.2)


def s2_mosque(c, t, u):
    hall(c, t, u, 1.0, zoom=0.0)
    beams(c, t, 1.0)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 40 - 80 * u, 20 * u, 1.0)
    for k, x in enumerate((70, 330, 750, 1010)):
        trunk(c, x, 1780, 1600, 130, 0.95, t=t)
    roof(c, 260, 0.9, t)
    c.restore()
    motes(c, t, (255, 236, 190), a=0.5)
    a = clamp((t - wt(2, "pillars")) / 0.4)
    if a > 0:
        text(c, "PILLARS OF", 540, 390, 100, TF_COND, CREAM, a, 0.06)
        text(c, "PALM TRUNKS", 540, 525, 140, TF_COND, GOLD, a, 0.06)
    lab(c, "SAHIH AL-BUKHARI 3585", t, B[1] + 0.3, B[2] + 0.2)


def s3_one(c, t, u):
    hall(c, t, u, 0.9)
    beams(c, t, 1.3, x0=700)
    c.save(); cam(c, 1.0 + 0.14 * ease(u), 0, 40 * u, 1.0)
    trunk(c, 120, 1760, 1500, 110, 0.6, t=t)
    trunk(c, 960, 1760, 1500, 110, 0.6, t=t)
    roof(c, 300, 0.7, t)
    trunk(c, 540, 1740, 1460, 160, 1.0, t=t, glow=0.5 + 0.3 * ease(clamp((t - wt(3, "stood")) / 0.6)))
    c.restore()
    motes(c, t, (255, 230, 180), a=0.5)
    a = clamp((t - wt(3, "sermon")) / 0.4)
    if a > 0:
        text(c, "THE SERMON", 540, 390, 100, TF_COND, CREAM, a, 0.06)
        text(c, "BY ONE TRUNK", 540, 525, 140, TF_COND, GOLD, a * clamp((t - wt(3, "stood")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 3583", t, B[2] + 0.3, B[3] + 0.2)


def s4_pulpit(c, t, u):
    hall(c, t, u, 0.95)
    beams(c, t, 1.0, x0=820)
    build = clamp((t - wt(5, "So")) / 2.4)
    c.save(); cam(c, 1.02 + 0.1 * ease(u), 0, 30 * u, 1.0)
    trunk(c, 250, 1760, 1500, 150, 0.95, t=t, glow=0.2)
    roof(c, 300, 0.75, t)
    planks(c, 700, 1560, t, 1 - build)
    minbar(c, 720, 1720, 1.6, build, 1.0, glow=0.3 * build)
    c.restore()
    motes(c, t, (255, 236, 190), a=0.45)
    a = clamp((t - wt(4, "Shall")) / 0.4) * clamp((wt(5, "He") - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "SHALL WE MAKE", 540, 390, 100, TF_COND, CREAM, a, 0.06)
        text(c, "A PULPIT?", 540, 525, 140, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(5, "If")) / 0.4)
    if b > 0:
        text(c, "“IF YOU WISH”", 540, 490, 140, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 3584", t, B[3] + 0.3, B[4] + 0.2)


def s5_friday(c, t, u):
    hall(c, t, u, 1.05)
    beams(c, t, 1.6, x0=900)
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 30 * u, 30 * u, 1.0)
    trunk(c, 200, 1760, 1500, 150, 0.7, t=t)
    roof(c, 300, 0.8, t)
    minbar(c, 700, 1720, 1.7, 1.0, 1.0, glow=0.55 + 0.2 * math.sin(t * 1.3))
    c.restore()
    motes(c, t, (255, 240, 200), a=0.55)
    a = clamp((t - wt(6, "Friday")) / 0.4)
    if a > 0:
        text(c, "FRIDAY", 540, 490, 170, TF_COND, GOLD, a, 0.08)
    lab(c, "SAHIH AL-BUKHARI 3584", t, B[4] + 0.3, B[5] + 0.2)


def s6_cry(c, t, u):
    hall(c, t, u, 0.55, dark=0.3)
    c.save(); cam(c, 1.04 + 0.14 * ease(u), 0, 30 * u, 1.0)
    roof(c, 300, 0.45, t)
    minbar(c, 740, 1720, 1.5, 1.0, 0.55)
    trunk(c, 400, 1740, 1460, 160, 0.8, shake=1.0, t=t, glow=0.15)
    c.restore()
    rings(c, 400, 1150, t, 1.0, speed=1.3)
    motes(c, t, (210, 220, 255), a=0.4)
    a = clamp((t - wt(7, "cry")) / 0.4) * clamp((L[8] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "IT CRIED", 540, 390, 120, TF_COND, CREAM, a, 0.06)
        text(c, "LIKE A CHILD", 540, 525, 130, TF_COND, GOLD, a * clamp((t - wt(7, "like")) / 0.3), 0.06)
    b = clamp((t - wt(8, "heard")) / 0.4)
    if b > 0:
        text(c, "THE PEOPLE", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "HEARD IT", 540, 525, 140, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 3585", t, B[5] + 0.3, B[6] + 0.2)


def s7_calm(c, t, u):
    warm = ease(clamp((t - wt(9, "embraced")) / 1.5))
    hall(c, t, u, 0.6 + 0.35 * warm, dark=0.25 * (1 - warm))
    c.save(); cam(c, 1.04 + 0.12 * ease(u), 0, 30 * u, 1.0)
    roof(c, 300, 0.5 + 0.3 * warm, t)
    minbar(c, 760, 1720, 1.5, 1.0, 0.6 + 0.3 * warm)
    calm = ease(clamp((t - wt(10, "until")) / 1.6))
    trunk(c, 420, 1740, 1460, 160, 0.8 + 0.2 * warm, shake=(1 - warm) * 0.8 + (1 - calm) * 0.2 * warm, t=t, glow=0.2 + 0.7 * warm)
    c.restore()
    rings(c, 420, 1150, t, (1 - calm) * (1 - 0.5 * warm), speed=1.0 - 0.6 * warm, rgb=(255, 220, 170))
    radial(c, 420, 1150, 420 + 80 * warm, (255, 214, 150), 0.45 * warm)
    motes(c, t, (255, 230, 180), a=0.5)
    a = clamp((t - wt(9, "embraced")) / 0.4) * clamp((L[10] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "HE CAME DOWN", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "AND EMBRACED IT", 540, 525, 110, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(10, "until")) / 0.4)
    if b > 0:
        text(c, "UNTIL IT", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "FELL QUIET", 540, 525, 140, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 3584", t, B[6] + 0.3, B[7] + 0.2)


def s8_end(c, t, u):
    lin(c, (0, 0, W, 1300), [(0, (40, 50, 100)), (0.6, (210, 150, 110)), (1, (250, 200, 140))])
    radial(c, 540, 1150, 420, (255, 226, 160), 0.6)
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 0, 0.4)
    for k, x in enumerate((60, 280, 800, 1020)):
        palm(c, x, 1340, 560 - (k % 2) * 120, (60, 40, 40), t, k)
    c.restore()
    floor(c, 1300, (150, 110, 70), (60, 40, 30))
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 20 * u, 1.0)
    trunk(c, 540, 1760, 900, 150, 0.9, t=t, glow=0.5)
    oil_lamp(c, 300, 1700, 1.0, t, 1.0, 1.0)
    c.restore()
    motes(c, t, (255, 236, 190), a=0.5)
    tf = wt(12, "Follow")
    a = clamp((t - wt(11, "remembrance")) / 0.4) * clamp((L[12] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "IT CRIED FOR", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "THE REMEMBRANCE", 540, 525, 110, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(12, "What")) / 0.4) * clamp((wt(12, "Next") - 0.1 - t) / 0.3)
    if b > 0:
        text(c, "WHAT ABOUT", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "OUR HEARTS?", 540, 525, 140, TF_COND, GOLD, b, 0.06)
    d = ease(clamp((t - wt(12, "Next") + 0.2) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 11", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "MUSA  ·  THE HIDDEN WISDOM  ·  NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)
    else:
        lab(c, "SAHIH AL-BUKHARI 3584", t, B[7] + 0.3, wt(12, "What") - 0.3)


SCENES = [s1_hook, s2_mosque, s3_one, s4_pulpit, s5_friday, s6_cry, s7_calm, s8_end]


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
