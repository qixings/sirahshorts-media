"""Sirah Shorts Special: The Man Who Gave Water to a Thirsty Dog (Sahih al-Bukhari 2363, 2466, 6009). No person is drawn,
not even as light: only the road, footprints, the well, a leather shoe, the dog, water, birds and a glow of mercy.
  python3 paint_special-thirsty-dog.py --probe 2,7,...      python3 paint_special-thirsty-dog.py --out out/paint.mp4
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import P, lin, radial, text, motes, stars, star_orn, cam, clamp, ease, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS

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


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


# ------------------------------------------------------------- pieces
def sky(c, t, y=1200, heat=1.0, night=0.0):
    top = mix((120, 150, 190), (14, 16, 40), night); mid = mix((240, 200, 140), (60, 50, 80), night); low = mix((255, 226, 160), (150, 100, 90), night)
    lin(c, (0, 0, W, y), [(0, top), (0.6, mid), (1, low)])
    if night > 0:
        stars(c, t, 0.9 * night, ymax=y - 300)
    if heat > 0 and night < 0.5:
        radial(c, 880, 800, 420, (255, 244, 200), 0.55 * heat * (1 - night))
        c.drawCircle(880, 800, 70, P((255, 250, 225), heat * (1 - night)))


def dunes(c, y=1200, shade=1.0, t=0.0, night=0.0):
    k = shade * (1 - 0.55 * night)
    hp = skia.Path(); hp.moveTo(-60, y); hp.quadTo(200, y - 200, 420, y - 120); hp.quadTo(700, y - 260, 900, y - 140)
    hp.quadTo(1040, y - 190, 1160, y - 90); hp.lineTo(1160, y + 10); hp.lineTo(-60, y + 10); hp.close()
    c.drawPath(hp, P(sh((214, 160, 104), k * 0.85)))
    lin(c, (0, y, W, H), [(0, sh((222, 170, 112), k)), (1, sh((120, 80, 50), k))])


def shimmer(c, t, y, a=1.0):
    for k in range(14):
        yy = y + k * 22
        ph = t * 2 + k
        p = skia.Path(); p.moveTo(0, yy)
        for x in range(0, W + 60, 60):
            p.lineTo(x, yy + 6 * math.sin(ph + x * 0.02))
        c.drawPath(p, P((255, 240, 210), 0.07 * a, stroke=3))


def road(c, y0, t, a=1.0):
    p = skia.Path(); p.moveTo(470, y0); p.lineTo(610, y0); p.lineTo(960, H); p.lineTo(120, H); p.close()
    c.drawPath(p, P((168, 120, 80), 0.6 * a))
    for k in range(10):
        yy = y0 + (H - y0) * (k / 10) ** 1.6
        c.drawCircle(540 + 200 * math.sin(k * 2.1) * (yy - y0) / (H - y0), yy, 3 + 6 * (yy - y0) / (H - y0), P((120, 84, 54), 0.5 * a))


def footprints(c, prog, pts, a=1.0):
    n = len(pts)
    for k, (x, y, sz) in enumerate(pts):
        v = clamp(prog * n - k)
        if v <= 0:
            break
        side = 1 if k % 2 else -1
        c.save(); c.translate(x + side * 18 * sz, y); c.rotate(-6 * side)
        c.drawOval(skia.Rect.MakeLTRB(-12 * sz, -28 * sz, 12 * sz, 20 * sz), P((96, 62, 36), a * v * 0.9))
        c.drawCircle(0, 30 * sz, 10 * sz, P((96, 62, 36), a * v * 0.9))
        c.restore()


def path_pts(x0, y0, x1, y1, n, s0, s1, wob=20):
    return [(x0 + (x1 - x0) * k / (n - 1) + wob * math.sin(k * 0.9), y0 + (y1 - y0) * k / (n - 1), s0 + (s1 - s0) * k / (n - 1)) for k in range(n)]


WALK = path_pts(560, 1880, 545, 1260, 16, 1.4, 0.45, 18)


def well(c, x, base, s, a=1.0, glow=0.0, t=0.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    if glow > 0:
        radial(c, 0, -150, 420, (255, 220, 160), 0.45 * glow * a)
    c.drawOval(skia.Rect.MakeXYWH(-140, -30, 280, 60), P((0, 0, 0), 0.3 * a, blur=10))
    c.drawRect(skia.Rect.MakeXYWH(-110, -120, 220, 120), P((160, 126, 92), a))
    for r in range(3):
        for k in range(5):
            off = 27 if r % 2 else 0
            rx = -110 + k * 55 + off - 27
            if rx > 70:
                continue
            c.drawRect(skia.Rect.MakeXYWH(max(-110, rx), -120 + r * 40, 52, 36), P((104, 78, 56), 0.8 * a, stroke=3))
    c.drawOval(skia.Rect.MakeXYWH(-112, -138, 224, 40), P((34, 26, 22), a))
    for xx in (-96, 96):
        c.drawLine(xx, -120, xx, -300, P((92, 64, 40), a, stroke=12))
    c.drawLine(-110, -300, 110, -300, P((92, 64, 40), a, stroke=12))
    c.drawLine(0, -300, 0, -170, P((200, 180, 140), 0.8 * a, stroke=3))
    c.restore()


def shaft(c, t, a=1.0, depth=0.0, ripple=0.0):
    """Looking down into the well: rings of stone narrowing to dark water."""
    cx, cy = 540, 1320
    c.drawRect(skia.Rect.MakeWH(W, H), P((40, 30, 24), a))
    for k in range(9, 0, -1):
        r = 80 + k * 70 + 30 * depth
        c.drawCircle(cx, cy, r, P(sh((130, 100, 76), 0.35 + 0.07 * k), a))
        for j in range(16):
            ang = j / 16 * 6.283 + k * 0.2
            c.drawLine(cx + math.cos(ang) * (r - 60), cy + math.sin(ang) * (r - 60), cx + math.cos(ang) * r, cy + math.sin(ang) * r, P((60, 44, 34), 0.5 * a, stroke=2))
    c.drawCircle(cx, cy, 110 + 30 * depth, P((16, 30, 40), a))
    radial(c, cx - 20, cy - 20, 90, (200, 230, 255), 0.5 * a)
    for k in range(3):
        rr = ((t * 0.7 + k / 3) % 1.0)
        c.drawCircle(cx, cy, 20 + 90 * rr, P((200, 230, 255), a * ripple * (1 - rr) * 0.8, stroke=3))


def shoe(c, x, y, s, a=1.0, ang=0.0, full=0.0, t=0.0):
    """A plain leather shoe, side view, optionally holding water."""
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-130, 30, 130, 60), P((0, 0, 0), 0.25 * a, blur=10))
    p = skia.Path(); p.moveTo(-120, 30); p.lineTo(-120, -40); p.quadTo(-118, -70, -80, -70); p.lineTo(-30, -70)
    p.quadTo(10, -30, 80, -20); p.quadTo(140, -10, 130, 30); p.close()
    c.drawPath(p, P((112, 70, 40), a)); c.drawPath(p, P((64, 38, 22), a, stroke=5))
    c.drawLine(-120, 30, 130, 30, P((50, 30, 18), a, stroke=10))
    if full > 0:
        w = skia.Path(); w.moveTo(-112, -62 + 4 * math.sin(t * 4)); w.quadTo(-70, -70, -30, -64 + 3 * math.sin(t * 5))
        w.lineTo(-40, -40); w.lineTo(-108, -40); w.close()
        c.drawPath(w, P((150, 200, 230), a * full))
        radial(c, -70, -60, 80, (220, 240, 255), 0.5 * a * full)
    c.restore()


def dog(c, x, y, s, t, a=1.0, pant=1.0, drink=0.0, face=1):
    """A lean dog, side view, simple shapes. drink lowers the head to the ground."""
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.scale(s * face, s)
    br = 1 + 0.03 * pant * math.sin(t * 9)
    col = (92, 64, 44); dk = (58, 40, 28)
    c.drawOval(skia.Rect.MakeLTRB(-170, 150, 170, 185), P((0, 0, 0), 0.3 * a, blur=12))
    for lx, ph in ((-110, 0), (-80, 1), (90, 2), (120, 3)):
        c.drawLine(lx, 40, lx + 4, 165, P(dk if ph % 2 else col, a, stroke=18, cap=skia.Paint.kRound_Cap))
    c.save(); c.scale(1, br)
    body = skia.Path(); body.moveTo(-150, -10); body.quadTo(-140, -50, -60, -48); body.quadTo(40, -55, 120, -40)
    body.quadTo(160, -20, 140, 30); body.quadTo(90, 60, 20, 40); body.quadTo(-60, 70, -130, 50); body.quadTo(-165, 30, -150, -10); body.close()
    c.drawPath(body, P(col, a))
    for k in range(4):
        c.drawLine(-10 + k * 26, -20, -16 + k * 26, 30, P(dk, 0.45 * a * pant, stroke=4))
    c.restore()
    tail = skia.Path(); tail.moveTo(-148, -10); tail.quadTo(-200, -40 + 10 * math.sin(t * 2), -210, 20)
    c.drawPath(tail, P(col, a, stroke=14, cap=skia.Paint.kRound_Cap))
    hd = 120 * drink
    c.save(); c.translate(130, -30); c.rotate(55 * drink)
    c.drawLine(0, 0, 50, -50, P(col, a, stroke=46, cap=skia.Paint.kRound_Cap))
    head = skia.Path(); head.moveTo(30, -90); head.quadTo(80, -110, 110, -70); head.lineTo(160, -50); head.quadTo(168, -30, 150, -26)
    head.lineTo(70, -22); head.quadTo(30, -30, 30, -90); head.close()
    c.drawPath(head, P(col, a))
    ear = skia.Path(); ear.moveTo(48, -88); ear.lineTo(40, -140); ear.lineTo(76, -96); ear.close()
    c.drawPath(ear, P(dk, a))
    c.drawCircle(104, -70, 6, P((20, 14, 10), a))
    c.drawCircle(160, -44, 7, P((20, 14, 10), a))
    if pant > 0:
        tg = skia.Path(); ty = 18 + 6 * math.sin(t * 9)
        tg.moveTo(120, -26); tg.quadTo(130, -26 + ty, 116, -26 + ty + 6); tg.quadTo(104, -26 + ty, 108, -26)
        c.drawPath(tg, P((200, 96, 96), a * pant))
    c.restore()
    c.restore()


def mud(c, x, y, s, a=1.0, wet=0.0, t=0.0):
    c.drawOval(skia.Rect.MakeLTRB(x - 170 * s, y - 34 * s, x + 170 * s, y + 34 * s), P((86, 58, 36), a))
    for k in range(6):
        c.drawLine(x - 120 * s + k * 48 * s, y - 14 * s, x - 100 * s + k * 48 * s, y + 10 * s, P((60, 40, 24), 0.7 * a * (1 - wet), stroke=3))
    if wet > 0:
        c.drawOval(skia.Rect.MakeLTRB(x - 150 * s * wet, y - 26 * s * wet, x + 150 * s * wet, y + 26 * s * wet), P((120, 170, 200), a * wet * 0.9))
        radial(c, x - 30 * s, y - 6 * s, 90 * s, (230, 245, 255), 0.5 * a * wet)


def birds(c, t, a=1.0, n=7):
    for k in range(n):
        ph = (t * 0.05 + k * 0.13) % 1.0
        x = -100 + ph * 1300; y = 820 + 90 * math.sin(k * 1.7) + 20 * math.sin(t + k)
        f = 18 * math.sin(t * 6 + k)
        p = skia.Path(); p.moveTo(x - 30, y - f); p.quadTo(x - 12, y - 6, x, y); p.quadTo(x + 12, y - 6, x + 30, y - f)
        c.drawPath(p, P((40, 30, 40), a, stroke=5))


def mercy(c, t, k, x=540, y=1300):
    if k <= 0:
        return
    radial(c, x, y, 900 * (0.6 + 0.4 * k), (255, 230, 170), 0.6 * k)
    for j in range(16):
        ang = j / 16 * 6.283 + t * 0.1
        r0 = 160; r1 = 160 + 520 * k
        c.drawLine(x + math.cos(ang) * r0, y + math.sin(ang) * r0, x + math.cos(ang) * r1, y + math.sin(ang) * r1, P((255, 236, 190), 0.18 * k, stroke=6))


def boat(c, x, y, s, a=1.0, t=0.0):
    c.save(); c.translate(x, y + 8 * math.sin(t * 1.2)); c.rotate(2 * math.sin(t)); c.scale(s, s)
    hull = skia.Path(); hull.moveTo(-300, -40); hull.lineTo(300, -40); hull.quadTo(260, 60, 180, 70); hull.lineTo(-180, 70); hull.quadTo(-260, 60, -300, -40); hull.close()
    c.drawPath(hull, P((70, 48, 34), a))
    for k in range(4):
        c.drawLine(-260 + k * 10, -20 + k * 22, 260 - k * 10, -20 + k * 22, P((44, 30, 22), a, stroke=4))
    c.drawRect(skia.Rect.MakeLTRB(-160, -140, 160, -40), P((92, 64, 44), a))
    roof = skia.Path(); roof.moveTo(-190, -140); roof.lineTo(0, -210); roof.lineTo(190, -140); roof.close()
    c.drawPath(roof, P((60, 42, 30), a))
    c.restore()


def waves(c, t, y, a=1.0):
    lin(c, (0, y, W, H), [(0, (30, 50, 70)), (1, (8, 14, 24))])
    for k in range(10):
        yy = y + 30 + k * 60
        p = skia.Path(); p.moveTo(0, yy)
        for x in range(0, W + 40, 40):
            p.lineTo(x, yy + 10 * math.sin(t * 1.5 + x * 0.015 + k))
        c.drawPath(p, P((140, 170, 200), 0.18 * a, stroke=3))


B = [0.0, L[2] - 0.15, L[4] - 0.15, L[5] - 0.15, L[7] - 0.15, L[9] - 0.15, L[11] - 0.15, L[13] - 0.15, DUR]
XF = 0.45
lab = K.label


def big(c, t, w0, end, top, bot, w1=None, s1=120, s2=130):
    a = clamp((t - w0) / 0.4) * (clamp((end - 0.1 - t) / 0.3) if end else 1)
    if a > 0:
        text(c, top, 540, 390, s1, TF_COND, CREAM, a, 0.06)
        text(c, bot, 540, 525, s2, TF_COND, GOLD, a * (clamp((t - w1) / 0.3) if w1 else 1), 0.06)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    sky(c, t, 1200, heat=0.8)
    c.save(); cam(c, 1.02 + 0.05 * ease(u), 0, 0, 0.4); dunes(c, 1200, 0.95, t); c.restore()
    shimmer(c, t, 1100, 0.8)
    c.save(); cam(c, 1.04 + 0.14 * ease(u), 0, 40 * u, 1.0)
    well(c, 380, 1560, 1.25, 1.0, glow=0.5, t=t)
    mud(c, 640, 1730, 0.9, 1.0, wet=0.0)
    dog(c, 820, 1560, 0.95, t, 1.0, pant=1.0, face=-1)
    shoe(c, 520, 1760, 0.6, 1.0, ang=-8, full=0.8, t=t)
    c.restore()
    motes(c, t, (255, 230, 170), a=0.4)
    a = clamp((3.0 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 290, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 400, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "THE THIRSTY DOG", 540, 490, 76, TF_COND, CREAM, a, 0.05)
    b = clamp((t - 3.1) / 0.4)
    if b > 0:
        text(c, "ALLAH", 540, 390, 120, TF_COND, CREAM, b, 0.06)
        text(c, "FORGAVE HIM", 540, 525, 130, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 2363", t, 3.1, B[1] + 0.2)


def s2_road(c, t, u):
    sky(c, t, 1150, heat=1.0)
    dunes(c, 1150, 1.0, t)
    shimmer(c, t, 1060, 1.0)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    road(c, 1150, t)
    footprints(c, clamp((t - B[1]) / (B[2] - B[1] - 0.4)), WALK)
    c.restore()
    radial(c, 540, 300, 900, (255, 236, 190), 0.12 + 0.08 * ease(u))
    motes(c, t, (255, 240, 200), a=0.35)
    a = clamp((t - L[2] - 0.2) / 0.4) * clamp((L[3] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "A STORY TOLD", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "BY THE PROPHET", 540, 520, 120, TF_COND, GOLD, a, 0.06)
        text(c, "PEACE BE UPON HIM", 540, 600, 32, TF_SANS, CREAM, a, 0.22)
    big(c, t, wt(3, "very"), None, "VERY", "THIRSTY", s1=130, s2=150)
    lab(c, "SAHIH AL-BUKHARI 6009", t, B[1] + 0.3, B[2] + 0.2)


def s3_down(c, t, u):
    k = ease(clamp((t - wt(4, "climbed")) / 1.2))
    if k < 0.5:
        sky(c, t, 1150, heat=0.9); dunes(c, 1150, 0.95, t)
        c.save(); cam(c, 1.05 + 0.8 * k, 0, 120 * k, 1.0); well(c, 540, 1600, 1.6, 1.0, glow=0.3, t=t); c.restore()
        c.drawRect(skia.Rect.MakeWH(W, H), P((20, 14, 10), 1.6 * k))
    else:
        shaft(c, t, 1.0, depth=ease(u), ripple=clamp((t - wt(4, "drank")) / 0.4))
        c.drawRect(skia.Rect.MakeWH(W, H), P((20, 14, 10), max(0, 1.6 * (1 - k))))
    big(c, t, wt(4, "climbed"), None, "DOWN", "INTO THE WELL")
    lab(c, "SAHIH AL-BUKHARI 6009", t, B[2] + 0.3, B[3] + 0.2)


def s4_dog(c, t, u):
    sky(c, t, 1150, heat=0.9)
    dunes(c, 1150, 0.95, t)
    shimmer(c, t, 1060, 0.7)
    c.save(); cam(c, 1.03 + 0.14 * ease(u), -20 * u, 40 * u, 1.0)
    well(c, 230, 1480, 0.9, 1.0, t=t)
    mud(c, 600, 1760, 1.2, 1.0)
    dog(c, 600, 1560, 1.35, t, 1.0, pant=1.0, drink=0.35 * (0.5 + 0.5 * math.sin(t * 1.5)), face=1)
    c.restore()
    motes(c, t, (255, 230, 170), a=0.3)
    big(c, t, wt(5, "panting"), L[6], "PANTING", "LICKING MUD", w1=wt(5, "licking"))
    big(c, t, wt(6, "thirsty"), None, "AS THIRSTY", "AS I WAS", s1=110)
    lab(c, "SAHIH AL-BUKHARI 2363", t, B[3] + 0.3, B[4] + 0.2)


def s5_shoe(c, t, u):
    shaft(c, t, 1.0, depth=0.4 + 0.3 * ease(u), ripple=0.6)
    fill = ease(clamp((t - wt(8, "filled")) / 0.8))
    rise = ease(clamp((t - wt(8, "climbed")) / 1.4))
    sx = 540; sy = 1330 - 900 * rise
    s = 0.8 + 0.9 * rise
    if t > L[8] - 0.3:
        radial(c, sx, sy, 300, (255, 230, 170), 0.35)
        shoe(c, sx, sy, s, clamp((t - L[8] + 0.3) / 0.4), ang=-4, full=fill, t=t)
    big(c, t, wt(7, "down"), L[8], "DOWN", "AGAIN")
    big(c, t, wt(8, "shoe"), None, "HIS SHOE", "FULL OF WATER", w1=wt(8, "water"))
    lab(c, "SAHIH AL-BUKHARI 2363", t, B[4] + 0.3, B[5] + 0.2)


def s6_give(c, t, u):
    sky(c, t, 1150, heat=0.7)
    dunes(c, 1150, 0.95, t)
    pour = ease(clamp((t - wt(9, "gave")) / 0.8))
    fg = ease(clamp((t - wt(10, "forgave")) / 1.2))
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 30 * u, 1.0)
    well(c, 150, 1420, 0.7, 1.0, glow=fg, t=t)
    mud(c, 470, 1780, 1.2, 1.0, wet=pour)
    shoe(c, 250, 1640, 0.85, 1.0, ang=-30 * pour, full=1 - 0.8 * pour, t=t)
    if 0 < pour < 1 or (t < L[10] and pour > 0):
        for k in range(10):
            ph = (t * 3 + k / 10) % 1.0
            c.drawCircle(180 + 60 * ph, 1600 + 160 * ph * ph, 8, P((180, 220, 245), 0.8))
    dog(c, 760, 1590, 1.2, t, 1.0, pant=0.4 * (1 - pour), drink=0.8 * pour, face=-1)
    c.restore()
    mercy(c, t, fg * 0.8, 540, 1400)
    motes(c, t, (255, 230, 170), a=0.4 + 0.3 * fg)
    big(c, t, wt(9, "water"), L[10], "WATER", "FOR THE DOG")
    big(c, t, wt(10, "thanked"), None, "ALLAH THANKED", "AND FORGAVE HIM", w1=wt(10, "forgave"), s1=104, s2=110)
    lab(c, "SAHIH AL-BUKHARI 2363", t, B[5] + 0.3, B[6] + 0.2)


def s7_reward(c, t, u):
    ev = ease(u)
    sky(c, t, 1200, heat=0.4 * (1 - ev), night=0.7 * ev)
    dunes(c, 1200, 0.9, t, night=0.6 * ev)
    birds(c, t, 0.9)
    c.save(); cam(c, 1.03 + 0.08 * ev, 0, 20 * u, 1.0)
    mud(c, 540, 1720, 1.3, 1.0, wet=1.0)
    dog(c, 820, 1580, 0.8, t, 1.0, pant=0.0, drink=0.0, face=-1)
    c.restore()
    k = clamp((t - wt(12, "living")) / 0.8)
    mercy(c, t, 0.5 * k, 540, 1500)
    motes(c, t, (255, 230, 170), a=0.45)
    big(c, t, wt(11, "reward"), L[12], "A REWARD", "FOR US?")
    big(c, t, wt(12, "any"), None, "ANY LIVING", "BEING", w1=wt(12, "being"))
    lab(c, "SAHIH AL-BUKHARI 2363", t, B[6] + 0.3, B[7] + 0.2)


def s8_end(c, t, u):
    lin(c, (0, 0, W, 1200), [(0, (10, 12, 30)), (1, (40, 46, 80))])
    stars(c, t, 0.9, ymax=900)
    waves(c, t, 1200)
    boat(c, 540, 1640, 1.1, 1.0, t)
    motes(c, t, (200, 220, 255), a=0.3)
    tf = wt(13, "Follow")
    d = ease(clamp((t - L[13] + 0.2) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 2", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "PROPHET NUH  ·  THE ARK  ·  NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)


SCENES = [s1_hook, s2_road, s3_down, s4_dog, s5_shoe, s6_give, s7_reward, s8_end]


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
