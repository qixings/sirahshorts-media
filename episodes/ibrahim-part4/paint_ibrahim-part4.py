"""Ibrahim Part 4, illustrated: The King Who Argued (Al-Baqarah 2:258, teaser 2:260). No people drawn.
Ibrahim (AS) is a glowing light only; the king is shown only by a palace, an empty throne and a crown.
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


B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 5, 6, 7, 8, 10)] + [DUR]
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


def fit(s, size, track, wmax=940):
    """Shrink a line of display text so it stays inside the safe width."""
    f = skia.Font(TF_COND, size)
    w = sum(f.measureText(ch) + track * size for ch in s)
    return size if w <= wmax else size * wmax / w


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    a = clamp((t - t0) / 0.4) * clamp((t1 - t) / 0.4)
    if a > 0:
        lin(c, (0, 260, W, 690), [(0, (6, 8, 16, 0)), (0.4, (6, 8, 16, int(120 * a))), (1, (6, 8, 16, 0))])
        s1, s2 = fit(l1, s1, 0.06), fit(l2, s2, 0.08)
        if l1:
            text(c, l1, 540, 520 - s2 * 0.72 - 20, s1, TF_COND, c1, a, 0.06)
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


# ------------------------------------------------------------- part 4 pieces
def crown(c, x, y, s, t, a=1.0, glow=0.6):
    """A plain gold crown resting on a cushion; stands for the kingship, no one wears it."""
    radial(c, x, y - 40 * s, 260 * s, (255, 200, 110), 0.45 * glow * a)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 120 * s, y, 240 * s, 46 * s), 22 * s, 22 * s), P((120, 34, 40), a))
    p = skia.Path(); p.moveTo(x - 86 * s, y); p.lineTo(x - 100 * s, y - 96 * s); p.lineTo(x - 50 * s, y - 50 * s); p.lineTo(x, y - 122 * s)
    p.lineTo(x + 50 * s, y - 50 * s); p.lineTo(x + 100 * s, y - 96 * s); p.lineTo(x + 86 * s, y); p.close()
    c.drawPath(p, P((226, 176, 82), a))
    c.drawPath(p, P((255, 226, 150), 0.7 * a, stroke=4 * s))
    c.drawRect(skia.Rect.MakeXYWH(x - 86 * s, y - 22 * s, 172 * s, 22 * s), P((178, 126, 52), a))
    for dx, dy in ((-100, -100), (0, -126), (100, -100)):
        c.drawCircle(x + dx * s, y + dy * s, 10 * s, P((255, 236, 180), a * (0.75 + 0.25 * math.sin(t * 4 + dx))))
    for dx in (-50, 0, 50):
        c.drawCircle(x + dx * s, y - 11 * s, 7 * s, P((190, 50, 60), a))


def throne(c, x, base, s, t, a=1.0, glow=0.6):
    """An empty high-backed throne on steps, with the crown on its seat."""
    for k in range(3):
        w = (460 - k * 70) * s
        c.drawRect(skia.Rect.MakeXYWH(x - w, base - (k + 1) * 44 * s, 2 * w, 46 * s), P(mix((74, 52, 44), (124, 90, 66), k / 2), a))
        c.drawLine(x - w, base - (k + 1) * 44 * s, x + w, base - (k + 1) * 44 * s, P((222, 182, 96), 0.45 * a, stroke=4 * s))
    b = base - 132 * s
    back = skia.Path(); back.moveTo(x - 170 * s, b); back.lineTo(x - 170 * s, b - 560 * s); back.quadTo(x, b - 760 * s, x + 170 * s, b - 560 * s)
    back.lineTo(x + 170 * s, b); back.close()
    c.drawPath(back, P((104, 70, 40), a)); c.drawPath(back, P((222, 182, 96), 0.9 * a, stroke=9 * s))
    inn = skia.Path(); inn.moveTo(x - 128 * s, b); inn.lineTo(x - 128 * s, b - 530 * s); inn.quadTo(x, b - 680 * s, x + 128 * s, b - 530 * s)
    inn.lineTo(x + 128 * s, b); inn.close()
    c.drawPath(inn, P((112, 30, 38), a))
    c.drawRect(skia.Rect.MakeXYWH(x - 200 * s, b - 190 * s, 400 * s, 190 * s), P((92, 62, 36), a))
    c.drawRect(skia.Rect.MakeXYWH(x - 200 * s, b - 200 * s, 400 * s, 20 * s), P((222, 182, 96), a))
    for sd in (-1, 1):
        c.drawRect(skia.Rect.MakeXYWH(x + sd * 215 * s - 26 * s, b - 300 * s, 52 * s, 300 * s), P((112, 78, 46), a))
        c.drawCircle(x + sd * 215 * s, b - 312 * s, 32 * s, P((222, 182, 96), a))
    crown(c, x, b - 240 * s, 0.95 * s, t, a, glow)


def throne_room(c, t, u, sunk=0.0, warm=1.0, throne_x=540, glow=0.6):
    """The king's hall: columns, a tall window behind the throne; sunk 0..1 is how far the sun has risen in it."""
    lin(c, (0, 0, W, H), [(0, (22, 14, 24)), (0.6, (64, 38, 40)), (1, (30, 18, 20))])
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 10 * u, 0.6)
    win = skia.Path(); win.moveTo(250, 1300); win.lineTo(250, 900); win.quadTo(540, 560, 830, 900); win.lineTo(830, 1300); win.close()
    c.save(); c.clipPath(win, doAntiAlias=True)
    lin(c, (250, 640, 830, 1300), [(0, mix((14, 18, 46), (90, 120, 180), sunk)), (1, mix((60, 50, 90), (255, 190, 120), sunk))])
    if sunk > 0:
        sun(c, 540, 1330 - 560 * sunk, 78, min(1, sunk * 2))
    c.restore()
    c.drawPath(win, P((222, 182, 96), 0.7, stroke=8))
    c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1560, (104, 66, 56), (30, 18, 20))
    car = skia.Path(); car.moveTo(400, 1560); car.lineTo(680, 1560); car.lineTo(880, H + 60); car.lineTo(200, H + 60); car.close()
    c.drawPath(car, P((116, 30, 38), 0.85))
    for x in (90, 990):
        K.column(c, x, 380, 1600, 120, t, 0.75)
    throne(c, throne_x, 1600, 0.86, t, 1.0, glow)
    for x in (90, 990):
        lamp(c, x - 10, 1690, 0.7, t, 1.0, glow=warm)
    c.restore()


