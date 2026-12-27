"""Yunus Part 1, illustrated: Swallowed by the Whale (As-Saffat 37:139-144, Al-Anbiya 21:87).
No people drawn. Yunus (AS) is a glowing light only; the people on the ship are only their lots, a lantern and the cargo.
  python3 paint_yunus-part1.py --probe 2,7,...      python3 paint_yunus-part1.py --out out/paint.mp4
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
__file__ = str(ROOT / "paint_yunus-part1.py")
_SRC = (ROOT.parent / "nuh-part2/paint_nuh-part2.py").read_text()
exec(compile(_SRC.split("# ------------------------------------------------------------- scenes")[0], "nuh_helpers", "exec"))
if K.TF_SANS is not None and "Montserrat" in K.TF_SANS.getFamilyName():          # the variable font opens at Thin, set it to SemiBold
    _V = skia.FontArguments.VariationPosition
    _co = _V.Coordinates([_V.Coordinate(0x77676874, 600.0)])
    TF_SANS = K.TF_SANS = K.TF_SANS.makeClone(skia.FontArguments().setVariationDesignPosition(_V(_co)))

B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 5, 7, 8, 9, 10)] + [DUR]
DIM = [(0, (4, 8, 18, 0)), (0.45, (4, 8, 18, 150)), (1, (4, 8, 18, 0))]
SAT = "AS-SAFFAT "


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    """Two lines that never touch: the second sits a clear gap under the first."""
    a = clamp((t - t0) / 0.4) * clamp((t1 - t) / 0.4)
    if a > 0:
        lin(c, (0, 260, W, 690), [(0, (6, 8, 16, 0)), (0.4, (6, 8, 16, int(120 * a))), (1, (6, 8, 16, 0))])
        y1 = 296 + s1 * 0.72
        text(c, l1, 540, y1, s1, TF_COND, c1, a, 0.06); text(c, l2, 540, y1 + 26 + s2 * 0.72, s2, TF_COND, c2, a, 0.06)


def lerp(a, b, k):
    return a + (b - a) * k


# ------------------------------------------------------------- pieces
def deep(c, t, top=(16, 62, 92), bot=(2, 8, 20), shafts=1.0):
    """Under the sea: a gradient, slanting shafts of light, bubbles."""
    lin(c, (-200, -200, W + 200, H + 200), [(0, top), (0.5, tuple((a + b) // 2 for a, b in zip(top, bot))), (1, bot)])
    for k in range(7):
        x = 60 + k * 170 + 40 * math.sin(t * 0.4 + k)
        p = skia.Path(); p.moveTo(x, -60); p.lineTo(x + 90, -60); p.lineTo(x - 120 + 40 * math.sin(t * 0.3 + k), 1250); p.lineTo(x - 330, 1250); p.close()
        pt = skia.Paint(AntiAlias=True); pt.setBlendMode(skia.BlendMode.kScreen); pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
        al = int(46 * shafts * (0.6 + 0.4 * math.sin(t * 0.8 + k * 1.9)))
        pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, 0), skia.Point(0, 1250)], [skia.Color(170, 226, 240, max(al, 0)), skia.Color(170, 226, 240, 0)]))
        c.drawPath(p, pt)


def bubbles(c, t, a=0.6, n=46, rgb=(190, 226, 240)):
    for k in range(n):
        x = (k * 97.3 + 30 * math.sin(t * 0.9 + k)) % W
        y = H - ((k * 211.7 + t * (50 + 14 * (k % 5))) % (H + 100))
        r = 3 + (k % 5) * 2.2
        c.drawCircle(x, y, r, P(rgb, a * 0.55, stroke=2)); c.drawCircle(x - r * 0.3, y - r * 0.3, r * 0.25, P((255, 255, 255), a * 0.7))


def fish_paths(op):
    """Outline of the great fish, nose to the right, about 1000 wide around (0, 0). op (0..1) opens the mouth."""
    o = 105 * op
    b = skia.Path()
    b.moveTo(500, -20 - o * 0.55)                                               # upper lip
    b.cubicTo(440, -150 - o * 0.5, 240, -215, 20, -205)
    b.cubicTo(-190, -195, -340, -110, -450, -36)
    b.lineTo(-450, 24)
    b.cubicTo(-330, 90, -170, 190, 60, 205)
    b.cubicTo(250, 212, 410, 130 + o * 0.6, 484, 0 + o * 1.35)                         # lower lip
    b.quadTo(390, 12 + o * 0.8, 285, 62)                                       # corner of the mouth
    b.quadTo(400, 4 - o * 0.3, 500, -20 - o * 0.55); b.close()
    return b


def fish(c, x, y, s, t, op=0.0, a=1.0, top=(34, 70, 96), bot=(118, 150, 164), flip=False, inner=0.0, tilt=0.0):
    """The great fish. inner (0..1): how much the light shows through its side."""
    c.save(); c.translate(x, y); c.rotate(tilt); c.scale(-s if flip else s, s)
    sw = math.sin(t * 1.6)
    tail = skia.Path(); tx, ty = -640, 26 * sw                                  # tail
    tail.moveTo(-430, -44); tail.quadTo(-540, -30 + ty * 0.6, tx + 40, ty - 10)
    tail.cubicTo(tx - 20, ty - 70, tx - 70, ty - 160, tx - 130, ty - 190); tail.quadTo(tx - 96, ty - 70, tx - 60, ty)
    tail.quadTo(tx - 96, ty + 74, tx - 120, ty + 170); tail.cubicTo(tx - 60, ty + 150, tx - 10, ty + 70, tx + 40, ty + 26)
    tail.quadTo(-540, 40 + ty * 0.6, -430, 40); tail.close()
    c.drawPath(tail, P(tuple(int(v * 0.85) for v in top), a))
    dor = skia.Path(); dor.moveTo(-60, -196); dor.quadTo(-130, -290, -210, -300); dor.quadTo(-180, -230, -210, -158); dor.close()
    c.drawPath(dor, P(tuple(int(v * 0.8) for v in top), a))
    body = fish_paths(op)
    if op > 0.02:                                                               # the dark of the mouth
        m = skia.Path(); o = 105 * op
        m.moveTo(488, -24 - o * 0.5); m.quadTo(400, -6 - o * 0.3, 275, 60); m.quadTo(390, 20 + o * 0.8, 476, 2 + o * 1.35); m.close()
        c.drawPath(m, P((6, 8, 16), a))
    pt = skia.Paint(AntiAlias=True)
    pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, -210), skia.Point(0, 210)],
                 [skia.Color(*top, int(255 * a)), skia.Color(*tuple((p + q) // 2 for p, q in zip(top, bot)), int(255 * a)), skia.Color(*bot, int(255 * a))], [0, 0.55, 1]))
    c.drawPath(body, pt)
    c.save(); c.clipPath(body, skia.ClipOp.kIntersect, True)
    for k in range(9):                                                          # pleats under the jaw
        g = skia.Path(); g.moveTo(430 - k * 6, 84 + k * 15 + 60 * op); g.quadTo(180, 110 + k * 15, -120 + k * 14, 96 + k * 12)
        c.drawPath(g, P((46, 74, 92), 0.45 * a, stroke=4))
    radial(c, 40, -230, 420, (150, 214, 232), 0.3 * a, sy=0.35)                 # light from above
    if inner > 0:
        radial(c, -30, 10, 330, (255, 206, 120), 0.85 * inner, sy=0.6)
    c.restore()
    fin = skia.Path(); fin.moveTo(150, 120); fin.cubicTo(120, 210, 40, 270 + 24 * sw, -50, 300 + 34 * sw); fin.cubicTo(-30, 230, 10, 170, 40, 112); fin.close()
    c.drawPath(fin, P(tuple(int(v * 0.95) for v in top), a))
    c.drawCircle(262, 6 - 10 * op, 10, P((10, 14, 22), a)); c.drawCircle(265, 3 - 10 * op, 2.6, P((200, 216, 226), 0.8 * a))
    c.restore()


def sail_ship(c, x, base, s, t, a=1.0, rock=2.0, load=1.0, sail=1.0, lit=0.6):
    """A wooden cargo ship heavy with sacks and jars, no figures. base = waterline."""
    c.save(); c.translate(x, base); c.rotate(rock * math.sin(t * 1.2)); c.scale(s, s)
    c.drawLine(0, -70, 0, -640, P((74, 50, 34), a, stroke=18))                  # mast
    if sail > 0:
        bl = 26 * math.sin(t * 1.4)
        q = skia.Path(); q.moveTo(-210, -600); q.lineTo(210, -600); q.quadTo(270 + bl, -420, 200, -270); q.quadTo(0, -230 + bl * 0.4, -200, -270); q.quadTo(-150 + bl, -430, -210, -600); q.close()
        pt = skia.Paint(AntiAlias=True)
        pt.setShader(skia.GradientShader.MakeLinear([skia.Point(-210, 0), skia.Point(240, 0)], [skia.Color(236, 218, 184, int(255 * a)), skia.Color(176, 146, 108, int(255 * a))]))
        c.drawPath(q, pt)
        for k in (-105, 0, 105):
            c.drawLine(k, -598, k * 0.98 + bl * 0.4, -262, P((150, 118, 84), 0.45 * a, stroke=4))
    c.drawLine(-230, -604, 230, -604, P((74, 50, 34), a, stroke=14))
    for x0 in (-330, 330):
        c.drawLine(0, -636, x0, -120, P((60, 42, 30), 0.7 * a, stroke=4))
    if load > 0:                                                                # the cargo, piled high
        r = np.random.default_rng(4)
        for row, (n, yy) in enumerate(((8, -112), (7, -166), (5, -218), (3, -266))):
            for k in range(n):
                xx = (k - (n - 1) / 2) * 68 + r.uniform(-8, 8)
                rgb = [(178, 140, 94), (160, 120, 80), (196, 160, 110), (146, 104, 74)][int(r.integers(0, 4))]
                c.drawRoundRect(skia.Rect.MakeXYWH(xx - 38, yy - 30, 76, 62), 24, 24, P(rgb, a))
                c.drawRoundRect(skia.Rect.MakeXYWH(xx - 38, yy - 30, 76, 62), 24, 24, P((84, 58, 38), 0.6 * a, stroke=4))
                c.drawLine(xx - 12, yy - 30, xx + 12, yy - 30, P((90, 60, 40), a, stroke=8))
    h = skia.Path(); h.moveTo(-430, -150); h.quadTo(-360, -84, -250, -80); h.lineTo(250, -80); h.quadTo(370, -84, 450, -170)
    h.cubicTo(420, -20, 350, 60, 250, 70); h.lineTo(-240, 70); h.cubicTo(-350, 60, -410, -30, -430, -150); h.close()
    pt = skia.Paint(AntiAlias=True)
    pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, -150), skia.Point(0, 70)], [skia.Color(134, 90, 56, int(255 * a)), skia.Color(58, 36, 26, int(255 * a))]))
    c.drawPath(h, pt)
    c.save(); c.clipPath(h, skia.ClipOp.kIntersect, True)
    for k in range(5):
        g = skia.Path(); g.moveTo(-440, -120 + k * 36); g.quadTo(0, -20 + k * 34, 460, -130 + k * 36); c.drawPath(g, P((44, 28, 20), 0.55 * a, stroke=4))
    c.restore()
    g = skia.Path(); g.moveTo(-430, -150); g.quadTo(-360, -84, -250, -80); g.lineTo(250, -80); g.quadTo(370, -84, 450, -170)
    c.drawPath(g, P((190, 138, 88), a, stroke=12))
    if lit > 0:
        c.drawLine(410, -150, 410, -232, P((60, 42, 30), a, stroke=6)); radial(c, 410, -240, 150, (255, 196, 110), 0.7 * lit * a); c.drawCircle(410, -240, 13, P((255, 232, 170), a))
    c.restore()


def swell(c, y0, t, rgb, amp=22, a=1.0, ph=0.0, foam=0.35):
    p = skia.Path(); p.moveTo(-80, H + 80); cr = skia.Path()
    for j in range(0, 1261, 20):
        x = -80 + j; y = y0 + amp * math.sin(x / 150 + t * 1.1 + ph) + amp * 0.4 * math.sin(x / 61 - t * 1.6 + ph)
        p.lineTo(x, y); (cr.moveTo if j == 0 else cr.lineTo)(x, y)
    p.lineTo(1200, H + 80); p.close()
    c.drawPath(p, P(rgb, a)); c.drawPath(cr, P((214, 232, 240), foam * a, stroke=6, blur=2))


def town(c, base, t, s=1.0, a=1.0, rgb=(120, 86, 70), x0=-40, x1=W + 40, seed=5, lit=0.7):
    """Plain flat-roofed houses with lit windows; nobody in sight."""
    r = np.random.default_rng(seed); x = x0
    while x < x1:
        w = r.uniform(90, 160) * s; h = r.uniform(90, 230) * s; k = r.uniform(0.8, 1.12)
        c.drawRect(skia.Rect.MakeLTRB(x, base - h, x + w, base + 30), P(tuple(min(255, int(v * k)) for v in rgb), a))
        c.drawRect(skia.Rect.MakeLTRB(x - 5, base - h - 10 * s, x + w + 5, base - h + 4 * s), P(tuple(int(v * k * 0.8) for v in rgb), a))
        for _ in range(int(r.integers(1, 3))):
            wx, wy = x + r.uniform(14, w - 34), base - h + r.uniform(24, max(26, h - 50)); fl = 0.8 + 0.2 * math.sin(t * 4 + wx)
            c.drawRect(skia.Rect.MakeXYWH(wx, wy, 17 * s, 26 * s), P((255, 206, 130), lit * fl * a)); radial(c, wx + 8, wy + 12, 42 * s, (255, 180, 90), 0.3 * lit * fl * a)
        x += w + r.uniform(-6, 14) * s


def lot(c, x, y, s, rot, a=1.0, glow=0.0):
    """One lot: a plain wooden arrow shaft without a head, with a painted band."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if glow > 0:
        radial(c, 0, 0, 260, (255, 210, 120), 0.8 * glow)
    c.drawLine(4, -130, 4, 142, P((0, 0, 0), 0.35 * a, stroke=26, blur=8))
    c.drawLine(0, -140, 0, 140, P((150, 104, 62), a, stroke=22)); c.drawLine(-4, -136, -4, 136, P((214, 168, 112), 0.8 * a, stroke=6))
    for k in (-84, -64):
        c.drawLine(-10, k, 10, k, P(GOLD if glow > 0 else (96, 56, 40), a, stroke=9, cap=skia.Paint.kButt_Cap))
    c.restore()


