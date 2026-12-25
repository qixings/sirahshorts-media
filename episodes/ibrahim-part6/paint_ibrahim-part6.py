"""Ibrahim Part 6, illustrated: The Dream of Sacrifice (As-Saffat 37:99-111, teaser Al-Baqarah 2:127). No people drawn.
Ibrahim (AS) and his son are glowing lights only; nothing graphic and no ransom animal is shown. Helpers and render code are shared with Part 4.
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_P4 = (ROOT.parent / "ibrahim-part4/paint_ibrahim-part4.py").read_text()
_CUT = "# ------------------------------------------------------------- scenes"
exec(compile(_P4.split(_CUT)[0], "part4_helpers", "exec"))
if K.TF_SANS is not None and "Montserrat" in K.TF_SANS.getFamilyName():          # the variable font opens at Thin, set it to SemiBold
    _V = skia.FontArguments.VariationPosition
    _co = _V.Coordinates([_V.Coordinate(0x77676874, 600.0)])
    TF_SANS = K.TF_SANS = K.TF_SANS.makeClone(skia.FontArguments().setVariationDesignPosition(_V(_co)))

B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 6, 7, 8, 9, 10)] + [DUR]
_big = bigtext


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    _big(c, t, t0, t1, l1, l2, c1, c2, min(s1, 100), min(s2, 168))       # keeps clear of the verse label above


# ------------------------------------------------------------- pieces
def tent(c, x, base, s, t, glow=1.0):
    """A plain tent with lamplight inside; no one shown."""
    p = skia.Path(); p.moveTo(x - 300 * s, base); p.quadTo(x - 120 * s, base - 170 * s, x, base - 330 * s); p.quadTo(x + 120 * s, base - 170 * s, x + 300 * s, base); p.close()
    radial(c, x, base - 100 * s, 460 * s, (255, 186, 110), 0.35 * glow)
    c.drawPath(p, P((104, 76, 74)))
    for dx in (-190, -100, 100, 190):
        c.drawLine(x, base - 326 * s, x + dx * s, base, P((70, 50, 56), 0.8, stroke=5 * s))
    d = skia.Path(); d.moveTo(x - 66 * s, base); d.quadTo(x - 24 * s, base - 120 * s, x, base - 230 * s); d.quadTo(x + 24 * s, base - 120 * s, x + 66 * s, base); d.close()
    c.drawPath(d, P((255, 204, 128), 0.85 + 0.08 * math.sin(t * 5)))


def dream(c, t, x, y, k=1.0):
    """Slow ribbons of pale dream light turning around a soft centre."""
    radial(c, x, y, 520, (170, 190, 255), 0.42 * k)
    for j in range(5):
        c.save(); c.translate(x, y); c.rotate(t * (7 + 2 * j) * (1 if j % 2 else -1) + j * 40); c.scale(1, 0.62 + 0.06 * j)
        r = 130 + 62 * j + 10 * math.sin(t * 1.3 + j)
        c.drawArc(skia.Rect.MakeLTRB(-r, -r, r, r), 20, 210 - 18 * j, False, P((220, 226, 255), (0.55 - 0.07 * j) * k, stroke=9 - j, blur=4, cap=skia.Paint.kRound_Cap))
        c.restore()


def path_line(c, y0, y1, x0, x1, rgb, a=1.0):
    """A sandy track that narrows into the distance."""
    p = skia.Path(); p.moveTo(x0 - 190, y1); p.cubicTo(x0 - 60, y1 - 160, x1 - 120, y0 + 150, x1 - 14, y0)
    p.lineTo(x1 + 14, y0); p.cubicTo(x1 - 20, y0 + 150, x0 + 130, y1 - 160, x0 + 190, y1); p.close()
    c.drawPath(p, P(rgb, a, blur=3))


def stone(c, x, y, w, h, rgb, a=1.0, glow=0.0):
    """One cut stone block with a lit top edge."""
    if glow > 0:
        radial(c, x + w / 2, y + h / 2, w * 0.9, (255, 220, 150), 0.4 * glow * a)
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 9, 9, P(rgb, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h * 0.2), 7, 7, P(mix(rgb, (255, 236, 200), 0.5), a))
    c.drawRect(skia.Rect.MakeXYWH(x + w * 0.16, y + h * 0.52, w * 0.4, 5), P(mix(rgb, (30, 20, 26), 0.4), 0.5 * a))


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    sky(c, (8, 10, 40), (40, 40, 98), (104, 84, 124))
    stars(c, t, 1.1, 1250)
    c.save(); cam(c, 1.04 + 0.08 * ease(u), 0, 12 * u, 0.6)
    dream(c, t, 540, 1050, 1.0)
    dunes(c, HZ + 60, (50, 42, 78), 0.9, 80)
    c.restore()
    c.save(); cam(c, 1.04 + 0.13 * ease(u), 0, 28 * u, 1.0)
    ground(c, 1500, (62, 50, 80), (14, 12, 24))
    tent(c, 850, 1640, 0.95, t)
    light(c, 400, 1560, 62, t, 1.3)
    s = clamp((t - wt(1, "that")) / 1.0)                                     # the son: a smaller light comes into view
    light(c, 640, 1610, 38, t + 1.3, 0.35 + 0.75 * s)
    for j in range(12):
        q = (t * 0.14 + j / 12) % 1.0
        c.drawCircle(400 + 140 * q + 60 * math.sin(6 * q + j), 1500 - 460 * q, 15 * (1 - q) + 5, P((214, 220, 255), 0.6 * math.sin(math.pi * q), blur=6))
    motes(c, t, (214, 218, 255), a=0.45)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET IBRAHIM  ·  PART 6", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    lin(c, (0, 180, W, 820), DIM)
    ts = wt(1, "that")
    bigtext(c, t, 0.4, ts - 0.3, "“I HAVE SEEN", "IN A DREAM”")
    bigtext(c, t, ts - 0.2, B[1] + 0.2, "“THAT I MUST", "SACRIFICE YOU”")
    lab(c, "AS-SAFFAT 37:102", t, 3.1, B[1] + 0.2)


def s2_son(c, t, u):
    tf = wt(2, "forbearing"); tn = wt(2, "now"); k = ease(u)
    sky(c, mix((20, 24, 66), (84, 130, 190), k), mix((96, 78, 116), (226, 190, 170), k), (255, 206, 146))
    stars(c, t, 0.7 * (1 - k), 900)
    c.save(); cam(c, 1.03 + 0.06 * k, 0, 0, 0.5)
    sun(c, 780, HZ + 90 - 190 * k, 84, 0.85)
    dunes(c, HZ + 60, (164, 118, 106), 1.4, 90)
    c.restore()
    c.save(); cam(c, 1.03 + 0.13 * k, 0, 20 * u, 1.0)
    ground(c, 1470, (188, 140, 104), (56, 38, 40))
    palm(c, 130, 1580, 470, (74, 76, 60), t, 0)
    g = clamp((t - tf + 0.3) / 1.0); w = ease(clamp((t - tn) / 3.0))           # the smaller light appears, then grows and walks beside him
    x = 410 + 90 * w
    path_line(c, 1470, 1920, 540, 700, (222, 178, 130), 0.8)
    light(c, x, 1620, 62, t, 1.25)
    light(c, x + 200 - 20 * w, 1670 - 25 * w, 26 + 22 * w, t + 1.3, 1.15 * g)
    motes(c, t, (255, 240, 205), a=0.45)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[1] + 0.2, tf - 0.35, "THE SON", "HE HAD PRAYED FOR")
    bigtext(c, t, tf - 0.25, tn - 0.1, "GOOD TIDINGS OF", "A FORBEARING BOY")
    bigtext(c, t, tn, B[2] + 0.2, "OLD ENOUGH TO", "STRIVE BESIDE HIM")
    lab(c, "AS-SAFFAT 37:100-102", t, B[1] + 0.3, B[2] + 0.2)


def s3_ask(c, t, u):
    k = ease(u)
    sky(c, (64, 52, 98), (186, 112, 104), (255, 186, 116))
    c.save(); cam(c, 1.04 + 0.08 * k, 0, 0, 0.5)
    sun(c, 540, 1180, 130, 0.8)
    dunes(c, HZ + 30, (128, 80, 88), 0.4, 110)
    c.restore()
    c.save(); cam(c, 1.04 + 0.16 * k, 0, 25 * u, 1.0)
    ground(c, 1500, (100, 66, 74), (22, 14, 22))
    hilltop(c, 540, 1960, 1300, 420, (62, 40, 52))
    light(c, 390, 1570, 62, t, 1.2)
    light(c, 690, 1600, 46, t + 1.3, 1.1)
    q = clamp((t - wt(3, "So")) / 1.6)                                         # his words cross softly from one light to the other
    for j in range(9):
        p = clamp(q * 1.5 - j * 0.055)
        if 0 < p < 1:
            c.drawCircle(400 + 280 * p, 1560 - 110 * math.sin(math.pi * p) + 10 * math.sin(j), 9 - 0.6 * j, P((255, 236, 190), 0.9, blur=4))
    motes(c, t, (255, 226, 190), a=0.4)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[2] + 0.2, wt(3, "So") - 0.15, "THEN", "HE ASKED HIM", s1=120)
    bigtext(c, t, wt(3, "So") - 0.05, B[3] + 0.2, "“SO SEE", "WHAT YOU THINK”")
    lab(c, "AS-SAFFAT 37:102", t, B[2] + 0.3, B[3] + 0.2)


def s4_answer(c, t, u):
    k = ease(u); g = clamp((t - wt(4, "do")) / 1.2); h = clamp((t - L[5]) / 1.5)
    sky(c, mix((56, 60, 120), (70, 118, 180), k), mix((196, 128, 116), (236, 196, 164), k), (255, 214, 150))
    c.save(); cam(c, 1.03 + 0.07 * k, 0, 0, 0.5)
    for j, (x, w2, h2) in enumerate(((120, 760, 300), (900, 820, 360), (520, 640, 220))):
        hilltop(c, x, HZ + 260, w2, h2 + 120, mix((150, 108, 112), (118, 82, 94), j / 2))
    c.restore()
    c.save(); cam(c, 1.03 + 0.14 * k, 0, 25 * u, 1.0)
    ground(c, 1480, (150, 106, 92), (34, 22, 28))
    hilltop(c, 600, 1980, 1400, 430, (92, 62, 64))
    light(c, 330, 1600, 58, t, 1.1)
    rays(c, 690, 1600, 0.9 * h, t)
    light(c, 690, 1600, 46 + 12 * g, t + 1.3, 1.1 + 0.35 * g)
    for j in range(3):                                                         # a steady, calm ring: he does not waver
        q = ((t - wt(4, "do")) * 0.3 - j / 3)
        if q > 0:
            q %= 1.0; c.drawOval(skia.Rect.MakeLTRB(690 - 70 - 330 * q, 1690 - 14 - 60 * q, 690 + 70 + 330 * q, 1690 + 14 + 60 * q), P((255, 232, 184), 0.5 * (1 - q), stroke=5, blur=2))
    motes(c, t, (255, 240, 205), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    td, to = wt(4, "do"), wt(5, "of")
    bigtext(c, t, B[3] + 0.2, td - 0.15, "HIS SON SAID", "“O MY FATHER”")
    bigtext(c, t, td - 0.05, L[5] - 0.15, "“DO AS YOU", "ARE COMMANDED”")
    bigtext(c, t, L[5] - 0.05, to - 0.2, "“YOU WILL FIND ME", "IF ALLAH WILLS”")
    bigtext(c, t, to - 0.1, B[4] + 0.2, "“OF THE", "STEADFAST”")
    lab(c, "AS-SAFFAT 37:102", t, B[3] + 0.3, B[4] + 0.2)


def s5_submit(c, t, u):
    k = ease(u); d = ease(clamp((t - wt(6, "put")) / 1.8))
    sky(c, (24, 24, 58), (104, 74, 102), (212, 138, 106))
    stars(c, t, 0.35, 700)
    c.save(); cam(c, 1.03 + 0.06 * k, 0, 0, 0.5)
    dunes(c, HZ + 40, (86, 60, 82), 0.8, 70)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * k, 0, 25 * u, 1.0)
    ground(c, 1450, (84, 58, 74), (16, 12, 20))
    c.drawOval(skia.Rect.MakeLTRB(130, 1560, 950, 1840), P((122, 86, 88), 0.55, blur=30))
    for j in range(7):                                                         # still grass bending low with the wind
        x = 70 + 160 * j
        for m in range(4):
            c.drawLine(x + 12 * m, 1800 + 14 * (j % 3), x + 12 * m + 26 + 14 * math.sin(t * 1.4 + j + m), 1725 + 14 * (j % 3), P((60, 46, 58), 0.9, stroke=5))
    light(c, 420, 1560 + 40 * d, 60, t, 1.15)
    light(c, 640, 1590 + 110 * d, 46 - 4 * d, t + 1.3, 1.15)
    motes(c, t, (240, 220, 230), a=0.35)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    ta = wt(6, "And")
    bigtext(c, t, B[4] + 0.2, ta - 0.1, "THEY BOTH", "SUBMITTED", s1=120)
    bigtext(c, t, ta, B[5] + 0.2, "HE PUT HIM DOWN", "UPON HIS FOREHEAD")
    lab(c, "AS-SAFFAT 37:103", t, B[4] + 0.3, B[5] + 0.2)


def s6_call(c, t, u):
    tc = wt(7, "O"); tv = wt(7, "You"); g = ease(clamp((t - tc + 0.4) / 1.2))
    sky(c, mix((24, 24, 58), (86, 128, 196), 0.8 * g), mix((104, 74, 102), (230, 204, 178), g), mix((212, 138, 106), (255, 224, 158), g))
    for j in range(13):                                                        # daylight pouring in from beyond the frame, no source is shown
        an = math.pi * (0.2 + 0.6 * j / 12) + 0.03 * math.sin(t * 0.5 + j)
        c.drawLine(540, -500, 540 + math.cos(an) * 2600, -500 + math.sin(an) * 2600, P((255, 240, 196), 0.15 * g, stroke=70, blur=24))
    lin(c, (0, 620, W, 1400), [(0, (255, 240, 206, 0)), (0.5, (255, 240, 206, int(90 * g))), (1, (255, 240, 206, 0))])
    for j in range(7):                                                         # clouds drawing apart
        sd = -1 if j % 2 else 1
        x = 540 + sd * (90 + 62 * j + 330 * g); y = 830 + 40 * (j % 3) + 20 * j
        c.drawOval(skia.Rect.MakeLTRB(x - 240, y - 56, x + 240, y + 56), P(mix((120, 96, 124), (255, 240, 220), g), 0.5, blur=26))
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    dunes(c, HZ + 60, mix((86, 60, 82), (190, 146, 118), g), 0.8, 70)
    ground(c, 1480, mix((84, 58, 74), (206, 158, 112), g), (36, 24, 30))
    light(c, 420, 1600, 60, t, 1.15 + 0.3 * g)
    light(c, 640, 1700 - 60 * clamp((t - tv) / 1.5), 42 + 4 * g, t + 1.3, 1.1 + 0.3 * g)
    motes(c, t, (255, 246, 214), a=0.35 + 0.35 * g)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[5] + 0.2, tc - 0.15, "THEN", "ALLAH CALLED", s1=120)
    bigtext(c, t, tc - 0.05, tv - 0.15, "", "“O IBRAHIM”")
    bigtext(c, t, tv - 0.05, B[6] + 0.2, "“YOU HAVE FULFILLED", "THE VISION”")
    lab(c, "AS-SAFFAT 37:104-105", t, B[5] + 0.3, B[6] + 0.2)


def s7_ransom(c, t, u):
    ta = wt(8, "And"); k = ease(clamp((t - ta) / 3.0))
    sky(c, (70, 128, 192), (236, 212, 180), (255, 222, 150))
    c.save(); cam(c, 1.03 + 0.07 * ease(u), 0, 0, 0.6)
    sun(c, 540, 1230 - 90 * ease(u), 110, 0.8)
    dunes(c, HZ + 50, (196, 150, 118), 0.3, 110)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1480, (210, 162, 112), (66, 44, 38))
    hilltop(c, 800, 1640, 700, 330, (170, 122, 90))
    if k > 0:                                                                  # the ransom, shown only as a gift of light coming down on the hill
        y = 760 + 540 * k
        c.drawLine(800, 560, 800, y, P((255, 246, 214), 0.45, stroke=90, blur=34))
        radial(c, 800, y, 330, (255, 236, 180), 0.8)
        star_orn(c, 800, y, 58 + 8 * math.sin(t * 2), t, 0.95)
    light(c, 270, 1610, 60, t, 1.3)
    light(c, 270 + 150 - 20 * ease(u), 1640, 46, t + 1.3, 1.3)
    motes(c, t, (255, 246, 214), a=0.6)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    tw = wt(8, "with")
    bigtext(c, t, B[6] + 0.2, ta - 0.1, "THIS WAS", "THE CLEAR TRIAL")
    bigtext(c, t, ta, tw - 0.1, "ALLAH RANSOMED", "HIS SON")
    bigtext(c, t, tw, B[7] + 0.2, "WITH A", "GREAT SACRIFICE")
    lab(c, "AS-SAFFAT 37:106-107", t, B[6] + 0.3, B[7] + 0.2)


def s8_peace(c, t, u):
    tp = wt(9, "Peace"); k = clamp((t - B[7]) / 4.0)
    sky(c, (14, 18, 54), (62, 56, 108), (170, 118, 120))
    stars(c, t, 1.0, 1200)
    for d, (y, rgb, sp) in enumerate(((1180, (84, 70, 112), 50), (1330, (64, 52, 90), 110), (1500, (44, 36, 66), 190))):
        c.save(); c.translate(90 - sp * ease(u), 0)
        for j in range(5):
            hilltop(c, -120 + j * 400 + d * 130, y + 260, 640, 400 + 50 * math.sin(j * 2.1 + d), rgb)
        n = 11 - 2 * d
        for j in range(n):                                                     # generation after generation: homes lit one by one, near to far
            x = 20 + j * 1120 / n + 24 * math.sin(j * 3.7 + d); q = clamp((k * 1.5 - (2 - d) * 0.32 - 0.03 * j) / 0.2)
            yy = y - 40 + 50 * math.sin(j * 1.9 + d); s = 0.13 + 0.08 * d
            if q > 0:
                radial(c, x, yy - 20, 130 * (0.6 + 0.4 * d), (255, 206, 130), 0.55 * q)
                tent(c, x, yy + 10, s, t + j, 0)
        c.restore()
    ground(c, 1660, (46, 38, 66), (12, 10, 20))
    g = clamp((t - tp) / 1.0)
    rays(c, 540, 1690, 0.9 * g, t)
    light(c, 540, 1700, 62, t, 1.2 + 0.35 * g)
    motes(c, t, (240, 226, 220), a=0.45)
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[7] + 0.2, tp - 0.15, "AMONG", "LATER GENERATIONS")
    bigtext(c, t, tp - 0.05, B[8] + 0.2, "“PEACE UPON", "IBRAHIM”")
    lab(c, "AS-SAFFAT 37:108-109", t, B[7] + 0.3, B[8] + 0.2)


def s9_next(c, t, u):
    sky(c, (78, 122, 178), (232, 198, 166), (255, 216, 148))
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 0, 0.5)
    sun(c, 240, 1090, 76, 0.6)
    for x, w2, h2, rgb in ((80, 900, 420, (160, 120, 110)), (980, 960, 480, (146, 106, 102)), (560, 700, 280, (178, 136, 118))):
        hilltop(c, x, HZ + 200, w2, h2, rgb)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1450, (204, 158, 114), (62, 42, 38))
    w, h = 118, 66
    for r in range(3):                                                         # only the foundations: rows of plain stone going up
        for j in range(5):
            q = clamp((t - B[8] - 0.35 - 0.24 * (r * 5 + j)) / 0.45)
            if q > 0:
                stone(c, 250 + j * (w + 4) + (0 if r % 2 == 0 else -30), 1660 - r * (h + 4) - 130 * (1 - ease(q)), w, h, mix((156, 132, 116), (190, 164, 138), (j * 7 + r * 3) % 5 / 4), q, 1 - q)
    light(c, 140, 1640, 58, t, 1.25)
    light(c, 960, 1660, 46, t + 1.3, 1.2)
    motes(c, t, (255, 244, 210), a=0.5)
    c.restore()
    tf = wt(10, "Follow"); tr = wt(10, "raise")
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[8] + 0.2, tr - 0.1, "NEXT", "IBRAHIM AND ISMAIL")
    bigtext(c, t, tr, tf - 0.4, "RAISE THE FOUNDATIONS", "OF THE HOUSE")
    if end_card(c, t, tf, "PART 7", "THE HOUSE  ·  NEXT") <= 0:
        lab(c, "AL-BAQARAH 2:127", t, B[8] + 0.3, tf - 0.6)


SCENES = [s1_hook, s2_son, s3_ask, s4_answer, s5_submit, s6_call, s7_ransom, s8_peace, s9_next]
exec(compile("def scene_img" + _P4.split("def scene_img", 1)[1], "part4_render", "exec"))