def sprout(c, x, base, s, g, w, t):
    """A small plant: g grows it 0..1, w withers it 0..1."""
    h = 330 * s * g
    bend = 90 * w * s + 10 * math.sin(t * 1.4)
    gr = mix((96, 190, 96), (128, 96, 62), w)
    p = skia.Path(); p.moveTo(x, base); p.quadTo(x, base - h * 0.6, x + bend, base - h + 120 * w * s)
    c.drawPath(p, P(gr, 1, stroke=13 * s))
    for k in range(5):
        f = (k + 1) / 5.5
        lg = clamp((g - f * 0.7) / 0.3)
        if lg <= 0:
            continue
        lx, ly = x + bend * f * f, base - (h - 120 * w * s) * f
        sd = 1 if k % 2 else -1
        c.save(); c.translate(lx, ly); c.rotate(sd * (-28 + 88 * w) + 4 * math.sin(t * 1.7 + k)); c.scale(sd * lg * s, lg * s)
        lf = skia.Path(); lf.moveTo(0, 0); lf.quadTo(55, -46, 118, -8); lf.quadTo(56, 28, 0, 0); lf.close()
        c.drawPath(lf, P(mix((120, 214, 112), (150, 108, 66), w))); c.restore()
    if g > 0.85:
        c.drawCircle(x + bend, base - h + 120 * w * s, 24 * s * clamp((g - 0.85) / 0.15), P(mix((255, 214, 130), (130, 96, 70), w)))


def compass(c, s, x, y, a, hot):
    text(c, s, x, y, 70, TF_COND, CREAM if hot else (190, 196, 225), a, 0.12)


