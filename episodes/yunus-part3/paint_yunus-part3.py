"""Yunus Part 3, illustrated: The Town That Believed (As-Saffat 37:147-148, Yunus 10:98, Al-Qalam 68:49-50).
No people drawn. Yunus (AS) is a glowing light only; the people of the town are only its lit windows and open doors.
  python3 paint_yunus-part3.py --probe 2,7,...      python3 paint_yunus-part3.py --out out/paint.mp4
"""
import pathlib, re
ROOT = pathlib.Path(__file__).resolve().parent
_ME = str(ROOT / "paint_yunus-part3.py")
_P1 = (ROOT.parent / "yunus-part1/paint_yunus-part1.py").read_text()
_P2 = (ROOT.parent / "yunus-part2/paint_yunus-part2.py").read_text()
_P5 = (ROOT.parent / "ibrahim-part5/paint_ibrahim-part5.py").read_text()
exec(compile(_P1.split("\ndef s1_hook")[0].replace("paint_yunus-part1.py", "paint_yunus-part3.py"), "yunus1_helpers", "exec"))
ROOT = pathlib.Path(_ME).parent
exec(compile("def shore" + _P2.split("\ndef shore", 1)[1].split("\ndef leaf", 1)[0], "shore", "exec"))


def mix(a, b, k):
    return tuple(int(p + (q - p) * k) for p, q in zip(a, b))


exec(compile("def flyer" + _P5.split("\ndef flyer", 1)[1].split("\ndef percher", 1)[0], "flyer", "exec"))

B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 5, 6, 7, 8, 9, 10)] + [DUR]
YUN = "YUNUS "
WARM = (255, 226, 160)


_town = town


def town(c, base, t, s=1.0, a=1.0, rgb=(120, 86, 70), x0=-40, x1=W + 40, seed=5, lit=0.7):
    """The Part 1 town, scaled on the canvas so far-off towns can be very small."""
    c.save(); c.translate(0, base); c.scale(s, s); _town(c, 0, t, 1.0, a, rgb, x0 / s, x1 / s, seed, lit); c.restore()


# ------------------------------------------------------------- pieces
def city(c, t, base, lit, rgb=(150, 108, 86), haze=(200, 160, 140), rows=5, w=640, seed=21, top_s=0.42):
    """A great town climbing a slope in rows, seen from outside. lit: 0..1 for the windows, or a function of the row."""
    for k in range(rows):
        f = k / max(1, rows - 1); s = lerp(top_s, 1.0, f); b = base + 290 * f ** 1.25
        c.save(); c.translate(540, b); c.scale(s, s)
        lv = lit(k) if callable(lit) else lit
        town(c, 0, t, 1.0, rgb=mix(haze, rgb, 0.45 + 0.55 * f), x0=-w / s, x1=w / s, seed=seed + k, lit=lv); c.restore()


def gloom(c, t, a, rgb=(20, 14, 26), y0=-200, y1=1000, part=0.0):
    """Heavy darkness hanging over the town: soft drifting shadow, no shape in it. part: 0..1 opens it to both sides."""
    if a <= 0:
        return
    lin(c, (-120, y0, W + 120, y1), [(0, (*rgb, int(235 * a))), (0.6, (*rgb, int(170 * a))), (1, (*rgb, 0))])
    for k in range(11):
        sd = 1 if k % 2 else -1; x = (k * 173 + t * (14 + 3 * (k % 4))) % (W + 500) - 250 + sd * 900 * part; y = 470 + (k % 4) * 130 + 18 * math.sin(t * 0.7 + k) - 260 * part
        radial(c, x, y, 330 + 40 * (k % 3), mix(rgb, (70, 50, 66), 0.35), 0.62 * a, sy=0.42, blend=skia.BlendMode.kSrcOver)


def birds(c, t, n, x0, y0, sp, s=0.4, rgb=(240, 226, 200), a=1.0, seed=2):
    r = np.random.default_rng(seed)
    for k in range(n):
        x = (x0 + r.uniform(0, 1500) + t * sp * r.uniform(0.8, 1.2)) % 1500 - 200
        y = y0 + r.uniform(-150, 150) + 22 * math.sin(t * 1.1 + k)
        flyer(c, x, y, s * r.uniform(0.7, 1.15), t, k * 1.3, rgb, 1 if sp > 0 else -1, a, rate=8)


