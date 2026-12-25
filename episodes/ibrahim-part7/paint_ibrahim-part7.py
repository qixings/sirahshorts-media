"""Ibrahim Part 7, illustrated: Building the House (Al-Baqarah 2:125-129, Sahih al-Bukhari 3364, teaser As-Saffat 37:140-142). No people drawn.
Ibrahim (AS) and Ismail (AS) are glowing lights only; the House is a plain stone building. Helpers and render code are shared with Parts 4 and 6.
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

B = [0.0] + [L[i] - 0.15 for i in (2, 3, 5, 6, 7, 9, 10, 11)] + [DUR]
_big = bigtext


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    _big(c, t, t0, t1, l1, l2, c1, c2, min(s1, 100), min(s2, 168))       # keeps clear of the verse label above


# ------------------------------------------------------------- pieces
STONE = (176, 146, 118)


def stone(c, x, y, w, h, rgb, a=1.0, glow=0.0):
    """One cut stone block with a lit top edge."""
    if glow > 0:
        radial(c, x + w / 2, y + h / 2, w * 0.9, (255, 220, 150), 0.4 * glow * a)
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h), 7, 7, P(rgb, a))
    c.drawRoundRect(skia.Rect.MakeXYWH(x, y, w, h * 0.2), 5, 5, P(mix(rgb, (255, 236, 200), 0.5), a))
    c.drawRect(skia.Rect.MakeXYWH(x + w * 0.16, y + h * 0.55, w * 0.4, 4), P(mix(rgb, (30, 20, 26), 0.4), 0.5 * a))


def house(c, cx, base, s, rows, warm=(255, 214, 150), night=0.0, glow=0.0):
    """The House as a plain stone building, front and one side; rows (float) is how many courses are laid, 9 is full height."""
    if rows <= 0:
        return
    n, bw, bh = 5, 104 * s, 62 * s
    fw = n * bw; x0 = cx - fw * 0.62; x1 = x0 + fw; sx, sy = 200 * s, 74 * s      # the side wall goes back to the right
    base_rgb = mix(STONE, (62, 58, 92), 0.62 * night)
    if glow > 0:
        radial(c, cx, base - 280 * s, 720 * s, warm, 0.42 * glow)
    c.drawOval(skia.Rect.MakeLTRB(x0 - 60 * s, base - 26 * s, x1 + sx + 60 * s, base + 40 * s), P((0, 0, 0), 0.35 * clamp(rows), blur=14))
    full = int(rows); part = rows - full
    if full > 0:                                                               # side wall, in shade
        top = base - full * bh
        p = skia.Path(); p.moveTo(x1, base); p.lineTo(x1 + sx, base - sy); p.lineTo(x1 + sx, top - sy); p.lineTo(x1, top); p.close()
        c.drawPath(p, P(mix(base_rgb, (40, 26, 36), 0.45)))
        for r in range(1, full):
            c.drawLine(x1, base - r * bh, x1 + sx, base - r * bh - sy, P((40, 28, 34), 0.45, stroke=3 * s))
        for r in range(full):
            for k in (0.33, 0.7):
                xx = x1 + sx * (k + (0.14 if r % 2 else 0)); yy = base - r * bh - sy * (xx - x1) / sx
                c.drawLine(xx, yy, xx, yy - bh, P((40, 28, 34), 0.4, stroke=3 * s))
        q = skia.Path(); q.moveTo(x0, top); q.lineTo(x1, top); q.lineTo(x1 + sx, top - sy); q.lineTo(x0 + sx, top - sy); q.close()
        c.drawPath(q, P(mix(base_rgb, (255, 236, 200), 0.3)))
        q2 = skia.Path(); m = 34 * s; q2.moveTo(x0 + m * 2.2, top - m * 0.4); q2.lineTo(x1 - m * 0.4, top - m * 0.4); q2.lineTo(x1 + sx - m * 2.2, top - sy + m * 0.4)
        q2.lineTo(x0 + sx + m * 0.4, top - sy + m * 0.4); q2.close()
        if rows < 9:
            c.drawPath(q2, P(mix(base_rgb, (26, 18, 26), 0.75)))             # still open above
    if full > 0:
        c.drawRect(skia.Rect.MakeLTRB(x0 + 3 * s, base - full * bh + 8 * s, x1, base), P(mix(base_rgb, (40, 26, 36), 0.6)))      # mortar behind the blocks
    for r in range(min(9, full + 1)):
        for j in range(n + (r % 2)):
            q = 1.0 if r < full else clamp((part * (n + 1) - j) / 1.0)
            if q <= 0:
                continue
            xa = max(x0, x0 + j * bw - (bw / 2 if r % 2 else 0)); xb = min(x1, x0 + (j + 1) * bw - (bw / 2 if r % 2 else 0))
            if xb - xa < 6:
                continue
            rgb = mix(mix(base_rgb, (110, 84, 74), 0.35 * (((j * 7 + r * 5) % 6) / 5)), (255, 214, 150), 0.12)
            stone(c, xa + 2 * s, base - (r + 1) * bh + 2 * s - 120 * s * (1 - ease(q)), xb - xa - 4 * s, bh - 4 * s, rgb, ease(q), 1 - q)


def valley(c, t, u, top, mid, bot, near, far, stars_a=0.0, sun_at=None):
    """The valley with rocky hills around it."""
    sky(c, top, mid, bot)
    if stars_a > 0:
        stars(c, t, stars_a, 1050)
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 0, 0.5)
    if sun_at:
        sun(c, sun_at[0], sun_at[1], 84, 0.8)
    for j, (x, w2, h2) in enumerate(((60, 860, 420), (1020, 920, 480), (330, 620, 270), (780, 560, 230))):
        hilltop(c, x, HZ + 210, w2, h2, mix(far, near, j / 4))
    c.drawRect(skia.Rect.MakeLTRB(-200, HZ + 206, W + 200, H + 200), P(near))
    c.restore()


def crossing(c, x0, y0, x1, y1, h, k, s=1.0):
    """A stone carried on a warm trail from one light to the other."""
    if not 0 < k < 1:
        return
    for j in range(8):
        q = clamp(k - 0.03 * j)
        c.drawCircle(x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - h * math.sin(math.pi * q) + 20 * s, 12 - j, P((255, 226, 160), 0.6 * (1 - j / 8), blur=5))
    x, y = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k - h * math.sin(math.pi * k)
    a = clamp(min(k, 1 - k) / 0.12)
    stone(c, x - 52 * s, y - 30 * s, 104 * s, 60 * s, STONE, a, 0.8)


def hillock(c, x, base, w, h, rgb, a=1.0):
    p = skia.Path(); p.moveTo(x - w / 2, base); p.cubicTo(x - w * 0.36, base - h * 0.1, x - w * 0.3, base - h, x - w * 0.08, base - h)
    p.lineTo(x + w * 0.1, base - h * 1.02); p.cubicTo(x + w * 0.3, base - h, x + w * 0.36, base - h * 0.1, x + w / 2, base); p.close()
    c.saveLayer()
    c.drawPath(p, P(rgb, a))
    c.save(); c.clipPath(p, doAntiAlias=True)
    lin(c, (x - w / 2, base - h * 1.1, x + w / 2, base), [(0, (255, 230, 180, int(120 * a))), (0.4, (255, 220, 170, 0))])
    for j in range(16):
        xx = x - w * 0.4 + (j * 137) % int(w * 0.8); yy = base - (j * 61) % int(h * 0.85)
        c.drawOval(skia.Rect.MakeXYWH(xx, yy, 34 + 5 * (j % 5), 16 + 2 * (j % 4)), P(mix(rgb, (40, 28, 34), 0.35), 0.5 * a))
    c.restore()
    m = skia.Paint(BlendMode=skia.BlendMode.kDstIn)                            # the foot of the slope melts into the ground
    m.setShader(skia.GradientShader.MakeLinear([skia.Point(0, base - h * 0.45), skia.Point(0, base)], [skia.Color(0, 0, 0, 255), skia.Color(0, 0, 0, 0)]))
    c.drawRect(skia.Rect.MakeLTRB(-400, base - h * 1.3, W + 400, base + 20), m)
    c.restore()


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    valley(c, t, u, (10, 14, 52), (70, 60, 122), (222, 146, 112), (52, 42, 74), (84, 66, 104), 0.9)
    c.save(); cam(c, 1.04 + 0.16 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1470, (112, 80, 88), (22, 16, 28))
    th = wt(1, "House"); g = 0.55 + 0.45 * clamp((t - th + 0.4) / 1.0)
    for j in range(9):                                                         # a shaft of light resting on the empty place
        c.drawLine(560 + (j - 4) * 14, 500, 560 + (j - 4) * 66, 1500, P((255, 232, 180), 0.075 * g, stroke=60, blur=18))
    hillock(c, 560, 1600, 860, 210, (138, 98, 88))
    radial(c, 560, 1400, 420, (255, 214, 150), 0.5 * g)
    k = clamp((t - th) / 1.2)
    if k > 0:                                                                  # the outline of what will stand there
        for q, a in ((1.0, 0.75), (1.0, 0.3)):
            r = skia.Path(); r.moveTo(400, 1392); r.lineTo(400, 1392 - 330 * ease(k)); r.lineTo(680, 1392 - 330 * ease(k)); r.lineTo(680, 1392); r.close()
            r.moveTo(680, 1392 - 330 * ease(k)); r.lineTo(780, 1352 - 330 * ease(k)); r.lineTo(780, 1352)
            r.moveTo(400, 1392 - 330 * ease(k)); r.lineTo(500, 1352 - 330 * ease(k)); r.lineTo(780, 1352 - 330 * ease(k))
            c.drawPath(r, P((255, 226, 160), a * k, stroke=4 if a > 0.5 else 16, blur=1 if a > 0.5 else 12))
    light(c, 250, 1610, 62, t, 1.3)
    light(c, 850, 1640, 48, t + 1.3, 1.15)
    motes(c, t, (255, 226, 190), a=0.5)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET IBRAHIM  ·  PART 7", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    lin(c, (0, 180, W, 820), DIM)
    tb = wt(1, "to", 2)
    bigtext(c, t, 0.4, tb - 0.15, "“ALLAH HAS", "ORDERED ME”")
    bigtext(c, t, tb - 0.05, B[1] + 0.2, "“TO BUILD", "A HOUSE HERE”")
    lab(c, "SAHIH AL-BUKHARI 3364", t, 3.1, B[1] + 0.2)


def s2_hillock(c, t, u):
    k = ease(u)
    valley(c, t, u, (70, 118, 180), (206, 188, 176), (255, 216, 160), (150, 108, 96), (186, 146, 130), 0, (860, 1010))
    c.save(); cam(c, 1.02 + 0.2 * k, 0, 10 + 60 * k, 1.0)
    ground(c, 1470, (214, 168, 122), (74, 50, 44))
    hillock(c, 540, 1640, 960, 270, (178, 130, 98))
    q = clamp((t - wt(2, "higher")) / 1.4)
    if q > 0:                                                                  # a line of light traces how it stands above the land
        c.save(); c.clipRect(skia.Rect.MakeLTRB(60, 1300, 60 + 960 * ease(q), 1700))
        p = skia.Path(); p.moveTo(60, 1640); p.cubicTo(194, 1613, 252, 1370, 463, 1370); p.lineTo(636, 1365); p.cubicTo(828, 1370, 886, 1613, 1020, 1640)
        c.drawPath(p, P((255, 240, 196), 0.9, stroke=6, blur=2)); c.drawPath(p, P((255, 226, 160), 0.4, stroke=22, blur=12)); c.restore()
    for j in range(8):
        x = 30 + 150 * j
        for m in range(3):
            c.drawLine(x + 14 * m, 1830 + 12 * (j % 3), x + 14 * m + 14 + 12 * math.sin(t * 1.6 + j + m), 1770 + 12 * (j % 3), P((112, 92, 56), 0.9, stroke=5))
    light(c, 250, 1570, 58, t, 1.25)
    light(c, 390, 1620, 46, t + 1.3, 1.15)
    motes(c, t, (255, 244, 210), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    th = wt(2, "higher")
    bigtext(c, t, B[1] + 0.2, th - 0.1, "HE POINTED TO", "A HILLOCK", s1=100)
    bigtext(c, t, th, B[2] + 0.2, "HIGHER THAN", "THE LAND AROUND IT")
    lab(c, "SAHIH AL-BUKHARI 3364", t, B[1] + 0.3, B[2] + 0.2)


def s3_help(c, t, u):
    tw = wt(3, "I"); tr = L[4]; k = ease(clamp((t - tw) / 1.6))
    valley(c, t, u, (60, 108, 176), (196, 190, 190), (255, 222, 170), (146, 106, 96), (180, 142, 130), 0, (200, 1060))
    c.save(); cam(c, 1.03 + 0.13 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1450, (208, 162, 116), (66, 44, 40))
    hillock(c, 540, 1760, 1300, 210, (184, 136, 102))
    house(c, 540, 1580, 0.92, 2.0 * clamp((t - tr + 0.1) / (B[3] - tr)), glow=0.5 * clamp((t - tr) / 1.0))
    light(c, 175, 1650, 60, t, 1.25)
    light(c, 1010 - 640 * k * (1 - ease(clamp((t - tr) / 1.0))), 1700, 48, t + 1.3, 1.15 + 0.3 * k)     # he comes to his father's side, then takes his place
    motes(c, t, (255, 244, 210), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[2] + 0.2, tr - 0.2, "ISMAIL ANSWERED", "“I WILL HELP YOU”")
    bigtext(c, t, tr - 0.1, B[3] + 0.2, "THEY RAISED", "THE FOUNDATIONS")
    lab(c, "SAHIH AL-BUKHARI 3364", t, B[2] + 0.3, tr - 0.2)
    lab(c, "AL-BAQARAH 2:127", t, tr - 0.1, B[3] + 0.2)


def s4_stones(c, t, u):
    k = ease(u)
    valley(c, t, u, mix((60, 108, 176), (72, 92, 160), k), (222, 184, 164), (255, 206, 146), (140, 98, 92), (176, 134, 126), 0, (840, 1080 + 60 * k))
    c.save(); cam(c, 1.05 + 0.13 * k, 30 - 60 * k, 25 * u, 1.0)
    ground(c, 1450, (200, 150, 108), (60, 40, 38))
    hillock(c, 540, 1770, 1300, 220, (176, 128, 98))
    house(c, 470, 1600, 0.92, 2.0 + 3.0 * u, glow=0.4)
    for j, (x, y) in enumerate(((860, 1720), (965, 1726), (910, 1662), (756, 1732))):          # stones waiting to be brought
        stone(c, x, y, 96, 56, mix(STONE, (120, 92, 80), j / 4))
    light(c, 130, 1610, 60, t, 1.25)
    light(c, 900, 1600, 48, t + 1.3, 1.2)
    for j in range(5):
        crossing(c, 900, 1610, 220, 1520, 330, (t - B[3] - 0.1 - 0.85 * j) / 1.5, 0.9)
    motes(c, t, (255, 236, 200), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    ta = wt(5, "and")
    bigtext(c, t, B[3] + 0.2, ta - 0.1, "ISMAIL BROUGHT", "THE STONES")
    bigtext(c, t, ta, B[4] + 0.2, "AND IBRAHIM", "WAS BUILDING")
    lab(c, "SAHIH AL-BUKHARI 3364", t, B[3] + 0.3, B[4] + 0.2)


def s5_high(c, t, u):
    ts = wt(6, "stood"); tc = wt(6, "carried"); k = ease(clamp((t - ts + 0.2) / 1.3))
    valley(c, t, u, (54, 50, 112), (196, 116, 112), (255, 180, 108), (92, 62, 82), (134, 90, 102), 0.25, (300, 1160))
    c.save(); cam(c, 1.03 + 0.13 * ease(u), 0, 40 - 20 * u, 1.0)
    ground(c, 1450, (148, 98, 88), (36, 24, 32))
    hillock(c, 540, 1790, 1300, 230, (132, 90, 82))
    house(c, 620, 1630, 1.0, 6.0 + 2.6 * u, warm=(255, 190, 120), glow=0.5)
    x = 190; d = ease(clamp((t - B[4] - 1.2) / 1.4)); xs = 400 - 210 * d         # the stone is brought to him, then he rises onto it
    radial(c, x, 1580, 260, (255, 214, 140), 0.6 * k)
    stone(c, xs - 92, 1600, 184, 86, mix(STONE, (220, 184, 140), 0.5), 1.0, 0.9 * k)
    if k > 0:
        c.drawLine(x, 1590, x, 1280, P((255, 232, 180), 0.3 * k, stroke=90, blur=30))
    light(c, x, 1595 - 90 * k, 60, t, 1.25 + 0.2 * k)
    light(c, 370, 1690, 48, t + 1.3, 1.2)
    for j in range(3):
        crossing(c, 370, 1630, 330, 1290, 0, (t - tc + 0.3 - 0.7 * j) / 1.2, 0.8)
    motes(c, t, (255, 220, 180), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    ti = wt(6, "Ibraaheem")
    bigtext(c, t, B[4] + 0.2, ti - 0.1, "WHEN THE WALLS", "BECAME HIGH")
    bigtext(c, t, ti, tc - 0.4, "IBRAHIM STOOD", "ON A STONE")
    bigtext(c, t, tc - 0.3, B[5] + 0.2, "AND", "CARRIED ON")
    lab(c, "SAHIH AL-BUKHARI 3364", t, B[4] + 0.3, B[5] + 0.2)


def s6_accept(c, t, u):
    to = wt(7, "Our"); g = ease(clamp((t - to) / 1.5))
    valley(c, t, u, (14, 16, 54), (62, 50, 108), (172, 104, 110), (46, 36, 66), (72, 54, 88), 1.0)
    c.save(); cam(c, 1.02 + 0.14 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1450, (84, 62, 86), (16, 12, 24))
    hillock(c, 540, 1790, 1300, 230, (78, 58, 76))
    house(c, 540, 1600, 0.86, 8.0, night=0.75, warm=(255, 214, 160), glow=0.35 + 0.35 * g)
    for side, x, y, s in ((0, 200, 1690, 60), (1, 900, 1710, 48)):
        for j in range(9):
            c.drawLine(x, -300, x + (j - 4) * 42 + 10 * math.sin(t * 0.5 + j), y, P((255, 236, 180), 0.07 * g, stroke=60, blur=18))
        radial(c, x, y, 380, (255, 236, 180), 0.3 * g)
        light(c, x, y, s, t + 1.3 * side, 1.2 + 0.3 * g)
        for j in range(16):                                                    # their words going up together
            q = (t * 0.13 + j / 16) % 1.0
            xx = x + (540 - x) * 0.85 * q + 26 * math.sin(5 * q + j + t * 0.6)
            c.drawCircle(xx, y - 90 - 900 * q, 7 * (1 - q) + 3, P((255, 236, 190), 0.85 * g * math.sin(math.pi * q), blur=3))
    motes(c, t, (240, 226, 220), a=0.45)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[5] + 0.2, to - 0.15, "AND BOTH OF THEM", "WERE SAYING")
    bigtext(c, t, to - 0.05, L[8] - 0.15, "“OUR LORD, ACCEPT", "THIS FROM US”")
    bigtext(c, t, L[8] - 0.05, B[6] + 0.2, "“YOU ARE THE HEARING", "THE KNOWING”")
    lab(c, "AL-BAQARAH 2:127", t, B[5] + 0.3, B[6] + 0.2)


def s7_messenger(c, t, u):
    tm = wt(9, "Send"); g = ease(clamp((t - tm) / 3.0)); k = clamp((t - B[6]) / 3.2)
    sky(c, mix((12, 14, 48), (50, 74, 140), g), mix((48, 40, 92), (206, 142, 134), g), mix((112, 78, 104), (255, 214, 146), g))
    stars(c, t, 1.0 - 0.6 * g, 1050)
    radial(c, 540, HZ - 20, 760, (255, 224, 160), 0.6 * g)                       # a dawn beyond the hills, nothing else is shown
    for j in range(13):
        an = math.pi + math.pi * (j + 0.5) / 13 + 0.02 * math.sin(t * 0.6 + j)
        c.drawLine(540, HZ, 540 + math.cos(an) * 1300, HZ + math.sin(an) * 1300, P((255, 232, 180), 0.10 * g, stroke=50, blur=20))
    for d, (y, rgb, sp) in enumerate(((1330, (78, 60, 96), 40), (1470, (58, 44, 76), 90), (1630, (38, 30, 56), 160))):
        c.save(); c.translate(70 - sp * ease(u), 0)
        for j in range(5):
            hilltop(c, -120 + j * 400 + d * 130, y + 240, 640, 320 + 50 * math.sin(j * 2.1 + d), mix(rgb, (170, 110, 100), 0.35 * g))
        n = 12 - 2 * d
        for j in range(n):                                                     # generation after generation: lamps lit, near to far
            x = 20 + j * 1120 / n + 24 * math.sin(j * 3.7 + d); yy = y - 20 + 50 * math.sin(j * 1.9 + d)
            q = clamp((k * 1.5 - (2 - d) * 0.32 - 0.03 * j) / 0.2)
            if q > 0:
                radial(c, x, yy, 110 * (0.6 + 0.4 * d), (255, 206, 130), 0.6 * q)
                c.drawCircle(x, yy, 6 + 3 * d, P((255, 236, 180), 0.95 * q, blur=2))
        c.restore()
    ground(c, 1730, (34, 26, 46), (10, 8, 18))
    light(c, 420, 1745, 58, t, 1.25)
    light(c, 640, 1765, 46, t + 1.3, 1.2)
    motes(c, t, (255, 236, 206), a=0.5)
    lin(c, (0, 180, W, 820), DIM)
    tf = wt(9, "from")
    bigtext(c, t, B[6] + 0.2, tm - 0.15, "THEY PRAYED FOR", "THOSE YET TO COME")
    bigtext(c, t, tm - 0.05, tf - 0.1, "“SEND AMONG THEM", "A MESSENGER”")
    bigtext(c, t, tf, B[7] + 0.2, "“A MESSENGER", "FROM THEMSELVES”")
    lab(c, "AL-BAQARAH 2:128-129", t, B[6] + 0.3, B[7] + 0.2)


def s8_return(c, t, u):
    ts = wt(10, "and", 2); g = ease(clamp((t - ts) / 1.2))
    valley(c, t, u, (44, 96, 170), (190, 196, 206), (255, 226, 176), (146, 108, 96), (182, 146, 132), 0, (880, 1040))
    c.save(); cam(c, 1.12 - 0.09 * ease(u), 0, 20, 1.0)                          # pulling back: the place grows
    ground(c, 1430, (212, 168, 122), (78, 54, 46))
    if g > 0:                                                                  # security: a calm ring of light around the place
        for j in range(2):
            c.drawOval(skia.Rect.MakeLTRB(540 - 500 * g, 1560 - 150 * g, 540 + 500 * g, 1560 + 170 * g), P((255, 240, 196), (0.7, 0.35)[j] * g, stroke=(6, 26)[j], blur=(2, 14)[j]))
    ps = [(-60, 1500), (-60, 1800), (240, 1980), (840, 1980), (1140, 1800), (1140, 1500)]
    for x, y in ps:                                                            # tracks worn into the sand from every side
        p = skia.Path(); p.moveTo(x, y); p.quadTo((x + 540) / 2, y - 60, 540, 1590)
        c.drawPath(p, P((240, 204, 156), 0.55, stroke=34, blur=6))
    back, front = [], []
    for j, (x, y) in enumerate(ps):                                            # travellers, shown only as small lamps coming back again and again
        for m in range(9):
            q = (t * 0.12 + m / 9 + j * 0.07) % 1.0
            xx = (1 - q) ** 2 * x + 2 * q * (1 - q) * (x + 540) / 2 + q * q * 540; yy = (1 - q) ** 2 * y + 2 * q * (1 - q) * (y - 60) + q * q * 1590
            front.append((xx, yy, math.sin(math.pi * clamp(q * 1.05))))
    for m in range(26):
        an = 2 * math.pi * m / 26 - t * 0.25
        (back if math.sin(an) < 0 else front).append((540 + 390 * math.cos(an), 1570 + 105 * math.sin(an), 1.0))
    def lampdot(q):
        radial(c, q[0], q[1], 46, (255, 200, 110), 0.6 * q[2]); c.drawCircle(q[0], q[1], 8, P((255, 250, 226), q[2])); c.drawCircle(q[0], q[1], 8, P((206, 130, 50), 0.8 * q[2], stroke=2.5))
    for q in back:
        lampdot(q)
    house(c, 510, 1590, 0.7, 9.0, glow=0.6 + 0.4 * g)
    for q in front:
        lampdot(q)
    motes(c, t, (255, 246, 214), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    tp = wt(10, "place")
    bigtext(c, t, B[7] + 0.2, tp - 0.3, "AND ALLAH", "MADE THE HOUSE")
    bigtext(c, t, tp - 0.2, ts - 0.1, "A PLACE OF RETURN", "FOR THE PEOPLE")
    bigtext(c, t, ts, B[8] + 0.2, "AND A PLACE OF", "SECURITY")
    lab(c, "AL-BAQARAH 2:125", t, B[7] + 0.3, B[8] + 0.2)


def sea(c, y, t, rgb, amp, sp, ph, a=1.0):
    p = skia.Path(); p.moveTo(-40, H + 40); p.lineTo(-40, y)
    for j in range(29):
        x = -40 + j * 42
        p.lineTo(x, y + amp * math.sin(x * 0.0085 + t * sp + ph) + amp * 0.4 * math.sin(x * 0.021 - t * sp * 1.3 + ph))
    p.lineTo(W + 60, H + 40); p.close()
    c.drawPath(p, P(rgb, a))
    c.save(); c.clipPath(p, doAntiAlias=True); c.drawPath(p, P((190, 214, 255), 0.35 * a, stroke=7, blur=2)); c.restore()


def ship(c, x, y, s, t):
    """A laden wooden ship, sacks and jars on deck, no one shown."""
    c.save(); c.translate(x, y); c.rotate(3.2 * math.sin(t * 1.1)); c.scale(s, s)
    c.drawLine(0, -40, 0, -470, P((74, 50, 42), 1, stroke=15))
    b = 34 * math.sin(t * 1.3)
    v = skia.Path(); v.moveTo(-170, -430); v.lineTo(170, -430); v.quadTo(215 + b, -270, 160, -130); v.lineTo(-160, -130); v.quadTo(-110 + b, -270, -170, -430); v.close()
    c.drawPath(v, P((214, 190, 160))); c.drawLine(-185, -430, 185, -430, P((74, 50, 42), 1, stroke=11))
    for k in (-0.33, 0.33):
        c.drawLine(k * 340, -426, k * 320 + b * 0.4, -134, P((150, 122, 104), 0.6, stroke=4))
    for k, (dx, w, h) in enumerate(((-200, 84, 64), (-120, 78, 84), (-45, 70, 58), (50, 80, 78), (130, 76, 60), (205, 70, 74))):
        c.drawRoundRect(skia.Rect.MakeXYWH(dx - w / 2, -36 - h, w, h + 20), 24, 24, P(((150, 108, 74), (122, 84, 62), (170, 128, 88))[k % 3]))
    h = skia.Path(); h.moveTo(-330, -84); h.quadTo(-290, -30, -240, -34); h.lineTo(240, -34); h.quadTo(290, -30, 340, -96); h.cubicTo(310, 40, 220, 92, 130, 96); h.lineTo(-130, 96); h.cubicTo(-220, 92, -300, 40, -330, -84); h.close()
    c.drawPath(h, P((92, 60, 46)))
    for k in range(3):
        c.drawLine(-285 + 24 * k, -4 + 30 * k, 290 - 24 * k, -4 + 30 * k, P((58, 38, 34), 0.8, stroke=4))
    lamp(c, 262, -92, 0.42, t)
    c.restore()


def s9_next(c, t, u):
    sky(c, (6, 8, 30), (28, 34, 82), (70, 78, 132), 1380)
    stars(c, t, 1.0, 1100)
    moon(c, 830, 900, 58)
    lin(c, (0, 1240, W, 1420), [(0, (110, 120, 170, 0)), (0.6, (110, 120, 170, 90)), (1, (110, 120, 170, 0))])
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    sea(c, 1370, t, (32, 46, 98), 12, 0.9, 0.0)
    for j in range(12):
        c.drawLine(830 - 60 + 11 * math.sin(t + j) - j * 3, 1400 + 22 * j, 830 + 60 + 11 * math.cos(t + j) + j * 3, 1400 + 22 * j, P((214, 224, 255), 0.4 - 0.025 * j, stroke=5, blur=3))
    ship(c, 330 + 90 * u, 1440 + 12 * math.sin(t * 1.3), 0.82, t)
    sea(c, 1500, t, (22, 34, 80), 20, 1.2, 1.4)
    tw = wt(11, "fish"); f = ease(clamp((t - tw + 0.5) / 1.6))
    if f > 0:                                                                  # a great dark shape passing beneath the water
        x = 1240 - 640 * f - 60 * clamp((t - tw) / 6); y = 1700
        c.save(); c.translate(x, y); c.rotate(-3 + 2 * math.sin(t))
        c.drawOval(skia.Rect.MakeLTRB(-380, -120, 400, 130), P((120, 160, 226), 0.22 * f, blur=40))
        p = skia.Path(); p.moveTo(-340, 6); p.cubicTo(-280, -120, 60, -130, 300, -16)
        w = 26 * math.sin(t * 2.2)
        p.cubicTo(360, -30, 400, -90 + w, 460, -108 + w); p.cubicTo(430, -40 + w, 430, 30 + w, 466, 96 + w); p.cubicTo(400, 80 + w, 356, 26, 300, 14)
        p.cubicTo(80, 120, -270, 116, -340, 6); p.close()
        c.drawPath(p, P((7, 11, 34), 0.95 * f, blur=5))
        fi = skia.Path(); fi.moveTo(-90, 70); fi.quadTo(-40, 170 + w, 60, 176 + w); fi.quadTo(20, 120, 10, 72); fi.close(); c.drawPath(fi, P((7, 11, 34), 0.95 * f, blur=4))
        c.restore()
    sea(c, 1610, t, (16, 26, 66), 24, 1.5, 3.1, 0.45)
    motes(c, t, (200, 214, 255), a=0.35)
    c.restore()
    tf = wt(11, "Follow"); ta = wt(11, "and")
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[8] + 0.2, ta - 0.1, "NEXT", "A LADEN SHIP")
    bigtext(c, t, ta, tf - 0.4, "AND A FISH", "IN THE SEA")
    if end_card(c, t, tf, "PROPHET YUNUS", "A NEW STORY  ·  NEXT") <= 0:
        lab(c, "AS-SAFFAT 37:140-142", t, B[8] + 0.3, tf - 0.6)


SCENES = [s1_hook, s2_hillock, s3_help, s4_stones, s5_high, s6_accept, s7_messenger, s8_return, s9_next]
exec(compile("def scene_img" + _P4.split("def scene_img", 1)[1], "part4_render", "exec"))
