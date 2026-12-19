"""Sirah Shorts Special: Uthman and the Well of Rumah (Sahih al-Bukhari 2778; Sunan an-Nasa'i 3608; Jami at-Tirmidhi 3699).
No person is drawn, not even as light: only the well, buckets, coins, palms, houses, a lit window, lanterns and a glow.
  python3 paint_special-well-of-rumah.py --probe 2,7,...      python3 paint_special-well-of-rumah.py --out out/paint.mp4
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


def bucket(c, x, y, s, a=1.0, full=0.0, t=0.0, rope=0.0):
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    if rope > 0:
        c.drawLine(0, -60, 0, -60 - rope, P((210, 190, 150), 0.8 * a, stroke=3))
    p = skia.Path(); p.moveTo(-46, -40); p.lineTo(46, -40); p.lineTo(36, 40); p.lineTo(-36, 40); p.close()
    c.drawPath(p, P((120, 82, 50), a)); c.drawPath(p, P((70, 46, 28), a, stroke=4))
    for yy in (-20, 20):
        c.drawLine(-44 + abs(yy) * 0.1, yy, 44 - abs(yy) * 0.1, yy, P((60, 40, 24), a, stroke=4))
    arc = skia.Path(); arc.moveTo(-44, -40); arc.quadTo(0, -100, 44, -40)
    c.drawPath(arc, P((60, 44, 30), a, stroke=4))
    if full > 0:
        c.drawOval(skia.Rect.MakeLTRB(-42, -48, 42, -32), P((150, 205, 235), a * full))
        radial(c, 0, -40, 50, (230, 245, 255), 0.4 * a * full)
    c.restore()


def coin(c, x, y, r, a=1.0, t=0.0, ph=0.0):
    sq = 0.35 + 0.65 * abs(math.cos(t * 2 + ph))
    c.save(); c.translate(x, y); c.scale(sq, 1)
    c.drawCircle(0, 0, r, P((214, 172, 84), a)); c.drawCircle(0, 0, r * 0.72, P((160, 120, 50), a, stroke=r * 0.12))
    c.restore()
    radial(c, x - r * 0.3, y - r * 0.3, r * 1.6, (255, 236, 180), 0.25 * a)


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


def house_big(c, x, base, s, t, a=1.0, window=1.0):
    c.save(); c.translate(x, base); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-260, -520, 520, 520), P((70, 54, 44), a))
    c.drawRect(skia.Rect.MakeXYWH(-280, -540, 560, 26), P((50, 38, 30), a))
    c.drawRect(skia.Rect.MakeXYWH(-60, -170, 120, 170), P((34, 24, 20), a))
    w = 0.85 + 0.15 * math.sin(t * 2.3)
    radial(c, 120, -380, 200, (255, 200, 110), 0.45 * window * w * a)
    c.drawRect(skia.Rect.MakeXYWH(80, -430, 80, 100), P((255, 206, 120), a * window * w))
    c.drawLine(120, -430, 120, -330, P((70, 54, 44), a, stroke=6))
    c.restore()


def flames(c, t, a=1.0, y=H):
    for k in range(18):
        x = 30 + k * 60 + 10 * math.sin(k * 3.1)
        h = 220 + 120 * math.sin(t * 3 + k * 1.3) + 80 * math.sin(k * 2.2)
        p = skia.Path(); p.moveTo(x - 50, y); p.quadTo(x - 30, y - h * 0.5, x + 8 * math.sin(t * 5 + k), y - h); p.quadTo(x + 30, y - h * 0.5, x + 50, y); p.close()
        c.drawPath(p, P((255, 120 + 60 * (k % 3), 40), 0.45 * a, blend=skia.BlendMode.kScreen))
    radial(c, 540, y - 100, 700, (255, 150, 60), 0.4 * a)


B = [0.0, L[2] - 0.15, L[4] - 0.15, L[5] - 0.15, L[7] - 0.15, L[9] - 0.15, L[11] - 0.15, L[12] - 0.15, DUR]
XF = 0.45
lab = K.label


def big(c, t, w0, end, top, bot, w1=None, s1=120, s2=130):
    a = clamp((t - w0) / 0.4) * (clamp((end - 0.1 - t) / 0.3) if end else 1)
    if a > 0:
        text(c, top, 540, 390, s1, TF_COND, CREAM, a, 0.06)
        text(c, bot, 540, 525, s2, TF_COND, GOLD, a * (clamp((t - w1) / 0.3) if w1 else 1), 0.06)


BUCKETS = [(-150, 0.9, 0.0), (150, 0.95, 1.3), (-260, 0.7, 2.1), (270, 0.75, 0.7), (0, 1.0, 1.7)]


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    sky(c, t, 1200, heat=0.6, night=0.2)
    c.save(); cam(c, 1.02 + 0.05 * ease(u), 0, 0, 0.4); dunes(c, 1200, 0.95, t, night=0.2); houses(c, 1200, t, 0.2)
    for px, h, ph in ((120, 520, 0), (960, 600, 1.2), (820, 420, 2.0)):
        palm(c, px, 1260, h, (40, 34, 26), t, ph)
    c.restore()
    c.save(); cam(c, 1.04 + 0.12 * ease(u), 0, 40 * u, 1.0)
    well(c, 540, 1640, 1.5, 1.0, glow=0.7, t=t)
    for k, (dx, s, ph) in enumerate(BUCKETS):
        bucket(c, 540 + dx * 1.45, 1700 + 30 * (k % 2) + 6 * math.sin(t * 2 + ph), 1.35 * s, 1.0, full=1.0, t=t)
    c.restore()
    motes(c, t, (255, 230, 170), a=0.45)
    a = clamp((3.0 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 290, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 400, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "THE WELL OF RUMAH", 540, 490, 76, TF_COND, CREAM, a, 0.05)
    big(c, t, max(3.1, wt(1, "everyone")), None, "WATER FOR", "EVERYONE", w1=wt(1, "Paradise"))
    lab(c, "SUNAN AN-NASA'I 3608", t, 3.1, B[1] + 0.2)


def s2_madinah(c, t, u):
    sky(c, t, 1150, heat=1.0)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), -30 * u, 0, 0.5); dunes(c, 1150, 1.0, t); houses(c, 1170, t, 0.0, seed=9)
    for px, h, ph in ((80, 560, 0.3), (300, 430, 1.0), (760, 480, 2.4), (1010, 620, 0.8)):
        palm(c, px, 1240, h, (52, 60, 34), t, ph)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 30 * u, 1.0)
    well(c, 540, 1680, 1.3, 1.0, glow=0.6 * ease(clamp((t - wt(3, "sweet")) / 0.8)), t=t)
    c.restore()
    motes(c, t, (255, 240, 200), a=0.35)
    big(c, t, wt(2, "Uthmaan"), L[3], "UTHMAN", "IBN AFFAN", w1=wt(2, "Affaan"), s1=140, s2=120)
    big(c, t, wt(3, "only"), None, "ONE SWEET WELL", "IN MADINAH", w1=wt(3, "Roomah"), s1=110, s2=120)
    lab(c, "SUNAN AN-NASA'I 3608", t, B[1] + 0.3, B[2] + 0.2)


def s3_pay(c, t, u):
    sky(c, t, 1150, heat=0.9)
    dunes(c, 1150, 0.95, t)
    c.save(); cam(c, 1.10 + 0.2 * ease(u), 0, 120, 1.0)
    well(c, 540, 1600, 1.7, 1.0, t=t)
    bucket(c, 700, 1580, 1.1, 1.0, full=0.3, t=t)
    for k in range(6):
        drop = ease(clamp((t - B[2] - 0.2 - k * 0.25) / 0.35))
        coin(c, 300 + k * 44, 1330 - 300 * (1 - drop) - k * 3, 40, drop, t, k)
    c.restore()
    big(c, t, wt(4, "drink"), None, "PAY", "TO DRINK", w1=wt(4, "paying"), s1=150, s2=150)
    lab(c, "JAMI AT-TIRMIDHI 3699", t, B[2] + 0.3, B[3] + 0.2)


def s4_call(c, t, u):
    ev = 0.5 + 0.3 * ease(u)
    sky(c, t, 1200, heat=0.3, night=ev)
    c.save(); cam(c, 1.02, 0, 0, 0.4); dunes(c, 1200, 0.9, t, night=ev); houses(c, 1200, t, ev, seed=4); c.restore()
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    well(c, 540, 1560, 1.2, 1.0, glow=0.5, t=t)
    k = ease(clamp((t - wt(6, "bucket")) / 1.0))
    for j, (dx, s, ph) in enumerate(BUCKETS):
        x = 540 + dx * 1.5 * (1 - k) + dx * 0.25 * k
        y = 1720 - 230 * k + 20 * math.sin(t * 2 + ph)
        bucket(c, x, y, 1.25 * s, 1.0, full=0.0, t=t, rope=300 * k)
    c.restore()
    pk = clamp((t - wt(6, "better")) / 0.8)
    radial(c, 540, 300, 700, (255, 230, 170), 0.35 * pk)
    motes(c, t, (255, 230, 170), a=0.35)
    big(c, t, wt(5, "who"), L[6], "WHO WILL", "BUY IT?", w1=wt(5, "buy"))
    big(c, t, wt(6, "better"), None, "SOMETHING BETTER", "IN PARADISE", w1=wt(6, "Paradise"), s1=96, s2=124)
    lab(c, "SUNAN AN-NASA'I 3608", t, B[3] + 0.3, B[4] + 0.2)


def s5_free(c, t, u):
    sky(c, t, 1150, heat=0.8)
    dunes(c, 1150, 0.95, t); houses(c, 1170, t, 0.0, seed=12)
    pour = clamp((t - L[7]) / 2.2)
    fr = ease(clamp((t - wt(8, "free")) / 0.8))
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 30 * u, 1.0)
    well(c, 540, 1520, 1.0, 1.0, glow=0.4 + 0.5 * fr, t=t)
    pouch(c, 330, 1660, 1.3, 1.0, tilt=-50 * ease(min(1, pour * 2)))
    coin_pile(c, 330, 1850, int(10 + 50 * pour))
    for k in range(8):
        ph = (t * 1.5 + k / 8) % 1.0
        if pour > 0.05 and pour < 0.98:
            coin(c, 300 + 30 * ph, 1700 + 150 * ph * ph, 18, 0.9, t, k)
    for j, (dx, s, ph) in enumerate(BUCKETS[:4]):
        bucket(c, 740 + (j % 2) * 190 - 40 * (j // 2), 1640 + 150 * (j // 2) + 8 * math.sin(t * 2 + ph), 1.15, fr, full=1.0, t=t)
    c.restore()
    birds(c, t, 0.7 * fr)
    motes(c, t, (255, 230, 170), a=0.4)
    big(c, t, wt(7, "wealth") - 0.4, L[8], "HIS OWN", "WEALTH", w1=wt(7, "wealth"), s1=130, s2=150)
    big(c, t, wt(8, "free"), None, "FREE FOR", "EVERYONE", w1=wt(8, "rich"), s1=130, s2=140)
    lab(c, "JAMI AT-TIRMIDHI 3699", t, B[4] + 0.3, B[5] + 0.2)


def s6_house(c, t, u):
    lin(c, (0, 0, W, 1250), [(0, (8, 10, 26)), (1, (36, 30, 52))])
    stars(c, t, 0.8, ymax=1000)
    lin(c, (0, 1250, W, H), [(0, (44, 34, 30)), (1, (16, 12, 12))])
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 20 * u, 1.0)
    house_big(c, 540, 1500, 1.25, t, 1.0, window=1.0)
    for k in range(9):
        lantern(c, 80 + k * 115, 1700 + 50 * math.sin(k * 1.9), 0.9, t, 0.75, k)
    c.restore()
    rem = clamp((t - wt(9, "reminded")) / 1.0)
    radial(c, 690, 1020, 420, (255, 210, 130), 0.35 * rem)
    big(c, t, wt(9, "reminded"), L[10], "HE REMINDED", "THEM", s1=120, s2=140)
    big(c, t, wt(10, "Allah"), None, "BY ALLAH,", "YES", w1=wt(10, "yes"), s1=130, s2=170)
    lab(c, "SAHIH AL-BUKHARI 2778", t, B[5] + 0.3, B[6] + 0.2)


def s7_reflect(c, t, u):
    lin(c, (0, 0, W, 1250), [(0, (10, 14, 36)), (1, (60, 50, 80))])
    stars(c, t, 1.0, ymax=1100)
    dunes(c, 1250, 0.8, t, night=0.8)
    c.save(); cam(c, 1.04 + 0.12 * ease(u), 0, 30 * u, 1.0)
    well(c, 540, 1640, 1.4, 1.0, glow=0.9, t=t)
    bucket(c, 540, 1460 - 40 * ease(u), 0.9, 1.0, full=1.0, t=t)
    c.restore()
    mercy(c, t, 0.5 * clamp((t - B[6]) / 1.2), 540, 1420)
    motes(c, t, (255, 230, 170), a=0.5)
    big(c, t, wt(11, "One"), wt(11, "What"), "ONE WELL", "FOR ALLAH", w1=wt(11, "given"), s1=140, s2=140)
    big(c, t, wt(11, "What"), None, "WHAT WILL", "YOUR WELL BE?", w1=wt(11, "your"), s1=130, s2=120)


def s8_end(c, t, u):
    lin(c, (0, 0, W, H), [(0, (20, 10, 10)), (1, (60, 24, 14))])
    stars(c, t, 0.5, ymax=700)
    flames(c, t, 0.8, H + 40)
    motes(c, t, (255, 170, 90), a=0.5)
    tf = wt(12, "Follow")
    d = ease(clamp((t - L[12] + 0.2) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 3", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "PROPHET IBRAHIM  ·  INTO THE FIRE  ·  NEXT", 540, 1420, 32, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)


SCENES = [s1_hook, s2_madinah, s3_pay, s4_call, s5_free, s6_house, s7_reflect, s8_end]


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