def facade(c, x, base, w, h, t, op, rgb, seed=0):
    """One house front, close up: a wooden door and two windows. op 0 = shut and dark, 1 = open and warm."""
    lin(c, (x - w / 2, base - h, x + w / 2, base), [(0, mix(rgb, (255, 236, 200), 0.18)), (1, mix(rgb, (20, 14, 18), 0.35))])
    c.drawRect(skia.Rect.MakeLTRB(x - w / 2 - 12, base - h - 26, x + w / 2 + 12, base - h + 10), P(mix(rgb, (20, 14, 18), 0.3)))
    r = np.random.default_rng(seed + 3)
    for _ in range(16):
        bx, by = r.uniform(x - w / 2 + 8, x + w / 2 - 60), r.uniform(base - h + 30, base - 40)
        c.drawRect(skia.Rect.MakeXYWH(bx, by, r.uniform(30, 52), 14), P(mix(rgb, (30, 18, 18), 0.4), 0.35))
    fl = 0.92 + 0.08 * math.sin(t * 5 + seed)
    for sx in (-1, 1):                                                          # windows
        wx, wy = x + sx * w * 0.27, base - h * 0.74
        q = skia.Path(); q.addRect(skia.Rect.MakeXYWH(wx - 30, wy, 60, 78)); q.addCircle(wx, wy, 30)
        c.drawPath(q, P(mix((26, 20, 32), (255, 208, 130), op * fl)))
        c.drawLine(wx, wy - 28, wx, wy + 78, P((60, 40, 32), 1, stroke=6)); c.drawLine(wx - 30, wy + 26, wx + 30, wy + 26, P((60, 40, 32), 1, stroke=6))
        radial(c, wx, wy + 20, 130, (255, 190, 100), 0.55 * op * fl)
    dw, dh = w * 0.34, h * 0.46; d = skia.Rect.MakeLTRB(x - dw / 2, base - dh, x + dw / 2, base)
    c.drawRect(d.makeOutset(14, 14), P(mix(rgb, (20, 14, 18), 0.45)))
    c.drawRect(d, P(mix((20, 14, 20), (255, 214, 142), op * fl)))
    lw = dw * (1 - 0.8 * op)                                                    # the door leaf swinging inwards
    c.drawRect(skia.Rect.MakeLTRB(x - dw / 2, base - dh, x - dw / 2 + lw, base), P((112, 72, 46)))
    for k in range(1, 4):
        xx = x - dw / 2 + lw * k / 4; c.drawLine(xx, base - dh, xx, base, P((66, 42, 30), 1, stroke=4))
    for yy in (base - dh * 0.8, base - dh * 0.2):
        c.drawLine(x - dw / 2, yy, x - dw / 2 + lw, yy, P((66, 42, 30), 1, stroke=8))
    c.drawCircle(x - dw / 2 + lw * 0.86, base - dh * 0.46, 7, P(GOLD))
    if op > 0:                                                                  # warm light spilling onto the street
        q = skia.Path(); q.moveTo(x - dw / 2, base); q.lineTo(x + dw / 2, base); q.lineTo(x + dw * 1.25, base + 330); q.lineTo(x - dw * 1.25, base + 330); q.close()
        pt = skia.Paint(AntiAlias=True); pt.setBlendMode(skia.BlendMode.kScreen)
        pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, base), skia.Point(0, base + 330)], [skia.Color(255, 200, 120, int(150 * op)), skia.Color(255, 190, 110, 0)]))
        c.drawPath(q, pt); radial(c, x, base - dh / 2, 330, (255, 200, 120), 0.5 * op)


def wheat(c, t, y0, y1, n, rgb, seed=1, h=120):
    r = np.random.default_rng(seed)
    for y, x, k in sorted((r.uniform(y0, y1), r.uniform(-40, W + 40), j) for j in range(n)):
        s = 0.55 + 0.75 * (y - y0) / max(1, y1 - y0); sw = 16 * s * math.sin(t * 1.5 + x / 130)
        p = skia.Path(); p.moveTo(x, y); p.quadTo(x + sw * 0.3, y - h * 0.6 * s, x + sw, y - h * s)
        cc = mix(rgb, (255, 236, 160), (k % 5) / 9); c.drawPath(p, P(mix(cc, (90, 70, 30), 0.35), 1, stroke=4 * s))
        c.save(); c.translate(x + sw, y - h * s); c.rotate(sw * 0.8); c.drawOval(skia.Rect.MakeXYWH(-6 * s, -34 * s, 12 * s, 42 * s), P(cc)); c.restore()