def spark_rings(c, x, y, t, a, rgb=(255, 224, 160), n=4, r1=620, sp=0.28):
    for k in range(n):
        ph = (t * sp + k / n) % 1
        c.drawCircle(x, y, 60 + r1 * ph, P(rgb, a * 0.55 * (1 - ph) * min(1, ph * 6), stroke=5 - 3 * ph))


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    v = ease(u)
    c.save(); cam(c, 1.03 + 0.12 * v, 0, 0, 0.5); deep(c, t); c.restore()
    c.save(); cam(c, 1.03 + 0.14 * v, 0, 0, 1.0)
    fx = 430 + 130 * u; fy = 1190 + 16 * math.sin(t * 1.1)
    fish(c, fx, fy, 0.86, t, 0.0, inner=0.7 + 0.25 * math.sin(t * 2.2), tilt=2 * math.sin(t * 0.7))
    light(c, fx - 26, fy + 6, 38, t, 1.0, True)                                 # Yunus (AS), alive inside
    c.restore()
    bubbles(c, t, 0.7)
    a = clamp((3.1 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 560), [(0, (4, 10, 22, int(225 * a))), (1, (4, 10, 22, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUNUS  ·  PART 1", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.1, B[1] + 0.2, "INSIDE THE FISH", "STILL ALIVE", s1=110, s2=170)
    lab(c, SAT + "37:142  ·  21:87", t, 3.2, B[1] + 0.2)


def s2_messenger(c, t, u):
    v = ease(u)
    sky(c, (54, 72, 128), (214, 150, 130), (255, 214, 160), 1180)
    c.save(); cam(c, 1.03 + 0.05 * v, 20 * u, 0, 0.4); sun(c, 760, 1060 - 60 * v, 62, 0.9); hills(c, 1160, (132, 104, 112), 90, 1.0); c.restore()
    c.save(); cam(c, 1.03 + 0.1 * v, 30 * u, 0, 0.8); town(c, 1290, t, 0.8, rgb=(168, 124, 98)); hills(c, 1330, (126, 96, 74), 30, 2.0); c.restore()
    c.save(); cam(c, 1.04 + 0.14 * v, 0, -20 * u, 1.0)
    hilltop(c, 540, 1960, 1500, 520, (92, 70, 58))
    rays(c, 540, 1390, 0.9, t); light(c, 540, 1385, 56, t, 1.1)                 # Yunus (AS)
    for x, h, k in ((110, 420, 0), (990, 360, 2)):
        palm(c, x, 1800, h, (58, 44, 40), t, k)
    motes(c, t, a=0.5); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[1] + 0.3, B[2] + 0.2, "PROPHET YUNUS (AS)", "ONE OF THE MESSENGERS", s1=104, s2=104)
    lab(c, SAT + "37:139", t, B[1] + 0.3, B[2] + 0.2)


def s3_anger(c, t, u):
    v = ease(u)
    sky(c, (34, 26, 58), (150, 62, 60), (236, 122, 74), 1140)
    for k in range(5):
        radial(c, (k * 260 + t * 26) % 1400 - 160, 300 + (k % 3) * 150, 330, (60, 30, 50), 0.5, sy=0.35, blend=skia.BlendMode.kSrcOver)
    c.save(); cam(c, 1.12 - 0.08 * v, -30 * u, 0, 0.7); town(c, 1230, t, 0.62, rgb=(84, 54, 60), x0=-40, x1=560, seed=9, lit=0.9); hills(c, 1250, (74, 50, 54), 24, 2.4); c.restore()
    ground(c, 1240, (110, 70, 58), (34, 22, 26))
    rd = skia.Path(); rd.moveTo(300, 1240); rd.cubicTo(420, 1370, 260, 1500, 620, 1640); rd.cubicTo(800, 1720, 860, 1820, 900, 1960)
    rd.lineTo(1320, 1960); rd.cubicTo(1200, 1760, 1020, 1660, 800, 1580); rd.cubicTo(500, 1480, 560, 1360, 336, 1240); rd.close()
    c.drawPath(rd, P((170, 116, 84), 0.75))
    k = lerp(0.1, 0.92, ease(u))                                                # Yunus (AS), leaving the town behind
    x = (1 - k) ** 2 * 330 + 2 * k * (1 - k) * 420 + k * k * 800; y = 1270 + 380 * k
    for j in range(14):
        ph = (j / 14 + t * 0.5) % 1; c.drawCircle(x - 170 * ph * (0.4 + k), y + 20 - 120 * ph, 20 * (1 - ph) + 4, P((230, 170, 130), 0.25 * (1 - ph), blur=8))
    light(c, x, y - 40 * (0.5 + k), 22 + 40 * k, t, 1.05)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[2] + 0.15, B[3] + 0.2, "HE WENT OFF", "IN ANGER", s1=120, s2=180, c2=(255, 170, 110))
    lab(c, "AL-ANBIYA 21:87", t, B[2] + 0.15, B[3] + 0.2)


def s4_ship(c, t, u):
    v = ease(u)
    sky(c, (24, 30, 66), (116, 84, 110), (240, 160, 110), 1240)
    stars(c, t, 0.5, 500); radial(c, 780, 1220, 520, (255, 180, 110), 0.5, sy=0.5)
    c.save(); cam(c, 1.02 + 0.1 * v, 0, 10 * u, 1.0)
    swell(c, 1240, t, (62, 74, 104), 8, ph=1.0, foam=0.2)
    sail_ship(c, 610, 1480 + 5 * math.sin(t * 1.5), 1.0, t, rock=1.2)
    swell(c, 1500, t, (40, 54, 84), 14, ph=0.4)
    q = skia.Path(); q.moveTo(-80, 1500); q.lineTo(230, 1500); q.lineTo(330, 2000); q.lineTo(-80, 2000); q.close()      # the quay
    c.drawPath(q, P((104, 78, 66)))
    for k in range(6):
        c.drawLine(-80, 1500 + k * 60, 236 + k * 13, 1500 + k * 60, P((58, 42, 38), 0.8, stroke=5))
    c.drawLine(180, 1500, 300, 1398, P((120, 82, 54), 1, stroke=20))            # the plank
    g = ease(clamp(u * 1.5)); x = lerp(60, 262, g); y = 1440 - 60 * ease(clamp((g - 0.55) / 0.45))
    light(c, x, y - 40, 40, t, 1.05)                                            # Yunus (AS)
    c.restore()
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[3] + 0.2, B[4] + 0.2, "THE SHIP WAS", "ALREADY FULL", s1=110, s2=160)
    lab(c, SAT + "37:140", t, B[3] + 0.2, B[4] + 0.2)


def s5_lots(c, t, u):
    """On deck at night: the lots, a swinging lantern, the sea behind."""
    lin(c, (0, 0, W, 1200), [(0, (8, 12, 30)), (1, (28, 40, 70))]); stars(c, t, 0.7, 800)
    c.save(); cam(c, 1.02 + 0.03 * ease(u), 0, 0, 0.6); swell(c, 1080, t, (24, 38, 66), 26, ph=0.6); swell(c, 1150, t, (18, 28, 52), 30, ph=2.2); c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 20 * u, 1.0)
    c.rotate(1.3 * math.sin(t * 1.2), 540, 1500)
    lin(c, (-120, 1250, W + 120, H + 160), [(0, (112, 74, 48)), (1, (38, 24, 20))])
    for k in range(-6, 8):
        c.drawLine(540 + k * 100, 1250, 540 + k * 230, H + 160, P((40, 26, 20), 0.8, stroke=5))
    c.drawRect(skia.Rect.MakeLTRB(-120, 1212, W + 120, 1262), P((88, 56, 38))); c.drawLine(-120, 1212, W + 120, 1212, P((180, 128, 84), 0.8, stroke=6))
    for k in range(9):
        c.drawLine(20 + k * 135, 1212, 20 + k * 135, 1130, P((80, 52, 36), 1, stroke=16))
    c.drawRect(skia.Rect.MakeLTRB(-120, 1112, W + 120, 1138), P((108, 70, 46)))
    sx = 540 + 60 * math.sin(t * 1.2)
    c.drawLine(540, 640, sx, 905, P((60, 44, 34), 0.0, stroke=5))
    radial(c, 540, 1540, 760, (255, 180, 96), 0.42 + 0.05 * math.sin(t * 9), sy=0.6)
    fallen = ease(clamp((t - L[6] + 0.1) / 0.7)); pick = ease(clamp((t - wt(6, "among") + 0.5) / 0.7))
    n = 7
    for k in range(n):                                                          # the lots drop onto the deck, one after another
        g = clamp((t - B[4] - 0.25 - k * 0.2) / 0.4); g = g * g
        if g <= 0 or k == 3:
            continue
        x = 540 + (k - 3) * 104; y = lerp(1330, 1580 + 26 * ((k * 5) % 3), g)
        lot(c, x, y, 0.92, (k - 3) * 7 + (1 - g) * 160, a=clamp(g * 4) * (1 - 0.45 * pick))
    g = clamp((t - B[4] - 0.85) / 0.4); g = g * g
    if g > 0:
        lot(c, 540, lerp(1330, 1595, g) - 70 * pick, 0.92 + 0.28 * pick, (1 - g) * 160, a=clamp(g * 4), glow=pick)
    lx = 950; light(c, lx - 40 * pick, 1320 - 8 * math.sin(t), 46, t, 1.05)     # Yunus (AS)
    lantern(c, 170, 1300, 1.1, t, 1.0); radial(c, 170, 1290, 260, (255, 190, 100), 0.4)
    c.restore()
    lin(c, (0, 180, W, 760), DIM)
    t6 = L[6] - 0.1
    bigtext(c, t, B[4] + 0.2, t6, "ON BOARD", "THEY CAST LOTS", s1=110, s2=150)
    bigtext(c, t, wt(6, "among") - 0.3, B[5] + 0.2, "HE WAS AMONG", "THOSE WHO LOST", s1=110, s2=150, c2=(255, 214, 140))
    lab(c, SAT + "37:141", t, B[4] + 0.2, B[5] + 0.2)


