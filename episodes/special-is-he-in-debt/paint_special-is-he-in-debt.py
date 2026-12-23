"""Sirah Shorts Special: Is He in Debt? (Sahih al-Bukhari 2289, 2295, 2298).
No person is drawn, not even as light: only a debt note, coins, a balance scale, a lamp, palm trunks, houses and the sky.
  python3 paint_special-is-he-in-debt.py --probe 2,7,...      python3 paint_special-is-he-in-debt.py --out out/paint.mp4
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


def houses(c, y, t, night=0.0, a=1.0, seed=3):
    """Low flat-roofed mud houses of Madinah, a row along the horizon."""
    rng = np.random.default_rng(seed)
    x = -40
    while x < W + 40:
        w = rng.uniform(110, 190); h = rng.uniform(90, 170)
        col = sh((196, 150, 102), (0.9 - 0.5 * night) * rng.uniform(0.85, 1.05))
        c.drawRect(skia.Rect.MakeXYWH(x, y - h, w, h), P(col, a))
        c.drawRect(skia.Rect.MakeXYWH(x - 4, y - h - 10, w + 8, 12), P(sh(col, 0.8), a))
        if rng.uniform() < 0.6:
            wx = x + w * rng.uniform(0.3, 0.6)
            lit = night * (0.6 + 0.4 * math.sin(t * 2 + x))
            c.drawRect(skia.Rect.MakeXYWH(wx, y - h * 0.65, 18, 26), P(mix((70, 50, 36), (255, 200, 110), lit), a))
        x += w + rng.uniform(-10, 20)


def coin_pile(c, x, y, n, a=1.0, seed=5):
    rng = np.random.default_rng(seed)
    for k in range(n):
        rr = rng.uniform(0, 1) ** 0.7
        ang = rng.uniform(-math.pi, 0)
        cx = x + math.cos(ang) * 130 * rr * 1.4; cy = y + math.sin(ang) * 60 * rr * (1 - k / (n + 8)) - k * 0.9
        c.drawOval(skia.Rect.MakeLTRB(cx - 22, cy - 8, cx + 22, cy + 8), P(sh((214, 172, 84), rng.uniform(0.75, 1.1)), a))
    radial(c, x, y - 30, 200, (255, 220, 140), 0.35 * a)


def pouch(c, x, y, s, a=1.0, tilt=0.0):
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(s, s)
    p = skia.Path(); p.moveTo(-30, -70); p.quadTo(-110, -10, -90, 60); p.quadTo(0, 110, 90, 60); p.quadTo(110, -10, 30, -70); p.close()
    c.drawPath(p, P((126, 86, 52), a)); c.drawPath(p, P((80, 52, 30), a, stroke=4))
    c.drawLine(-36, -70, 36, -70, P((200, 170, 110), a, stroke=8))
    c.restore()


def lantern(c, x, y, s, t, a=1.0, ph=0.0):
    fl = 0.8 + 0.2 * math.sin(t * 7 + ph)
    radial(c, x, y, 120 * s, (255, 180, 90), 0.35 * a * fl)
    c.drawRect(skia.Rect.MakeXYWH(x - 12 * s, y - 18 * s, 24 * s, 36 * s), P((255, 210, 120), a * fl))
    c.drawRect(skia.Rect.MakeXYWH(x - 15 * s, y - 24 * s, 30 * s, 8 * s), P((50, 36, 26), a))
    c.drawLine(x, y - 24 * s, x, y - 70 * s, P((40, 30, 24), a, stroke=3))


def dinar(c, x, y, r, a=1.0, t=0.0, ph=0.0, flat=1.0):
    """A plain gold coin (no figure on it)."""
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.scale(1, flat)
    c.drawCircle(0, r * 0.14, r, P((120, 84, 30), a))
    p = skia.Paint(AntiAlias=True); p.setAlphaf(clamp(a))
    p.setShader(skia.GradientShader.MakeLinear([skia.Point(-r, -r), skia.Point(r, r)], [skia.Color(255, 226, 140), skia.Color(206, 156, 66), skia.Color(150, 104, 40)], [0, 0.5, 1]))
    c.drawCircle(0, 0, r, p)
    c.drawCircle(0, 0, r * 0.78, P((130, 92, 36), 0.8 * a, stroke=r * 0.07))
    for k in range(4):
        c.save(); c.rotate(k * 45); c.drawRect(skia.Rect.MakeXYWH(-r * 0.3, -r * 0.3, r * 0.6, r * 0.6), P((130, 92, 36), 0.5 * a, stroke=r * 0.05)); c.restore()
    c.restore()
    gl = 0.5 + 0.5 * math.sin(t * 2.2 + ph)
    radial(c, x - r * 0.35, y - r * 0.35 * flat, r * 0.9, (255, 246, 210), 0.55 * gl * a)


def note(c, x, y, s, a=1.0, rot=0.0, coins=3, fade=0.0, t=0.0):
    """A debt note: a parchment with ruled lines and three small coin marks (no writing, so nothing is misread)."""
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-122, -150, 260, 320), P((0, 0, 0), 0.35 * a, blur=16))
    p = skia.Path(); p.moveTo(-130, -160)
    for k in range(1, 9):
        p.lineTo(-130 + k * 32.5, -160 + (5 if k % 2 else -3))
    for k in range(1, 9):
        p.lineTo(130 + (4 if k % 2 else -4), -160 + k * 40)
    for k in range(1, 9):
        p.lineTo(130 - k * 32.5, 160 + (6 if k % 2 else -2))
    for k in range(1, 8):
        p.lineTo(-130 + (4 if k % 2 else -4), 160 - k * 40)
    p.close()
    q = skia.Paint(AntiAlias=True); q.setAlphaf(clamp(a))
    q.setShader(skia.GradientShader.MakeLinear([skia.Point(-130, -160), skia.Point(130, 160)], [skia.Color(238, 214, 164), skia.Color(206, 170, 112)], [0, 1]))
    c.drawPath(p, q); c.drawPath(p, P((128, 92, 52), 0.8 * a, stroke=4))
    ink = a * (1 - fade)
    for k, w in enumerate((180, 150, 190, 120)):
        c.drawLine(-w / 2, -110 + k * 38, w / 2, -110 + k * 38, P((84, 56, 34), 0.75 * ink, stroke=7))
    for k in range(coins):
        c.drawCircle(-58 + k * 58, 92, 21, P((150, 60, 40), 0.9 * ink, stroke=6))
    c.restore()


def scale(c, x, y, s, tilt, t, left=None, right=None, a=1.0):
    """Brass balance. tilt > 0 lowers the left pan. left/right draw callbacks get the pan centre."""
    br = (206, 160, 84); dk = (112, 78, 38)
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-190, -18, 380, 50), P((0, 0, 0), 0.4 * a, blur=14))
    b = skia.Path(); b.moveTo(-130, 10); b.quadTo(-110, -40, -26, -52); b.lineTo(26, -52); b.quadTo(110, -40, 130, 10); b.close()
    c.drawPath(b, P(br, a)); c.drawPath(b, P(dk, a, stroke=4))
    c.drawLine(0, -50, 0, -560, P(dk, a, stroke=26)); c.drawLine(-3, -50, -3, -560, P(br, a, stroke=16))
    for yy in (-150, -330, -500):
        c.drawOval(skia.Rect.MakeXYWH(-24, yy - 10, 48, 20), P(br, a)); c.drawOval(skia.Rect.MakeXYWH(-24, yy - 10, 48, 20), P(dk, a, stroke=3))
    ang = -math.radians(tilt)
    ex, ey = 270 * math.cos(ang), 270 * math.sin(ang)
    lx, ly, rx, ry = -ex, -560 - ey, ex, -560 + ey
    c.drawLine(lx, ly, rx, ry, P(dk, a, stroke=24)); c.drawLine(lx, ly - 3, rx, ry - 3, P(br, a, stroke=14))
    c.drawCircle(0, -560, 26, P(br, a)); c.drawCircle(0, -560, 26, P(dk, a, stroke=4))
    for k, (px, py, cb) in enumerate(((lx, ly, left), (rx, ry, right))):
        px += 5 * math.sin(t * 1.4 + k); by = py + 270
        for dx in (-105, 0, 105):
            c.drawLine(px, py, px + dx, by, P((226, 190, 120), 0.8 * a, stroke=3))
        rim = skia.Rect.MakeLTRB(px - 125, by - 24, px + 125, by + 24)
        c.drawOval(rim, P((86, 60, 32), a))
        if cb:
            cb(px, by)
        pan = skia.Path(); pan.moveTo(px - 125, by); pan.arcTo(rim, 180, -180, False); pan.cubicTo(px + 100, by + 74, px - 100, by + 74, px - 125, by); pan.close()
        c.drawPath(pan, P(br, a)); c.drawPath(pan, P(dk, a, stroke=4))
    c.restore()


def on_note(c, t, s=0.62, fade=0.0):
    return lambda px, by: note(c, px, by - 160 * s + 16, s, 1.0, 2 * math.sin(t), fade=fade)


def on_coins(c, t, drops=(1, 1, 1)):
    def f(px, by):
        for k, d in enumerate(drops):
            if d > 0:
                dinar(c, px - 52 + 52 * k, by - 26 - (14 if k == 1 else 0) - 420 * (1 - d), 40, clamp(d * 3), t, k)
    return f


def table(c, y, night=0.0):
    lin(c, (0, y, W, H), [(0, sh((128, 86, 52), 1 - 0.5 * night)), (0.1, sh((96, 62, 38), 1 - 0.5 * night)), (1, sh((40, 26, 18), 1 - 0.4 * night))])
    for k in range(6):
        yy = y + 40 + k * k * 22
        c.drawLine(0, yy, W, yy, P((30, 18, 12), 0.35, stroke=3))
    c.drawLine(0, y, W, y, P((220, 170, 110), 0.45, stroke=5))


def oil_lamp(c, x, y, s, t):
    fl = 0.85 + 0.1 * math.sin(t * 11) + 0.06 * math.sin(t * 17.3)
    radial(c, x + 60 * s, y - 90 * s, 700 * s * fl, (255, 160, 70), 0.42)
    b = skia.Path(); b.moveTo(x - 90 * s, y - 30 * s); b.cubicTo(x - 80 * s, y + 20 * s, x + 50 * s, y + 20 * s, x + 90 * s, y - 50 * s)
    b.quadTo(x + 40 * s, y - 60 * s, x + 20 * s, y - 62 * s); b.lineTo(x - 50 * s, y - 62 * s); b.close()
    c.drawPath(b, P((150, 92, 50))); c.drawPath(b, P((80, 46, 26), 1, stroke=4))
    h = skia.Path(); h.addCircle(x - 96 * s, y - 32 * s, 24 * s); c.drawPath(h, P((130, 78, 42), 1, stroke=10 * s))
    fx, fy = x + 84 * s, y - 52 * s
    f = skia.Path(); f.moveTo(fx - 13 * s, fy); f.quadTo(fx - 18 * s, fy - 40 * s, fx + 5 * math.sin(t * 9), fy - 86 * s * fl); f.quadTo(fx + 20 * s, fy - 36 * s, fx + 13 * s, fy); f.close()
    c.drawPath(f, P((255, 186, 76))); c.drawCircle(fx, fy - 16 * s, 9 * s, P((255, 248, 214)))


def mosque(c, t, u, night=0.0, glow=0.0):
    """The Prophet's mosque in Madinah as palm trunks under a palm-leaf roof, open to the sky; empty."""
    sky(c, t, 1300, heat=0.4, night=night)
    dunes(c, 1240, 0.9, t, night=night); houses(c, 1250, t, night, seed=21)
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 10 * u, 1.0)
    lin(c, (-100, 1330, W + 100, H + 100), [(0, sh((196, 150, 100), 1 - 0.55 * night)), (1, sh((92, 62, 42), 1 - 0.4 * night))])
    radial(c, 540, 1420, 620, (255, 220, 150), 0.25 + 0.45 * glow, sy=0.4)
    for depth, col in ((0.62, (92, 64, 44)), (1.0, (62, 42, 30))):
        col = sh(col, 1 - 0.35 * night); base = 1330 + 330 * (depth - 0.55) / 0.45
        for bx in (-1.0, -0.52, 0.52, 1.0):
            x = 540 + bx * 500 * depth * 1.02; w = 62 * depth
            c.drawRect(skia.Rect.MakeLTRB(x - w / 2, 620, x + w / 2, base), P(col))
            c.drawRect(skia.Rect.MakeLTRB(x - w / 2, 620, x - w / 2 + w * 0.28, base), P(sh(col, 1.45), 0.8))
            for k in range(int((base - 640) / (46 * depth))):
                yy = 650 + k * 46 * depth
                c.drawLine(x - w / 2, yy, x + w / 2, yy + 12, P(sh(col, 0.55), 1, stroke=4 * depth))
            c.drawOval(skia.Rect.MakeXYWH(x - w, base - 10, w * 2, 22), P((0, 0, 0), 0.3, blur=8))
    lin(c, (-100, 540, W + 100, 640), [(0, (40, 30, 22)), (1, (74, 54, 36))])
    r = np.random.default_rng(8)
    for k in range(120):
        x = r.uniform(-60, W + 60); ln = r.uniform(40, 130)
        c.drawLine(x, 632, x + r.uniform(-20, 20) + 5 * math.sin(t * 1.3 + k), 632 + ln, P(sh((86, 78, 44), r.uniform(0.6, 1.1)), 1, stroke=7))
    for k in range(3):
        rp = skia.Path(); x0 = 330 + k * 150
        rp.moveTo(x0, 700); rp.lineTo(x0 + 70, 700); rp.lineTo(x0 + 10 + k * 30, 1560); rp.lineTo(x0 - 190 + k * 30, 1560); rp.close()
        c.drawPath(rp, P((255, 226, 160), (0.06 + 0.12 * glow) * (1 + 0.3 * math.sin(t * 1.5 + k)), blend=skia.BlendMode.kScreen))
    c.restore()