def ant(c, x, y, s, t, ph, rgb=(44, 26, 22), face=1, a=1.0):
    c.save(); c.translate(x, y); c.scale(s * face, s)
    for k, bx in enumerate((-8, 2, 12)):
        for sd in (-1, 1):
            q = 7 * math.sin(t * 13 + ph + k * 2 + (0 if sd > 0 else 3.1)); foot = bx + (k - 1) * 15 + q
            p = skia.Path(); p.moveTo(bx, 0); p.lineTo((bx + foot) / 2, -15 if sd > 0 else -10); p.lineTo(foot, 22 if sd > 0 else 17)
            c.drawPath(p, P(rgb, (1 if sd > 0 else 0.6) * a, stroke=3.4))
    c.drawOval(skia.Rect.MakeLTRB(-52, -19, -10, 11), P(rgb, a)); c.drawOval(skia.Rect.MakeLTRB(-12, -11, 18, 7), P(rgb, a)); c.drawOval(skia.Rect.MakeLTRB(15, -18, 43, 7), P(rgb, a))
    for d in (0, 7):
        p = skia.Path(); p.moveTo(36, -14); p.quadTo(48 + d, -34, 62 + d, -26 + 4 * math.sin(t * 6 + ph)); c.drawPath(p, P(rgb, a, stroke=3))
    c.drawOval(skia.Rect.MakeLTRB(-44, -16, -22, -7), P((150, 100, 80), 0.6 * a, blur=2)); c.restore()


