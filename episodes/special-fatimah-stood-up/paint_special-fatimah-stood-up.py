"""Sirah Shorts Special: The Day Fatimah Stood Up for Her Father (Sahih al-Bukhari 240, 520). No person is drawn, and the
Prophet (peace be upon him) and Fatimah are not shown at all, not even as light. Only places and objects: the Kaaba at
dusk, a prayer mat, empty cushions and cups, a dark cloth bundle, running footprints in the sand, lamps and dawn.
  python3 paint_special-fatimah-stood-up.py --probe 2,7,...      python3 paint_special-fatimah-stood-up.py --out out/paint.mp4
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



# ------------------------------------------------------------- pieces
def sand(c, y=1250, shade=1.0, dusk=0.0):
    lin(c, (0, y, W, H), [(0, sh((196, 150, 104), shade)), (1, sh((96, 66, 44), shade))])
    if dusk > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, y, W, H), P((10, 12, 36), 0.4 * dusk))


def sky(c, t, y=1250, shade=1.0, dusk=0.4, dawn=0.0):
    top = sh((30, 30, 70), shade); mid = sh((150, 90, 90), shade); low = sh((240, 170, 110), shade)
    if dawn > 0:
        top = tuple(int(a + (b - a) * dawn) for a, b in zip(top, (70, 90, 150)))
        low = tuple(int(a + (b - a) * dawn) for a, b in zip(low, (255, 214, 150)))
    lin(c, (0, 0, W, y), [(0, top), (0.62, mid), (1, low)])
    if dusk > 0:
        c.drawRect(skia.Rect.MakeLTRB(0, 0, W, y), P((10, 12, 36), 0.5 * dusk))
        stars(c, t, 0.8 * dusk, ymax=y - 300)


def hills(c, y=1250, shade=1.0):
    hp = skia.Path(); hp.moveTo(-60, y); hp.quadTo(160, y - 260, 360, y - 180); hp.quadTo(620, y - 330, 860, y - 200)
    hp.quadTo(1000, y - 260, 1160, y - 120); hp.lineTo(1160, y); hp.close()
    c.drawPath(hp, P(sh((70, 52, 56), shade)))


def kaaba(c, x, y, s, t, a=1.0, glow=0.4):
    """The Kaaba: a dark cube in 3/4 view with a gold band near the top."""
    if a <= 0:
        return
    radial(c, x, y - 220 * s, 620 * s, (255, 210, 150), 0.35 * glow * a)
    c.drawOval(skia.Rect.MakeLTRB(x - 330 * s, y - 30 * s, x + 330 * s, y + 40 * s), P((0, 0, 0), 0.35 * a, blur=16 * s))
    fl = skia.Path(); fl.moveTo(x - 260 * s, y - 20 * s); fl.lineTo(x + 40 * s, y + 20 * s); fl.lineTo(x + 40 * s, y - 440 * s); fl.lineTo(x - 260 * s, y - 470 * s); fl.close()
    fr = skia.Path(); fr.moveTo(x + 40 * s, y + 20 * s); fr.lineTo(x + 250 * s, y - 30 * s); fr.lineTo(x + 250 * s, y - 470 * s); fr.lineTo(x + 40 * s, y - 440 * s); fr.close()
    c.drawPath(fl, P((26, 24, 28), a)); c.drawPath(fr, P((14, 13, 16), a))
    for p_, y0 in ((fl, 0), (fr, 0)):
        pass
    bl = skia.Path(); bl.moveTo(x - 260 * s, y - 400 * s); bl.lineTo(x + 40 * s, y - 370 * s); bl.lineTo(x + 40 * s, y - 330 * s); bl.lineTo(x - 260 * s, y - 360 * s); bl.close()
    br = skia.Path(); br.moveTo(x + 40 * s, y - 370 * s); br.lineTo(x + 250 * s, y - 400 * s); br.lineTo(x + 250 * s, y - 360 * s); br.lineTo(x + 40 * s, y - 330 * s); br.close()
    sh_ = 0.85 + 0.15 * math.sin(t * 1.3)
    c.drawPath(bl, P(GOLD, a * sh_)); c.drawPath(br, P(sh(GOLD, 0.75), a * sh_))
    c.drawLine(x + 40 * s, y + 20 * s, x + 40 * s, y - 440 * s, P((60, 56, 60), a * 0.8, stroke=2 * s))


def mat(c, x, y, s, a=1.0, glow=0.0, t=0.0):
    """A prayer mat on the sand, seen in perspective, softly lit."""
    if a <= 0:
        return
    if glow > 0:
        radial(c, x, y - 40 * s, 520 * s, (255, 222, 160), 0.5 * glow * a)
    p = skia.Path(); p.moveTo(x - 150 * s, y - 230 * s); p.lineTo(x + 150 * s, y - 230 * s); p.lineTo(x + 230 * s, y + 90 * s); p.lineTo(x - 230 * s, y + 90 * s); p.close()
    c.drawPath(p, P((120, 40, 40), a))
    c.save(); c.clipPath(p, doAntiAlias=True)
    lin(c, (x - 230 * s, y - 230 * s, x + 230 * s, y + 90 * s), [(0, (0, 0, 0, 70)), (1, (255, 220, 170, 40))])
    c.restore()
    q = skia.Path(); q.moveTo(x - 115 * s, y - 200 * s); q.lineTo(x + 115 * s, y - 200 * s); q.lineTo(x + 180 * s, y + 60 * s); q.lineTo(x - 180 * s, y + 60 * s); q.close()
    c.drawPath(q, P(GOLD, a * 0.8, stroke=5 * s))
    ar = skia.Path(); ar.moveTo(x - 60 * s, y - 120 * s); ar.quadTo(x, y - 210 * s, x + 60 * s, y - 120 * s)
    c.drawPath(ar, P(GOLD, a * 0.8, stroke=5 * s))


def cushion(c, x, y, s, a=1.0, ang=0.0, rgb=(92, 60, 56)):
    """An empty floor cushion: the men are never drawn, only where they sat."""
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-110, -10, 110, 30), P((0, 0, 0), 0.3 * a, blur=10))
    c.drawRoundRect(skia.Rect.MakeLTRB(-100, -60, 100, 14), 30, 30, P(rgb, a))
    c.drawRoundRect(skia.Rect.MakeLTRB(-100, -60, 100, 14), 30, 30, P(sh(rgb, 0.6), a, stroke=4))
    c.drawLine(-80, -24, 80, -24, P(sh(rgb, 1.3), a * 0.6, stroke=4))
    c.restore()


def cup(c, x, y, s, a=1.0, ang=0.0):
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    p = skia.Path(); p.moveTo(-26, -50); p.lineTo(26, -50); p.lineTo(18, 0); p.lineTo(-18, 0); p.close()
    c.drawPath(p, P((176, 140, 90), a)); c.drawOval(skia.Rect.MakeLTRB(-26, -56, 26, -44), P((90, 64, 40), a))
    c.restore()


def bundle(c, x, y, s, a=1.0, ang=0.0):
    """A heavy, dark, shapeless cloth bundle (kept non-graphic)."""
    if a <= 0:
        return
    c.save(); c.translate(x, y); c.rotate(ang); c.scale(s, s)
    c.drawOval(skia.Rect.MakeLTRB(-120, 20, 120, 60), P((0, 0, 0), 0.35 * a, blur=12))
    p = skia.Path(); p.moveTo(-120, 30); p.quadTo(-150, -60, -60, -90); p.quadTo(0, -120, 70, -86); p.quadTo(150, -50, 120, 30); p.close()
    c.drawPath(p, P((52, 40, 36), a)); c.drawPath(p, P((30, 22, 20), a, stroke=4))
    c.drawLine(-40, -100, 10, -130, P((70, 54, 46), a, stroke=8)); c.drawLine(10, -130, 40, -98, P((70, 54, 46), a, stroke=8))
    c.restore()


def footprints(c, prog, pts, s=1.0, a=1.0, t=0.0):
    """Small running footprints appearing along a path; pts = list of (x, y, size)."""
    n = len(pts)
    for k, (x, y, sz) in enumerate(pts):
        v = clamp(prog * n - k)
        if v <= 0:
            break
        side = 1 if k % 2 else -1
        c.save(); c.translate(x + side * 16 * sz, y); c.rotate(-8 * side)
        c.drawOval(skia.Rect.MakeLTRB(-11 * sz, -26 * sz, 11 * sz, 20 * sz), P((62, 38, 22), a * v * 0.95))
        c.drawCircle(0, 30 * sz, 9 * sz, P((62, 38, 22), a * v * 0.95))
        c.restore()
        if k == int(prog * n) and prog < 1:
            radial(c, x, y, 70 * sz, (255, 220, 160), 0.6 * a)


def path_pts(x0, y0, x1, y1, n, s0, s1, wob=40):
    return [(x0 + (x1 - x0) * k / (n - 1) + wob * math.sin(k * 0.9), y0 + (y1 - y0) * k / (n - 1), s0 + (s1 - s0) * k / (n - 1)) for k in range(n)]


RUN1 = path_pts(560, 1880, 520, 1330, 14, 1.4, 0.55, 30)
RUN2 = path_pts(160, 1900, 560, 1480, 12, 1.5, 0.9, 20)

B = [0.0, L[2] - 0.15, L[3] - 0.15, L[5] - 0.15, L[7] - 0.15, L[9] - 0.15, L[11] - 0.15, L[13] - 0.15, DUR]
XF = 0.45
lab = K.label


def big2(t, w0, top, bot, w1=None, end=None):
    a = clamp((t - w0) / 0.4) * (clamp((end - 0.1 - t) / 0.3) if end else 1)
    return a


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    sky(c, t, 1250, 0.9, dusk=0.45)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 0, 0, 0.4); hills(c, 1250, 0.9); c.restore()
    sand(c, 1250, 0.95, 0.2)
    c.save(); cam(c, 1.04 + 0.16 * ease(u), 0, 40 * u, 1.0)
    kaaba(c, 560, 1300, 0.55, t, 1.0, 0.5)
    footprints(c, clamp(t / 4.2), RUN1, a=1.0, t=t)
    c.restore()
    lamp_dots(c, t, 10, 560, 1330, 470, 30, a=0.45, seed=3, size=0.6)
    motes(c, t, (255, 210, 150), a=0.45)
    a = clamp((3.2 - t) / 0.6)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        star_orn(c, 540, 290, 50, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 400, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "THE DAY FATIMAH STOOD UP", 540, 490, 68, TF_COND, CREAM, a, 0.05)
    b = clamp((t - 3.3) / 0.4)
    if b > 0:
        text(c, "A YOUNG GIRL", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "CAME RUNNING", 540, 525, 130, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 520", t, 3.3, B[1] + 0.2)


def s2_kaaba(c, t, u):
    sky(c, t, 1150, 0.95, dusk=0.35)
    sand(c, 1150, 0.95, 0.15)
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 30 * u, 1.0)
    kaaba(c, 540, 1240, 1.1, t, 1.0, 0.7)
    mat(c, 540, 1680, 1.15, 1.0, glow=0.55 + 0.1 * math.sin(t * 2), t=t)
    c.restore()
    motes(c, t, (255, 220, 170), a=0.45)
    a = clamp((t - wt(2, "praying")) / 0.4)
    if a > 0:
        text(c, "IN PRAYER", 540, 390, 120, TF_COND, CREAM, a, 0.06)
        text(c, "AT THE KAABA", 540, 525, 130, TF_COND, GOLD, a * clamp((t - wt(2, "Kaaba")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 240", t, B[1] + 0.3, B[2] + 0.2)


SEATS = [(170, 1560, 1.0, -6), (380, 1500, 0.85, 4), (640, 1490, 0.85, -3), (880, 1550, 1.0, 8), (520, 1700, 1.15, 0)]


def s3_watch(c, t, u, topple=0.0):
    sky(c, t, 1150, 0.8, dusk=0.6)
    sand(c, 1150, 0.8, 0.35)
    c.save(); cam(c, 1.02 + 0.05 * ease(u), 0, 0, 0.5); kaaba(c, 860, 1180, 0.45, t, 0.9, 0.3); c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), -30 * u, 30 * u, 1.0)
    radial(c, 520, 1560, 520, (255, 160, 90), 0.25)
    for k, (x, y, s, ang) in enumerate(SEATS):
        tp = topple * (1 if k % 2 else -1)
        cushion(c, x + 30 * tp, y + 10 * abs(tp), s, 1.0, ang + 28 * tp)
    for k, (x, y) in enumerate(((300, 1610), (760, 1600), (500, 1580))):
        cup(c, x, y, 0.9, 1.0, 70 * topple * (1 if k % 2 else -1))
    c.restore()
    motes(c, t, (255, 200, 140), a=0.35)


def s3_men(c, t, u):
    s3_watch(c, t, u)
    a = clamp((t - wt(3, "watching")) / 0.4) * clamp((L[4] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "THEY SAT", 540, 390, 120, TF_COND, CREAM, a, 0.06)
        text(c, "AND WATCHED", 540, 525, 130, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(4, "Who")) / 0.4)
    if b > 0:
        text(c, "“WHO WILL", 540, 390, 120, TF_COND, CREAM, b, 0.06)
        text(c, "DO IT?”", 540, 525, 130, TF_COND, GOLD, b * clamp((t - wt(4, "slaughtered")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 240", t, B[2] + 0.3, B[3] + 0.2)


def s4_bundle(c, t, u):
    sky(c, t, 1150, 0.85, dusk=0.5)
    sand(c, 1150, 0.85, 0.25)
    c.save(); cam(c, 1.03 + 0.16 * ease(u), 0, 50 * u, 1.0)
    kaaba(c, 540, 1200, 0.9, t, 1.0, 0.5)
    mat(c, 540, 1690, 1.2, 1.0, glow=0.5, t=t)
    land = ease(clamp((t - wt(6, "laid")) / 0.9))
    carry = ease(clamp((t - wt(5, "brought")) / 1.4))
    bx = 1180 - 520 * carry + 0 * land; by = 1560 + 60 * land
    bundle(c, bx - 60 * land, by - 40 * (1 - land) * math.sin(t * 3) * (1 - carry), 1.0, 0.95 * carry, ang=-6 + 6 * land)
    c.restore()
    c.drawRect(skia.Rect.MakeWH(W, H), P((20, 8, 8), 0.2 * land))
    motes(c, t, (255, 200, 140), a=0.35)
    a = clamp((t - wt(5, "waited")) / 0.4) * clamp((L[6] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "HE BROUGHT IT", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "AND WAITED", 540, 525, 130, TF_COND, GOLD, a, 0.06)
    b = clamp((t - wt(6, "prostration")) / 0.4)
    if b > 0:
        text(c, "DURING", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "PROSTRATION", 540, 525, 130, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 520", t, B[3] + 0.3, B[4] + 0.2)


def s5_still(c, t, u):
    lau = clamp((t - wt(7, "laughed")) / 0.5) * clamp((L[8] + 0.3 - t) / 0.6)
    if t < L[8] - 0.1:
        s3_watch(c, t, u, topple=lau * (0.6 + 0.4 * math.sin(t * 8)))
        a = clamp((t - wt(7, "laughed")) / 0.4)
        text(c, "THEY LAUGHED", 540, 470, 140, TF_COND, GOLD, a * clamp((L[8] - 0.1 - t) / 0.3), 0.06)
    else:
        k = clamp((t - L[8] + 0.1) / 0.5)
        sky(c, t, 1150, 0.85, dusk=0.55)
        sand(c, 1150, 0.85, 0.3)
        c.save(); cam(c, 1.06 + 0.12 * ease(u), 0, 30 * u, 1.0)
        kaaba(c, 540, 1200, 0.9, t, 1.0, 0.45)
        mat(c, 540, 1690, 1.2, 1.0, glow=0.65, t=t)
        bundle(c, 480, 1620, 1.0, 0.95, ang=0)
        c.restore()
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 6, 12), 0.25 * (1 - k)))
        motes(c, t, (255, 220, 170), a=0.4)
        b = clamp((t - wt(8, "did")) / 0.4)
        if b > 0:
            text(c, "HE DID NOT", 540, 390, 110, TF_COND, CREAM, b, 0.06)
            text(c, "LIFT HIS HEAD", 540, 525, 130, TF_COND, GOLD, b * clamp((t - wt(8, "head")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 240", t, B[4] + 0.3, B[5] + 0.2)


def s6_run(c, t, u):
    sky(c, t, 1150, 0.9, dusk=0.4)
    sand(c, 1150, 0.92, 0.2)
    c.save(); cam(c, 1.03 + 0.1 * ease(u), 0, 20 * u, 1.0)
    kaaba(c, 760, 1220, 0.7, t, 1.0, 0.55)
    mat(c, 600, 1560, 0.85, 1.0, glow=0.5, t=t)
    run = clamp((t - wt(10, "came") + 1.6) / 2.4)
    footprints(c, run, RUN2, a=1.0, t=t)
    th = ease(clamp((t - wt(10, "threw")) / 0.8))
    bundle(c, 560 + 460 * th, 1520 + 160 * th - 220 * math.sin(math.pi * th), 0.75, 0.95 * (1 - 0.3 * th), ang=160 * th)
    if th > 0:
        radial(c, 600, 1480, 560, (255, 226, 170), 0.6 * th)
    c.restore()
    motes(c, t, (255, 220, 170), a=0.45)
    a = clamp((t - wt(9, "Fatimah")) / 0.4) * clamp((L[10] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "FATIMAH", 540, 390, 120, TF_COND, GOLD, a, 0.06)
        text(c, "ONLY A YOUNG GIRL", 540, 510, 90, TF_COND, CREAM, a * clamp((t - wt(9, "young")) / 0.3), 0.06)
    b = clamp((t - wt(10, "threw")) / 0.4)
    if b > 0:
        text(c, "SHE THREW", 540, 390, 120, TF_COND, CREAM, b, 0.06)
        text(c, "IT OFF HIS BACK", 540, 525, 110, TF_COND, GOLD, b, 0.06)
    lab(c, "SAHIH AL-BUKHARI 520", t, B[5] + 0.3, B[6] + 0.2)


def s7_faces(c, t, u):
    gust = ease(clamp((t - wt(11, "spoke")) / 1.0))
    s3_watch(c, t, u, topple=0.15 * gust * math.sin(t * 5))
    radial(c, 540, 1600, 760, (255, 226, 170), 0.45 * gust)
    for k in range(18):
        ph = (t * 0.6 + k / 18) % 1.0
        c.drawLine(-100 + ph * 1400, 1300 + k * 30, -40 + ph * 1400, 1300 + k * 30, P((255, 236, 190), 0.4 * gust * (1 - ph), stroke=3))
    a = clamp((t - wt(11, "spoke")) / 0.4) * clamp((L[12] - 0.1 - t) / 0.3)
    if a > 0:
        text(c, "SHE SPOKE OUT", 540, 390, 110, TF_COND, CREAM, a, 0.06)
        text(c, "TO THEIR FACES", 540, 525, 130, TF_COND, GOLD, a, 0.06)
    w = clamp((t - L[12] + 0.2) / 0.6)
    if w > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((8, 8, 16), 0.5 * w))
        footprints(c, 1.0, RUN2, a=w, t=t)
    b = clamp((t - wt(12, "young")) / 0.4)
    if b > 0:
        text(c, "A YOUNG GIRL", 540, 390, 110, TF_COND, CREAM, b, 0.06)
        text(c, "DID NOT WAIT", 540, 525, 130, TF_COND, GOLD, b * clamp((t - wt(12, "wait")) / 0.3), 0.06)
    lab(c, "SAHIH AL-BUKHARI 520 · 240", t, B[6] + 0.3, B[7] + 0.2)


def s8_end(c, t, u):
    dawn = ease(clamp((t - B[7]) / 2.0))
    sky(c, t, 1150, 0.95, dusk=0.4 * (1 - dawn), dawn=dawn)
    sand(c, 1150, 0.95)
    d0 = ease(clamp((t - L[13] + 0.2) / 0.8))
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 20 * u, 1.0)
    kaaba(c, 540, 1240 + 560 * d0, 0.8 - 0.3 * d0, t, 1.0, 0.6)
    c.restore()
    motes(c, t, (255, 220, 160), a=0.45)
    tf = wt(13, "Follow")
    d = ease(clamp((t - L[13] + 0.2) / 0.8))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((6, 8, 14), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 9", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "YUSUF  ·  THE REUNION  ·  NEXT", 540, 1420, 34, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.2)


SCENES = [s1_hook, s2_kaaba, s3_men, s4_bundle, s5_still, s6_run, s7_faces, s8_end]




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