B = [0.0, L[2] - 0.15, L[3] - 0.15, L[4] - 0.15, L[5] - 0.15, L[6] - 0.15, L[8] - 0.15, L[9] - 0.15, L[10] - 0.15, DUR]
XF = 0.45
lab = K.label


def big(c, t, w0, end, top, bot, w1=None, s1=120, s2=130):
    a = clamp((t - w0) / 0.4) * (clamp((end - 0.1 - t) / 0.3) if end else 1)
    if a > 0:
        text(c, top, 540, 390, s1, TF_COND, CREAM, a, 0.06)
        text(c, bot, 540, 525, s2, TF_COND, GOLD, a * (clamp((t - w1) / 0.3) if w1 else 1), 0.06)


def room(c, t, night=0.6):
    lin(c, (0, 0, W, 1500), [(0, sh((70, 46, 34), 1 - 0.5 * night)), (1, sh((150, 100, 62), 1 - 0.4 * night))])
    K.TEX.draw(c)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    room(c, t, 0.8)
    c.save(); cam(c, 1.02 + 0.14 * ease(u), 0, 30 * u, 1.0)
    table(c, 1330, 0.3)
    oil_lamp(c, 800, 1420, 1.3, t)
    note(c, 430, 1360, 1.45, 1.0, -7 + 1.5 * math.sin(t * 0.8), t=t)
    for k in range(3):
        dinar(c, 700 + k * 118, 1640 + 26 * (k % 2), 58, 1.0, t, k, flat=0.6)
    c.restore()
    motes(c, t, (255, 210, 140), a=0.5)
    a = clamp((3.0 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(200 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 290, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 400, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "IS HE IN DEBT?", 540, 500, 92, TF_COND, CREAM, a, 0.05)
    big(c, t, max(3.1, wt(1, "asked")), None, "ONE QUESTION", "BEFORE THE PRAYER", w1=wt(1, "before"), s1=120, s2=112)
    lab(c, "SAHIH AL-BUKHARI 2289", t, 3.1, B[1] + 0.2)


def s2_clear(c, t, u):
    sky(c, t, 1200, heat=1.0)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), -30 * u, 0, 0.5); dunes(c, 1200, 1.0, t); houses(c, 1215, t, 0.0, seed=9)
    for px, h, ph in ((60, 560, 0.3), (230, 420, 1.0), (1010, 600, 0.8)):
        palm(c, px, 1270, h, (52, 60, 34), t, ph)
    c.restore()
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 20 * u, 1.0)
    table(c, 1540)
    k = ease(clamp((t - wt(2, "nothing")) / 0.8))
    scale(c, 540, 1660, 1.15, 5 * math.sin(t * 1.5) * (1 - k), t)
    radial(c, 540, 1300, 560, (255, 240, 190), 0.4 * k)
    c.restore()
    motes(c, t, (255, 240, 200), a=0.35)
    big(c, t, wt(2, "nothing") - 0.2, None, "HE OWED", "NOTHING", s1=130, s2=150)
    lab(c, "SAHIH AL-BUKHARI 2289", t, B[1] + 0.3, B[2] + 0.2)


