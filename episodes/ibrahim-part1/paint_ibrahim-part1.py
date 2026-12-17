"""Ibrahim Part 1, illustrated: The Star, the Moon and the Sun (Al-An'am 6:74-79). No people drawn.
Ibrahim (AS) is a glowing light only; his father and people are shown only through a lamp-lit doorway and their idols.
"""
import argparse, json, math, pathlib, subprocess, sys, time
import numpy as np
import skia

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT.parents[1] / "engine" / "core"))
import paint as K
from paint import P, lin, radial, text, light, motes, stars, star_orn, cam, clamp, ease, palm, W, H, FPS, GOLD, CREAM, TF_COND, TF_SANS

TIM = json.loads((ROOT / "audio/timing.json").read_text())
SEG = TIM["segments"]; DUR = TIM["total_duration"]
L = {s["id"]: s["start"] for s in SEG}; E = {s["id"]: s["end"] for s in SEG}


def wt(i, word, nth=1):
    s = next(x for x in SEG if x["id"] == i)
    ws = s["vo"].split(); tot = sum(len(w) for w in ws); acc = 0; k = 0
    for w in ws:
        if w.lower().strip(".,:!?'\"“”").startswith(word.lower()):
            k += 1
            if k == nth:
                return s["start"] + (s["end"] - s["start"]) * acc / tot
        acc += len(w)
    return s["start"]


B = [0.0] + [L[i] - 0.15 for i in (2, 4, 5, 6, 8, 10, 11)] + [DUR]
XF = 0.45
lab = K.label
HZ = 1300  # horizon
NIGHT = (8, 10, 28)
DIM = [(0, (6, 8, 16, 0)), (0.45, (6, 8, 16, 150)), (1, (6, 8, 16, 0))]


# ------------------------------------------------------------- pieces
def sky(c, top, mid, bot, y1=HZ):
    c.drawRect(skia.Rect.MakeWH(W, H), P(bot))
    lin(c, (0, 0, W, y1 + 40), [(0, top), (0.65, mid), (1, bot)])


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def dunes(c, y0, rgb, ph=0.0, amp=50, a=1.0):
    p = skia.Path(); p.moveTo(-60, H + 40); p.lineTo(-60, y0)
    for j in range(7):
        x = -60 + j * 200
        p.quadTo(x + 100, y0 - amp * (0.6 + 0.4 * math.sin(j * 1.3 + ph)), x + 200, y0)
    p.lineTo(W + 60, H + 40); p.close()
    c.drawPath(p, P(rgb, a))


def ground(c, y0, top, bot):
    lin(c, (0, y0, W, H), [(0, top), (1, bot)])


def hilltop(c, x, base, w, h, rgb, a=1.0):
    p = skia.Path(); p.moveTo(x - w / 2, base); p.cubicTo(x - w * 0.3, base - h * 0.6, x - w * 0.12, base - h, x, base - h)
    p.cubicTo(x + w * 0.12, base - h, x + w * 0.3, base - h * 0.6, x + w / 2, base); p.close()
    c.drawPath(p, P(rgb, a))


def sun(c, x, y, r, a=1.0):
    radial(c, x, y, r * 4.5, (255, 200, 110), 0.5 * a)
    c.drawCircle(x, y, r, P((255, 222, 140), a))
    c.drawCircle(x, y, r * 0.7, P((255, 244, 200), 0.8 * a))


def moon(c, x, y, r, a=1.0):
    """A full moon with soft craters."""
    radial(c, x, y, r * 3.4, (210, 220, 255), 0.4 * a)
    c.drawCircle(x, y, r, P((236, 238, 250), a))
    for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.15, 0.16), (0.05, 0.42, 0.12), (0.35, -0.35, 0.1)):
        c.drawCircle(x + dx * r, y + dy * r, rr * r, P((200, 204, 226), 0.6 * a))


def bright_star(c, x, y, r, t, a=1.0):
    radial(c, x, y, r * 7, (255, 244, 210), 0.55 * a)
    tw = 1 + 0.12 * math.sin(t * 5)
    for ang in (0, math.pi / 2):
        c.save(); c.translate(x, y); c.rotate(math.degrees(ang) + 10 * math.sin(t * 0.4))
        c.drawLine(-r * 4 * tw, 0, r * 4 * tw, 0, P((255, 248, 225), 0.7 * a, stroke=3, blur=2))
        c.restore()
    c.drawCircle(x, y, r, P((255, 252, 236), a))