def sun_rays(c, x, y, a, t, rgb=(255, 236, 190), n=9, ln=1700):
    """Broad shafts fanning down from a break in the sky."""
    for k in range(n):
        ang = math.pi / 2 + (k - (n - 1) / 2) * 0.17 + 0.02 * math.sin(t * 0.5 + k); w = 0.045 + 0.015 * math.sin(t * 0.8 + k * 2)
        p = skia.Path(); p.moveTo(x, y); p.lineTo(x + math.cos(ang - w) * ln, y + math.sin(ang - w) * ln); p.lineTo(x + math.cos(ang + w) * ln, y + math.sin(ang + w) * ln); p.close()
        pt = skia.Paint(AntiAlias=True); pt.setBlendMode(skia.BlendMode.kScreen); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        pt.setShader(skia.GradientShader.MakeRadial(skia.Point(x, y), ln, [skia.Color(*rgb, int(clamp(a) * 120)), skia.Color(*rgb, 0)]))
        c.drawPath(p, pt)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    """The whole story in one picture: darkness over a town, lifting away as every window glows."""
    g = ease(clamp((t - 0.9) / 2.8)); v = ease(u)
    sky(c, mix((26, 22, 50), (78, 110, 160), g), mix((92, 54, 78), (226, 170, 140), g), mix((206, 112, 84), (255, 220, 160), g), 1180)
    radial(c, 540, 1130, 760, (255, 210, 140), 0.45 + 0.25 * g, sy=0.6)
    sun_rays(c, 540, 380, 0.9 * g, t)
    c.save(); cam(c, 1.02 + 0.12 * v, 0, 0, 1.0)
    ground(c, 1200, mix((70, 44, 50), (140, 98, 76), g), (22, 14, 20))
    city(c, t, 1210, 0.95 + 0.1 * g, rgb=mix((84, 56, 62), (164, 116, 88), g), haze=mix((70, 46, 60), (220, 176, 146), g))
    lin(c, (-120, 1520, W + 120, H + 80), [(0, (30, 18, 24, 0)), (1, (20, 12, 18, 255))])
    c.restore()
    c.save(); c.translate(0, -620 * g); gloom(c, t, 0.78 * (1 - 0.85 * g), y1=1150); c.restore(); motes(c, t, a=0.6 * g)
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 560), [(0, (8, 6, 16, int(225 * a))), (1, (8, 6, 16, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUNUS  ·  PART 3", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.0, B[1] + 0.2, "THE TOWN", "THAT BELIEVED", s1=120, s2=160)
    lab(c, YUN + "10:98", t, 3.1, B[1] + 0.2)


def s2_road(c, t, u):
    """Dusk: the light on the road, and the great town filling the horizon."""
    v = ease(u)
    sky(c, (28, 34, 78), (134, 92, 118), (250, 180, 124), 1120); stars(c, t, 0.6, 560)
    c.save(); cam(c, 1.02 + 0.06 * v, 0, 0, 0.5); hills(c, 1140, (120, 86, 104), 110, 0.7); c.restore()
    c.save(); cam(c, 1.02 + 0.16 * v, 0, 12 * u, 1.0)
    ground(c, 1130, (110, 74, 70), (30, 20, 26))
    g = clamp((t - B[1]) / 2.4)
    city(c, t, 1120, lambda k: 0.95 * ease(clamp(g * 2.4 - k * 0.32)), rgb=(94, 64, 68), haze=(150, 104, 112), rows=5)
    lin(c, (-120, 1410, W + 120, H + 80), [(0, (86, 56, 54)), (1, (26, 17, 22))])
    rd = skia.Path(); rd.moveTo(510, 1410); rd.cubicTo(500, 1530, 700, 1590, 600, 1720); rd.cubicTo(520, 1810, 380, 1880, 330, 2010)
    rd.lineTo(900, 2010); rd.cubicTo(880, 1880, 900, 1790, 860, 1700); rd.cubicTo(800, 1570, 590, 1530, 576, 1410); rd.close(); c.drawPath(rd, P((176, 124, 94), 0.8))
    k = ease(clamp(u * 1.1)); x, y, s = lerp(610, 600, k), lerp(1770, 1545, k), lerp(64, 44, k)
    c.drawOval(skia.Rect.MakeXYWH(x - s, y + s * 1.25, s * 2, s * 0.5), P((30, 18, 20), 0.4, blur=9)); light(c, x, y, s, t, 1.1)       # Yunus (AS)
    motes(c, t, a=0.45); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[1] + 0.2, B[2] + 0.2, "A HUNDRED THOUSAND", "OR MORE", s1=110, s2=190)
    lab(c, SAT + "37:147", t, B[1] + 0.3, B[2] + 0.2)


def s3_doors(c, t, u):
    """A street of shut doors; then, on the word itself, they open one after another."""
    tb = E[3] - 1.65; tq = L[3] + 1.2
    ops = [ease(clamp((t - tb + 0.25 - d) / 0.6)) for d in (0.0, 0.22, 0.44)]; g = ops[2]
    sky(c, mix((20, 24, 56), (44, 52, 100), g), mix((60, 48, 84), (150, 104, 120), g), mix((120, 84, 100), (250, 186, 130), g), 1000); stars(c, t, 0.8 - 0.4 * g, 600)
    c.save(); cam(c, 1.0 + 0.05 * ease(u), 0, 0, 0.6)
    c.save(); c.translate(540, 1080); town(c, 0, t, 0.9, rgb=(84, 62, 78), x0=-640, x1=640, seed=31, lit=0.1 + 0.8 * g); c.restore(); c.restore()
    c.save(); cam(c, 1.02 + 0.13 * ease(u), 0, 10 * u, 1.0)
    lin(c, (-120, 1480, W + 120, H + 120), [(0, mix((62, 46, 56), (120, 82, 70), g)), (1, (22, 15, 22))])
    r = np.random.default_rng(8)
    for _ in range(46):
        y = r.uniform(1495, H); s = (y - 1440) / 260; c.drawOval(skia.Rect.MakeXYWH(r.uniform(-60, W), y, 74 * s, 24 * s), P((34, 24, 32), 0.4, stroke=3))
    c.drawRect(skia.Rect.MakeLTRB(-60, 1130, W + 60, 1492), P(mix((40, 30, 48), (78, 54, 62), g)))      # the lane behind the houses
    for (x, w, h, rgb, sd), op in zip(((150, 330, 520, (120, 88, 84), 1), (930, 330, 560, (112, 82, 86), 2), (540, 400, 640, (140, 102, 90), 0)), (ops[1], ops[2], ops[0])):
        facade(c, x, 1490, w, h, t, op, mix(mix(rgb, (50, 44, 76), 0.45), rgb, g), sd)
    lx = 540; ly = 1716 + 6 * math.sin(t * 1.4)
    c.drawOval(skia.Rect.MakeXYWH(lx - 58, ly + 66, 116, 26), P((16, 10, 16), 0.45, blur=9)); light(c, lx, ly, 48, t, 1.05 + 0.2 * g)      # Yunus (AS), waiting in the street
    motes(c, t, a=0.5 * g); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[2] + 0.15, tq, "WOULD THEY", "TURN AWAY?", s1=130, s2=190)
    bigtext(c, t, tq + 0.05, tb - 0.15, "THE ANSWER", "IN ONE WORD", s1=120, s2=170)
    bigtext(c, t, tb - 0.1, B[3] + 0.2, "THEY", "BELIEVED", s1=130, s2=220, c2=WARM)
    lab(c, SAT + "37:148", t, B[2] + 0.2, B[3] + 0.2)


def s4_lifted(c, t, u):
    """The darkness over the town tears open and is carried off; daylight pours down."""
    g = ease(clamp((t - wt(4, "We") + 0.2) / 2.6))
    sky(c, mix((24, 18, 38), (92, 146, 196), g), mix((60, 40, 58), (210, 196, 180), g), mix((110, 70, 70), (255, 226, 170), g), 1180)
    radial(c, 540, 300, 900, (255, 240, 200), 0.75 * g)
    sun_rays(c, 540, 60, 1.2 * g, t, n=11, ln=1900)
    c.save(); cam(c, 1.16 - 0.12 * ease(u), 0, 0, 1.0)
    ground(c, 1240, mix((66, 42, 48), (176, 130, 92), g), mix((20, 14, 20), (84, 58, 46), g))
    city(c, t, 1230, 0.9 - 0.35 * g, rgb=mix((60, 40, 50), (190, 140, 104), g), haze=mix((62, 42, 56), (232, 200, 168), g), seed=41)
    lin(c, (-120, 1540, W + 120, H + 80), [(0, (30, 20, 24, 0)), (1, (26, 17, 20, 230))])
    c.restore()
    gloom(c, t, (1 - g) ** 1.3, y1=1200, part=g)                                # the gloom parts and is carried off
    motes(c, t, a=0.7 * g)
    if g > 0.35:
        birds(c, t - B[3], 5, -300, 930, 120, 0.34, (250, 240, 220), clamp((g - 0.35) / 0.3), seed=6)
    lin(c, (0, 180, W, 760), DIM)
    tw_ = wt(4, "We") - 0.1
    bigtext(c, t, B[3] + 0.15, tw_, "WHEN THEY", "BELIEVED", s1=120, s2=200)
    bigtext(c, t, tw_ + 0.05, B[4] + 0.2, "THE PUNISHMENT", "WAS REMOVED", s1=120, s2=170, c2=WARM)
    lab(c, YUN + "10:98", t, B[3] + 0.2, B[4] + 0.2)


def s5_life(c, t, u):
    """A clear morning: ripe fields, palms, water, birds, and the town at peace behind them."""
    sky(c, (92, 160, 210), (190, 214, 212), (255, 236, 190), 1140); sun(c, 800, 850, 60, 0.95)
    c.save(); cam(c, 1.02 + 0.05 * u, 30 * u, 0, 0.5); hills(c, 1130, (150, 170, 150), 100, 2.0); c.restore()
    c.save(); cam(c, 1.03 + 0.08 * u, 10 - 50 * u, 0, 0.8); city(c, t, 1150, 0.25, rgb=(214, 166, 122), haze=(228, 206, 176), rows=3, w=760, seed=41)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * u, 20 - 70 * u, 0, 1.0)
    lin(c, (-150, 1370, W + 150, H + 100), [(0, (150, 168, 92)), (0.4, (196, 158, 74)), (1, (110, 78, 40))])
    q = skia.Path(); q.moveTo(560, 1370); q.cubicTo(700, 1450, 380, 1510, 480, 1600); q.lineTo(700, 1600); q.cubicTo(590, 1520, 800, 1450, 610, 1370); q.close(); c.drawPath(q, P((120, 184, 206)))
    c.save(); c.clipPath(q, skia.ClipOp.kIntersect, True)
    for k in range(24):
        y = 1380 + k * 9.5; x = 380 + (k * 97 + t * 26) % 400; c.drawLine(x, y, x + 46, y, P((240, 250, 250), 0.6, stroke=3))
    c.restore()
    for x, h, k in ((120, 330, 0), (235, 260, 1), (900, 300, 2), (1010, 370, 3)):
        palm(c, x, 1480, h, (74, 104, 62), t, k)
    wheat(c, t, 1610, 1990, 230, (222, 178, 84), 5, 150); c.restore()
    birds(c, t - B[4], 7, -100, 930, 90, 0.42, (252, 246, 232), 1.0, seed=3); motes(c, t, a=0.5)
    lin(c, (0, 180, W, 760), [(0, (20, 40, 60, 0)), (0.45, (20, 40, 60, 140)), (1, (20, 40, 60, 0))])
    bigtext(c, t, B[4] + 0.1, B[5] + 0.2, "THEY ENJOYED LIFE", "FOR A TIME", s1=112, s2=180)
    lab(c, SAT + "37:148", t, B[4] + 0.15, B[5] + 0.2)