def s3_left(c, t, u):
    sky(c, t, 1200, heat=0.7, night=0.12)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 30 * u, 0, 0.5); dunes(c, 1200, 0.95, t); houses(c, 1215, t, 0.0, seed=12)
    palm(c, 120, 1270, 520, (52, 60, 34), t, 1.4); palm(c, 960, 1270, 440, (52, 60, 34), t, 0.2)
    c.restore()
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 20 * u, 1.0)
    table(c, 1540)
    t3 = wt(3, "three")
    dr = [ease(clamp((t - t3 + 0.5 - k * 0.28) / 0.4)) for k in range(3)]
    tilt = 13 * ease(clamp((t - L[3]) / 0.7)) * (1 - sum(dr) / 3)
    scale(c, 540, 1660, 1.15, tilt, t, left=on_note(c, t), right=on_coins(c, t, dr))
    c.restore()
    motes(c, t, (255, 240, 200), a=0.35)
    big(c, t, wt(3, "debt"), wt(3, "The"), "A DEBT, AND", "THREE DINARS", w1=t3, s1=120, s2=140)
    big(c, t, wt(3, "The") + 0.1, None, "HE LED", "HIS PRAYER TOO", s1=120, s2=124)
    lab(c, "SAHIH AL-BUKHARI 2289", t, B[2] + 0.3, B[3] + 0.2)