def s6_swallow(c, t, u):
    """Under the surface: the light sinks, the great fish comes, its mouth closes."""
    v = clamp((t - B[5]) / 2.3)                                                 # 0..1 until the fish has him
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 0, 0, 0.5); deep(c, t, (20, 62, 90), (2, 8, 20), 1.0 - 0.7 * ease(u)); c.restore()
    c.save(); cam(c, 1.02 + 0.06 * ease(u), 0, 0, 1.0)
    e = ease(v); lx, ly = 770, lerp(860, 1240, e)
    away = ease(clamp((u - 0.45) / 0.55))
    fx = lerp(-460, 420, e) + 120 * away; fy = lerp(1420, 1234, e) + 200 * away
    op = ease(clamp(v / 0.5)) * (1 - ease(clamp((t - B[5] - 2.2) / 0.45)))
    inside = ease(clamp((t - B[5] - 2.2) / 0.4))
    if inside < 1:
        fish(c, fx, fy, 0.86, t, op, tilt=lerp(-14, 0, e))
        light(c, lx, ly, 44, t, 1.1 * (1 - inside))                             # Yunus (AS)
    else:
        fish(c, fx, fy, 0.86, t, 0.0, inner=0.65 * (1 - 0.5 * away) * ease(clamp((t - B[5] - 2.6) / 0.7)), tilt=9 * away)
        q = ease(clamp((t - B[5] - 2.6) / 0.7)); light(c, lerp(lx - 60, fx - 20, q), lerp(ly, fy + 8, q), lerp(42, 34, q), t, 0.95 - 0.35 * away, False)
    c.restore()
    bubbles(c, t, 0.8)
    c.drawRect(skia.Rect.MakeWH(W, H), P((2, 5, 12), 0.35 * away))
    lin(c, (0, 180, W, 760), DIM)
    ta = wt(7, "and")
    bigtext(c, t, B[5] + 0.3, ta, "THEN THE FISH", "SWALLOWED HIM", s1=110, s2=160)
    bigtext(c, t, ta + 0.1, B[6] + 0.2, "THE QUR'AN SAYS", "HE WAS TO BLAME", s1=100, s2=150, c2=(255, 214, 140))
    lab(c, SAT + "37:142", t, B[5] + 0.3, B[6] + 0.2)