SPOTS = [(170, 1120, .5), (420, 1060, .42), (700, 1085, .46), (930, 1130, .5), (120, 1310, .62), (860, 1330, .66), (240, 1560, .84), (850, 1590, .88)]


def s6_only(c, t, u):
    """Night over a wide land: town after town in the dark, and one that shines."""
    v = ease(u); to = wt(6, "Only") - 0.2; g = ease(clamp((t - to) / 1.1))
    sky(c, (8, 12, 34), (26, 30, 62), (54, 50, 84), 1000); stars(c, t, 1.0, 960)
    c.save(); cam(c, 1.0 + 0.2 * v, 0, -30 * v, 1.0)
    lin(c, (-150, 960, W + 150, H + 150), [(0, (34, 34, 60)), (1, (12, 12, 26))])
    for k, y in enumerate((1010, 1120, 1280, 1480, 1700)):
        hills(c, y, mix((40, 40, 68), (16, 15, 32), k / 4), 60, k * 1.7)
    for k, (x, y, s) in enumerate(SPOTS):                                       # the other towns, dark and quiet
        ap = clamp((t - B[5] - 0.3 - k * 0.28) / 0.5)
        c.save(); c.translate(x, y); town(c, 0, t, s * 0.62, a=ap, rgb=(58, 54, 84), x0=-125 * s, x1=105 * s, seed=60 + k, lit=0.0); c.restore()
    radial(c, 540, 1440, 560, (255, 206, 130), 0.15 + 0.7 * g, sy=0.62)
    if g > 0:
        rays(c, 540, 1440, 0.9 * g, t, WARM); spark_rings(c, 540, 1420, t, 0.8 * g, r1=480)
    c.save(); c.translate(540, 1480)
    town(c, -58, t, 0.62, rgb=mix((66, 58, 84), (196, 142, 104), g), x0=-210, x1=180, seed=71, lit=0.12 + 0.9 * g)
    town(c, 0, t, 0.8, rgb=mix((60, 52, 78), (176, 124, 92), g), x0=-250, x1=200, seed=72, lit=0.12 + 0.9 * g); c.restore()
    motes(c, t, a=0.6 * g); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[5] + 0.2, to, "WAS THERE ANY", "OTHER TOWN?", s1=120, s2=180, c2=(190, 206, 236))
    bigtext(c, t, to + 0.05, B[6] + 0.2, "ONLY THE PEOPLE", "OF YUNUS", s1=120, s2=210, c2=WARM)
    lab(c, YUN + "10:98", t, B[5] + 0.25, B[6] + 0.2)