def bird(c, x, y, s, t, ph, a=1.0, rgb=(30, 26, 44)):
    f = math.sin(t * 9 + ph)
    p = skia.Path(); p.moveTo(x - 62 * s, y - 34 * s * f); p.quadTo(x - 26 * s, y - 20 * s - 10 * s * f, x, y)
    p.quadTo(x + 26 * s, y - 20 * s - 10 * s * f, x + 62 * s, y - 34 * s * f); p.quadTo(x + 24 * s, y + 2 * s, x, y + 16 * s)
    p.quadTo(x - 24 * s, y + 2 * s, x - 62 * s, y - 34 * s * f); p.close()
    c.drawPath(p, P(rgb, a))


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    tth = wt(1, "Then"); k = ease(clamp((t - tth) / 2.2))
    throne_room(c, t, u, sunk=k, warm=1.0 - 0.4 * k, glow=1.0 - 0.6 * k)
    g = clamp((t - tth) / 0.8)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 25 * u, 1.0)
    light(c, 270, 1640, 42, t, 0.55 + 0.6 * g)
    if k > 0:
        for j in range(6):                                              # sunlight through the window onto the floor
            c.drawLine(420 + j * 48, 1000, 180 + j * 150, H, P((255, 214, 150), 0.10 * k, stroke=60, blur=16))
    motes(c, t, (255, 220, 160), a=0.35)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET IBRAHIM  ·  PART 4", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, 0.4, tth - 0.1, "“I GIVE LIFE", "AND CAUSE DEATH”", s1=120, s2=150, c2=(255, 176, 120))
    bigtext(c, t, tth, B[1] + 0.2, "THEN IBRAHIM SPOKE", "OF THE SUN", s1=100, s2=170)
    lab(c, "AL-BAQARAH 2:258", t, 3.1, B[1] + 0.2)


def s2_kingship(c, t, u):
    g = ease(clamp((t - B[1]) / 5))
    sky(c, (18, 16, 44), (92, 58, 92), (232, 140, 92))
    stars(c, t, 0.5, 800)
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 10 * u, 0.5)
    dunes(c, HZ + 60, (70, 44, 62), 0.4, 70)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1500, (96, 62, 58), (22, 14, 20))
    palace(c, 620, 1520, 1.15, 0.95, glow=1.0)
    crown(c, 620, 880 + 8 * math.sin(t * 1.3), 1.0, t, clamp((t - B[1]) / 1.0), 1.0)
    for x in (300, 940):
        palm(c, x, 1560, 330, (34, 24, 36), t, x)
    light(c, 140 + 150 * g, 1650, 42, t, 1.05)
    motes(c, t, (255, 210, 150), a=0.35)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[1] + 0.2, wt(2, "so") - 0.1, "ALLAH HAD GIVEN HIM", "KINGSHIP", s1=100, s2=190)
    bigtext(c, t, wt(2, "so"), B[2] + 0.2, "HE ARGUED", "ABOUT HIS LORD", s1=120, s2=150, c2=(255, 176, 120))
    lab(c, "AL-BAQARAH 2:258", t, B[1] + 0.3, B[2] + 0.2)


def s3_life(c, t, u):
    tg, td = wt(3, "gives"), wt(3, "causes")
    g = ease(clamp((t - B[2] - 0.3) / (tg + 1.2 - B[2])))
    w = ease(clamp((t - td) / 1.8))
    sky(c, mix((40, 66, 110), (24, 26, 54), w), mix((150, 150, 150), (92, 74, 96), w), mix((255, 214, 150), (196, 122, 92), w))
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 10 * u, 0.5)
    sun(c, 250, 1010 + 260 * w, 70, 0.9)
    dunes(c, HZ + 50, (110, 88, 78), 1.2, 80)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1540, (104, 80, 58), (30, 22, 20))
    c.drawOval(skia.Rect.MakeXYWH(560, 1610, 340, 56), P((58, 40, 30)))
    sprout(c, 730, 1630, 1.35, g, w, t)
    light(c, 330, 1580, 58, t, 1.15)
    motes(c, t, (255, 232, 180), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[2] + 0.2, tg - 0.1, "IBRAHIM SAID", "“MY LORD”", s1=110, s2=180)
    bigtext(c, t, tg, B[3] + 0.2, "GIVES LIFE", "AND CAUSES DEATH", s1=130, s2=140)
    lab(c, "AL-BAQARAH 2:258", t, B[2] + 0.3, B[3] + 0.2)