def ribs(c, t, a):
    """A quiet dark vault: soft curved ribs around the light."""
    for k in range(7):
        d = 1 + k * 0.32; z = d + 0.03 * math.sin(t * 1.1 + k)
        r = skia.Rect.MakeLTRB(540 - 250 * z, 1280 - 300 * z, 540 + 250 * z, 1280 + 250 * z)
        c.drawOval(r, P((74, 58, 74), a * (0.75 - 0.09 * k), stroke=20 + 8 * k, blur=9))
        c.drawOval(r, P((186, 132, 104), a * 0.34 * (1 - k / 7), stroke=5, blur=2))


def s7_dark(c, t, u):
    lin(c, (0, 0, W, H), [(0, (3, 5, 14)), (1, (8, 6, 16))])
    c.save(); cam(c, 1.0 + 0.16 * ease(u), 0, 0, 1.0)
    ribs(c, t, 1.0)
    light(c, 540, 1290 + 8 * math.sin(t * 1.3), 44, t, 0.95)                    # Yunus (AS)
    motes(c, t, (150, 170, 210), a=0.35); c.restore()
    g = ease(clamp((t - wt(8, "Only") + 0.2) / 1.2))                            # darkness closing in, layer by layer
    for k in range(3):
        gk = clamp(g * 3 - k)
        p = skia.Paint(AntiAlias=True); r0 = 900 - 190 * k
        p.setShader(skia.GradientShader.MakeRadial(skia.Point(540, 1290), r0, [skia.Color(0, 0, 6, 0), skia.Color(0, 0, 6, int(150 * gk))], [0.3, 1.0]))
        c.drawRect(skia.Rect.MakeWH(W, H), p)
    to = wt(8, "Only") - 0.1
    bigtext(c, t, B[6] + 0.2, to, "NO SKY", "NO SHORE", s1=140, s2=170, c2=(190, 206, 236))
    bigtext(c, t, to + 0.1, B[7] + 0.2, "DARKNESS", "UPON DARKNESS", s1=140, s2=160, c2=(190, 206, 236))
    lab(c, "AL-ANBIYA 21:87", t, B[6] + 0.2, B[7] + 0.2)