def s7_deep(c, t, u):
    """A look back: the great fish in the dark sea, the light inside it calling."""
    c.save(); cam(c, 1.16 - 0.1 * ease(u), 0, 0, 0.6); deep(c, t, (14, 50, 84), (2, 6, 18), 0.8); c.restore()
    c.save(); cam(c, 1.0 + 0.1 * ease(u), 0, 0, 1.0)
    fx = 470 + 130 * u; fy = 1270 + 14 * math.sin(t * 1.1)
    fish(c, fx, fy, 0.8, t, 0.0, inner=0.8 + 0.2 * math.sin(t * 2.2), tilt=2 * math.sin(t * 0.7))
    for k in range(4):
        ph = (t * 0.34 + k / 4) % 1; c.drawCircle(fx - 24, fy + 6 - 640 * ph, 32 + 190 * ph, P(WARM, 0.6 * (1 - ph) * min(1, ph * 6), stroke=6 - 3 * ph))
    light(c, fx - 24, fy + 6, 42, t, 1.15); c.restore(); bubbles(c, t, 0.7)     # Yunus (AS)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[6] + 0.15, B[7] + 0.2, "AND PROPHET", "YUNUS (AS)?", s1=120, s2=190)
    lab(c, "AL-ANBIYA 21:87", t, B[6] + 0.2, B[7] + 0.2)