def s4_third(c, t, u):
    sky(c, t, 1200, heat=0.25, night=0.55)
    c.save(); cam(c, 1.02 + 0.05 * ease(u), -20 * u, 0, 0.5); dunes(c, 1200, 0.9, t, night=0.55); houses(c, 1215, t, 0.55, seed=4)
    palm(c, 70, 1270, 540, (30, 30, 26), t, 0.7); palm(c, 1000, 1270, 500, (30, 30, 26), t, 2.1)
    c.restore()
    c.save(); cam(c, 1.02 + 0.12 * ease(u), 0, 20 * u, 1.0)
    table(c, 1540, 0.4)
    fall = clamp((t - L[4]) / 0.9)
    scale(c, 540, 1660, 1.15, 17 * ease(fall) + 1.5 * math.sin(t * 2) * (1 - 0.5 * u), t, left=on_note(c, t))
    c.restore()
    motes(c, t, (200, 200, 230), a=0.3)
    big(c, t, wt(4, "owed"), None, "THREE DINARS OWED", "NOTHING LEFT", w1=wt(4, "nothing") - 0.2, s1=96, s2=146)
    lab(c, "SAHIH AL-BUKHARI 2289", t, B[3] + 0.3, B[4] + 0.2)


def s5_mosque(c, t, u):
    mosque(c, t, u, night=0.6, glow=0.15)
    motes(c, t, (255, 220, 170), a=0.35)
    lin(c, (0, 0, W, 620), [(0, (8, 8, 18, 190)), (1, (8, 8, 18, 0))])
    big(c, t, wt(5, "pray") - 0.1, None, "PRAY FOR YOUR", "COMPANION", w1=wt(5, "companion") - 0.1, s1=120, s2=150)
    lab(c, "SAHIH AL-BUKHARI 2289", t, B[4] + 0.3, B[5] + 0.2)