def horizon_mask(c, y, rgb, a=1.0):
    """Covers everything below the horizon so a body can sink behind it."""
    c.drawRect(skia.Rect.MakeLTRB(0, y, W, H), P(rgb, a))


def rays(c, x, y, g, t, rgb=(255, 236, 180)):
    for k in range(11):
        ang = math.pi / 2 + (k - 5) * 0.1 + math.sin(t * 0.5 + k) * 0.02
        c.drawLine(x, y - 1500, x + math.cos(ang) * 320, y, P(rgb, 0.09 * g, stroke=54, blur=14))
    radial(c, x, y, 380, rgb, 0.3 * g)


def idol(c, x, base, h, w, a=1.0, glow=0.0, broken=0.0):
    """A plain carved standing stone: no face, no figure. broken tips the top half over."""
    c.save(); c.translate(x, base)
    c.drawOval(skia.Rect.MakeXYWH(-w, -16, 2 * w, 32), P((0, 0, 0), 0.4 * a, blur=10))
    if broken <= 0:
        p = skia.Path(); p.moveTo(-w / 2, 0); p.lineTo(-w * 0.42, -h * 0.9); p.quadTo(0, -h * 1.05, w * 0.42, -h * 0.9); p.lineTo(w / 2, 0); p.close()
        c.drawPath(p, P((92, 80, 74), a))
        lin(c, (-w / 2, -h, w / 2, 0), [(0, (255, 190, 120, int(70 * glow * a))), (1, (20, 14, 12, int(120 * a)))])
        for k in range(3):
            c.drawLine(-w * 0.4, -h * (0.25 + k * 0.2), w * 0.4, -h * (0.25 + k * 0.2), P((60, 50, 46), 0.6 * a, stroke=4))
    else:
        p = skia.Path(); p.moveTo(-w / 2, 0); p.lineTo(-w * 0.46, -h * 0.45); p.lineTo(-w * 0.1, -h * 0.52); p.lineTo(w * 0.2, -h * 0.4)
        p.lineTo(w * 0.46, -h * 0.5); p.lineTo(w / 2, 0); p.close()
        c.drawPath(p, P((92, 80, 74), a))
        lin(c, (-w / 2, -h * 0.5, w / 2, 0), [(0, (255, 190, 120, int(50 * glow * a))), (1, (20, 14, 12, int(120 * a)))])
        c.save(); c.translate(w * 0.9 * broken, -h * 0.05); c.rotate(-80 * broken)
        q = skia.Path(); q.moveTo(-w * 0.42, 0); q.lineTo(-w * 0.42, -h * 0.45); q.quadTo(0, -h * 0.6, w * 0.42, -h * 0.45); q.lineTo(w * 0.42, 0); q.close()
        c.drawPath(q, P((84, 72, 66), a)); c.restore()
        for k in range(5):
            c.drawRect(skia.Rect.MakeXYWH(-w + k * w * 0.45, -14 - (k % 2) * 6, 18, 14), P((80, 70, 64), a))
    c.drawRect(skia.Rect.MakeXYWH(-w * 0.65, -24, w * 1.3, 24), P((70, 60, 56), a))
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


def hall(c, t, a=1.0):
    """Inside a temple: dark stone walls, an arched back, warm floor."""
    lin(c, (0, 0, W, H), [(0, (26, 18, 16)), (0.6, (60, 40, 30)), (1, (30, 20, 16))])
    for x in (90, 990):
        c.drawRect(skia.Rect.MakeLTRB(x - 60, 300, x + 60, 1560), P((72, 54, 42), a))
        c.drawRect(skia.Rect.MakeLTRB(x - 80, 280, x + 80, 330), P((96, 72, 54), a))
    arch = skia.Path(); arch.moveTo(260, 1560); arch.lineTo(260, 760); arch.quadTo(540, 420, 820, 760); arch.lineTo(820, 1560); arch.close()
    c.drawPath(arch, P((44, 32, 28), a))
    ground(c, 1560, (96, 70, 50), (36, 26, 20))