def s8_chosen(c, t, u):
    """The light on a high place at dawn, brighter than ever."""
    g = ease(clamp((t - B[7]) / 2.4)); v = ease(u)
    sky(c, (38, 52, 108), (196, 132, 134), (255, 216, 152), 1240); stars(c, t, 0.7 * (1 - 0.6 * g), 620)
    c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.4); radial(c, 540, 1240, 800, (255, 214, 146), 0.7, sy=0.6); hills(c, 1250, (150, 108, 124), 130, 0.4); hills(c, 1340, (118, 82, 100), 90, 2.4); c.restore()
    sun_rays(c, 540, 120, 0.9 * g, t, n=7)
    c.save(); cam(c, 1.02 + 0.13 * v, 0, -10 * v, 1.0)
    hilltop(c, 540, 1980, 1700, 440, (76, 52, 62)); hilltop(c, 540, 2010, 1500, 420, (58, 40, 50))
    y = 1450 - 14 * g
    rays(c, 540, y, 1.0 * g, t, WARM); spark_rings(c, 540, y, t, g, r1=560)
    light(c, 540, y, 58 + 16 * g, t, 1.05 + 0.3 * g)                            # Yunus (AS)
    motes(c, t, a=0.8); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    ta = wt(8, "and") - 0.1
    bigtext(c, t, B[7] + 0.15, ta, "HIS LORD", "CHOSE HIM", s1=130, s2=210)
    bigtext(c, t, ta + 0.05, B[8] + 0.2, "ONE OF", "THE RIGHTEOUS", s1=120, s2=180, c2=WARM)
    lab(c, "AL-QALAM 68:50", t, B[7] + 0.2, B[8] + 0.2)


def s9_mercy(c, t, u):
    """One coast cut open: the fish below the waves, the town on the cliff above, one light falling on both."""
    t2 = wt(9, "They") - 0.15; tm = wt(9, "And") - 0.1
    a1 = ease(clamp((t - B[8]) / 0.8)); a2 = ease(clamp((t - t2) / 0.9)); g = ease(clamp((t - tm) / 1.4))
    sky(c, mix((26, 34, 78), (96, 128, 176), g), mix((96, 76, 112), (232, 178, 146), g), mix((190, 130, 118), (255, 224, 168), g), 1260); stars(c, t, 0.6 * (1 - g), 600)
    radial(c, 420, 760, 800, (255, 226, 170), 0.55 * g)
    c.save(); cam(c, 1.02 + 0.07 * ease(u), 0, 0, 1.0)
    c.save(); c.translate(830, 1080); town(c, -44, t, 0.6, rgb=mix((92, 68, 84), (206, 156, 120), g), x0=-210, x1=330, seed=81, lit=0.15 + 0.85 * a2)
    town(c, 6, t, 0.78, rgb=mix((80, 58, 72), (184, 132, 100), g), x0=-230, x1=330, seed=82, lit=0.15 + 0.85 * a2); c.restore()
    radial(c, 850, 1020, 400, (255, 200, 120), 0.45 * a2)
    lin(c, (-120, 1270, W + 120, H + 120), [(0, mix((36, 88, 118), (70, 146, 168), g)), (0.5, mix((12, 44, 74), (22, 78, 112), g)), (1, (3, 12, 28))])
    cl = skia.Path(); cl.moveTo(560, 1086); cl.lineTo(1250, 1080); cl.lineTo(1250, 2060); cl.lineTo(900, 2060); cl.cubicTo(830, 1850, 800, 1660, 760, 1500); cl.cubicTo(730, 1380, 650, 1260, 560, 1086); cl.close()
    pt = skia.Paint(AntiAlias=True); pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 1080), skia.Point(0, 2000)], [skia.Color(*mix((104, 74, 76), (168, 122, 96), g)), skia.Color(22, 20, 34)])); c.drawPath(cl, pt)
    c.save(); c.clipPath(cl, skia.ClipOp.kIntersect, True)
    for k in range(12):
        c.drawLine(540, 1150 + k * 76, 1250, 1130 + k * 80, P((40, 28, 38), 0.35, stroke=7))
    c.restore()
    fx, fy = 425 + 26 * math.sin(t * 0.5), 1600 + 12 * math.sin(t * 1.1)
    fish(c, fx, fy, 0.5, t, 0.0, inner=0.5 + 0.5 * a1)
    p = skia.Path(); p.moveTo(-120, 1272)
    for j in range(0, 781, 20):
        p.lineTo(-120 + j, 1272 + 9 * math.sin(j / 60 + t * 1.8))
    c.drawPath(p, P((226, 242, 244), 0.75, stroke=7))
    sun_rays(c, 420, 480, 1.3 * g, t, n=9, ln=1500)
    if g > 0:
        spark_rings(c, fx - 14, fy, t, 0.8 * g, r1=260, n=3); spark_rings(c, 850, 1010, t + 1, 0.8 * g, r1=300, n=3)
    light(c, fx - 14, fy + 4, 30, t, 1.05 + 0.25 * g)                           # Yunus (AS)
    motes(c, t, a=0.7 * g); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[8] + 0.15, t2, "HE CALLED", "ON ALLAH", s1=130, s2=210)
    bigtext(c, t, t2 + 0.05, tm, "THEY", "BELIEVED", s1=130, s2=210)
    bigtext(c, t, tm + 0.05, B[9] + 0.2, "MERCY REACHED", "THEM BOTH", s1=120, s2=200, c2=WARM)
    lab(c, "AL-ANBIYA 21:87", t, B[8] + 0.2, t2); lab(c, YUN + "10:98", t, t2, tm); lab(c, "AL-QALAM 68:49  ·  10:98", t, tm, B[9] + 0.2)