def s6_pay(c, t, u):
    g = ease(clamp((t - L[7]) / 1.0))
    mosque(c, t, 0.3 * u, night=0.55 * (1 - 0.7 * g), glow=0.2 + 0.8 * g)
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 20 * u, 1.0)
    tp = wt(6, "pay")
    dr = [ease(clamp((t - tp + 0.5 - k * 0.3) / 0.4)) for k in range(3)]
    n = sum(dr) / 3
    scale(c, 540, 1720, 1.1, 17 * (1 - ease(n)), t, left=on_note(c, t, fade=g), right=on_coins(c, t, dr))
    radial(c, 540, 1300, 700, (255, 232, 170), 0.5 * g)
    c.restore()
    motes(c, t, (255, 230, 170), a=0.4 + 0.3 * g)
    lin(c, (0, 0, W, 620), [(0, (8, 8, 18, 190)), (1, (8, 8, 18, 0))])
    big(c, t, wt(6, "Aboo"), wt(6, "and"), "ABU QATADA", "SPOKE UP", s1=140, s2=120)
    big(c, t, wt(6, "and"), L[7], "I WILL PAY", "HIS DEBT", w1=tp + 0.2, s1=140, s2=160)
    big(c, t, L[7] + 0.1, None, "SO HE LED", "THE PRAYER", s1=130, s2=140)
    lab(c, "SAHIH AL-BUKHARI 2289", t, B[5] + 0.3, B[6] + 0.2)