def s4_claim(c, t, u):
    throne_room(c, t, 0.4 + 0.6 * u, sunk=0.0, warm=1.0, glow=1.0 + 0.4 * math.sin(t * 5))
    c.save(); cam(c, 1.07 + 0.06 * ease(u), 0, 25 * u, 1.0)
    radial(c, 540, 1200, 620, (255, 90, 60), 0.18 + 0.06 * math.sin(t * 5))
    light(c, 270, 1640, 42, t, 1.0)
    motes(c, t, (255, 170, 120), a=0.4)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[3] + 0.2, wt(4, "I") - 0.1, "THE KING", "ANSWERED", s1=120, s2=170)
    bigtext(c, t, wt(4, "I"), B[4] + 0.2, "“I GIVE LIFE", "AND CAUSE DEATH”", s1=120, s2=150, c2=(255, 160, 110))
    lab(c, "AL-BAQARAH 2:258", t, B[3] + 0.3, B[4] + 0.2)


def s5_east(c, t, u):
    ts = wt(5, "Allah"); k = ease(clamp((t - ts) / (B[5] - ts)))
    sky(c, mix((12, 16, 44), (70, 120, 190), k), mix((60, 50, 90), (190, 180, 180), k), mix((150, 90, 90), (255, 206, 130), k))
    stars(c, t, 0.8 * (1 - k), 1000)
    c.save(); cam(c, 1.03 + 0.06 * ease(u), -10 * u, 10 * u, 0.5)
    sy = HZ + 110 - 420 * k
    rays_a = 0.10 * k
    for j in range(14):
        ang = -math.pi * (j / 13) + 0.06 * math.sin(t * 0.7)
        c.drawLine(780, sy, 780 + math.cos(ang) * 1300, sy + math.sin(ang) * 1300, P((255, 226, 160), rays_a, stroke=50, blur=18))
    sun(c, 780, sy, 110, 1.0)
    dunes(c, HZ + 60, mix((40, 32, 56), (150, 104, 84), k), 0.9, 80)
    c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1480, mix((44, 34, 48), (176, 124, 90), k), (34, 24, 26))
    hilltop(c, 260, 1700, 700, 230, mix((30, 24, 38), (110, 76, 62), k))
    light(c, 260, 1450, 44, t, 1.1)
    compass(c, "EAST", 860, 1620, clamp((t - wt(5, "east") + 0.3) / 0.4), True)
    motes(c, t, (255, 232, 180), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[4] + 0.2, B[5] + 0.2, "ALLAH BRINGS UP", "THE SUN FROM THE EAST", s1=120, s2=116)
    lab(c, "AL-BAQARAH 2:258", t, B[4] + 0.3, B[5] + 0.2)


def s6_west(c, t, u):
    sky(c, (10, 12, 34), (34, 34, 70), (78, 62, 92))
    stars(c, t, 1.0, 1200)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 14 * u, 10 * u, 0.5)
    radial(c, 300, HZ + 40, 420, (120, 130, 210), 0.22 + 0.05 * math.sin(t * 2), sy=0.4)   # an empty horizon: no sun
    dunes(c, HZ + 60, (32, 28, 50), 1.7, 80)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1480, (44, 36, 54), (12, 10, 18))
    palace(c, 760, 1540, 0.75, 0.5, glow=0.5)
    ar = 0.5 + 0.5 * math.sin(t * 5)
    p = skia.Path(); p.moveTo(260, 1370); p.lineTo(300, 1320); p.lineTo(340, 1370)
    c.drawPath(p, P(GOLD, 0.4 + 0.5 * ar, stroke=10)); c.drawLine(300, 1330, 300, 1450, P(GOLD, 0.4 + 0.5 * ar, stroke=10))
    compass(c, "WEST", 300, 1560, 1.0, False)
    light(c, 240, 1700, 42, t, 1.0)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[5] + 0.1, B[6] + 0.2, "“SO BRING IT UP", "FROM THE WEST”", s1=120, s2=170)
    lab(c, "AL-BAQARAH 2:258", t, B[5] + 0.2, B[6] + 0.2)