def s8_until(c, t, u):
    """Far below: the fish small in a wide sea, days and nights passing above."""
    d = 0.5 + 0.5 * math.cos((t - B[7]) * 2.1)
    top = tuple(int(lerp(a, b, d)) for a, b in zip((10, 22, 50), (30, 92, 122)))
    c.save(); cam(c, 1.16 - 0.12 * ease(u), 0, 0, 0.6); deep(c, t, top, (2, 6, 16), 0.3 + 0.8 * d); c.restore()
    c.save(); cam(c, 1.2 - 0.16 * ease(u), 0, 0, 1.0)
    for k, (x, h, w2) in enumerate(((150, 260, 700), (930, 340, 800), (520, 150, 1100))):
        hilltop(c, x, 1940, w2, h, (8 + k * 2, 16 + k * 3, 30 + k * 3))
    x = lerp(400, 640, u); y = 1300 + 14 * math.sin(t)
    fish(c, x, y, 0.5, t, 0.0, top=(26, 54, 78), bot=(84, 112, 128), inner=0.8)
    light(c, x - 14, y + 4, 21, t, 1.0, False); c.restore()                     # Yunus (AS)
    bubbles(c, t, 0.4, 26)
    lin(c, (0, 180, W, 760), DIM)
    ti = wt(9, "if") - 0.15
    bigtext(c, t, B[7] + 0.3, ti, "UNTIL THE DAY", "OF RESURRECTION", s1=110, s2=140)
    bigtext(c, t, ti + 0.1, B[8] + 0.2, "IF NOT FOR", "ONE THING", s1=120, s2=190, c2=(255, 226, 160))
    lab(c, SAT + "37:143-144", t, B[7] + 0.3, B[8] + 0.2)