def s7_repay(c, t, u):
    sky(c, t, 1250, heat=0.9)
    c.save(); cam(c, 1.02 + 0.05 * ease(u), 20 * u, 0, 0.5); dunes(c, 1250, 1.0, t); houses(c, 1265, t, 0.0, seed=16)
    palm(c, 80, 1310, 580, (52, 60, 34), t, 0.5); palm(c, 1010, 1310, 520, (52, 60, 34), t, 1.8)
    c.restore()
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 20 * u, 1.0)
    table(c, 1500)
    fill = clamp((t - L[8]) / 2.5)
    pouch(c, 290, 1560, 1.35, 1.0, tilt=-8); pouch(c, 800, 1570, 1.25, 1.0, tilt=8)
    coin_pile(c, 540, 1660, int(14 + 60 * fill))
    td = wt(8, "responsible")
    for k in range(5):
        lift = clamp((t - td + 0.4 - k * 0.22) / 1.8)
        x = 170 + k * 185
        note(c, x + 14 * math.sin(t + k), 1270 + 30 * (k % 2) - 330 * ease(lift), 0.55, 1 - ease(lift), (k - 2) * 5 + 3 * math.sin(t * 1.2 + k), fade=clamp(lift * 2))
    radial(c, 540, 1150, 760, (255, 240, 190), 0.5 * clamp((t - td) / 1.0))
    c.restore()
    motes(c, t, (255, 236, 180), a=0.6)
    lin(c, (0, 0, W, 620), [(0, (30, 30, 50, 150)), (1, (30, 30, 50, 0))])
    big(c, t, wt(8, "Muslim") - 0.2, td, "IF A MUSLIM", "DIES IN DEBT", w1=wt(8, "dies"), s1=130, s2=140)
    big(c, t, td, None, "I AM", "RESPONSIBLE", w1=td + 0.3, s1=130, s2=160)
    lab(c, "SAHIH AL-BUKHARI 2298", t, B[6] + 0.3, B[7] + 0.2)


