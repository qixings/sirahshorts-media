"""Ibrahim Part 3, illustrated: Into the Fire (Al-Anbiya 21:66-71, As-Saffat 37:97-98, Al-Ankabut 29:24). No people drawn.
Ibrahim (AS) is a glowing light only; his people are lanterns; the structure is a plain stone enclosure.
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


B = [0.0] + [L[i] - 0.15 for i in (2, 4, 6, 7, 8, 9, 11)] + [DUR]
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


# ------------------------------------------------------------- part 2 pieces
IDOLS = [(200, 380, 110), (370, 470, 130), (710, 470, 130), (880, 380, 110)]   # small idols; the biggest stands at 540


def temple(c, t, u, broken=(0, 0, 0, 0), glow=0.8, lamp_a=1.0, big_glow=0.6, dark=0.0):
    hall(c, t)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    for k, (x, h, w) in enumerate(IDOLS):
        idol(c, x, 1560, h, w, 1.0, glow, broken=broken[k])
    idol(c, 540, 1580, 640, 180, 1.0, big_glow)
    for x in (110, 970):
        lamp(c, x, 1480, 0.75, t, lamp_a)
    c.restore()
    if dark > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((4, 4, 10), dark))


def lanterns(c, t, n, k, cx=540, cy=1700, rx=420, ry=90, a=1.0, ph=0.0):
    """The people, shown only as small lamps; k from 0 (far, at the door) to 1 (gathered in a ring)."""
    for j in range(n):
        ang = math.pi * (0.1 + 0.8 * j / max(1, n - 1)) + ph
        tx, ty = cx + rx * math.cos(ang), cy + ry * math.sin(ang) * 0.6 + 40
        sx, sy = 960, 1500
        x, y = sx + (tx - sx) * k, sy + (ty - sy) * k
        lamp(c, x, y, 0.42, t + j, a)


def fire_glow(c, t, g):
    lin(c, (0, 900, W, H), [(0, (255, 120, 40, 0)), (1, (255, 110, 30, int(200 * g)))])
    for j in range(40):
        ph = (t * (0.25 + 0.02 * (j % 5)) + j * 0.137) % 1.0
        x = (j * 97) % W + 30 * math.sin(t * 2 + j)
        y = H - ph * 1100
        c.drawCircle(x, y, 3 + (j % 3), P((255, 190, 90), g * (1 - ph) * 0.9, blur=2))


# ------------------------------------------------------------- part 3 pieces
COOL = (150, 205, 255)
ENC_X, ENC_BASE = 540, 1640


def flames(c, x, base, s, t, a=1.0, cool=0.0):
    """Tall layered flames; cool (0..1) turns them into a soft pale-blue calm glow."""
    c.save(); c.translate(x, base); c.scale(s, s)
    hot1, hot2 = (255, 120, 40), (255, 200, 90)
    k1, k2 = mix(hot1, (120, 180, 255), cool), mix(hot2, (210, 235, 255), cool)
    hsc = 1.0 - 0.55 * cool
    radial(c, 0, -220, 620, mix((255, 140, 60), COOL, cool), 0.55 * a)
    for k in range(9):
        ph = t * (5.5 - 3.5 * cool) + k * 1.1
        xx = (k - 4) * 48
        hh = (300 + 120 * math.sin(k * 2.3)) * hsc + 40 * math.sin(ph) * (1 - cool)
        f = skia.Path()
        f.moveTo(xx - 70, 0)
        f.cubicTo(xx - 90, -hh * 0.4, xx + 22 * math.sin(ph), -hh * 0.7, xx + 10 * math.sin(ph * 0.7), -hh)
        f.cubicTo(xx + 40, -hh * 0.6, xx + 90, -hh * 0.35, xx + 70, 0); f.close()
        c.drawPath(f, P(k1, 0.55 * a, blur=6))
    for k in range(6):
        ph = t * (6.5 - 4 * cool) + k * 1.7
        xx = (k - 2.5) * 50
        hh = (190 + 60 * math.sin(k * 1.9)) * hsc + 25 * math.sin(ph) * (1 - cool)
        f = skia.Path()
        f.moveTo(xx - 40, 0); f.cubicTo(xx - 50, -hh * 0.5, xx + 12 * math.sin(ph), -hh * 0.8, xx, -hh)
        f.cubicTo(xx + 24, -hh * 0.6, xx + 50, -hh * 0.3, xx + 40, 0); f.close()
        c.drawPath(f, P(k2, 0.8 * a, blur=3))
    c.restore()


def sparks(c, t, g, cool=0.0, x0=540, spread=420, top=700, base=1600):
    rgb = mix((255, 190, 90), (200, 230, 255), cool)
    for j in range(46):
        sp = (0.22 + 0.03 * (j % 5)) * (1 - 0.6 * cool)
        ph = (t * sp + j * 0.137) % 1.0
        x = x0 + ((j * 97) % (2 * spread) - spread) * (0.6 + 0.4 * ph) + 26 * math.sin(t * 2 + j)
        y = base - ph * (base - top)
        c.drawCircle(x, y, 2.5 + (j % 3), P(rgb, g * (1 - ph) * 0.9, blur=2))


def enclosure(c, x, base, g, t, a=1.0, glow=0.0, gcol=(255, 150, 70)):
    """A plain stone enclosure, built row by row as g goes 0..1. No figures."""
    rows, cols = 8, 9
    bw, bh = 104, 58
    w = cols * bw
    if glow > 0:
        radial(c, x, base - 260, 640, gcol, 0.35 * glow)
    for r in range(rows):
        gr = clamp(g * (rows + 1) - r)
        if gr <= 0:
            break
        for k in range(cols):
            off = (r % 2) * bw / 2
            xx = x - w / 2 + k * bw + off - (bw / 2 if r % 2 else 0)
            if xx < x - w / 2 - 10 or xx + bw > x + w / 2 + 10:
                continue
            drop = (1 - ease(gr)) * 80
            yy = base - (r + 1) * bh - drop
            shade = 0.82 + 0.18 * math.sin(k * 1.7 + r * 2.1)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx + 3, yy + 3, bw - 6, bh - 6), 8, 8),
                        P(tuple(int(v * shade) for v in (118, 96, 80)), a * ease(gr)))
            if glow > 0:
                c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx + 3, yy + 3, bw - 6, 10), 6, 6),
                            P(gcol, 0.35 * glow * a * ease(gr)))


def front_wall(c, x, base, a=1.0, glow=0.0, gcol=(255, 150, 70)):
    """Low front wall drawn over the fire so the flames rise from inside the enclosure."""
    bw, bh = 104, 58
    for r in range(3):
        for k in range(9):
            xx = x - 468 + k * bw + (r % 2) * 26
            if xx + bw > x + 480:
                continue
            yy = base - (r + 1) * bh
            shade = 0.7 + 0.15 * math.sin(k * 1.7 + r * 2.1)
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx + 3, yy + 3, bw - 6, bh - 6), 8, 8),
                        P(tuple(int(v * shade) for v in (110, 88, 74)), a))
            c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(xx + 3, yy + 3, bw - 6, 8), 6, 6), P(gcol, 0.4 * glow * a))


def palace(c, cx, base, s, shade=1.0, glow=0.0):
    """A distant palace with columns and a pediment (no one shown)."""
    cl = tuple(int(v * shade) for v in (120, 84, 56))
    c.drawRect(skia.Rect.MakeLTRB(cx - 330 * s, base - 40 * s, cx + 330 * s, base), P(cl))
    for k in range(6):
        K.column(c, cx - 275 * s + k * 110 * s, base - 330 * s, base - 40 * s, 52 * s, 0, 0.8 * shade)
    c.drawRect(skia.Rect.MakeLTRB(cx - 330 * s, base - 390 * s, cx + 330 * s, base - 330 * s), P(cl))
    tri = skia.Path(); tri.moveTo(cx - 330 * s, base - 390 * s); tri.lineTo(cx, base - 520 * s); tri.lineTo(cx + 330 * s, base - 390 * s); tri.close()
    c.drawPath(tri, P(tuple(int(v * 0.85) for v in cl)))
    if glow > 0:
        radial(c, cx, base - 200 * s, 380 * s, (255, 170, 90), 0.3 * glow)


def night_plain(c, t, u, warm=0.0):
    sky(c, mix((8, 10, 28), (30, 12, 16), warm), mix((30, 28, 64), (100, 40, 26), warm), mix((70, 54, 74), (170, 70, 34), warm))
    stars(c, t, 0.9 * (1 - warm), 1100)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 0.6)
    dunes(c, HZ + 40, mix((26, 24, 40), (40, 18, 16), warm), 0.8, 60)
    c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1420, mix((34, 30, 44), (60, 28, 18), warm), (12, 10, 14))
    c.restore()


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    tth = wt(1, "Then")
    k = ease(clamp((t - tth) / 1.2))
    night_plain(c, t, u, warm=1.0 - 0.6 * k)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    enclosure(c, ENC_X, ENC_BASE, 1.0, t, glow=1.0 - 0.5 * k, gcol=mix((255, 150, 70), COOL, k))
    flames(c, ENC_X, ENC_BASE - 120, 1.15, t, 1.0, cool=k)
    front_wall(c, ENC_X, ENC_BASE, glow=1.0, gcol=mix((255, 150, 70), COOL, k))
    sparks(c, t, 0.8, cool=k)
    light(c, ENC_X, ENC_BASE - 240, 40, t, 0.6 + 0.6 * k)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET IBRAHIM  ·  PART 3", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, 0.4, tth - 0.1, "THEY PLANNED", "TO BURN HIM", s1=120, s2=170, c2=(255, 170, 100))
    bigtext(c, t, tth, B[1] + 0.2, "THEN ALLAH SPOKE", "TO THE FIRE", s1=110, s2=160, c2=(220, 236, 255))
    lab(c, "AL-ANBIYA 21:68-70", t, 3.1, B[1] + 0.2)


def s2_uff(c, t, u):
    temple(c, t, u, broken=(1, 1, 1, 1), glow=0.3, lamp_a=0.8, big_glow=0.6)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    lanterns(c, t, 7, 1.0, 540, 1640, 440, 80, 0.9)
    light(c, 540, 1700, 40, t, 1.0)                                      # Ibrahim (AS), among them
    motes(c, t, (255, 210, 150), a=0.3)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[1] + 0.2, L[3] - 0.15, "“DO YOU WORSHIP WHAT", "CANNOT BENEFIT OR HARM YOU?”", s1=88, s2=86)
    bigtext(c, t, L[3], B[2] + 0.2, "“UFF TO YOU”", "WILL YOU NOT USE REASON?", s1=130, s2=96, c2=(255, 214, 140))
    lab(c, "AL-ANBIYA 21:66-67", t, B[1] + 0.3, B[2] + 0.2)


def s3_burn(c, t, u):
    k = ease(clamp((t - B[2]) / 2.5))
    night_plain(c, t, u, warm=0.25 + 0.35 * k)
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 30 * u, 1.0)
    for ring, (n, rx, ry, cy, s) in enumerate(((9, 470, 90, 1620, 0.42), (7, 330, 60, 1560, 0.34))):
        for j in range(n):
            ang = math.pi * (0.05 + 0.9 * j / (n - 1))
            sh = 6 * math.sin(t * 7 + j * 1.3) * k                          # an agitated crowd of lamps
            lamp(c, 540 + rx * math.cos(ang) + sh, cy + ry * math.sin(ang) * 0.6, s, t + j, 1.0)
    light(c, 540, 1500, 38, t, 1.0)                                      # Ibrahim (AS), surrounded
    fire_glow(c, t, 0.25 * k)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[2] + 0.2, L[5] - 0.15, "“KILL HIM,", "OR BURN HIM”", s1=130, s2=170, c2=(255, 170, 100))
    bigtext(c, t, L[5], B[3] + 0.2, "“BURN HIM, AND", "SUPPORT YOUR GODS”", s1=110, s2=130, c2=(255, 170, 100))
    lab(c, "AL-ANKABUT 29:24", t, B[2] + 0.3, L[5] - 0.1)
    lab(c, "AL-ANBIYA 21:68", t, L[5], B[3] + 0.2)


def s4_build(c, t, u):
    g = clamp((t - B[3]) / max(1.0, (B[4] - B[3]) * 0.85))
    night_plain(c, t, u, warm=0.6)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    enclosure(c, ENC_X, ENC_BASE, g, t)
    for j in range(6):
        ang = math.pi * (0.05 + 0.9 * j / 5)
        lamp(c, 540 + 520 * math.cos(ang), 1760 + 50 * math.sin(ang), 0.4, t + j, 0.9)
    fire_glow(c, t, 0.35)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[3] + 0.2, B[4] + 0.2, "“BUILD A STRUCTURE", "FOR HIM”", s1=110, s2=170, c2=(255, 170, 100))
    lab(c, "AS-SAFFAT 37:97", t, B[3] + 0.3, B[4] + 0.2)


def s5_command(c, t, u):
    tf = wt(7, "O")
    k = ease(clamp((t - tf) / 1.6))
    night_plain(c, t, u, warm=0.9 * (1 - k))
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 30 * u, 1.0)
    gc = mix((255, 150, 70), COOL, k)
    enclosure(c, ENC_X, ENC_BASE, 1.0, t, glow=1.0, gcol=gc)
    flames(c, ENC_X, ENC_BASE - 120, 1.25, t, 1.0, cool=k)
    front_wall(c, ENC_X, ENC_BASE, glow=1.0, gcol=gc)
    sparks(c, t, 0.9, cool=k)
    light(c, ENC_X, ENC_BASE - 250, 40, t, 0.7 + 0.5 * k)               # Ibrahim (AS), inside, unharmed
    if k > 0:
        radial(c, ENC_X, ENC_BASE - 300, 700, COOL, 0.25 * k)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[4] + 0.2, tf - 0.1, "BUT ALLAH", "SAID", s1=120, s2=190)
    bigtext(c, t, tf, B[5] + 0.2, "“O FIRE, BE COOLNESS", "AND SAFETY”", s1=100, s2=170, c2=(220, 236, 255))
    lab(c, "AL-ANBIYA 21:69", t, B[4] + 0.3, B[5] + 0.2)


def s6_saved(c, t, u):
    night_plain(c, t, u, warm=0.0)
    c.save(); cam(c, 1.05 + 0.1 * ease(u), 0, 30 * u, 1.0)
    enclosure(c, ENC_X, ENC_BASE, 1.0, t, glow=0.6, gcol=COOL)
    flames(c, ENC_X, ENC_BASE - 120, 1.25, t, 0.7, cool=1.0)
    front_wall(c, ENC_X, ENC_BASE, glow=0.6, gcol=COOL)
    sparks(c, t, 0.7, cool=1.0)
    rays(c, ENC_X, ENC_BASE - 250, 0.6, t, (230, 240, 255))
    light(c, ENC_X, ENC_BASE - 250, 46, t, 1.25)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[5] + 0.2, B[6] + 0.2, "ALLAH SAVED HIM", "FROM THE FIRE", s1=120, s2=170, c2=(220, 236, 255))
    lab(c, "AL-ANKABUT 29:24", t, B[5] + 0.3, B[6] + 0.2)


def s7_losers(c, t, u):
    d = ease(clamp((t - B[6]) / 3.0))
    sky(c, (24, 30, 64), (150, 110, 120), (255, 196, 140))
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, -10 * u, 0.6)
    sun(c, 860, HZ - 60 - 80 * d, 70, 0.9)
    dunes(c, HZ + 40, (70, 50, 60), 0.8, 60)
    c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1420, (90, 66, 60), (24, 18, 18))
    enclosure(c, ENC_X, ENC_BASE, 1.0, t, glow=0.3, gcol=COOL)
    light(c, ENC_X, ENC_BASE - 250, 44, t, 1.2)
    for j in range(7):                                                   # the people's lamps, scattering and fading
        ang = math.pi * (0.05 + 0.9 * j / 6)
        rr = 520 + 380 * d
        lamp(c, 540 + rr * math.cos(ang), 1780 + 60 * math.sin(ang), 0.4, t + j, 1.0 - 0.8 * d, glow=1.0 - 0.8 * d)
    motes(c, t, (255, 230, 190), a=0.3)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[6] + 0.2, L[10] - 0.15, "THEY PLANNED AGAINST HIM", "THEY BECAME THE LOSERS", s1=84, s2=100, c2=(255, 214, 140))
    bigtext(c, t, L[10], B[7] + 0.2, "SIGNS FOR A PEOPLE", "WHO BELIEVE", s1=100, s2=170)
    lab(c, "AL-ANBIYA 21:70", t, B[6] + 0.3, L[10] - 0.1)
    lab(c, "AL-ANKABUT 29:24", t, L[10], B[7] + 0.2)


def s8_next(c, t, u):
    g = ease(clamp((t - B[7]) / 2.5))
    sky(c, (16, 12, 30), (80, 44, 60), (190, 110, 70))
    stars(c, t, 0.5, 900)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 20 * u, 1.0)
    dunes(c, HZ + 40, (40, 26, 34), 0.5, 60)
    ground(c, 1460, (60, 40, 40), (18, 12, 14))
    palace(c, 600, 1480, 1.05, 0.8, glow=0.6 * g)
    light(c, 220 + 120 * g, 1560, 38, t, 1.0)                            # Ibrahim (AS), approaching the king's palace
    c.restore()
    tf = wt(11, "Follow")
    a = clamp((t - B[7] - 0.2) / 0.4) * clamp((tf - 0.5 - t) / 0.4)
    if a > 0:
        lin(c, (0, 260, W, 690), [(0, (6, 8, 16, 0)), (0.4, (6, 8, 16, int(120 * a))), (1, (6, 8, 16, 0))])
        text(c, "A KING ARGUES", 540, 410, 120, TF_COND, CREAM, a, 0.06)
        text(c, "ABOUT HIS LORD", 540, 540, 150, TF_COND, GOLD, a, 0.06)
    if end_card(c, t, tf, "PART 4", "THE KING WHO ARGUED  ·  NEXT") <= 0:
        lab(c, "AL-BAQARAH 2:258", t, B[7] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_uff, s3_burn, s4_build, s5_command, s6_saved, s7_losers, s8_next]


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
