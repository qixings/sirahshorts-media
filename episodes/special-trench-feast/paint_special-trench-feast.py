"""Sirah Shorts Special: A Thousand Fed at the Trench (Sahih al-Bukhari 4101, 4102). No person is drawn, and the Prophet
(peace be upon him) is not shown at all, not even as light. Only places and objects: the trench, spades, the rock, a
stone, a sack of barley, a young goat, the clay pot, the oven, bread, and many small lamps for the people.
  python3 paint_special-trench-feast.py --probe 2,7,...      python3 paint_special-trench-feast.py --out out/paint.mp4
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import palm, P, lin, radial, text, motes, stars, star_orn, cam, clamp, ease, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS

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
def fire(c, x, y, s, t, a=1.0):
    """Small cooking fire of three logs with flickering flames."""
    if a <= 0:
        return
    radial(c, x, y - 40 * s, 260 * s, (255, 150, 70), 0.55 * a)
    for k, ang in enumerate((-18, 0, 18)):
        c.save(); c.translate(x, y); c.rotate(ang)
        c.drawRoundRect(skia.Rect.MakeLTRB(-110 * s, -12 * s, 110 * s, 12 * s), 10 * s, 10 * s, P((80, 48, 28), a))
        c.restore()
    for k in range(5):
        fl = 1 + 0.18 * math.sin(t * (9 + k) + k * 1.3)
        fx = x + (k - 2) * 26 * s
        hgt = (70 + 30 * (2 - abs(k - 2))) * s * fl
        f = skia.Path(); f.moveTo(fx - 22 * s, y - 6 * s); f.quadTo(fx - 26 * s, y - hgt * 0.6, fx + 4 * s * math.sin(t * 7 + k), y - hgt)
        f.quadTo(fx + 26 * s, y - hgt * 0.6, fx + 22 * s, y - 6 * s); f.close()
        c.drawPath(f, P((255, 150 + 20 * (k % 2), 60), 0.9 * a))
        g = skia.Path(); g.moveTo(fx - 10 * s, y - 6 * s); g.quadTo(fx - 10 * s, y - hgt * 0.4, fx, y - hgt * 0.62)
        g.quadTo(fx + 10 * s, y - hgt * 0.4, fx + 10 * s, y - 6 * s); g.close()
        c.drawPath(g, P((255, 236, 170), 0.9 * a))


def steam(c, x, y, s, t, a=1.0, n=5):
    for k in range(n):
        ph = (t * 0.35 + k / n) % 1.0
        yy = y - ph * 420 * s
        xx = x + (k - n / 2) * 30 * s + 40 * s * math.sin(t * 1.2 + k * 1.9 + ph * 4)
        r = (30 + 70 * ph) * s
        c.drawCircle(xx, yy, r, P((240, 232, 220), a * 0.22 * (1 - ph) * min(1, ph * 5), blur=18 * s))


def pot(c, x, y, s, t, a=1.0, bubble=1.0, glow=0.0, lid=False):
    """Earthenware cooking pot (round belly, short neck), bubbling meat stew."""
    if a <= 0:
        return
    if glow > 0:
        radial(c, x, y - 120 * s, 460 * s, (255, 214, 140), 0.55 * glow)
    body = skia.Path(); body.addOval(skia.Rect.MakeLTRB(x - 190 * s, y - 250 * s, x + 190 * s, y + 20 * s))
    c.drawPath(body, P((168, 96, 56), a))
    c.save(); c.clipPath(body, doAntiAlias=True)
    lin(c, (x - 190 * s, y - 250 * s, x + 190 * s, y + 20 * s), [(0, (255, 210, 150, 70)), (0.45, (0, 0, 0, 0)), (1, (0, 0, 0, 140))], horizontal=True)
    for k in range(3):
        c.drawLine(x - 180 * s, y - (150 - k * 30) * s, x + 180 * s, y - (150 - k * 30) * s, P((120, 64, 36), a * 0.5, stroke=4 * s))
    c.restore()
    neck = skia.Rect.MakeLTRB(x - 120 * s, y - 300 * s, x + 120 * s, y - 230 * s)
    c.drawRect(neck, P((150, 84, 48), a))
    c.drawOval(skia.Rect.MakeLTRB(x - 140 * s, y - 322 * s, x + 140 * s, y - 280 * s), P((176, 104, 62), a))
    c.drawOval(skia.Rect.MakeLTRB(x - 118 * s, y - 316 * s, x + 118 * s, y - 288 * s), P((92, 46, 26), a))
    if lid:
        c.drawOval(skia.Rect.MakeLTRB(x - 132 * s, y - 330 * s, x + 132 * s, y - 290 * s), P((140, 80, 46), a))
    elif bubble > 0:
        for k in range(7):
            ph = (t * (1.1 + 0.13 * k) + k * 0.37) % 1.0
            bx = x + (k - 3) * 30 * s; by = y - 302 * s - ph * 10 * s
            c.drawCircle(bx, by, (5 + 9 * ph) * s, P((210, 150, 100), a * bubble * (1 - ph), stroke=2.5 * s))
        steam(c, x, y - 320 * s, s, t, a * bubble)
    # handles
    for d in (-1, 1):
        hp = skia.Path(); hp.moveTo(x + d * 150 * s, y - 220 * s); hp.quadTo(x + d * 230 * s, y - 200 * s, x + d * 182 * s, y - 140 * s)
        c.drawPath(hp, P((140, 78, 44), a, stroke=16 * s))


def oven(c, x, y, s, t, a=1.0, glow=0.6):
    """Clay bread oven (tannur): a low dome with a glowing mouth."""
    p = skia.Path(); p.moveTo(x - 200 * s, y); p.quadTo(x - 200 * s, y - 260 * s, x, y - 270 * s); p.quadTo(x + 200 * s, y - 260 * s, x + 200 * s, y); p.close()
    c.drawPath(p, P((176, 124, 80), a))
    c.save(); c.clipPath(p, doAntiAlias=True)
    lin(c, (x - 200 * s, y - 270 * s, x + 200 * s, y), [(0, (255, 220, 170, 60)), (0.5, (0, 0, 0, 0)), (1, (0, 0, 0, 120))], horizontal=True)
    c.restore()
    m = skia.Path(); m.moveTo(x - 80 * s, y); m.quadTo(x - 80 * s, y - 130 * s, x, y - 135 * s); m.quadTo(x + 80 * s, y - 130 * s, x + 80 * s, y); m.close()
    fl = 1 + 0.1 * math.sin(t * 9)
    c.drawPath(m, P((60, 26, 14), a))
    c.drawPath(m, P((255, 150, 60), a * glow * 0.8 * fl))
    radial(c, x, y - 60 * s, 220 * s, (255, 160, 80), a * glow * 0.6)


def loaf(c, x, y, s, a=1.0, ang=0):
    c.save(); c.translate(x, y); c.rotate(ang)
    c.drawOval(skia.Rect.MakeLTRB(-90 * s, -36 * s, 90 * s, 36 * s), P((214, 160, 96), a))
    c.drawOval(skia.Rect.MakeLTRB(-70 * s, -26 * s, 70 * s, 18 * s), P((236, 190, 120), a * 0.7))
    for k in range(4):
        c.drawCircle((-45 + k * 30) * s, -4 * s, 5 * s, P((170, 110, 60), a))
    c.restore()


def sack(c, x, y, s, a=1.0, spill=0.0, t=0.0):
    """A small cloth sack of barley, grains spilling."""
    p = skia.Path(); p.moveTo(x - 110 * s, y); p.quadTo(x - 140 * s, y - 150 * s, x - 60 * s, y - 210 * s)
    p.lineTo(x + 60 * s, y - 210 * s); p.quadTo(x + 140 * s, y - 150 * s, x + 110 * s, y); p.close()
    c.drawPath(p, P((196, 168, 120), a)); c.drawPath(p, P((140, 112, 72), a, stroke=4 * s))
    c.drawLine(x - 64 * s, y - 196 * s, x + 64 * s, y - 196 * s, P((120, 90, 56), a, stroke=10 * s))
    c.drawOval(skia.Rect.MakeLTRB(x - 70 * s, y - 230 * s, x + 70 * s, y - 196 * s), P((226, 196, 120), a))
    if spill > 0:
        rng = np.random.default_rng(4)
        for k in range(46):
            gx = x + 120 * s + rng.uniform(0, 170) * s * spill; gy = y - rng.uniform(0, 26) * s
            c.save(); c.translate(gx, gy); c.rotate(rng.uniform(0, 180))
            c.drawOval(skia.Rect.MakeLTRB(-7 * s, -3.5 * s, 7 * s, 3.5 * s), P((232, 200, 120), a * clamp(spill * 1.5)))
            c.restore()


def goat(c, x, y, s, t, a=1.0):
    """A small young goat in simple flat shapes (side view)."""
    col_ = (232, 222, 204); dk = (120, 100, 84)
    c.save(); c.translate(x, y); c.scale(s, s)
    br = math.sin(t * 2.2) * 2
    for lx in (-60, -30, 40, 66):
        c.drawRoundRect(skia.Rect.MakeLTRB(lx - 8, -40, lx + 8, 60), 6, 6, P(dk, a))
    c.drawOval(skia.Rect.MakeLTRB(-90, -110 - br, 100, -20), P(col_, a))
    hp = skia.Path(); hp.moveTo(80, -80); hp.quadTo(110, -150, 140, -150); hp.lineTo(170, -120); hp.quadTo(150, -100, 120, -80); hp.close()
    c.drawPath(hp, P(col_, a))
    c.drawOval(skia.Rect.MakeLTRB(118, -170, 150, -150), P(col_, a))
    c.drawLine(128, -165, 120, -190, P(dk, a, stroke=6)); c.drawLine(138, -165, 140, -192, P(dk, a, stroke=6))
    c.drawCircle(150, -138, 4, P((40, 30, 24), a))
    c.drawLine(-88, -80, -110, -100 + 6 * math.sin(t * 5), P(col_, a, stroke=12))
    c.restore()


def spade(c, x, y, s, ang, a=1.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeLTRB(-7, -360, 7, 0), 6, 6, P((120, 84, 50), a))
    b = skia.Path(); b.moveTo(-50, 0); b.lineTo(50, 0); b.quadTo(46, 90, 0, 110); b.quadTo(-46, 90, -50, 0); b.close()
    c.drawPath(b, P((126, 130, 136), a)); c.drawPath(b, P((80, 84, 90), a, stroke=4))
    c.restore()


def trench(c, t, u, shade=1.0, dusk=0.0, y=1200):
    """Open land with a long trench cut across it, dug earth piled along the edge."""
    sky_top = sh((40, 46, 90), shade); sky_mid = sh((200, 130, 90), shade); sky_low = sh((246, 190, 130), shade)
    lin(c, (0, 0, W, y), [(0, sky_top), (0.62, sky_mid), (1, sky_low)])
    if dusk > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, y), P((10, 12, 36), 0.55 * dusk))
        stars(c, t, 0.8 * dusk, ymax=900)
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 0, 0.35)
    hp = skia.Path(); hp.moveTo(-60, y); hp.quadTo(200, y - 160, 420, y - 120); hp.quadTo(700, y - 220, 1140, y - 90); hp.lineTo(1140, y); hp.close()
    c.drawPath(hp, P(sh((92, 66, 60), shade)))
    c.restore()
    lin(c, (0, y, W, H), [(0, sh((196, 150, 100), shade)), (1, sh((90, 62, 40), shade))])
    # the trench: a dark band running in perspective
    tp = skia.Path(); tp.moveTo(-80, y + 220); tp.lineTo(W + 80, y + 120); tp.lineTo(W + 80, y + 260); tp.lineTo(-80, y + 470); tp.close()
    c.drawPath(tp, P(sh((60, 38, 26), shade)))
    lin(c, (0, y + 120, W, y + 470), [(0, (0, 0, 0, 0)), (1, (0, 0, 0, 90))])
    for k in range(9):
        mx = -40 + k * 140
        mound = skia.Path(); mound.moveTo(mx - 90, y + 140 - k * 9 + 60); mound.quadTo(mx, y + 60 - k * 9 + 60, mx + 110, y + 140 - k * 9 + 60); mound.close()
        c.drawPath(mound, P(sh((150, 108, 70), shade)))
    if dusk > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, y, W, H), P((10, 12, 36), 0.4 * dusk))


def rock(c, x, y, s, a=1.0, crumble=0.0):
    p = skia.Path(); p.moveTo(x - 200 * s, y); p.lineTo(x - 170 * s, y - 150 * s); p.lineTo(x - 40 * s, y - 210 * s)
    p.lineTo(x + 120 * s, y - 180 * s); p.lineTo(x + 210 * s, y - 60 * s); p.lineTo(x + 200 * s, y); p.close()
    c.drawPath(p, P((120, 112, 104), a * (1 - crumble)))
    c.drawPath(p, P((70, 64, 60), a * (1 - crumble), stroke=5 * s))


def house(c, t, u, shade=1.0, door_glow=0.6, x=540, base=1500):
    """A simple mud-brick house front with an open doorway glowing from inside."""
    c.drawRect(skia.Rect.MakeLTRB(x - 420, base - 620, x + 420, base), P(sh((176, 132, 90), shade)))
    lin(c, (x - 420, base - 620, x + 420, base), [(0, (0, 0, 0, 0)), (1, (0, 0, 0, 90))])
    c.drawRect(skia.Rect.MakeLTRB(x - 450, base - 650, x + 450, base - 600), P(sh((140, 100, 66), shade)))
    for k in range(10):
        c.drawCircle(x - 400 + k * 90, base - 628, 12, P(sh((96, 66, 40), shade)))
    d = skia.Path(); d.moveTo(x - 110, base); d.lineTo(x - 110, base - 300); d.quadTo(x, base - 400, x + 110, base - 300); d.lineTo(x + 110, base); d.close()
    c.drawPath(d, P((40, 22, 14)))
    c.drawPath(d, P((255, 190, 110), door_glow * (0.85 + 0.1 * math.sin(t * 6))))
    radial(c, x, base - 150, 420, (255, 190, 110), 0.5 * door_glow)


def lamp_dots(c, t, n, cx, cy, rx, ry, a=1.0, seed=2, size=1.0, march=0.0):
    """Many small lamps: the people, never drawn as bodies."""
    rng = np.random.default_rng(seed)
    for k in range(n):
        r = math.sqrt(rng.uniform(0.02, 1)); ang = rng.uniform(0, 6.28)
        px = cx + math.cos(ang) * r * rx; py = cy + math.sin(ang) * r * ry
        px += march * (1 - r) * 0
        depth = (py - (cy - ry)) / (2 * ry + 1)
        sz = (3 + 6 * depth) * size
        tw = 0.6 + 0.4 * math.sin(t * 3 + k)
        c.drawCircle(px, py, sz * 3, P((255, 190, 110), 0.12 * a * tw, blend=skia.BlendMode.kScreen))
        c.drawCircle(px, py, sz, P((255, 228, 170), a * (0.6 + 0.4 * tw)))


def stone_cord(c, x, y, s, a=1.0, t=0.0):
    """A flat stone with a cloth band wound around it, resting on the earth."""
    c.drawOval(skia.Rect.MakeLTRB(x - 210 * s, y - 20 * s, x + 210 * s, y + 40 * s), P((0, 0, 0), 0.3 * a, blur=14))
    p = skia.Path(); p.moveTo(x - 190 * s, y); p.quadTo(x - 200 * s, y - 120 * s, x - 40 * s, y - 130 * s)
    p.quadTo(x + 170 * s, y - 130 * s, x + 190 * s, y - 20 * s); p.quadTo(x + 100 * s, y + 20 * s, x - 190 * s, y); p.close()
    c.drawPath(p, P((150, 142, 132), a))
    c.save(); c.clipPath(p, doAntiAlias=True)
    lin(c, (x - 200 * s, y - 130 * s, x + 200 * s, y + 20 * s), [(0, (255, 240, 220, 60)), (1, (0, 0, 0, 110))])
    c.drawRect(skia.Rect.MakeLTRB(x - 40 * s, y - 140 * s, x + 30 * s, y + 30 * s), P((214, 196, 160), a))
    c.drawRect(skia.Rect.MakeLTRB(x - 40 * s, y - 140 * s, x + 30 * s, y + 30 * s), P((150, 130, 96), a, stroke=3 * s))
    c.restore()
    tail = skia.Path(); tail.moveTo(x + 20 * s, y + 8 * s); tail.quadTo(x + 120 * s, y + 60 * s + 6 * math.sin(t), x + 260 * s, y + 40 * s)
    c.drawPath(tail, P((214, 196, 160), a, stroke=18 * s))


B = [0.0, L[2] - 0.15, L[3] - 0.15, L[4] - 0.15, L[6] - 0.15, L[7] - 0.15, L[9] - 0.15, L[11] - 0.15, DUR]
XF = 0.45
lab = K.label


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    lin(c, (0, 0, W, H), [(0, (14, 14, 30)), (0.6, (40, 26, 22)), (1, (24, 16, 12))])
    stars(c, t, 0.6, ymax=700)
    c.save(); cam(c, 1.05 + 0.16 * ease(u), 0, 40 * u, 1.0)
    fire(c, 540, 1600, 1.5, t)
    pot(c, 540, 1540, 1.55, t, 1.0, 1.0, glow=0.55)
    c.restore()
    lamp_dots(c, t, 160, 540, 1560, 620, 260, a=0.35 + 0.5 * ease(clamp((t - wt(1, "thousand")) / 1.0)), seed=5, size=0.8)
    motes(c, t, (255, 200, 140), a=0.45)
    a = clamp((3.2 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 290, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 400, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "A THOUSAND FED AT THE TRENCH", 540, 490, 68, TF_COND, CREAM, a, 0.05)
    b = clamp((t - 3.3) / 0.4)
    if b > 0:
        text(c, "ONE SMALL POT", 540, 390, 100, TF_COND, CREAM, b, 0.06)
        text(c, "A THOUSAND ATE", 540, 525, 120, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 4102", t, 3.3, B[1] + 0.2)


def s2_trench(c, t, u):
    trench(c, t, u, 0.95, dusk=0.15)
    c.save(); cam(c, 1.03 + 0.12 * ease(u), -40 * u, 30 * u, 1.0)
    rock(c, 640, 1540, 1.1)
    for k, (x, y, ang) in enumerate(((220, 1500, -14), (420, 1470, 8), (860, 1420, -6), (1000, 1400, 12))):
        spade(c, x, y + 4 * math.sin(t * 1.5 + k), 1.0, ang)
    c.restore()
    motes(c, t, (255, 220, 170), a=0.4)
    a = clamp((t - wt(2, "nothing")) / 0.4)
    if a > 0:
        text(c, "THREE DAYS", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "WITHOUT FOOD", 540, 525, 130, TF_COND, GOLD, a * clamp((t - wt(2, "three")) / 0.3), 0.06)
    else:
        b = clamp((t - B[1] - 0.2) / 0.4)
        text(c, "THE TRENCH", 540, 470, 140, TF_COND, GOLD, b, 0.08)
    lab(c, "SAHIH AL-BUKHARI 4101", t, B[1] + 0.3, B[2] + 0.2)


def s3_stone(c, t, u):
    lin(c, (0, 0, W, H), [(0, (30, 26, 34)), (0.55, (120, 84, 60)), (1, (70, 48, 32))])
    radial(c, 540, 1200, 700, (255, 200, 140), 0.35)
    c.save(); cam(c, 1.0 + 0.18 * ease(u), 0, 50 * u, 1.0)
    lin(c, (0, 1350, W, H), [(0, (150, 110, 74)), (1, (80, 54, 36))])
    spade(c, 900, 1480, 0.95, 14, 0.9)
    stone_cord(c, 500, 1460, 1.5, 1.0, t)
    c.restore()
    motes(c, t, (255, 220, 170), a=0.45)
    a = clamp((t - wt(3, "stone")) / 0.4)
    if a > 0:
        text(c, "A STONE TIED", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "FROM HUNGER", 540, 525, 130, TF_COND, GOLD, a * clamp((t - wt(3, "hunger")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 4101", t, B[2] + 0.3, B[3] + 0.2)


def s4_home(c, t, u):
    lin(c, (0, 0, W, 1000), [(0, (40, 46, 90)), (1, (230, 160, 110))])
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 0, 0, 0.4)
    for k, x in enumerate((60, 980)):
        palm(c, x, 1000, 600, (60, 40, 40), t, k)
    c.restore()
    lin(c, (0, 1000, W, H), [(0, (170, 126, 84)), (1, (80, 56, 38))])
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 30 - 60 * u, 30 * u, 1.0)
    house(c, t, u, 0.95, 0.5)
    ins = ease(clamp((t - wt(5, "His")) / 0.8))
    sack(c, 300, 1720, 1.1, ins, spill=ease(clamp((t - wt(5, "barley")) / 1.2)), t=t)
    goat(c, 700, 1700, 1.3 * (0.8 + 0.2 * ins), t, ins)
    c.restore()
    motes(c, t, (255, 230, 180), a=0.45)
    a = clamp((t - wt(4, "hurried")) / 0.4) * clamp((L[5] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "HE HURRIED", 540, 470, 140, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(5, "barley")) / 0.4)
    if b > 0:
        text(c, "A LITTLE BARLEY", 540, 390, 100, TF_COND, CREAM, b, 0.06)
        text(c, "ONE YOUNG GOAT", 540, 525, 110, TF_COND, GOLD, b * clamp((t - wt(5, "goat")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 4102", t, B[3] + 0.3, B[4] + 0.2)


def interior(c, t, u, warm=1.0):
    lin(c, (0, 0, W, H), [(0, sh((60, 38, 28), warm)), (0.55, sh((140, 92, 60), warm)), (1, sh((70, 46, 30), warm))])
    for k in range(6):
        c.drawLine(0, 300 + k * 150, W, 300 + k * 150, P(sh((90, 60, 40), warm), 0.35, stroke=3))


def s5_cook(c, t, u):
    interior(c, t, u, 0.9)
    c.save(); cam(c, 1.03 + 0.14 * ease(u), 0, 40 * u, 1.0)
    lin(c, (0, 1500, W, H), [(0, (120, 84, 56)), (1, (60, 40, 26))])
    oven(c, 860, 1620, 0.9, t, 1.0, 0.7)
    fire(c, 430, 1660, 1.2, t)
    pot(c, 430, 1610, 1.25, t, 1.0, 1.0, glow=0.35)
    c.restore()
    motes(c, t, (255, 210, 150), a=0.45)
    a = clamp((t - wt(6, "whispered")) / 0.4)
    if a > 0:
        text(c, "“COME, WITH", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "ONE OR TWO MEN”", 540, 525, 110, TF_COND, GOLD, a * clamp((t - wt(6, "one")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 4101", t, B[4] + 0.3, B[5] + 0.2)


def s6_call(c, t, u):
    trench(c, t, u, 0.8, dusk=0.5)
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 30 * u, 1.0)
    for k, (x, y, ang) in enumerate(((160, 1520, -20), (380, 1490, 10), (900, 1430, -8))):
        spade(c, x, y, 0.9, ang, 0.85)
    go = ease(clamp((t - wt(7, "go")) / 2.5))
    lamp_dots(c, t, 120, 540 + 160 * go, 1420 - 140 * go, 520 - 140 * go, 120, a=0.4 + 0.5 * clamp((t - wt(7, "called")) / 0.8), seed=8)
    c.restore()
    k_ = clamp((t - L[8] + 0.2) / 0.6)
    if k_ > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((20, 12, 8), 0.55 * k_))
        c.save(); c.translate(0, 60 * (1 - k_))
        fire(c, 540, 1680, 1.3, t, k_)
        pot(c, 540, 1630, 1.35, t, k_, 1.0, glow=0.4 * k_)
        c.restore()
    motes(c, t, (255, 220, 170), a=0.4)
    a = clamp((t - wt(7, "people")) / 0.4) * clamp((L[8] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "“O PEOPLE OF", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "THE TRENCH!”", 540, 525, 130, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(8, "Keep")) / 0.4)
    if b > 0:
        text(c, "KEEP THE POT", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "ON THE FIRE", 540, 525, 130, TF_COND, GOLD, b * clamp((t - wt(8, "fire")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 4102", t, B[5] + 0.3, B[6] + 0.2)


def s7_bless(c, t, u):
    bl = ease(clamp((t - wt(9, "bless")) / 1.4))
    interior(c, t, u, 0.85 + 0.25 * bl)
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 30 * u, 1.0)
    lin(c, (0, 1500, W, H), [(0, (130, 92, 60)), (1, (64, 42, 28))])
    oven(c, 820, 1620, 0.85, t, 1.0, 0.6 + 0.3 * bl)
    fire(c, 360, 1660, 1.1, t)
    pot(c, 360, 1610, 1.15, t, 1.0, 1.0, glow=0.2 + 0.6 * bl)
    radial(c, 820, 1500, 360, (255, 226, 160), 0.45 * bl)
    for k in range(14):
        ph = (t * 0.25 + k / 14) % 1.0
        c.drawCircle(360 + 60 * math.sin(k * 2.1 + t), 1250 - ph * 700, 4 + 3 * math.sin(k), P((255, 236, 180), bl * (1 - ph) * 0.9, blend=skia.BlendMode.kScreen))
        c.drawCircle(820 + 50 * math.sin(k * 1.7 + t), 1340 - ph * 600, 3 + 3 * math.cos(k), P((255, 236, 180), bl * (1 - ph) * 0.8, blend=skia.BlendMode.kScreen))
    sv = ease(clamp((t - wt(10, "served")) / 1.2))
    for k in range(5):
        loaf(c, 300 + k * 120, 1745 - 20 * (k % 2), 0.8, sv * clamp((t - wt(10, "served") - k * 0.15) / 0.3), ang=-8 + 4 * k)
    c.restore()
    motes(c, t, (255, 230, 180), a=0.5)
    a = clamp((t - wt(9, "bless")) / 0.4) * clamp((L[10] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "BLESS THE DOUGH", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "AND THE POT", 540, 525, 130, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(10, "Come")) / 0.4)
    if b > 0:
        text(c, "“COME IN", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "DO NOT CROWD”", 540, 525, 130, TF_COND, GOLD, b * clamp((t - wt(10, "crowd")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 4101", t, B[6] + 0.3, B[7] + 0.2)


def s8_end(c, t, u):
    lin(c, (0, 0, W, 1100), [(0, (22, 26, 60)), (1, (120, 70, 60))])
    stars(c, t, 0.7, ymax=800)
    lin(c, (0, 1100, W, H), [(0, (110, 76, 50)), (1, (50, 34, 22))])
    c.save(); cam(c, 1.02 + 0.1 * ease(u), 0, 20 * u, 1.0)
    grow = ease(clamp((t - L[11]) / 2.2))
    lamp_dots(c, t, int(140 + 560 * grow), 540, 1380, 560, 230, a=0.9, seed=11, size=0.9)
    house(c, t, u, 0.75, 0.8, x=540, base=1300)
    c.restore()
    pp = ease(clamp((t - L[12] + 0.3) / 0.7))
    if pp > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((16, 10, 8), 0.6 * pp))
        fire(c, 540, 1700, 1.35, t, pp)
        pot(c, 540, 1650, 1.4, t, pp, 1.0, glow=0.5 * pp)
    motes(c, t, (255, 220, 160), a=0.45)
    tf = wt(13, "Follow")
    a = clamp((t - wt(11, "thousand")) / 0.4) * clamp((L[12] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "A THOUSAND", 540, 390, 120, TF_COND, CREAM, a, 0.06)
        text(c, "ATE THEIR FILL", 540, 525, 120, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(12, "still")) / 0.4) * clamp((L[13] - 0.1 - t) / 0.3)
    if b > 0:
        text(c, "STILL BUBBLING", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "AS IF UNTOUCHED", 540, 525, 110, TF_COND, GOLD, b, 0.06)
    d = ease(clamp((t - L[13] + 0.2) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 3", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "YUSUF  ·  SOLD IN EGYPT  ·  NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)
    else:
        lab(c, "SAHIH AL-BUKHARI 4102", t, B[7] + 0.3, L[13] - 0.3)


SCENES = [s1_hook, s2_trench, s3_stone, s4_home, s5_cook, s6_call, s7_bless, s8_end]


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