def s8_reflect(c, t, u):
    room(c, t, 1.0)
    win = skia.Path(); win.moveTo(390, 1140); win.lineTo(390, 760); win.arcTo(skia.Rect.MakeLTRB(390, 610, 690, 910), 180, 180, False); win.lineTo(690, 1140); win.close()
    c.save(); cam(c, 1.02 + 0.1 * ease(u), 0, 20 * u, 1.0)
    c.save(); c.clipPath(win, skia.ClipOp.kIntersect, True)
    lin(c, (380, 600, 700, 1150), [(0, (8, 12, 34)), (1, (40, 40, 80))])
    for x, y, r, ph in K.STARS[:90]:
        c.drawCircle(390 + x * 0.28, 610 + y * 0.48, r * 0.9, P((255, 250, 230), 0.5 + 0.5 * math.sin(t * 2 + ph)))
    c.restore()
    c.drawPath(win, P((40, 26, 18), 1, stroke=20))
    table(c, 1330, 0.4)
    oil_lamp(c, 220, 1440, 1.0, t)
    note(c, 580, 1480, 1.15, 1.0, 5 + 1.5 * math.sin(t), t=t)
    dinar(c, 850, 1650, 54, 1.0, t, 1, flat=0.6)
    c.restore()
    motes(c, t, (255, 210, 140), a=0.45)
    big(c, t, L[9], None, "A DEBT YOU", "STILL OWE?", w1=wt(9, "still"), s1=140, s2=150)


def s9_end(c, t, u):
    sky(c, t, 1350, heat=0.3, night=0.35)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 0, 0, 1.0)
    for k, (x, h, w) in enumerate(((130, 420, 620), (420, 300, 560), (720, 380, 620), (1010, 480, 640))):
        m = skia.Path(); m.moveTo(x - w / 2, 1400); m.quadTo(x - w * 0.16, 1400 - h * 0.95, x, 1400 - h); m.quadTo(x + w * 0.2, 1400 - h * 0.8, x + w / 2, 1400); m.close()
        c.drawPath(m, P(sh((130, 90, 84), 0.7 + 0.1 * (k % 2))))
    lin(c, (-60, 1390, W + 60, H + 60), [(0, (120, 82, 66)), (1, (40, 28, 30))])
    for k, (x0, y0) in enumerate(((130, 960), (420, 1080), (720, 1000), (1010, 900))):
        v = ease(clamp((t - L[10] - 0.1 * k) / 4.5))
        x = x0 + (540 + (k - 1.5) * 130 - x0) * v; y = y0 - 60 + (640 - y0 + 50 * (k % 2)) * v + 12 * math.sin(t * 2 + k)
        f = 34 * math.sin(t * 8 + k * 1.3); z = 1.2 + 0.7 * v
        b = skia.Path(); b.moveTo(x - 52 * z, y - f * z); b.quadTo(x - 20 * z, y - 16 * z, x, y); b.quadTo(x + 20 * z, y - 16 * z, x + 52 * z, y - f * z)
        b.quadTo(x + 18 * z, y + 4 * z, x, y + 16 * z); b.quadTo(x - 18 * z, y + 4 * z, x - 52 * z, y - f * z); b.close()
        c.drawPath(b, P((250, 240, 220)))
    c.restore()
    tf = wt(10, "Follow")
    d = ease(clamp((t - tf + 0.5) / 0.7))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 5", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "PROPHET IBRAHIM  ·  FOUR BIRDS  ·  NEXT", 540, 1420, 32, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)


SCENES = [s1_hook, s2_clear, s3_left, s4_third, s5_mosque, s6_pay, s7_repay, s8_reflect, s9_end]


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