def doorway(c, x, base, w, h, t, a=1.0):
    """A house door with lamplight spilling out: the father's house, no one shown."""
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2 - 30, base - h - 30, w + 60, h + 30), P((120, 90, 64), a))
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, base - h, w, h), P((255, 196, 120), 0.85 * a))
    radial(c, x, base - h * 0.4, w * 1.6, (255, 190, 110), 0.35 * a)
    sp = skia.Path(); sp.moveTo(x - w / 2, base); sp.lineTo(x + w / 2, base); sp.lineTo(x + w * 1.4, base + 260); sp.lineTo(x - w * 1.4, base + 260); sp.close()
    c.drawPath(sp, P((255, 196, 120), 0.18 * a, blur=10))


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    a = clamp((t - t0) / 0.4) * clamp((t1 - t) / 0.4)
    if a > 0:
        lin(c, (0, 260, W, 690), [(0, (6, 8, 16, 0)), (0.4, (6, 8, 16, int(120 * a))), (1, (6, 8, 16, 0))])
        if l1:
            text(c, l1, 540, 400, s1, TF_COND, c1, a, 0.06)
        text(c, l2, 540, 520 if l1 else 470, s2, TF_COND, c2, a, 0.08)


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


def arc_pos(k, x0, x1, ytop, ybot):
    """Position along a rising-and-setting arc, k from 0 (rising) to 1 (set)."""
    x = x0 + (x1 - x0) * k
    y = ybot - (ybot - ytop) * math.sin(math.pi * clamp(k))
    return x, y


def watcher(c, t, x=300, base=1500, h=260, rgb=(28, 24, 40)):
    """Ibrahim (AS) on a low hill, a glowing light only."""
    hilltop(c, x, base + 60, 760, h, rgb)
    light(c, x, base - h + 20, 36, t, 1.0)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    tm, ts, tt = L[1] + 1.93, L[1] + 3.92, L[1] + 6.0
    ks = clamp((t - 0.0) / (tm - 0.3)); km = clamp((t - tm + 0.4) / (ts - tm)); kn = clamp((t - ts + 0.4) / (tt - ts))
    day = math.sin(math.pi * kn) if t > ts - 0.4 else 0.0
    sky(c, mix(NIGHT, (90, 130, 190), day), mix((24, 22, 50), (230, 160, 110), day), mix((50, 36, 60), (250, 200, 140), day))
    stars(c, t, 0.9 * (1 - day), 1100)
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 20 * u, 0.6)
    if t < tm + 0.3:                                                     # the star sinks
        x, y = 760 + 40 * ks, 860 + 480 * ease(ks)
        bright_star(c, x, y, 12, t, clamp((tm + 0.3 - t) / 0.4))
    if tm - 0.4 < t < ts + 0.3:                                          # the moon rises and sets
        x, y = arc_pos(km, 900, 180, 800, 1400)
        moon(c, x, y, 70, clamp((t - tm + 0.4) / 0.4) * clamp((ts + 0.3 - t) / 0.4))
    if t > ts - 0.4:                                                     # the sun rises and sets
        x, y = arc_pos(kn, 920, 160, 820, 1420)
        sun(c, x, y, 90, clamp((t - ts + 0.4) / 0.4))
    c.restore()
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 20 * u, 1.0)
    horizon_mask(c, HZ, mix((30, 24, 40), (120, 86, 66), day))
    dunes(c, HZ + 40, mix((24, 20, 36), (110, 78, 60), day), 0.4, 60)
    ground(c, 1460, mix((30, 24, 36), (130, 96, 70), day), (14, 10, 16))
    watcher(c, t, 300, 1560, 220, mix((20, 18, 30), (90, 64, 50), day))
    motes(c, t, (255, 230, 190), a=0.3)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET IBRAHIM  ·  PART 1", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 0.5, tm - 0.1, "", "THE STAR SET", s2=170)
    bigtext(c, t, tm, ts - 0.1, "", "THE MOON SET", s2=170, c2=(220, 226, 250))
    bigtext(c, t, ts, tt - 0.1, "", "THE SUN SET", s2=170, c2=(255, 214, 140))
    bigtext(c, t, tt, B[1] + 0.2, "THEN IBRAHIM", "SPOKE...", s1=120, s2=170)
    lab(c, "AL-AN'AM 6:76-78", t, 3.1, B[1] + 0.2)


