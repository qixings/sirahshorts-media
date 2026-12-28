"""Yunus Part 2, illustrated: A Prayer in the Darkness (Al-Anbiya 21:87-88, As-Saffat 37:143-147).
No people drawn. Yunus (AS) is a glowing light only; the people he is sent to are only the lit windows of a town.
  python3 paint_yunus-part2.py --probe 2,7,...      python3 paint_yunus-part2.py --out out/paint.mp4
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_ME = str(ROOT / "paint_yunus-part2.py")
_P1 = (ROOT.parent / "yunus-part1/paint_yunus-part1.py").read_text()
exec(compile(_P1.split("\ndef s1_hook")[0].replace("paint_yunus-part1.py", "paint_yunus-part2.py"), "yunus1_helpers", "exec"))
ROOT = pathlib.Path(_ME).parent
exec(compile("def ribs" + _P1.split("\ndef ribs", 1)[1].split("\ndef s7_dark", 1)[0], "ribs", "exec"))

B = [0.0] + [L[i] - 0.15 for i in (2, 3, 5, 6, 7, 8, 9, 10)] + [DUR]
ANB = "AL-ANBIYA "
WARM = (255, 226, 160)


# ------------------------------------------------------------- pieces
def shore(c, t, top, mid, bot, sand=(206, 174, 134), sand2=(112, 84, 66), sea_rgb=(64, 118, 142), hz=1080, edge=1290):
    """A wide bare beach: sky, sea, foam sliding in and out, sand and a few stones. Nothing grows here."""
    sky(c, top, mid, bot, hz)
    lin(c, (-120, hz, W + 120, edge + 120), [(0, tuple(int(v * 1.12) for v in sea_rgb)), (1, tuple(int(v * 0.72) for v in sea_rgb))])
    for k in range(16):
        y = hz + 8 + k * 13; x = (k * 197 + t * (16 + k * 2)) % (W + 300) - 150
        c.drawLine(x, y, x + 60 + k * 9, y, P((240, 246, 240), 0.32, stroke=2 + k * 0.18))
    sl = 26 * math.sin(t * 0.8)
    for off, rgb, a in ((-16, (238, 246, 244), 0.85), (0, tuple(int(v * 0.78) for v in sand), 1.0), (44, sand, 1.0)):
        p = skia.Path(); p.moveTo(-120, H + 120)
        for j in range(0, 1321, 30):
            x = -120 + j; y = edge + off + (sl if off <= 0 else 26) + 16 * math.sin(x / 170 + 0.6) + 7 * math.sin(x / 63 + t * 0.7)
            p.lineTo(x, y)
        p.lineTo(W + 120, H + 120); p.close(); c.drawPath(p, P(rgb, a))
    lin(c, (-120, edge + 130, W + 120, H + 120), [(0, (*sand2, 0)), (1, (*sand2, 235))])
    r = np.random.default_rng(12)
    for _ in range(26):
        x, y = r.uniform(-40, W + 40), r.uniform(edge + 120, H); s = r.uniform(5, 20) * (y - edge) / 420
        c.drawOval(skia.Rect.MakeXYWH(x, y, s * 2.2, s), P(tuple(int(v * 0.72) for v in sand), 0.8))


def leaf(c, x, y, s, rot, a=1.0, rgb=(86, 146, 72)):
    """A broad gourd leaf with pale veins."""
    if s <= 0.02:
        return
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    p = skia.Path(); p.moveTo(0, 0)
    p.cubicTo(-40, -34, -104, -20, -100, 34); p.cubicTo(-134, 66, -96, 116, -56, 112); p.cubicTo(-40, 150, -10, 158, 0, 176)
    p.cubicTo(10, 158, 40, 150, 56, 112); p.cubicTo(96, 116, 134, 66, 100, 34); p.cubicTo(104, -20, 40, -34, 0, 0); p.close()
    c.drawPath(p, P((10, 26, 16), 0.28 * a, blur=10))
    pt = skia.Paint(AntiAlias=True)
    pt.setShader(skia.GradientShader.MakeLinear([skia.Point(0, -20), skia.Point(0, 170)],
                 [skia.Color(*tuple(min(255, int(v * 1.25)) for v in rgb), int(255 * a)), skia.Color(*tuple(int(v * 0.68) for v in rgb), int(255 * a))]))
    c.drawPath(p, pt)
    for ex, ey in ((0, 158), (-78, 44), (78, 44), (-50, 100), (50, 100)):
        c.drawLine(0, 6, ex, ey, P((196, 222, 150), 0.6 * a, stroke=4))
    c.restore()


def gourd(c, x, y, s, a=1.0):
    if s <= 0.02:
        return
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawLine(0, -24, 0, 6, P((92, 122, 58), a, stroke=7))
    for cy, rx, ry in ((26, 24, 28), (74, 42, 44)):
        c.drawOval(skia.Rect.MakeLTRB(-rx, cy - ry, rx, cy + ry), P((206, 186, 98), a))
    c.drawOval(skia.Rect.MakeLTRB(-26, 44, -8, 92), P((246, 234, 166), 0.6 * a, blur=4))
    c.restore()


VINE = [(850, 1590), (905, 1330), (800, 1090), (540, 1075), (330, 1085), (215, 1190), (235, 1330)]


def _vine_path():
    p = skia.Path(); q = VINE
    p.moveTo(*q[0]); p.cubicTo(*q[1], *q[2], *q[3]); p.cubicTo(*q[4], *q[5], *q[6])
    return p


def gourd_plant(c, t, g, a=1.0):
    """The gourd plant: a vine that climbs from the sand on the right, arches over the light and leafs out. g 0..1."""
    if g <= 0:
        return
    m = skia.PathMeasure(_vine_path(), False); n = m.getLength()
    seg = skia.Path(); m.getSegment(0, n * g, seg, True)
    c.drawPath(seg, P((52, 82, 40), a, stroke=26)); c.drawPath(seg, P((112, 156, 74), a, stroke=12))
    ks = [(0.10, 1, .62), (0.18, -1, .72), (0.27, 1, .86), (0.35, -1, .92), (0.43, 1, 1.02), (0.50, -1, 1.06), (0.57, 1, 1.1), (0.64, -1, 1.06),
          (0.71, 1, 1.0), (0.78, -1, .94), (0.85, 1, .82), (0.92, -1, .7), (0.99, 1, .56)]
    for k, (u, sd, s) in enumerate(ks):
        gk = ease(clamp((g - u) / 0.16)) if g < 1 else 1.0
        gk = max(gk, ease(clamp((g - u * 0.86) / 0.14)))
        pos, tan = m.getPosTan(n * u)
        ang = math.degrees(math.atan2(tan.y(), tan.x()))
        rot = (18 if sd > 0 else -18) + 5 * math.sin(t * 1.2 + k) + (ang + 180 if abs(ang) > 90 else ang) * 0.12
        rgb = ((92, 154, 74), (76, 136, 68), (106, 166, 84))[k % 3]
        leaf(c, pos.x() + sd * 16, pos.y() - 42, s * gk * 0.98, rot, a, rgb)
    for u, s in ((0.33, .8), (0.60, .95), (0.82, .75)):
        pos, _ = m.getPosTan(n * u); gourd(c, pos.x(), pos.y() + 96, s * ease(clamp((g - u - 0.1) / 0.12)) if g < 0.99 else s, a)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    v = ease(u)
    c.save(); cam(c, 1.03 + 0.1 * v, 0, 0, 0.5); deep(c, t, (12, 48, 78), (2, 6, 18), 0.7); c.restore()
    c.save(); cam(c, 1.03 + 0.14 * v, 0, 0, 1.0)
    fx = 560 + 40 * u; fy = 1240 + 14 * math.sin(t * 1.1); lx, ly = fx - 26, fy + 6
    g = ease(clamp(t / 1.4))
    fish(c, fx, fy, 0.86, t, 0.0, inner=0.75 + 0.25 * math.sin(t * 2.4), tilt=2 * math.sin(t * 0.7))
    for k in range(5):                                                          # the call rises towards the surface
        ph = (t * 0.32 + k / 5) % 1
        c.drawCircle(lx, ly - 760 * ph, 34 + 210 * ph, P(WARM, 0.6 * g * (1 - ph) * min(1, ph * 6), stroke=6 - 3 * ph))
    rays(c, lx, ly, 0.9 * g, t, WARM)
    light(c, lx, ly, 42, t, 1.1, True)                                          # Yunus (AS), calling out inside the fish
    c.restore(); bubbles(c, t, 0.7)
    a = clamp((3.1 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 560), [(0, (4, 10, 22, int(225 * a))), (1, (4, 10, 22, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET YUNUS  ·  PART 2", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    bigtext(c, t, 3.1, B[1] + 0.2, "ONE PRAYER", "ANSWERED", s1=120, s2=180)
    lab(c, ANB + "21:87-88", t, 3.2, B[1] + 0.2)


def s2_dark(c, t, u):
    lin(c, (0, 0, W, H), [(0, (3, 5, 14)), (1, (8, 6, 16))])
    c.save(); cam(c, 1.0 + 0.16 * ease(u), 0, 0, 1.0)
    ribs(c, t, 1.0)
    light(c, 540, 1290 + 8 * math.sin(t * 1.3), 46, t, 1.0)                     # Yunus (AS)
    motes(c, t, (150, 170, 210), a=0.4); c.restore()
    bigtext(c, t, B[1] + 0.2, B[2] + 0.2, "WITHIN THE DARKNESS", "HE CALLED OUT", s1=104, s2=160, c2=(190, 206, 236))
    lab(c, ANB + "21:87", t, B[1] + 0.2, B[2] + 0.2)


def s3_prayer(c, t, u):
    """The words themselves: the light brightens, then bows low and soft."""
    t4 = L[4] - 0.1; g = ease(clamp((t - B[2]) / 1.6)); low = ease(clamp((t - t4) / 1.0))
    lin(c, (0, 0, W, H), [(0, (6, 10, 28)), (0.6, (12, 10, 24)), (1, (12, 8, 18))])
    c.save(); cam(c, 1.06 + 0.12 * ease(u), 0, 0, 1.0)
    ribs(c, t, 0.75)
    y = 1270 + 95 * low
    rays(c, 540, y, 1.7 * g * (1 - 0.55 * low), t, WARM); spark_rings(c, 540, y, t, g * (1 - 0.7 * low))
    light(c, 540, y, 60 - 14 * low, t, 1.3 - 0.3 * low)                         # Yunus (AS)
    motes(c, t, (255, 226, 170), a=0.7 * g); c.restore()
    tg = wt(3, "Glory") - 0.1
    bigtext(c, t, B[2] + 0.15, tg, "THERE IS NO GOD", "BUT YOU", s1=120, s2=190)
    bigtext(c, t, tg + 0.05, t4, "GLORY BE", "TO YOU", s1=130, s2=190)
    bigtext(c, t, t4 + 0.05, B[3] + 0.2, "I WAS AMONG", "THE WRONGDOERS", s1=120, s2=150, c2=(255, 214, 140))
    lab(c, ANB + "21:87", t, B[2] + 0.15, B[3] + 0.2)


def s4_order(c, t, u):
    """Far down in a wide dark sea the fish is small; two rings of light leave it, one after the other."""
    c.save(); cam(c, 1.14 - 0.1 * ease(u), 0, 0, 0.6); deep(c, t, (14, 50, 82), (2, 6, 16), 0.8); c.restore()
    c.save(); cam(c, 1.16 - 0.12 * ease(u), 0, 0, 1.0)
    for k, (x, h, w2) in enumerate(((150, 260, 700), (930, 340, 800), (520, 150, 1100))):
        hilltop(c, x, 1960, w2, h, (8 + k * 2, 16 + k * 3, 30 + k * 3))
    x = lerp(430, 620, u); y = 1330 + 14 * math.sin(t); tt = wt(5, "Then")
    fish(c, x, y, 0.55, t, 0.0, top=(26, 54, 78), bot=(84, 112, 128), inner=0.9)
    for t0, rgb in ((B[3] + 0.3, WARM), (tt, (255, 200, 130))):
        for d in (0.0, 0.35, 0.7):
            q = (t - t0 - d) / 2.4
            if 0 < q < 1:
                c.drawCircle(x - 14, y - 420 * ease(q), 30 + 330 * ease(q), P(rgb, 0.75 * (1 - q) * min(1, q * 8), stroke=6))
    light(c, x - 14, y + 4, 25, t, 1.15, True); c.restore()                     # Yunus (AS)
    bubbles(c, t, 0.45, 30)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[3] + 0.2, tt - 0.05, "FIRST", "HE PRAISED ALLAH", s1=130, s2=140)
    bigtext(c, t, tt, B[4] + 0.2, "THEN HE ADMITTED", "HIS OWN WRONG", s1=110, s2=150, c2=(255, 214, 140))
    lab(c, ANB + "21:87", t, B[3] + 0.2, B[4] + 0.2)


def s5_answer(c, t, u):
    """The answer: the sea fills with light and the great fish climbs."""
    ta = wt(6, "We"); g = ease(clamp((t - ta + 0.3) / 1.8))
    top = tuple(int(lerp(a, b, g)) for a, b in zip((16, 58, 90), (120, 196, 206))); bot = tuple(int(lerp(a, b, g)) for a, b in zip((2, 8, 20), (10, 54, 84)))
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 0, 0.6); deep(c, t, top, bot, 0.6 + 1.6 * g)
    radial(c, 620, -40, 1150, (255, 240, 200), 0.75 * g); c.restore()
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 0, 1.0)
    fx = lerp(420, 590, ease(u)); fy = lerp(1470, 1180, ease(clamp(u * 1.1)))
    fish(c, fx, fy, 0.82, t, 0.0, inner=0.8, tilt=lerp(0, -20, g))
    light(c, fx - 24, fy + 8, 40, t, 1.1 + 0.25 * g)                            # Yunus (AS)
    motes(c, t, (255, 244, 210), a=0.7 * g); c.restore()
    bubbles(c, t, 0.9, 60)
    lin(c, (0, 180, W, 760), DIM)
    ts = wt(6, "saved") - 0.25
    bigtext(c, t, ta - 0.1, ts, "WE", "ANSWERED HIM", s1=130, s2=170)
    bigtext(c, t, ts + 0.05, B[5] + 0.2, "AND SAVED HIM", "FROM THE DISTRESS", s1=120, s2=134)
    lab(c, ANB + "21:88", t, B[4] + 0.2, B[5] + 0.2)


def s6_shore(c, t, u):
    """An open, bare shore at first light. The light rests on the sand, faint."""
    v = ease(u)
    c.save(); cam(c, 1.16 - 0.12 * v, 20 * (1 - u), 0, 1.0)
    shore(c, t, (70, 92, 138), (186, 158, 164), (250, 210, 172), (190, 162, 132), (92, 72, 64), (74, 112, 140))
    radial(c, 800, 1080, 520, (255, 220, 170), 0.55, sy=0.45)
    k = ease(clamp((t - B[5]) / 4.5)); fx = lerp(560, 1010, k)                   # the great fish going back out to sea
    fa = 1 - clamp((k - 0.55) / 0.4)
    if fa > 0:
        c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, 0, W + 200, 1172))
        b = skia.Path(); b.moveTo(fx - 190, 1180); b.cubicTo(fx - 120, 1100, fx + 60, 1086, fx + 180, 1180); b.close()
        c.drawPath(b, P((40, 70, 92), fa)); b2 = skia.Path(); b2.moveTo(fx - 20, 1112); b2.quadTo(fx - 50, 1070, fx - 84, 1064); b2.quadTo(fx - 72, 1096, fx - 76, 1122); b2.close()
        c.drawPath(b2, P((34, 60, 82), fa)); c.restore()
        c.drawLine(fx - 220, 1174, fx + 210, 1174, P((236, 246, 246), 0.7 * fa, stroke=7, blur=2))
    ill = ease(clamp((t - wt(7, "ill") + 0.9) / 0.9))
    ly = 1540
    c.drawOval(skia.Rect.MakeXYWH(400, ly + 26, 280, 46), P((60, 44, 40), 0.4, blur=14))
    radial(c, 540, ly + 60, 420, (255, 214, 150), 0.42 - 0.2 * ill, sy=0.28)
    light(c, 540, ly + 5 * math.sin(t * 0.9), 58 - 8 * ill, t, 1.0 - 0.32 * ill, ill < 0.5)   # Yunus (AS), weak and ill
    c.restore()
    lin(c, (0, 180, W, 760), [(0, (20, 22, 40, 0)), (0.45, (20, 22, 40, 130)), (1, (20, 22, 40, 0))])
    to, ti = wt(7, "He") - 0.1, wt(7, "ill") - 0.75
    bigtext(c, t, to, ti, "CAST ONTO", "AN OPEN SHORE", s1=120, s2=160)
    bigtext(c, t, ti + 0.05, B[6] + 0.2, "AND HE", "WAS ILL", s1=130, s2=180, c2=(255, 214, 140))
    lab(c, SAT + "37:145", t, B[5] + 0.3, B[6] + 0.2)


def s7_gourd(c, t, u):
    """On the bare sand a gourd plant climbs and spreads its leaves over the light."""
    g = ease(clamp((t - wt(8, "made") + 0.5) / max(1.2, B[7] - wt(8, "made") - 0.2)))
    c.save(); cam(c, 1.04 + 0.1 * ease(u), 0, -10 * u, 1.0)
    shore(c, t, (92, 138, 178), (206, 200, 186), (252, 226, 184), (212, 180, 138), (120, 90, 68), (78, 134, 152))
    radial(c, 180, 700, 620, (255, 236, 190), 0.4)
    c.drawOval(skia.Rect.MakeXYWH(240, 1580, 640, 90), P((60, 48, 44), 0.42 * g, blur=24))
    radial(c, 540, 1600, 420, (255, 220, 160), 0.35, sy=0.28)
    light(c, 540, 1500 + 5 * math.sin(t), 56, t, 0.75 + 0.3 * g)                 # Yunus (AS), under its shade
    gourd_plant(c, t, max(0.03, g)); c.restore()
    lin(c, (0, 180, W, 760), [(0, (20, 26, 40, 0)), (0.45, (20, 26, 40, 130)), (1, (20, 26, 40, 0))])
    bigtext(c, t, B[6] + 0.25, B[7] + 0.2, "ALLAH MADE", "A GOURD PLANT GROW", s1=120, s2=118, c2=(206, 232, 150))
    lab(c, SAT + "37:146", t, B[6] + 0.25, B[7] + 0.2)


def s8_promise(c, t, u):
    """Golden hour on the same shore: the plant in full leaf, the light strong again."""
    g = ease(clamp((t - wt(9, "Thus") + 0.3) / 1.2)); v = ease(u)
    c.save(); cam(c, 1.2 - 0.14 * v, 0, 0, 1.0)
    shore(c, t, (64, 74, 128), (226, 150, 116), (255, 214, 150), (208, 160, 116), (96, 64, 56), (112, 110, 132))
    sun(c, 300, 1010, 62, 1.0)
    for k in range(18):
        y = 1090 + k * 11; w_ = 90 + k * 5; c.drawLine(300 - w_ / 2 + 14 * math.sin(t * 3 + k), y, 300 + w_ / 2 + 14 * math.sin(t * 3 + k), y, P((255, 228, 170), 0.45, stroke=5))
    c.drawOval(skia.Rect.MakeXYWH(240, 1580, 640, 90), P((60, 40, 44), 0.42, blur=24))
    rays(c, 540, 1490, 1.2 * g, t, WARM); spark_rings(c, 540, 1490, t, 0.8 * g, r1=520)
    light(c, 540, 1490, 60 + 10 * g, t, 1.05 + 0.25 * g)                        # Yunus (AS)
    gourd_plant(c, t, 1.0); motes(c, t, a=0.6); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    ta = wt(9, "Thus") - 0.15
    bigtext(c, t, ta, B[8] + 0.2, "THUS DO WE SAVE", "THE BELIEVERS", s1=116, s2=170)
    lab(c, ANB + "21:88", t, B[7] + 0.25, B[8] + 0.2)


def s9_town(c, t, u):
    """The road to a great town: row upon row of lit windows, nobody in sight."""
    v = ease(u)
    sky(c, (22, 28, 66), (112, 78, 108), (244, 170, 116), 1120); stars(c, t, 0.7, 600)
    c.save(); cam(c, 1.02 + 0.12 * v, 0, 10 * u, 0.6)
    radial(c, 540, 1130, 700, (255, 190, 120), 0.45, sy=0.5)
    g = clamp((t - B[8]) / 2.6)
    for k, (base, s, rgb) in enumerate(((1130, 0.42, (112, 80, 92)), (1185, 0.55, (100, 70, 78)), (1250, 0.7, (88, 60, 66)), (1330, 0.9, (74, 50, 56)))):
        c.save(); c.translate(540, base); c.scale(s, s)
        town(c, 0, t, 1.0, rgb=rgb, x0=-640 / s, x1=640 / s, seed=21 + k, lit=0.95 * ease(clamp(g * 2.2 - k * 0.3))); c.restore()
    c.restore()
    c.save(); cam(c, 1.02 + 0.12 * v, 0, 0, 1.0)
    ground(c, 1350, (92, 62, 56), (26, 18, 24))
    rd = skia.Path(); rd.moveTo(500, 1350); rd.cubicTo(470, 1480, 700, 1560, 560, 1700); rd.cubicTo(460, 1790, 300, 1860, 240, 2000)
    rd.lineTo(860, 2000); rd.cubicTo(860, 1860, 900, 1760, 860, 1660); rd.cubicTo(800, 1540, 590, 1480, 580, 1350); rd.close()
    c.drawPath(rd, P((168, 118, 88), 0.75))
    k = ease(clamp(u * 1.15)); light(c, lerp(580, 640, k), lerp(1760, 1590, k), lerp(62, 48, k), t, 1.1)   # Yunus (AS), on the road
    motes(c, t, a=0.4); c.restore()
    lin(c, (0, 180, W, 760), DIM)
    tw_, tf = wt(10, "Would"), wt(10, "Follow")
    bigtext(c, t, B[8] + 0.25, tw_ - 0.1, "A HUNDRED THOUSAND", "OR MORE", s1=110, s2=180)
    bigtext(c, t, tw_, tf - 0.35, "WOULD THEY", "BELIEVE?", s1=130, s2=190, c2=WARM)
    if end_card(c, t, tf, "PART 3", "A HUNDRED THOUSAND PEOPLE") <= 0:
        lab(c, SAT + "37:147", t, B[8] + 0.25, tf - 0.5)


SCENES = [s1_hook, s2_dark, s3_prayer, s4_order, s5_answer, s6_shore, s7_gourd, s8_promise, s9_town]
exec(compile("def scene_img" + _SRC.split("\ndef scene_img", 1)[1], "nuh_render", "exec"))
