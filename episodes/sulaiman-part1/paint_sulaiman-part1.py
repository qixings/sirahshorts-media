"""Sulaiman Part 1, illustrated: The Valley of the Ants (An-Naml 27:15-20).
No people drawn. Dawud (AS) and Sulaiman (AS) are glowing lights only; the men are only spears and banners,
the jinn are only rows of plain glimmers with no shape.
  python3 paint_sulaiman-part1.py --probe 2,7,...      python3 paint_sulaiman-part1.py --out out/paint.mp4
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_P3 = (ROOT.parent / "yunus-part3/paint_yunus-part3.py").read_text()
_P5b = (ROOT.parent / "ibrahim-part5/paint_ibrahim-part5.py").read_text()
exec(compile(_P3.split("# ------------------------------------------------------------- scenes")[0].replace("paint_yunus-part3.py", "paint_sulaiman-part1.py"), "yunus3_helpers", "exec"))
exec(compile("def percher" + _P5b.split("\ndef percher", 1)[1].split("\ndef ", 1)[0], "percher", "exec"))

B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11)] + [DUR]
NAML = "AN-NAML "
# when each cue word is really spoken, seconds after its line starts (from the pauses in vo.mp3)
CUE = {(2, "Sulaymaan"): 2.96, (2, "they"): 4.65, (4, "jinn"): 2.48, (4, "men"): 3.3, (4, "birds"): 4.05, (4, "all"): 5.28, (6, "ants"): 2.1, (6, "Enter"): 3.2, (6, "Or"): 4.75, (6, "without"): 7.76,
       (7, "and"): 2.81, (8, "upon"): 3.9, (9, "among"): 2.54, (10, "and"): 1.82, (11, "Follow"): 3.3}


def wt(i, word):
    return L[i] + CUE[(i, word)]


COLS = [(246, 236, 214), (214, 150, 92), (110, 148, 176), (230, 190, 110)]


# ------------------------------------------------------------- pieces
def spears(c, t, y, n, s, a=1.0, rgb=(60, 40, 40), flag=(176, 60, 48), x0=-60, x1=W + 60, ph=0.0, march=1.0):
    """One rank of upright spears, some with a long pennant. Only the poles are drawn, never who holds them."""
    for k in range(n):
        x = lerp(x0, x1, (k + 0.5) / n); bob = 7 * s * march * math.sin(t * 5 + k * 0.9 + ph); h = (190 + 16 * (k % 3)) * s
        c.drawLine(x, y + 40 * s, x, y - h + bob, P(rgb, a, stroke=6 * s))
        tip = skia.Path(); tip.moveTo(x - 8 * s, y - h + bob); tip.lineTo(x, y - h - 34 * s + bob); tip.lineTo(x + 8 * s, y - h + bob); tip.close(); c.drawPath(tip, P((226, 206, 160), a))
        if k % 3 == 1:
            f = skia.Path(); yy = y - h + 14 * s + bob; w = 84 * s; wv = 9 * s * math.sin(t * 4 + k)
            f.moveTo(x, yy); f.cubicTo(x + w * 0.35, yy - 8 * s + wv, x + w * 0.65, yy + 14 * s - wv, x + w, yy + 16 * s + wv)
            f.cubicTo(x + w * 0.65, yy + 34 * s - wv, x + w * 0.35, yy + 30 * s + wv, x, yy + 44 * s); f.close(); c.drawPath(f, P(flag if k % 2 else GOLD, a))


def dust(c, t, y, a, rgb=(222, 176, 126), n=12, r=190):
    for k in range(n):
        x = (k * 131 + t * (18 + 4 * (k % 3))) % (W + 400) - 200
        radial(c, x, y + 16 * math.sin(t * 0.9 + k), r + 40 * (k % 3), rgb, 0.5 * a, sy=0.42, blend=skia.BlendMode.kSrcOver)


def glimmers(c, t, y, n, s, a, x0=60, x1=W - 60, ph=0.0):
    """A rank of plain glimmers of light, for the jinn: no shape at all."""
    for k in range(n):
        x = lerp(x0, x1, k / (n - 1)); yy = y + 8 * math.sin(t * 2.2 + k * 1.1 + ph); fl = 0.75 + 0.25 * math.sin(t * 6 + k * 2.3 + ph)
        radial(c, x, yy, 64 * s, (120, 210, 230), 0.75 * a * fl); c.drawCircle(x, yy, 7 * s, P((226, 252, 255), a * fl))


def bird_rows(c, t, y, rows, n, s, a=1.0, gap=None, dx=150, dy=104, cx=540):
    """Birds in straight ranks, each holding its place. gap=(row, k) leaves one place empty and returns where it is."""
    hole = None
    for r in range(rows):
        for k in range(n):
            x = cx + (k - (n - 1) / 2) * dx; yy = y + r * dy + 7 * math.sin(t * 1.6 + k * 0.6 + r)
            if gap == (r, k):
                hole = (x, yy); continue
            flyer(c, x, yy, s, t, (k + r) * 0.5, COLS[(k + r) % 4], 1, a, rate=8)
    return hole


def mound(c, x, base, s, rgb=(150, 104, 66), a=1.0, glow=0.0):
    """An ant hill: a small cone of earth with a dark door at the top."""
    p = skia.Path(); p.moveTo(x - 190 * s, base); p.cubicTo(x - 100 * s, base - 30 * s, x - 60 * s, base - 128 * s, x - 34 * s, base - 134 * s)
    p.lineTo(x + 34 * s, base - 134 * s); p.cubicTo(x + 60 * s, base - 128 * s, x + 100 * s, base - 30 * s, x + 190 * s, base); p.quadTo(x, base + 44 * s, x - 190 * s, base); p.close()
    c.drawOval(skia.Rect.MakeLTRB(x - 215 * s, base - 22 * s, x + 225 * s, base + 40 * s), P((30, 18, 18), 0.35 * a, blur=14 * s))
    pt = skia.Paint(AntiAlias=True); pt.setShader(skia.GradientShader.MakeLinear([skia.Point(x - 150 * s, 0), skia.Point(x + 150 * s, 0)], [skia.Color(*mix(rgb, (255, 226, 170), 0.3), int(255 * a)), skia.Color(*mix(rgb, (40, 24, 24), 0.45), int(255 * a))])); c.drawPath(p, pt)
    r = np.random.default_rng(int(x) % 97 + 3)
    for _ in range(26):
        q = r.uniform(0, 1); w = lerp(150, 40, q) * s; c.drawCircle(x + r.uniform(-w, w) * 0.9, base - 128 * s * q, r.uniform(2, 5) * s, P(mix(rgb, (50, 30, 26), 0.5), 0.6 * a))
    c.drawOval(skia.Rect.MakeLTRB(x - 32 * s, base - 144 * s, x + 32 * s, base - 124 * s), P((34, 20, 18), a))
    if glow > 0:
        radial(c, x, base - 134 * s, 90 * s, (255, 196, 110), 0.8 * glow)


def tufts(c, t, pts, h=130, rgb=(96, 118, 58)):
    for i, (x, y, s) in enumerate(pts):
        for j in range(7):
            sw = 12 * s * math.sin(t * 1.4 + j + i); p = skia.Path(); p.moveTo(x + j * 7 * s, y)
            p.quadTo(x + j * 7 * s + sw * .3, y - h * 0.55 * s, x + (j - 3) * 24 * s + sw, y - h * s + abs(j - 3) * 14 * s); c.drawPath(p, P(mix(rgb, (230, 210, 120), (j % 3) / 6), 1, stroke=6 * s))


def pebbles(c, y0, y1, n, seed, rgb=(100, 70, 50)):
    r = np.random.default_rng(seed)
    for y in sorted(r.uniform(y0, y1, n)):
        s = r.uniform(8, 24) * (0.4 + (y - y0) / max(1, y1 - y0)); x = r.uniform(-40, W + 40)
        c.drawOval(skia.Rect.MakeXYWH(x, y, s * 2, s), P(rgb, 0.75)); c.drawOval(skia.Rect.MakeXYWH(x + s * 0.3, y + s * 0.1, s, s * 0.35), P(mix(rgb, (255, 230, 180), 0.4), 0.6))


def rays(c, x, y, g, t, rgb=WARM):
    """Only a wide warm glow around the light: no beam above it."""
    radial(c, x, y, 430, rgb, 0.38 * g)


def ant(c, x, y, s, t, ph, rgb=(44, 26, 22), face=1, a=1.0):
    """An ant from the side: three body parts, six bent legs, two feelers."""
    c.save(); c.translate(x, y); c.scale(s * face, s); dk = mix(rgb, (0, 0, 0), 0.35)
    for sd in (0, 1):
        for k, (bx, kx, fx) in enumerate(((-10, -30, -52), (0, -4, -10), (10, 28, 46))):
            q = 7 * math.sin(t * 13 + ph + k * 2.1 + sd * 3.1); lift = 5 * max(0, math.cos(t * 13 + ph + k * 2.1 + sd * 3.1)); o = 9 * sd
            p = skia.Path(); p.moveTo(bx, -4); p.lineTo(kx + o + q * 0.4, -21 + 4 * sd); p.lineTo(fx + o + q, 24 - lift)
            pt = P(dk if sd else rgb, 1.0 * a if sd == 0 else 0.7 * a, stroke=3.4); pt.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, pt)
    c.drawOval(skia.Rect.MakeLTRB(-66, -27, -18, 7), P(rgb, a)); c.drawCircle(-15, -7, 5, P(rgb, a)); c.drawOval(skia.Rect.MakeLTRB(-13, -15, 19, 3), P(rgb, a)); c.drawOval(skia.Rect.MakeLTRB(17, -25, 45, 1), P(rgb, a))
    for d in (0, 1):
        w = 4 * math.sin(t * 6 + ph + d * 1.4); p = skia.Path(); p.moveTo(38, -21); p.lineTo(46 + 8 * d, -44 + 9 * d + w); p.lineTo(66 + 8 * d, -41 + 14 * d + w)
        pt = P(rgb, a, stroke=2.8); pt.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, pt)
    c.drawOval(skia.Rect.MakeLTRB(-56, -23, -34, -14), P((170, 116, 90), 0.5 * a, blur=2)); c.drawCircle(35, -15, 2.4, P((240, 200, 160), 0.8 * a)); c.restore()


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    """Ground level at sunset: one ant on a rise, and a line of banners and dust filling the horizon."""
    v = ease(u)
    sky(c, (52, 40, 92), (206, 110, 92), (255, 200, 120), 1220); radial(c, 640, 1180, 760, (255, 214, 140), 0.65, sy=0.7); sun(c, 640, 1090, 74, 0.95)
    sh = 3.5 * math.sin(t * 21) * clamp((t - 1.0) / 1.5)
    c.save(); cam(c, 1.0 + 0.16 * v, 0, sh, 0.8)
    hills(c, 1200, (150, 84, 88), 90, 1.0)
    dust(c, t, 1200, 0.7, (240, 170, 120)); spears(c, t, 1235, 26, 0.55, rgb=(74, 42, 50)); spears(c, t, 1275, 20, 0.8, rgb=(54, 30, 40), ph=1.0); dust(c, t + 5, 1290, 0.9, (214, 146, 104)); c.restore()
    c.save(); cam(c, 1.02 + 0.12 * v, 0, sh * 0.5, 1.0)
    lin(c, (-120, 1330, W + 120, H + 160), [(0, (168, 104, 70)), (0.4, (112, 66, 50)), (1, (40, 24, 28))]); pebbles(c, 1360, 1900, 46, 4)
    hilltop(c, 420, 1900, 1300, 260, (72, 42, 38)); radial(c, 420, 1560, 420, (255, 190, 110), 0.35)
    tufts(c, t, [(900, 1800, 1.5), (-10, 1860, 1.6), (1010, 1900, 1.2)], rgb=(70, 66, 44))
    ant(c, 420 + 8 * math.sin(t * 0.8), 1590, 3.3, t * 0.35, 0, rgb=(30, 16, 18)); c.restore()
    motes(c, t, a=0.6)
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 560), [(0, (8, 6, 16, int(225 * a))), (1, (8, 6, 16, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET SULAIMAN  ·  PART 1", 540, 230, 80, TF_COND, CREAM, a, 0.05)
    bigtext(c, t, 3.0, B[1] + 0.2, "ONE SMALL ANT", "SAW IT COMING", s1=120, s2=170)
    lab(c, NAML + "27:18", t, 3.1, B[1] + 0.2)


def s2_knowledge(c, t, u):
    """Two lights on a height under the stars, and light coming down upon them both."""
    v = ease(u); tp = wt(2, "they") - 0.1; g = ease(clamp((t - B[1]) / 2.0)); pr = ease(clamp((t - tp) / 0.9))
    sky(c, (10, 16, 52), (44, 52, 108), (150, 116, 140), 1300); stars(c, t, 1.0, 1150)
    c.save(); cam(c, 1.0 + 0.05 * v, 0, 0, 0.4); hills(c, 1330, (56, 52, 96), 150, 0.6); hills(c, 1420, (40, 38, 76), 110, 2.2); c.restore()
    sun_rays(c, 540, 60, 0.9 * g, t, n=9, ln=1700)
    c.save(); cam(c, 1.02 + 0.13 * v, 0, -20 * v, 1.0)
    hilltop(c, 540, 1990, 1900, 460, (34, 30, 60)); hilltop(c, 540, 2010, 1700, 420, (22, 20, 42))
    ts = wt(2, "Sulaymaan") - 0.3; g2 = ease(clamp((t - ts) / 0.9))
    rays(c, 390, 1470, 0.8 * g, t, WARM); light(c, 390, 1470, 60, t, 1.1)        # Dawud (AS)
    if g2 > 0:
        rays(c, 700, 1490, 0.8 * g2, t, WARM); light(c, 700, 1490, 54 * g2 + 1, t, 1.1 * g2)      # Sulaiman (AS)
    for k in range(26):                                                         # quiet sparks of light, coming down
        q = (t * 0.22 + k * 0.137) % 1; x = 540 + (k % 9 - 4) * 74 + 20 * math.sin(t + k); c.drawCircle(x, lerp(700, 1430, q), 4 + (k % 3), P(WARM, 0.9 * g * math.sin(math.pi * q)))
    spark_rings(c, 545, 1470, t, pr, r1=700); motes(c, t, a=0.6); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[1] + 0.15, tp, "ALLAH GAVE THEM", "KNOWLEDGE", s1=120, s2=200)
    bigtext(c, t, tp + 0.05, B[2] + 0.2, "AND THEY", "PRAISED HIM", s1=120, s2=190, c2=WARM)
    lab(c, NAML + "27:15", t, B[1] + 0.2, B[2] + 0.2)


def s3_birds(c, t, u):
    """Morning: birds wheel around the light and settle on a branch near it; their calls travel to it."""
    v = ease(u)
    sky(c, (40, 112, 150), (160, 200, 190), (255, 232, 176), 1240); sun(c, 840, 880, 56, 0.9)
    c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.5); hills(c, 1260, (128, 164, 140), 140, 1.7); hills(c, 1360, (92, 132, 100), 100, 0.2); c.restore()
    c.save(); cam(c, 1.02 + 0.13 * v, 0, -10 * v, 1.0)
    lin(c, (-120, 1440, W + 120, H + 140), [(0, (124, 146, 82)), (0.5, (96, 112, 62)), (1, (40, 52, 36))])
    hilltop(c, 560, 1960, 1500, 330, (78, 98, 56)); lx, ly = 560, 1540
    for k in range(9):
        an = (t - B[2]) * 0.75 + k * 0.698; x = lx + 420 * math.cos(an); y = 1240 + 150 * math.sin(an); f = -1 if math.sin(an) > 0 else 1
        if math.sin(an) < 0:
            flyer(c, x, y, 0.55, t, k, COLS[k % 4], f, 1.0)
    rays(c, lx, ly, 0.5, t, WARM); light(c, lx, ly, 62, t, 1.15)                 # Sulaiman (AS)
    for k in range(9):
        an = (t - B[2]) * 0.75 + k * 0.698
        if math.sin(an) >= 0:
            flyer(c, lx + 420 * math.cos(an), 1240 + 150 * math.sin(an), 0.78, t, k, COLS[k % 4], -1, 1.0)
    br = skia.Path(); br.moveTo(-80, 1700); br.quadTo(120, 1640, 330, 1650); c.drawPath(br, P((82, 56, 40), 1, stroke=24)); br = skia.Path(); br.moveTo(150, 1655); br.quadTo(210, 1600, 260, 1590); c.drawPath(br, P((82, 56, 40), 1, stroke=12))
    for k, (x, y) in enumerate(((70, 1650), (190, 1632), (300, 1636))):
        percher(c, x, y, 0.62, t, k * 1.7, COLS[(k + 1) % 4], 1)
    for k in range(4):                                                          # the call, crossing over to the light
        q = (t * 0.45 + k / 4) % 1; x = lerp(330, lx - 70, q); r = 20 + 16 * math.sin(math.pi * q)
        c.drawArc(skia.Rect.MakeLTRB(x - r, lerp(1585, ly, q) - r, x + r, lerp(1585, ly, q) + r), -55, 110, False, P((255, 246, 214), 0.95 * math.sin(math.pi * q), stroke=6))
    tufts(c, t, [(880, 1880, 1.5), (1000, 1800, 1.1)]); motes(c, t, a=0.5); c.restore()
    lin(c, (0, 180, W, 760), [(0, (10, 36, 50, 0)), (0.45, (10, 36, 50, 165)), (1, (10, 36, 50, 0))])
    bigtext(c, t, B[2] + 0.15, B[3] + 0.2, "THE LANGUAGE", "OF BIRDS", s1=130, s2=220)
    lab(c, NAML + "27:16", t, B[2] + 0.2, B[3] + 0.2)


def s4_rows(c, t, u):
    """Three kinds of ranks fill the plain, one after another: glimmers, spears and banners, birds."""
    v = ease(u); tj, tm, tb, tr = wt(4, "jinn") - 0.2, wt(4, "men") - 0.2, wt(4, "birds") - 0.2, wt(4, "all") - 0.1
    aj, am, ab = (ease(clamp((t - q) / 0.7)) for q in (tj, tm, tb))
    sky(c, (30, 44, 98), (186, 118, 124), (255, 206, 136), 1260); radial(c, 540, 1240, 800, (255, 214, 146), 0.6, sy=0.5)
    c.save(); cam(c, 1.0 + 0.04 * v, 0, 0, 0.5); hills(c, 1230, (140, 96, 116), 120, 0.9); c.restore()
    c.save(); cam(c, 1.03 + 0.1 * v, 0, -10 * v, 1.0)
    lin(c, (-120, 1250, W + 120, H + 160), [(0, (190, 134, 100)), (0.4, (132, 84, 70)), (1, (44, 28, 40))])
    bird_rows(c, t, 800, 3, 7, 0.5, ab)
    if aj > 0:
        lin(c, (-120, 1160, W + 120, 1420), [(0, (20, 40, 70, 0)), (0.5, (20, 40, 70, int(120 * aj))), (1, (20, 40, 70, 0))])
        glimmers(c, t, 1240, 17, 0.7, aj); glimmers(c, t, 1310, 14, 0.9, aj, 20, W - 20, 1.5)
    if am > 0:
        spears(c, t, 1510 + 40 * (1 - am), 20, 0.75, am, rgb=(70, 44, 46)); spears(c, t, 1610 + 50 * (1 - am), 16, 0.95, am, rgb=(52, 32, 38), ph=1.2); dust(c, t, 1650, 0.8 * am, (206, 146, 110))
    hilltop(c, 540, 2020, 1300, 260, (38, 24, 36)); rays(c, 540, 1745, 0.4, t, WARM); light(c, 540, 1745, 46, t, 1.15)      # Sulaiman (AS)
    motes(c, t, a=0.5); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[3] + 0.15, tj, "HIS SOLDIERS", "GATHERED", s1=120, s2=200)
    for a0, a1, w in ((tj, tm, "JINN"), (tm, tb, "MEN"), (tb, tr, "BIRDS")):
        bigtext(c, t, a0 + 0.05, a1 + 0.1, "RANKS OF", w, s1=110, s2=220)
    bigtext(c, t, tr + 0.05, B[4] + 0.2, "ALL", "IN ROWS", s1=110, s2=220, c2=WARM)
    lab(c, NAML + "27:17", t, B[3] + 0.2, B[4] + 0.2)


def s5_valley(c, t, u):
    """Over the ridge: a warm valley full of small earth homes, busy with ants."""
    v = ease(u)
    sky(c, (70, 128, 160), (224, 196, 150), (255, 226, 160), 1060); sun(c, 250, 860, 58, 0.9)
    c.save(); cam(c, 1.24 - 0.2 * v, 0, 90 - 90 * v, 0.7); hills(c, 1060, (166, 130, 104), 210, 0.3)
    dust(c, t, 960, 0.45); spears(c, t, 985, 30, 0.34, rgb=(92, 60, 54)); c.restore()
    c.save(); cam(c, 1.24 - 0.2 * v, 0, 90 - 90 * v, 1.0)
    for sd in (-1, 1):
        p = skia.Path(); x = 540 + sd * 720; p.moveTo(x, 940); p.cubicTo(540 + sd * 480, 980, 540 + sd * 400, 1120, 540 + sd * 120, 1180); p.lineTo(540 + sd * 100, 1300); p.lineTo(x, 1400); p.close(); c.drawPath(p, P((140, 104, 72) if sd < 0 else (120, 86, 64)))
    lin(c, (-200, 1160, W + 200, H + 200), [(0, (206, 164, 104)), (0.4, (176, 122, 76)), (1, (84, 52, 40))]); pebbles(c, 1230, 1950, 60, 9, (128, 86, 58))
    for k, (x, y, s) in enumerate(((330, 1230, .28), (560, 1216, .24), (760, 1240, .3), (180, 1320, .45), (640, 1340, .5), (930, 1350, .48), (400, 1480, .72), (850, 1540, .85), (150, 1690, 1.05), (640, 1800, 1.3))):
        mound(c, x, y, s, (168, 116, 72))
    for row, (y, s, sp) in enumerate(((1290, .2, 26), (1400, .32, 40), (1590, .5, 60), (1850, .85, 96))):
        for k in range(9):
            f = 1 if row % 2 else -1; x = (k * 143 + f * t * sp) % (W + 300) - 150; ant(c, x, y + 14 * s * math.sin(x / 60), s, t, k * 1.3, rgb=(52, 28, 24), face=f)
    tufts(c, t, [(960, 1760, 1.5), (20, 1900, 1.5)]); c.restore(); motes(c, t, a=0.5)
    lin(c, (0, 180, W, 760), [(0, (20, 34, 46, 0)), (0.45, (20, 34, 46, 160)), (1, (20, 34, 46, 0))])
    bigtext(c, t, B[4] + 0.1, B[5] + 0.2, "THE VALLEY", "OF THE ANTS", s1=130, s2=200)
    lab(c, NAML + "27:18", t, B[4] + 0.15, B[5] + 0.2)


TUN = [[(540, 1140), (575, 1270), (760, 1330), (880, 1345)], [(540, 1140), (575, 1270), (520, 1390), (300, 1440), (190, 1450)], [(540, 1140), (575, 1270), (520, 1390), (560, 1530), (700, 1580), (860, 1600)], [(540, 1140), (575, 1270), (520, 1390), (560, 1530), (500, 1660), (330, 1740)], [(540, 1140), (575, 1270), (520, 1390), (560, 1530), (500, 1660), (600, 1790), (740, 1830)]]      # a winding shaft with rooms on both sides


def along(pts, q):
    q = clamp(q) * (len(pts) - 1); i = min(int(q), len(pts) - 2); f = q - i
    return lerp(pts[i][0], pts[i + 1][0], f), lerp(pts[i][1], pts[i + 1][1], f), pts[i + 1][0] - pts[i][0]


def s6_call(c, t, u):
    """The hill cut open: one ant calls from the top, the others run down to their warm rooms, as the army nears."""
    te = wt(6, "Enter") - 0.15; to = wt(6, "Or") - 0.15; tw_ = wt(6, "without") - 0.1
    call = clamp((t - wt(6, "ants") + 0.2) / 0.4); run = clamp((t - te) / 3.4); near = ease(clamp((t - to) / 2.6)); sh = 6 * near * math.sin(t * 27)
    sky(c, mix((60, 104, 140), (62, 44, 74), near), mix((220, 180, 140), (170, 96, 84), near), mix((255, 220, 156), (240, 160, 104), near), 1160)
    c.save(); cam(c, 1.02 + 0.03 * u, 0, sh * 0.6, 0.6)
    dust(c, t, 1080, 0.3 + 0.6 * near); s = 0.4 + 0.75 * near; spears(c, t, 1130, int(28 - 12 * near), s, rgb=(70, 42, 46)); dust(c, t + 3, 1130, 0.3 + 0.7 * near, (214, 150, 110)); c.restore()
    c.save(); cam(c, 1.02 + 0.1 * ease(u), 0, sh - 14 * u, 1.0)
    lin(c, (-120, 1180, W + 120, H + 160), [(0, (150, 100, 66)), (0.12, (108, 68, 50)), (1, (40, 24, 28))]); pebbles(c, 1230, 1940, 50, 12, (74, 46, 38))
    mound(c, 540, 1188, 0.95, (160, 108, 68))
    for pts in TUN:
        p = skia.Path(); p.moveTo(540, 1075); [p.lineTo(*q) for q in pts]
        pt = P((30, 16, 18), 1, stroke=46); pt.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(p, pt)
    for i, pts in enumerate(TUN):
        x, y = pts[-1]; q = skia.Rect.MakeLTRB(x - 150, y - 62, x + 150, y + 74); c.drawOval(q, P((34, 18, 20)))
        g = 0.45 + 0.55 * run; radial(c, x, y, 210, (255, 184, 96), 0.75 * g, sy=0.55); c.drawOval(skia.Rect.MakeLTRB(x - 120, y + 36, x + 120, y + 66), P((112, 70, 44)))
        for k in range(4):
            if run * 1.25 > 0.35 + k * 0.17:
                ant(c, x - 78 + k * 52, y + 28, 0.52, t * 0.5, k, rgb=(20, 10, 12), face=1 if k % 2 else -1)
    for k in range(20):                                                         # running home: up the hill, in at the door, down
        q = (t - te - k * 0.16) / 2.3
        if q < 0:
            f = -1 if k % 2 else 1; x = 540 - f * (300 + (k // 2) * 62); ant(c, x + 10 * math.sin(t + k), 1176, 0.62, t * (0.4 if t < te else 1), k, rgb=(44, 22, 20), face=f)
        elif q < 0.35:
            f = -1 if k % 2 else 1; w = q / 0.35; x = lerp(540 - f * (300 + (k // 2) * 62), 540 - f * 24, w); y = 1176 - 120 * clamp((w - 0.55) / 0.45); ant(c, x, y, 0.62, t * 1.6, k, rgb=(44, 22, 20), face=f)
        elif q < 1:
            x, y, d = along(TUN[k % 5], (q - 0.35) / 0.65); ant(c, x, y + 6, 0.5, t * 1.6, k, rgb=(226, 170, 110), face=1 if d > 0 else -1)
    if t < to + 2.2:                                                            # the one who calls
        out = clamp((to + 2.2 - t) / 0.4); ant(c, 545, 1040, 1.25, t * 0.5, 0, rgb=(36, 16, 18), face=1, a=out)
        for k in range(3):
            q = (t * 0.9 + k / 3) % 1; c.drawCircle(590, 1015, 30 + 300 * q, P((255, 240, 200), 0.75 * call * out * (1 - q), stroke=7 - 4 * q))
    c.restore(); motes(c, t, a=0.4)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[5] + 0.2, te, "ONE ANT CALLED", "“O ANTS!”", s1=110, s2=220)
    bigtext(c, t, te + 0.05, to, "ENTER", "YOUR HOMES", s1=130, s2=200, c2=WARM)
    bigtext(c, t, to + 0.05, tw_, "THE SOLDIERS", "MAY CRUSH YOU", s1=120, s2=170)
    bigtext(c, t, tw_ + 0.05, B[6] + 0.2, "WITHOUT", "KNOWING IT", s1=120, s2=190)
    lab(c, NAML + "27:18", t, B[5] + 0.2, B[6] + 0.2)


def s7_smile(c, t, u):
    """The great light above, the small ant on its hill below, and her words rising between them."""
    ts = wt(7, "and") - 0.15; g = ease(clamp((t - ts) / 1.0)); v = ease(u)
    sky(c, (44, 58, 108), mix((190, 130, 120), (240, 180, 130), g), mix((250, 196, 130), (255, 226, 160), g), 1300)
    c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.5); hills(c, 1300, (150, 108, 108), 150, 1.4); hills(c, 1390, (124, 84, 84), 100, 0.1); c.restore()
    c.save(); cam(c, 1.02 + 0.12 * v, 0, 0, 1.0)
    lin(c, (-120, 1460, W + 120, H + 160), [(0, (178, 122, 80)), (0.5, (120, 76, 56)), (1, (46, 28, 32))]); pebbles(c, 1500, 1940, 40, 6)
    lx, ly = 700, 1130 + 8 * math.sin(t * 1.2); radial(c, lx, ly, 760, (255, 214, 140), 0.35 + 0.5 * g)
    if g > 0:
        rays(c, lx, ly, 0.8 * g, t, WARM); spark_rings(c, lx, ly, t, g, r1=620)
    light(c, lx, ly, 92 + 20 * g, t, 1.1 + 0.25 * g)                            # Sulaiman (AS)
    mound(c, 320, 1760, 1.55, (166, 112, 70)); ant(c, 322, 1512, 1.7, t * 0.4, 0, rgb=(40, 20, 20))
    for k in range(7):                                                          # her small words, rising
        q = (t * 0.32 + k / 7) % 1; x = lerp(410, lx - 90, q) + 24 * math.sin(q * 7); y = lerp(1470, ly + 70, q); c.drawCircle(x, y, 7 + 5 * q, P(WARM, math.sin(math.pi * q))); radial(c, x, y, 46, WARM, 0.6 * math.sin(math.pi * q))
    tufts(c, t, [(900, 1880, 1.7), (30, 1900, 1.2)]); motes(c, t, a=0.7); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[6] + 0.1, ts, "HE UNDERSTOOD", "HER WORDS", s1=120, s2=200)
    bigtext(c, t, ts + 0.05, B[7] + 0.2, "AND", "HE SMILED", s1=120, s2=220, c2=WARM)
    lab(c, NAML + "27:19", t, B[6] + 0.15, B[7] + 0.2)


def s8_grateful(c, t, u):
    """Quiet blue hour: the light alone on a height, turning to its Lord."""
    v = ease(u); tq = wt(8, "upon") - 0.1; g = ease(clamp((t - B[7]) / 2.6))
    sky(c, (14, 24, 66), (74, 74, 126), (226, 158, 140), 1420); stars(c, t, 0.95, 1100)
    c.save(); cam(c, 1.0 + 0.05 * v, 0, 0, 0.4); hills(c, 1420, (92, 74, 112), 150, 0.2); hills(c, 1510, (66, 54, 90), 110, 2.6); c.restore()
    sun_rays(c, 540, 40, 1.0 * g, t, n=7, ln=1750)
    c.save(); cam(c, 1.02 + 0.14 * v, 0, -20 * v, 1.0)
    hilltop(c, 540, 2010, 1500, 460, (40, 32, 58)); y = 1470
    rays(c, 540, y, 0.9 * g, t, WARM); spark_rings(c, 540, y, t, 0.7 * g, r1=560, sp=0.2); light(c, 540, y, 60, t, 1.15)      # Sulaiman (AS)
    for k in range(16):                                                         # gratitude, rising
        q = (t * 0.2 + k * 0.171) % 1; c.drawCircle(540 + 110 * math.sin(k * 2.1 + t * 0.4), lerp(1400, 780, q), 4 + k % 4, P(WARM, 0.9 * math.sin(math.pi * q)))
    motes(c, t, a=0.7); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[7] + 0.15, tq, "HELP ME", "TO BE GRATEFUL", s1=130, s2=168)
    bigtext(c, t, tq + 0.05, B[8] + 0.2, "UPON ME", "AND MY PARENTS", s1=130, s2=156, c2=WARM)
    lab(c, NAML + "27:19", t, B[7] + 0.2, B[8] + 0.2)


def s9_mercy(c, t, u):
    """The sky opens with soft light over a still lake, stars joining one great company."""
    v = ease(u); tm = wt(9, "among") - 0.1; g = ease(clamp((t - B[8]) / 2.0)); g2 = ease(clamp((t - tm) / 1.0))
    sky(c, (12, 26, 62), (46, 84, 124), (190, 200, 190), 1260); stars(c, t, 0.7 + 0.3 * g2, 1200)
    radial(c, 540, 820, 900, (255, 232, 176), 0.55 * g); sun_rays(c, 540, 300, 0.8 * g, t, n=11, ln=1500)
    c.save(); cam(c, 1.02 + 0.08 * v, 0, 0, 1.0)
    for k in range(34):                                                         # many small stars gathering in an arch
        an = math.pi * (k + 0.5) / 34; r = 470 + 46 * (k % 3); ap = clamp(g2 * 2.2 - (k % 12) * 0.1); x, y = 540 - r * math.cos(an), 1250 - r * 1.0 * math.sin(an)
        c.drawCircle(x, y, 6 + k % 3, P((255, 246, 214), ap)); radial(c, x, y, 52, WARM, 0.7 * ap * (0.8 + 0.2 * math.sin(t * 3 + k)))
    hills(c, 1270, (48, 74, 96), 90, 1.1)
    lin(c, (-120, 1300, W + 120, H + 140), [(0, (150, 176, 172)), (0.3, (62, 104, 126)), (1, (10, 24, 44))]); K.water(c, 1310, t, 1.0, (255, 240, 200), 24)
    radial(c, 540, 1500, 420, (255, 224, 160), 0.5 * g, sy=0.5)
    hilltop(c, 540, 1960, 900, 260, (20, 32, 48)); light(c, 540, 1680, 52, t, 1.2); motes(c, t, a=0.8); c.restore()      # Sulaiman (AS)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[8] + 0.15, tm, "ADMIT ME", "BY YOUR MERCY", s1=130, s2=166)
    bigtext(c, t, tm + 0.05, B[9] + 0.2, "AMONG", "THE RIGHTEOUS", s1=120, s2=168, c2=WARM)
    lab(c, NAML + "27:19", t, B[8] + 0.2, B[9] + 0.2)


def s10_heart(c, t, u):
    """The whole army still behind him; in front, the small hill standing safe."""
    v = ease(u); ta = wt(10, "and") - 0.1; g = ease(clamp((t - ta) / 0.9))
    sky(c, (60, 92, 140), (232, 170, 130), (255, 224, 156), 1240); sun(c, 540, 1120, 90, 0.9); radial(c, 540, 1130, 800, (255, 220, 150), 0.6)
    bird_rows(c, t, 800, 2, 8, 0.36, 1.0, dx=136, dy=86)
    c.save(); cam(c, 1.02 + 0.08 * v, 0, 0, 0.8); hills(c, 1240, (170, 118, 104), 90, 2.0); glimmers(c, t, 1255, 18, 0.6, 0.9)
    spears(c, t, 1350, 22, 0.6, rgb=(84, 52, 50), march=0.15); spears(c, t, 1420, 17, 0.8, rgb=(62, 38, 42), ph=1, march=0.15); c.restore()
    c.save(); cam(c, 1.02 + 0.12 * v, 0, 0, 1.0)
    lin(c, (-120, 1420, W + 120, H + 160), [(0, (196, 138, 92)), (0.5, (134, 86, 60)), (1, (50, 30, 34))]); pebbles(c, 1450, 1940, 44, 15)
    rays(c, 690, 1500, 0.4 + 0.6 * g, t, WARM); light(c, 690, 1500, 60 + 10 * g, t, 1.15 + 0.2 * g)      # Sulaiman (AS)
    mound(c, 300, 1800, 1.3, (170, 116, 72), glow=0.7 * g)
    for k in range(3):
        ant(c, 300 + (k - 1) * 120, 1628 + 60 * abs(k - 1), 0.95, t * 0.5, k * 2, rgb=(44, 22, 20), face=1)
    tufts(c, t, [(930, 1880, 1.6)]); motes(c, t, a=0.7); c.restore()
    lin(c, (0, 180, W, 760), [(0, (20, 24, 44, 0)), (0.45, (20, 24, 44, 170)), (1, (20, 24, 44, 0))])
    bigtext(c, t, B[9] + 0.1, ta, "HE LED", "A GREAT ARMY", s1=120, s2=190)
    bigtext(c, t, ta + 0.05, B[10] + 0.2, "HE ASKED", "TO BE GRATEFUL", s1=120, s2=168, c2=WARM)
    lab(c, NAML + "27:17-19", t, B[9] + 0.15, B[10] + 0.2)


def s11_missing(c, t, u):
    """The ranks of birds, and one empty place."""
    v = ease(u); tf = wt(11, "Follow")
    sky(c, (34, 48, 100), (150, 104, 130), (250, 190, 134), 1500); stars(c, t, 0.5, 600)
    c.save(); cam(c, 1.0 + 0.05 * v, 0, 0, 0.5); hills(c, 1560, (110, 76, 100), 130, 1.0); hills(c, 1680, (66, 46, 74), 110, 2.8); c.restore()
    c.save(); cam(c, 1.0 + 0.16 * v, 0, 40 * v, 1.0)
    hole = bird_rows(c, t, 900, 5, 6, 0.6, 1.0, gap=(2, 3), dx=172, dy=130)
    g = ease(clamp((t - B[10] - 0.4) / 0.8)); x, y = hole
    radial(c, x, y, 190, (255, 220, 140), 0.6 * g); pt = P(GOLD, g, stroke=6); pt.setPathEffect(skia.DashPathEffect.Make([18, 14], t * 26)); c.drawCircle(x, y, 74 + 5 * math.sin(t * 3), pt)
    q = (t * 0.25) % 1; fy = lerp(y - 20, y + 380, q); c.save(); c.translate(x + 46 * math.sin(q * 11), fy); c.rotate(40 * math.sin(q * 11)); fe = skia.Path(); fe.moveTo(-34, 0); fe.quadTo(0, -20, 34, 0); fe.quadTo(0, 14, -34, 0); fe.close(); c.drawPath(fe, P((244, 196, 140), g * math.sin(math.pi * q))); c.drawLine(-44, 2, 30, 0, P((90, 56, 44), g * math.sin(math.pi * q), stroke=3)); c.restore()      # a feather, drifting down
    light(c, 540, 1720, 46, t, 1.1); motes(c, t, a=0.5); c.restore()            # Sulaiman (AS)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[10] + 0.15, tf - 0.4, "BUT ONE BIRD", "WAS MISSING", s1=120, s2=190)
    if end_card(c, t, tf, "PART 2", "THE MISSING BIRD  ·  NEXT") <= 0:
        lab(c, NAML + "27:20", t, B[10] + 0.2, tf - 0.5)


SCENES = [s1_hook, s2_knowledge, s3_birds, s4_rows, s5_valley, s6_call, s7_smile, s8_grateful, s9_mercy, s10_heart, s11_missing]
exec(compile("def scene_img" + _SRC.split("\ndef scene_img", 1)[1], "nuh_render", "exec"))