def s2_idols(c, t, u):
    hall(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    for k, (x, h, w) in enumerate([(300, 420, 120), (540, 560, 160), (780, 420, 120)]):
        idol(c, x, 1560, h, w, 1.0, 0.8)
    for x in (170, 910):
        lamp(c, x, 1500, 0.8, t, 1.0)
    doorway(c, 960, 1560, 120, 260, t, 0.0)
    light(c, 540, 1760, 40, t, 1.0)                                      # Ibrahim (AS), facing the idols
    motes(c, t, (255, 210, 150), a=0.35)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    tq = wt(2, "You", 2)
    bigtext(c, t, B[1] + 0.2, wt(2, "Do") - 0.1, "TO HIS FATHER", "AZAR", s1=110, s2=170)
    bigtext(c, t, wt(2, "Do"), tq - 0.1, "“DO YOU TAKE", "IDOLS AS GODS?”", s1=110, s2=150)
    bigtext(c, t, tq, B[2] + 0.2, "“YOU ARE CLEARLY", "ASTRAY”", s1=110, s2=170, c2=(255, 214, 140))
    lab(c, "AL-AN'AM 6:74", t, B[1] + 0.3, B[2] + 0.2)


def s3_star(c, t, u):
    sky(c, NIGHT, (20, 20, 48), (40, 32, 58))
    stars(c, t, 0.9, 1200)
    c.save(); cam(c, 1.04 + 0.14 * ease(u), -20 * u, 10 * u, 0.7)
    g = ease(clamp((t - wt(4, "saw")) / 0.8))
    bright_star(c, 720, 860, 10 + 6 * g, t, 0.5 + 0.5 * g)
    c.restore()
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, 20 * u, 1.0)
    dunes(c, HZ + 40, (24, 20, 36), 1.0, 60)
    ground(c, 1460, (30, 24, 36), (12, 10, 16))
    watcher(c, t, 320, 1560, 220, (20, 18, 30))
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    tl = wt(4, "This")
    bigtext(c, t, B[2] + 0.2, tl - 0.1, "THE NIGHT", "COVERED HIM", s1=110, s2=160)
    bigtext(c, t, tl, B[3] + 0.2, "", "“THIS IS MY LORD”", s2=150)
    lab(c, "AL-AN'AM 6:76", t, B[2] + 0.3, B[3] + 0.2)


def s4_set(c, t, u):
    k = ease(clamp((t - B[3]) / max(0.5, wt(5, "I") - B[3])))
    sky(c, NIGHT, (20, 20, 48), (44, 34, 58))
    stars(c, t, 0.8, 1200)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 0.7)
    bright_star(c, 720 + 60 * k, 860 + 500 * k, 14, t, 1.0)
    c.restore()
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    horizon_mask(c, HZ, (30, 24, 40))
    dunes(c, HZ + 40, (24, 20, 36), 1.0, 60)
    ground(c, 1460, (30, 24, 36), (12, 10, 16))
    watcher(c, t, 320, 1560, 220, (20, 18, 30))
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[3] + 0.2, wt(5, "I") - 0.1, "", "BUT IT SET", s2=170)
    bigtext(c, t, wt(5, "I"), B[4] + 0.2, "“I DO NOT LOVE", "THINGS THAT SET”", s1=110, s2=150, c2=(255, 214, 140))
    lab(c, "AL-AN'AM 6:76", t, B[3] + 0.3, B[4] + 0.2)


def s5_moon(c, t, u):
    tb = wt(6, "But")
    k = clamp((t - B[4]) / (B[5] - B[4] - 0.2))
    bg = (12, 16, 40)
    sky(c, bg, (30, 36, 70), (54, 52, 80))
    stars(c, t, 0.6, 1200)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 0.7)
    x, y = arc_pos(0.15 + 0.85 * k, 960, 140, 860, 1420)
    moon(c, x, y, 90, 1.0)
    c.restore()
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    horizon_mask(c, HZ, (34, 34, 56))
    dunes(c, HZ + 40, (30, 30, 50), 2.0, 60)
    ground(c, 1460, (40, 40, 60), (14, 14, 22))
    watcher(c, t, 540, 1580, 200, (26, 26, 40))
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[4] + 0.2, tb - 0.1, "THE MOON ROSE", "“THIS IS MY LORD”", s1=110, s2=140, c2=(220, 226, 250))
    bigtext(c, t, tb, B[5] + 0.2, "", "IT SET TOO", s2=170, c2=(220, 226, 250))
    lab(c, "AL-AN'AM 6:77", t, B[4] + 0.3, B[5] + 0.2)