def s9_call(c, t, u):
    lin(c, (0, 0, W, H), [(0, (4, 8, 24)), (0.6, (8, 8, 20)), (1, (10, 7, 16))])
    g = ease(clamp((t - B[8]) / 2.0))
    c.save(); cam(c, 1.1 + 0.1 * ease(u), 0, 0, 1.0)
    ribs(c, t, 0.8)
    rays(c, 540, 1260, 1.6 * g, t, (255, 226, 160)); spark_rings(c, 540, 1280, t, g)
    light(c, 540, 1285, 46 + 16 * g, t, 1.0 + 0.3 * g)                          # Yunus (AS), calling out
    motes(c, t, (255, 226, 170), a=0.6 * g); c.restore()
    tw_, tf = wt(10, "What"), wt(10, "Follow")
    bigtext(c, t, B[8] + 0.3, tw_ - 0.1, "IN THE DARKNESS", "HE CALLED OUT", s1=110, s2=160)
    bigtext(c, t, tw_, tf - 0.35, "WHAT DID", "HE SAY?", s1=130, s2=190, c2=(255, 226, 160))
    if end_card(c, t, tf, "PART 2", "A PRAYER IN THE DARKNESS") <= 0:
        lab(c, "AL-ANBIYA 21:87", t, B[8] + 0.3, tf - 0.5)


SCENES = [s1_hook, s2_messenger, s3_anger, s4_ship, s5_lots, s6_swallow, s7_dark, s8_until, s9_call]
exec(compile("def scene_img" + _SRC.split("\ndef scene_img", 1)[1], "nuh_render", "exec"))