def s7_silent(c, t, u):
    k = ease(clamp((t - B[6]) / 2.8))
    throne_room(c, t, 0.3 + 0.7 * u, sunk=0.8 + 0.2 * k, warm=1.0 - 0.75 * k, glow=0.7 * (1 - k))
    c.drawRect(skia.Rect.MakeWH(W, H), P((6, 6, 16), 0.32 * k))
    c.save(); cam(c, 1.06 + 0.07 * ease(u), 0, 25 * u, 1.0)
    light(c, 270, 1640, 46, t, 1.25)
    motes(c, t, (220, 224, 255), a=0.35)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[6] + 0.2, B[7] + 0.2, "HE WAS", "OVERWHELMED", s1=120, s2=190)
    lab(c, "AL-BAQARAH 2:258", t, B[6] + 0.3, B[7] + 0.2)


def s8_sun(c, t, u):
    k = ease(u)
    sky(c, (58, 104, 176), (180, 172, 176), (255, 206, 130))
    c.save(); cam(c, 1.02 + 0.06 * k, 0, 0, 0.5)
    y = 1240 - 270 * k
    for j in range(18):
        ang = 2 * math.pi * j / 18 + t * 0.05
        c.drawLine(540, y, 540 + math.cos(ang) * 1400, y + math.sin(ang) * 1400, P((255, 232, 170), 0.10, stroke=56, blur=20))
    sun(c, 540, y, 215, 1.0)
    dunes(c, HZ + 90, (170, 116, 90), 0.3, 70)
    c.restore()
    c.save(); cam(c, 1.10 - 0.07 * k, 0, 0, 1.0)
    ground(c, 1540, (150, 102, 80), (40, 26, 28))
    palace(c, 700, 1580, 0.42, 0.55, glow=0.2)
    light(c, 260, 1640, 44, t, 1.2)
    motes(c, t, (255, 240, 200), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    tb = wt(8, "But")
    bigtext(c, t, B[7] + 0.2, tb - 0.1, "HE HAD BEEN GIVEN", "A KINGDOM", s1=100, s2=180)
    bigtext(c, t, tb, B[8] + 0.2, "BUT ALLAH", "BRINGS UP THE SUN", s1=130, s2=140)
    lab(c, "AL-BAQARAH 2:258", t, B[7] + 0.3, B[8] + 0.2)


def s9_next(c, t, u):
    g = ease(clamp((t - B[8]) / 6))
    sky(c, (30, 30, 70), (150, 96, 120), (255, 186, 130))
    stars(c, t, 0.4, 700)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 15 * u, 0.6)
    for x, w, h, rgb in ((160, 620, 330, (92, 66, 92)), (900, 700, 400, (84, 60, 86)), (520, 560, 250, (104, 74, 96))):
        hilltop(c, x, 1620, w, h + 140, rgb)
    c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1460, (84, 58, 72), (20, 14, 22))
    hilltop(c, 540, 1760, 900, 260, (58, 40, 54))
    light(c, 540, 1470, 48, t, 1.15)
    for j, (x0, y0) in enumerate(((60, 980), (1020, 900), (240, 820), (860, 1080))):
        x = x0 + (540 - x0) * 0.6 * g + 24 * math.sin(t * 1.2 + j); y = y0 + (1330 - y0) * 0.45 * g + 16 * math.sin(t * 1.7 + j * 2)
        bird(c, x, y, 1.1, t, j * 1.6)
    motes(c, t, (255, 224, 190), a=0.4)
    c.restore()
    tf = wt(10, "Follow")
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[8] + 0.2, tf - 0.4, "“SHOW ME HOW YOU GIVE", "LIFE TO THE DEAD”", s1=96, s2=140)
    if end_card(c, t, tf, "PART 5", "FOUR BIRDS  ·  NEXT") <= 0:
        lab(c, "AL-BAQARAH 2:260", t, B[8] + 0.3, tf - 0.6)


SCENES = [s1_hook, s2_kingship, s3_life, s4_claim, s5_east, s6_west, s7_silent, s8_sun, s9_next]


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