def s6_sun(c, t, u):
    ta = wt(8, "And", 1)
    k = clamp((t - B[5]) / (B[6] - B[5] - 0.2))
    day = math.sin(math.pi * clamp(0.1 + 0.85 * k))
    sky(c, mix((40, 30, 60), (90, 140, 200), day), mix((200, 110, 80), (220, 190, 150), day), mix((250, 170, 110), (250, 220, 170), day))
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 20 * u, 0.7)
    x, y = arc_pos(0.1 + 0.85 * k, 980, 120, 880, 1440)
    sun(c, x, y, 120, 1.0)
    c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 20 * u, 1.0)
    horizon_mask(c, HZ, mix((90, 60, 50), (170, 124, 86), day))
    dunes(c, HZ + 40, mix((80, 54, 44), (160, 116, 80), day), 0.7, 60)
    ground(c, 1460, mix((90, 64, 50), (176, 130, 90), day), (40, 28, 22))
    palm(c, 880, 1500, 520, mix((40, 28, 22), (70, 52, 36), day), t)
    watcher(c, t, 360, 1580, 220, mix((60, 42, 36), (120, 86, 62), day))
    motes(c, t, (255, 230, 180), a=0.3)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[5] + 0.2, ta - 0.1, "“THIS IS MY LORD,", "THIS IS GREATER”", s1=104, s2=140, c2=(255, 214, 140))
    bigtext(c, t, ta, B[6] + 0.2, "", "AND THE SUN SET", s2=150, c2=(255, 214, 140))
    lab(c, "AL-AN'AM 6:78", t, B[5] + 0.3, B[6] + 0.2)


def s7_face(c, t, u):
    g = ease(clamp((t - B[6]) / 2.0))
    sky(c, (20, 24, 60), (120, 110, 150), (240, 200, 160))
    stars(c, t, 0.5 * (1 - g), 900)
    c.save(); cam(c, 1.02 + 0.12 * ease(u), 0, -30 * u, 1.0)
    dunes(c, 1360, (90, 70, 74), 0.2, 70)
    dunes(c, 1480, (60, 46, 50), 1.6, 50)
    ground(c, 1560, (70, 54, 56), (20, 16, 18))
    rays(c, 540, 1420, 0.5 + 0.5 * g, t)
    light(c, 540, 1420, 44, t, 1.1)                                      # Ibrahim (AS), turning to his Lord
    motes(c, t, (255, 236, 200), a=0.45 * g)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[6] + 0.2, wt(10, "the", 1) - 0.1, "", "“I TURN MY FACE”", s2=150)
    bigtext(c, t, wt(10, "the", 1), B[7] + 0.2, "TO THE CREATOR OF", "THE HEAVENS AND EARTH", s1=96, s2=104, c2=(255, 232, 180))
    lab(c, "AL-AN'AM 6:79", t, B[6] + 0.3, B[7] + 0.2)


def s8_next(c, t, u):
    hall(c, t)
    g = ease(clamp((t - B[7] - 0.4) / 1.2))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    for k, (x, h, w) in enumerate([(300, 420, 120), (780, 420, 120)]):
        idol(c, x, 1560, h, w, 1.0, 0.5, broken=g)
    idol(c, 540, 1560, 560, 160, 1.0, 0.6)                               # the biggest, left standing
    for x in (170, 910):
        lamp(c, x, 1500, 0.8, t, 0.7)
    c.restore()
    tf = wt(11, "Follow")
    a = clamp((t - B[7] - 0.2) / 0.4) * clamp((tf - 0.6 - t) / 0.4)
    if a > 0:
        text(c, "NEXT", 540, 380, 110, TF_COND, CREAM, a, 0.08)
        text(c, "THE BROKEN IDOLS", 540, 520, 130, TF_COND, GOLD, a, 0.06)
    if end_card(c, t, tf, "PART 2", "THE BROKEN IDOLS  ·  NEXT") <= 0:
        lab(c, "AL-ANBIYA 21:58", t, B[7] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_idols, s3_star, s4_set, s5_moon, s6_sun, s7_face, s8_next]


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