def s10_next(c, t, u):
    """A green valley: birds wheeling around a new light far off, ants on the ground close by."""
    v = ease(u); ta = wt(10, "and") - 0.1; g = ease(clamp((t - ta) / 0.9))
    sky(c, (54, 104, 150), (186, 190, 170), (255, 224, 160), 1160); sun(c, 260, 900, 54, 0.9)
    c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.5); hills(c, 1140, (130, 146, 128), 130, 1.2); hills(c, 1220, (104, 126, 92), 90, 3.0); c.restore()
    c.save(); cam(c, 1.02 + 0.14 * v, 0, -26 * v, 1.0)
    lin(c, (-120, 1290, W + 120, H + 120), [(0, (128, 134, 78)), (0.35, (166, 128, 78)), (1, (84, 56, 38))])
    rays(c, 700, 1235, 0.35, t, WARM); light(c, 700, 1235, 44, t, 1.15)          # Sulaiman (AS), far off
    r = np.random.default_rng(5)
    for _ in range(34):
        x, y = r.uniform(-60, W + 40), r.uniform(1480, H + 20); s = r.uniform(8, 26) * (y - 1300) / 420; c.drawOval(skia.Rect.MakeXYWH(x, y, s * 2, s), P((96, 68, 48), 0.7))
    for x, k in ((60, 0), (980, 1), (1040, 2), (20, 3)):
        for j in range(6):
            sw = 14 * math.sin(t * 1.3 + j + k); p = skia.Path(); p.moveTo(x + j * 9, 1560 + k * 24); p.quadTo(x + j * 9 + sw * .4, 1500 + k * 24, x + (j - 3) * 22 + sw, 1440 + k * 24 + abs(j - 3) * 12); c.drawPath(p, P((92, 122, 62), 1, stroke=6))
    hm = skia.Path(); hm.moveTo(120, 1760); hm.quadTo(230, 1600, 300, 1596); hm.quadTo(400, 1606, 500, 1760); hm.close(); c.drawPath(hm, P((134, 94, 60)))
    c.drawOval(skia.Rect.MakeLTRB(278, 1600, 332, 1624), P((36, 22, 20)))
    for k in range(6):                                                          # the ants, walking home
        q = (k / 6 + (t - B[9]) * 0.045) % 1; x = lerp(1260, 420, q); y = 1740 + 16 * math.sin(q * 9) + 40 * (1 - q); ant(c, x, y, 0.98 + 0.15 * g, t, k * 1.4, face=-1, a=min(1, q * 9, (1 - q) * 9))
    motes(c, t, a=0.4); c.restore()
    for k in range(8):                                                          # birds circling
        an = (t - B[9]) * 0.5 + k * 0.785; x = 640 + 380 * math.cos(an); y = 960 + 100 * math.sin(an); flyer(c, x, y, 0.42 + 0.1 * math.sin(an), t, k, ((246, 236, 214), (206, 150, 98), (120, 140, 160))[k % 3], -1 if math.sin(an) > 0 else 1, 1.0, rate=9)
    lin(c, (0, 180, W, 760), [(0, (16, 30, 40, 0)), (0.45, (16, 30, 40, 150)), (1, (16, 30, 40, 0))])
    tf = wt(10, "Follow")
    bigtext(c, t, B[9] + 0.15, ta, "HE KNEW", "THE SPEECH OF BIRDS", s1=120, s2=128)
    bigtext(c, t, ta + 0.05, tf - 0.4, "AND SMILED AT", "AN ANT'S WORDS", s1=120, s2=160)
    if end_card(c, t, tf, "PROPHET SULAIMAN", "A NEW STORY  ·  NEXT") <= 0:
        lab(c, "AN-NAML 27:16-19", t, B[9] + 0.2, tf - 0.5)


SCENES = [s1_hook, s2_road, s3_doors, s4_lifted, s5_life, s6_only, s7_deep, s8_chosen, s9_mercy, s10_next]
exec(compile("def scene_img" + _SRC.split("\ndef scene_img", 1)[1], "nuh_render", "exec"))
