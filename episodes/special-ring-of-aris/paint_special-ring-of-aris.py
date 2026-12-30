"""Sirah Shorts Special: The Ring That Fell in the Well of Aris (Sahih al-Bukhari 5866, 5873, 5875, 5879).
No person is drawn, not even as light: only a silver ring, a well, letters, lamps, palms, houses and the sky.
The engraving is three plain strokes, not writing, out of respect for the names.
  python3 paint_special-ring-of-aris.py --probe 2,7,...      python3 paint_special-ring-of-aris.py --out out/paint.mp4
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_SRC = (ROOT.parent / "special-is-he-in-debt/paint_special-is-he-in-debt.py").read_text()
exec(compile(_SRC.split("# ------------------------------------------------------------- scenes")[0], "debt_helpers", "exec"))
_WELL = (ROOT.parent / "special-well-of-rumah/paint_special-well-of-rumah.py").read_text()
exec(compile("def bucket" + _WELL.split("\ndef bucket", 1)[1].split("\ndef coin(", 1)[0], "bucket", "exec"))
if K.TF_SANS is not None and "Montserrat" in K.TF_SANS.getFamilyName():          # the variable font opens at Thin, set it to SemiBold
    _V = skia.FontArguments.VariationPosition
    _co = _V.Coordinates([_V.Coordinate(0x77676874, 600.0)])
    TF_SANS = K.TF_SANS = K.TF_SANS.makeClone(skia.FontArguments().setVariationDesignPosition(_V(_co)))

B = [0.0] + [L[i] - 0.15 for i in range(2, 11)] + [DUR]


# ------------------------------------------------------------- pieces
def veil(c, a=200, h=640):
    lin(c, (0, 0, W, h), [(0, (6, 8, 20, a)), (0.6, (6, 8, 20, int(a * 0.75))), (1, (6, 8, 20, 0))])


def fit(c, s, x, y, size, rgb, a, mw=960, track=0.05):
    f = skia.Font(TF_COND, size); w = sum(f.measureText(ch) + track * size for ch in s)
    text(c, s, x, y, size * min(1, mw / w), TF_COND, rgb, a, track)


def grad(pts, cols, pos):
    q = skia.Paint(AntiAlias=True)
    q.setShader(skia.GradientShader.MakeLinear([skia.Point(*pts[0]), skia.Point(*pts[1])], [skia.Color(*k) for k in cols], pos))
    return q


def ring(c, x, y, s, t, eng=3.0, rot=0.0, a=1.0, flat=1.0, glow=1.0):
    """A plain silver signet ring; eng (0..3) is how many of the three engraved strokes are cut."""
    if a <= 0:
        return
    radial(c, x, y, 330 * s, (210, 226, 255), 0.42 * glow * a)
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s * flat)
    if a < 1:
        c.saveLayerAlpha(None, int(255 * clamp(a)))
    cols = [(250, 252, 255), (150, 160, 180), (232, 238, 248), (92, 100, 122), (206, 214, 230)]
    q = grad(((-130, -130), (130, 140)), cols, [0, 0.3, 0.5, 0.75, 1]); q.setStyle(skia.Paint.kStroke_Style)
    c.drawOval(skia.Rect.MakeLTRB(-104, -92, 116, 128), P((52, 58, 78), 1, stroke=40))
    q.setStrokeWidth(34); c.drawOval(skia.Rect.MakeLTRB(-110, -96, 110, 124), q)
    c.drawOval(skia.Rect.MakeLTRB(-92, -78, 92, 106), P((60, 66, 88), 0.9, stroke=5))
    c.drawOval(skia.Rect.MakeLTRB(-126, -112, 126, 140), P((255, 255, 255), 0.5, stroke=3))
    b = skia.Rect.MakeLTRB(-86, -186, 86, -46)                                   # the signet face
    c.drawOval(b.makeOffset(5, 9), P((46, 52, 72)))
    c.drawOval(b, grad(((-86, -186), (86, -46)), cols, [0, 0.35, 0.55, 0.85, 1]))
    c.drawOval(b.makeInset(11, 10), P((84, 92, 116), 0.9, stroke=5))
    for k, w2 in enumerate((40, 50, 40)):
        g = clamp(eng - k)
        if g > 0:
            yy = -144 + k * 28
            c.drawLine(-w2, yy, -w2 + 2 * w2 * g, yy, P((44, 50, 72), 1, stroke=11)); c.drawLine(-w2, yy + 5, -w2 + 2 * w2 * g, yy + 5, P((255, 255, 255), 0.5, stroke=2))
    if a < 1:
        c.restore()
    for k, (gx, gy) in enumerate(((-72, -168), (96, -26), (-84, 88))):
        g = max(0.0, math.sin(t * 1.9 + k * 2.1)) ** 4
        if g > 0.02:
            r = 58 * g
            c.drawLine(gx - r, gy, gx + r, gy, P((255, 255, 255), 0.9 * a, stroke=4, blur=1.5)); c.drawLine(gx, gy - r, gx, gy + r, P((255, 255, 255), 0.9 * a, stroke=4, blur=1.5))
            radial(c, gx, gy, 70 * g, (255, 255, 255), 0.7 * a)
    c.restore()


def shaft(c, cx, cy, R, t, level=1.0, day=0.4, dry=0.0):
    """Looking straight down a stone well. level is how high the water stands, dry (0..1) shows the empty bed."""
    lin(c, (-200, -200, W + 200, H + 200), [(0, sh((206, 164, 112), 0.35 + 0.6 * day)), (1, sh((136, 98, 64), 0.35 + 0.6 * day))])
    r = np.random.default_rng(4)
    for k in range(90):
        x, y = r.uniform(-100, W + 100), r.uniform(-100, H + 100)
        c.drawOval(skia.Rect.MakeXYWH(x, y, r.uniform(8, 30), r.uniform(5, 14)), P(sh((110, 78, 50), 0.5 + 0.5 * day), 0.6))
    c.drawCircle(cx + 14, cy + 26, R * 1.27, P((0, 0, 0), 0.45, blur=26))
    N = 12
    for k in range(N):
        rr = R * 1.24 * (0.865 ** k); lit = (0.45 + 0.65 * day) * (0.90 ** k) * (0.62 if k > 0 else 1.0)
        ox, oy = cx - 4 * k, cy + 5 * k
        c.drawCircle(ox, oy, rr, P(sh((190, 154, 112), lit)))
        nst = 20; r2 = rr * 0.865
        for j in range(nst):
            an = (j + 0.5 * (k % 2)) * math.tau / nst
            sd = 0.82 + 0.3 * ((j * 7 + k * 3) % 5) / 5
            seg = skia.Path(); a0 = math.degrees(an) + 0.9; sw = 360 / nst - 1.8
            seg.arcTo(skia.Rect.MakeLTRB(ox - rr * 0.985, oy - rr * 0.985, ox + rr * 0.985, oy + rr * 0.985), a0, sw, True)
            seg.arcTo(skia.Rect.MakeLTRB(ox - 4 - r2 * 1.02, oy + 5 - r2 * 1.02, ox - 4 + r2 * 1.02, oy + 5 + r2 * 1.02), a0 + sw, -sw, False); seg.close()
            side = 0.8 + 0.35 * math.sin(an + 0.8)
            c.drawPath(seg, P(sh((198, 162, 118), lit * sd * side)))
        c.drawCircle(ox, oy, rr * 0.985, P((40, 28, 22), 0.65, stroke=3))
    kb = N; bx, by, br = cx - 4 * kb, cy + 5 * kb, R * 1.24 * (0.865 ** kb)
    if dry > 0:                                                                 # the bed: wet sand and pebbles
        c.drawCircle(bx, by, br * 1.02, P(sh((120, 88, 60), 0.5 + 0.4 * day)))
        for k in range(46):
            an, q = r.uniform(0, math.tau), r.uniform(0, 1) ** 0.5; px, py = bx + math.cos(an) * br * 0.92 * q, by + math.sin(an) * br * 0.92 * q; z = r.uniform(5, 13)
            c.drawOval(skia.Rect.MakeXYWH(px - z, py - z * 0.7, z * 2, z * 1.4), P(sh((168, 144, 118), r.uniform(0.45, 0.95))))
            c.drawOval(skia.Rect.MakeXYWH(px - z * 0.6, py - z * 0.5, z, z * 0.4), P((255, 236, 200), 0.18))
    wa = clamp(1 - dry)
    if wa > 0:
        kw = kb - 5.5 * level; wx, wy, wr = cx - 4 * kw, cy + 5 * kw, R * 1.24 * (0.865 ** kw)
        q = skia.Paint(AntiAlias=True); q.setAlphaf(wa)
        q.setShader(skia.GradientShader.MakeRadial(skia.Point(wx - wr * 0.2, wy - wr * 0.3), wr * 1.3, [skia.Color(*sh((92, 160, 186), 0.55 + 0.5 * day)), skia.Color(20, 58, 88), skia.Color(6, 18, 36)], [0, 0.55, 1]))
        c.drawCircle(wx, wy, wr, q)
        for k in range(3):
            z = ((t * 0.35 + k / 3) % 1.0)
            c.drawCircle(wx + wr * 0.1, wy, wr * 0.95 * z, P((200, 236, 250), 0.45 * (1 - z) * wa, stroke=4))
        return wx, wy, wr
    return bx, by, br


def wellhead(c, x, base, s, a=1.0, glow=0.0):
    """A low round stone well with a wooden frame and rope, open at the top."""
    c.save(); c.translate(x, base); c.scale(s, s)
    if glow > 0:
        radial(c, 0, -150, 460, (214, 232, 255), 0.5 * glow * a)
    c.drawOval(skia.Rect.MakeXYWH(-190, -40, 400, 84), P((0, 0, 0), 0.35 * a, blur=12))
    for xx in (-128, 128):
        c.drawLine(xx, -130, xx, -420, P((70, 46, 30), a, stroke=20)); c.drawLine(xx - 3, -130, xx - 3, -420, P((134, 94, 58), a, stroke=9))
    c.drawLine(-160, -420, 160, -420, P((70, 46, 30), a, stroke=22)); c.drawLine(-160, -424, 160, -424, P((134, 94, 58), a, stroke=9))
    c.drawOval(skia.Rect.MakeLTRB(-160, -176, 160, -104), P((206, 168, 122), a)); c.drawOval(skia.Rect.MakeLTRB(-126, -164, 126, -116), P((22, 20, 28), a))
    body = skia.Path(); body.moveTo(-160, -140); body.arcTo(skia.Rect.MakeLTRB(-160, -176, 160, -104), 180, -180, False); body.lineTo(166, 0); body.arcTo(skia.Rect.MakeLTRB(-166, -36, 166, 36), 0, 180, False); body.close()
    # body front only: below the rim's front edge
    c.drawPath(body, grad(((-166, 0), (166, 0)), [(116, 86, 60), (212, 172, 124), (104, 76, 54)], [0, 0.42, 1]))
    c.save(); c.clipPath(body, skia.ClipOp.kIntersect, True)
    for r in range(4):
        yy = -104 + r * 38
        p = skia.Path(); p.moveTo(-170, yy - 34); p.quadTo(0, yy + 38, 170, yy - 34); c.drawPath(p, P((74, 52, 38), 0.8 * a, stroke=4))
        for k in range(-3, 4):
            kx = k * 52 + (26 if r % 2 else 0); c.drawLine(kx, yy + 2 - abs(kx) * 0.14, kx, yy + 40 - abs(kx) * 0.14, P((74, 52, 38), 0.7 * a, stroke=4))
    c.restore()
    c.restore()


def letter(c, x, y, s, t, rot=0.0, seal=0.0, a=1.0, empty=0.0):
    """A parchment letter with ruled strokes; empty pulses the place for a stamp, seal presses the ring's round mark."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-200, -270, 420, 570), P((0, 0, 0), 0.4 * a, blur=20))
    c.drawRect(skia.Rect.MakeXYWH(-210, -280, 420, 560), grad(((-210, -280), (210, 280)), [(246, 228, 184), (226, 196, 140), (200, 164, 108)], [0, 0.6, 1]))
    for yy in (-292, 268):
        c.drawRoundRect(skia.Rect.MakeXYWH(-226, yy, 452, 30), 15, 15, P((196, 156, 100))); c.drawLine(-216, yy + 8, 216, yy + 8, P((255, 240, 204), 0.7, stroke=4))
    r = np.random.default_rng(6)
    for k in range(7):
        x0 = 168; yy = -216 + k * 44
        while x0 > -160:                                                        # ink strokes, right to left, no real writing
            w = r.uniform(26, 74); c.drawLine(x0, yy, max(-168, x0 - w), yy + r.uniform(-3, 3), P((76, 50, 32), 0.75, stroke=8)); x0 -= w + 20
    if empty > 0:
        pu = 0.6 + 0.4 * math.sin(t * 4)
        q = P((168, 60, 40), empty * pu, stroke=6); q.setPathEffect(skia.DashPathEffect.Make([16, 13], t * 14)); c.drawCircle(0, 172, 62, q)
    if seal > 0:
        c.drawCircle(0, 172, 62, P((140, 44, 34), seal)); c.drawCircle(0, 172, 50, P((210, 110, 84), seal, stroke=5))
        for k, w2 in enumerate((22, 28, 22)):
            c.drawLine(-w2, 152 + k * 20, w2, 152 + k * 20, P((240, 190, 160), seal, stroke=7))
    c.restore()


def inkset(c, x, y, s, t):
    """Reed pen and ink pot."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawOval(skia.Rect.MakeXYWH(-70, 20, 160, 34), P((0, 0, 0), 0.4, blur=9))
    p = skia.Path(); p.moveTo(-34, -60); p.cubicTo(-86, -30, -76, 36, -40, 40); p.lineTo(40, 40); p.cubicTo(76, 36, 86, -30, 34, -60); p.close()
    c.drawPath(p, grad(((-80, 0), (80, 0)), [(50, 74, 96), (120, 164, 186), (34, 52, 72)], [0, 0.35, 1]))
    c.drawOval(skia.Rect.MakeXYWH(-36, -70, 72, 20), P((14, 14, 24)))
    c.drawLine(6, -60, 120, -300, P((96, 66, 36), 1, stroke=15)); c.drawLine(3, -60, 117, -300, P((206, 164, 100), 1, stroke=6))
    c.restore()


def grove(c, t, u, night=0.0, y=1250, seed=9, heat=0.9):
    sky(c, t, y, heat=heat, night=night)
    c.save(); cam(c, 1.02 + 0.06 * ease(u), -30 * u, 0, 0.5); dunes(c, y, 1.0, t, night=night); houses(c, y + 12, t, night, seed=seed)
    g = mix((58, 84, 44), (24, 32, 34), night)
    for px, h, ph in ((40, 640, 0.3), (210, 480, 1.0), (880, 520, 2.4), (1040, 680, 0.8)):
        palm(c, px, y + 80, h, g, t, ph)
    c.restore()


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    c.save(); cam(c, 1.0 + 0.34 * ease(u), 10 * math.sin(t * 0.5), -60 * u, 1.0)
    wx, wy, wr = shaft(c, 540, 1180, 470, t, 0.95, 0.32)
    ring(c, wx - 12 + 5 * math.sin(t), wy + 14, 0.62, t, rot=-18 + 6 * math.sin(t * 0.7), flat=0.9, glow=1.3)
    c.drawCircle(wx, wy, wr, P((70, 140, 170), 0.16))
    for k in range(5):
        an = t * 0.5 + k * 1.3; c.drawLine(wx - 70 + math.cos(an) * wr * 0.5, wy + math.sin(an) * wr * 0.6, wx + 40 + math.cos(an) * wr * 0.5, wy + math.sin(an) * wr * 0.6, P((220, 244, 255), 0.35, stroke=5))
    c.restore()
    motes(c, t, (220, 232, 255), a=0.5)
    veil(c, 235, 720)
    a = clamp((3.0 - t) / 0.4)
    if a > 0:
        star_orn(c, 540, 150, 38, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 246, 40, TF_SANS, GOLD, a, 0.24)
    big(c, t, -0.4, None, "THREE DAYS", "ONE SMALL RING", w1=2.6, s1=130, s2=140)
    K.label(c, "SAHIH AL-BUKHARI 5879", t, 3.2, B[1] + 0.2)


def desk(c, t, u, z=0.12):
    room(c, t, 0.75)
    win = skia.Path(); win.moveTo(660, 1090); win.lineTo(660, 860); win.arcTo(skia.Rect.MakeLTRB(660, 740, 900, 980), 180, 180, False); win.lineTo(900, 1090); win.close()
    c.save(); c.clipPath(win, skia.ClipOp.kIntersect, True)
    lin(c, (640, 730, 910, 1100), [(0, (16, 22, 54)), (1, (96, 74, 100))])
    for x, y, r, ph in K.STARS[:70]:
        c.drawCircle(660 + x * 0.23, 740 + y * 0.32, r * 0.9, P((255, 250, 230), 0.5 + 0.5 * math.sin(t * 2 + ph)))
    c.restore()
    c.drawPath(win, P((40, 26, 18), 1, stroke=18))
    table(c, 1240, 0.2)


def s2_write(c, t, u):
    c.save(); cam(c, 1.02 + 0.14 * ease(u), 0, 30 * u, 1.0)
    desk(c, t, u)
    letter(c, 430, 1480, 1.0, t, -6)
    inkset(c, 820, 1500, 1.35, t)
    oil_lamp(c, 200, 1230, 1.0, t)
    c.restore()
    motes(c, t, (255, 214, 150), a=0.5); veil(c, 215)
    big(c, t, wt(2, "wanted") - 0.1, None, "A LETTER TO", "THE BYZANTINES", w1=wt(2, "Byzantines") - 0.2, s1=120, s2=136)
    K.label(c, "SAHIH AL-BUKHARI 5875", t, B[1] + 0.3, B[2] + 0.2)


def s3_stamp(c, t, u):
    c.save(); cam(c, 1.10 + 0.22 * ease(u), 30 - 40 * u, -40 - 150 * ease(u), 1.0)
    desk(c, t, u)
    letter(c, 540, 1440, 1.25, t, 2 * math.sin(t * 0.7), empty=clamp((t - wt(3, "unless") + 0.8) / 0.5))
    oil_lamp(c, 130, 1230, 0.9, t)
    c.restore()
    motes(c, t, (255, 214, 150), a=0.5); veil(c, 225)
    big(c, t, wt(3, "They") - 0.1, None, "NO STAMP?", "NOT READ", w1=wt(3, "unless") - 0.1, s1=130, s2=150)
    K.label(c, "SAHIH AL-BUKHARI 5875", t, B[2] + 0.3, B[3] + 0.2)


def s4_ring(c, t, u):
    lin(c, (0, 0, W, H), [(0, (14, 16, 38)), (0.55, (52, 46, 74)), (1, (22, 16, 26))])
    radial(c, 540, 1200, 900, (255, 190, 110), 0.38)
    for k in range(14):
        an = k * math.tau / 14 + t * 0.06
        c.drawLine(540 + math.cos(an) * 330, 1230 + math.sin(an) * 330, 540 + math.cos(an) * 1300, 1230 + math.sin(an) * 1300, P((255, 224, 170), 0.07, stroke=70, blur=18, blend=skia.BlendMode.kScreen))
    te = wt(4, "engraved")
    e = 3 * clamp((t - te) / 2.6)
    c.save(); cam(c, 1.0 + 0.16 * ease(u), 0, 60 * u, 1.0)
    cl = skia.Path(); cl.moveTo(90, 1700); cl.cubicTo(300, 1560, 780, 1560, 990, 1700); cl.cubicTo(1080, 1830, 0, 1830, 90, 1700); cl.close()
    c.drawPath(cl, P((74, 24, 34))); c.drawPath(cl, P((186, 140, 72), 0.8, stroke=5))
    ring(c, 540, 1330 + 10 * math.sin(t * 1.2), 2.25 * (0.75 + 0.25 * ease(clamp((t - B[3]) / 1.2))), t, eng=e, rot=5 * math.sin(t * 0.6))
    if 0 < e < 3:                                                              # sparks at the cutting point
        k = int(e); w2 = (40, 50, 40)[k]; px = 540 + (-w2 + 2 * w2 * (e - k)) * 2.25; py = 1330 + (-144 + k * 28) * 2.25
        radial(c, px, py, 90, (255, 220, 150), 0.9)
        for j in range(9):
            q = (t * 2.4 + j * 0.17) % 1.0; an = j * 2.4
            c.drawCircle(px + math.cos(an) * 90 * q, py - 60 * q + 120 * q * q + math.sin(an) * 40 * q, 5 * (1 - q) + 1, P((255, 226, 150), 1 - q))
    c.restore()
    motes(c, t, (255, 224, 170), a=0.7); veil(c, 200)
    tm = wt(4, "Muhammad")
    big(c, t, wt(4, "silver") - 0.1, tm - 0.15, "A SILVER", "RING", s1=130, s2=160)
    a = clamp((t - tm) / 0.4)
    fit(c, "MUHAMMAD,", 540, 390, 130, CREAM, a); fit(c, "THE MESSENGER OF ALLAH", 540, 520, 130, GOLD, clamp((t - tm - 0.9) / 0.4), 900)
    K.label(c, "SAHIH AL-BUKHARI 5875", t, B[3] + 0.3, B[4] + 0.2)


def s5_pass(c, t, u):
    """Three lit arches; the ring moves from one to the next."""
    room(c, t, 0.8); lin(c, (0, 1498, W, 1700), [(0, (76, 50, 31)), (1, (60, 38, 24))])
    ts = [wt(5, "Aboo"), wt(5, "Then"), E[5] - 1.45]
    xs = (200, 540, 880)
    c.save(); cam(c, 1.0 + 0.06 * ease(u), 0, 20 * u, 1.0)
    table(c, 1560, 0.3)
    for k, x in enumerate(xs):
        g = ease(clamp((t - ts[k] + 0.2) / 0.6))
        p = skia.Path(); p.moveTo(x - 128, 1560); p.lineTo(x - 128, 1060); p.cubicTo(x - 128, 940, x - 50, 900, x, 850); p.cubicTo(x + 50, 900, x + 128, 940, x + 128, 1060); p.lineTo(x + 128, 1560); p.close()
        c.drawPath(p, P(mix((26, 18, 20), (120, 78, 44), g)))
        c.save(); c.clipPath(p, skia.ClipOp.kIntersect, True)
        radial(c, x, 1180, 420, (255, 204, 120), 0.75 * g)
        lantern(c, x, 1010, 1.9, t, 0.25 + 0.75 * g, k)
        c.drawLine(x, 850, x, 890, P((40, 30, 24), 1, stroke=4))
        c.restore()
        c.drawPath(p, P(mix((90, 62, 40), GOLD, g), 1, stroke=9))
        c.drawRoundRect(skia.Rect.MakeXYWH(x - 92, 1500, 184, 62), 14, 14, P((96, 30, 42))); c.drawRoundRect(skia.Rect.MakeXYWH(x - 92, 1500, 184, 62), 14, 14, P((206, 160, 84), 0.9, stroke=4))
        text(c, ("ABU BAKR", "UMAR", "UTHMAN")[k], x, 1680, 74, TF_COND, GOLD, g, 0.04)
    k1, k2 = ease(clamp((t - ts[1] + 0.5) / 0.8)), ease(clamp((t - ts[2] + 0.5) / 0.8))
    x = xs[0] + 340 * k1 + 340 * k2; lift = 150 * (math.sin(math.pi * k1) + math.sin(math.pi * k2))
    ring(c, x, 1400 - lift + 5 * math.sin(t * 2), 0.72 * ease(clamp((t - B[4]) / 0.6)), t, rot=3 * math.sin(t))
    c.restore()
    motes(c, t, (255, 220, 160), a=0.5); veil(c, 200)
    big(c, t, wt(5, "wore") - 0.3, None, "THE RING", "PASSED ON", w1=ts[1], s1=130, s2=150)
    K.label(c, "SAHIH AL-BUKHARI 5866", t, B[4] + 0.3, B[5] + 0.2)


def s6_fall(c, t, u):
    grove(c, t, u, 0.0, 1250, 9)
    tk, tf = wt(6, "took"), E[6] - 0.95
    c.save(); cam(c, 1.02 + 0.20 * ease(u), 0, -40 * ease(u), 1.0)
    lin(c, (-200, 1330, W + 200, H + 200), [(0, (190, 146, 96, 0)), (0.2, (184, 140, 92)), (1, (92, 62, 42))])
    f = clamp((t - tf) / 0.55)
    wellhead(c, 540, 1710, 1.65, glow=0.35 + 0.65 * clamp((t - tf - 0.4) / 0.3))
    ra = clamp((t - tk + 0.3) / 0.5); y = 1080 + 8 * math.sin(t * 2) + 400 * f * f
    c.save(); c.clipRect(skia.Rect.MakeLTRB(-200, -200, W + 200, 1500))
    ring(c, 540, y, 0.62, t, rot=8 * math.sin(t * 1.3) + 260 * f, a=ra)
    c.restore()
    for k in range(7):                                                          # a few drops leap up
        q = clamp((t - tf - 0.55) / 0.75)
        if 0 < q < 1:
            an = -math.pi / 2 + (k - 3) * 0.24
            c.drawCircle(540 + math.cos(an) * 330 * q, 1470 + math.sin(an) * 330 * q + 330 * q * q, 9 * (1 - q) + 3, P((206, 236, 250), 1 - q * 0.6))
    c.restore()
    motes(c, t, (255, 240, 200), a=0.35); veil(c, 190)
    big(c, t, wt(6, "Uthmaan") - 0.1, tk - 0.1, "UTHMAN AT", "THE WELL OF ARIS", w1=wt(6, "well"), s1=120, s2=124)
    big(c, t, tf - 0.35, None, "AND IT", "FELL IN", w1=tf, s1=130, s2=160)
    K.label(c, "SAHIH AL-BUKHARI 5879", t, B[5] + 0.3, B[6] + 0.2)


def s7_days(c, t, u):
    """Three suns cross the sky, one for each day."""
    q = clamp((t - B[6]) / (B[7] - B[6])) * 3; d = min(2, int(q)); f = q - d
    n = clamp(1.25 * abs(math.cos(math.pi * f)) ** 3)
    n = n if 0.03 < q < 2.98 else 1.0
    n *= 0.85
    grove(c, t, u, n, 1250, 9, heat=0.0)
    sx = 40 + 1000 * f; sy = 1240 - 560 * math.sin(math.pi * f)
    radial(c, sx, sy, 380, (255, 236, 180), 0.6 * (1 - n)); c.drawCircle(sx, sy, 62, P((255, 248, 216), 1 - 0.6 * n))
    c.save(); cam(c, 1.06 + 0.08 * ease(u), 0, 0, 1.0)
    lin(c, (-200, 1330, W + 200, H + 200), [(0, (190, 146, 96, 0)), (0.2, sh((184, 140, 92), 1 - 0.6 * n)), (1, sh((92, 62, 42), 1 - 0.5 * n))])
    wellhead(c, 540, 1710, 1.45)
    by = 1310 + 130 * math.sin(t * 2.6)
    c.drawLine(540, 1710 - 420 * 1.45, 540, by - 70, P((226, 204, 160), 0.95, stroke=5))
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0, 0, W, 1508)); bucket(c, 540, by, 1.15, 1.0, full=1.0, t=t); c.restore()
    for k in range(d + 1):                                                     # a lantern left for each day
        lantern(c, 170 + k * 100, 1770, 1.5, t, 0.35 + 0.65 * n, k)
    c.restore()
    veil(c, 190)
    text(c, "SEARCHING", 540, 390, 120, TF_COND, CREAM, clamp((t - B[6] - 0.2) / 0.3), 0.06)
    text(c, f"DAY {d + 1}", 540, 530, 160 + 24 * (1 - clamp(f / 0.12)), TF_COND, GOLD, clamp(f / 0.08), 0.06)
    K.label(c, "SAHIH AL-BUKHARI 5879", t, B[6] + 0.3, B[7] + 0.2)


def s8_dry(c, t, u):
    td = wt(8, "drained")
    lev = 1 - ease(clamp((t - B[7]) / (td + 0.5 - B[7])))
    dry = ease(clamp((t - td + 0.1) / 0.8))
    c.save(); cam(c, 1.0 + 0.55 * ease(u), 30 * u, -70 * u, 1.0)
    bx, by, br = shaft(c, 540, 1180, 470, t, 0.95 * lev, 0.5, dry)
    s = ease(clamp((t - td - 0.2) / 0.8))                                       # a lamp's light sweeps the empty bed
    if s > 0:
        radial(c, bx + br * 0.55 * math.cos(t * 1.7), by + br * 0.5 * math.sin(t * 1.7), br * 0.9, (255, 220, 150), 0.6 * s)
    c.restore()
    motes(c, t, (230, 224, 210), a=0.35); veil(c, 225, 720)
    big(c, t, wt(8, "well") - 0.1, wt(8, "But") - 0.05, "THE WELL", "WAS DRAINED", w1=td - 0.2, s1=130, s2=146)
    big(c, t, wt(8, "But"), None, "THE RING", "NOT FOUND", w1=E[8] - 1.0, s1=130, s2=160)
    K.label(c, "SAHIH AL-BUKHARI 5879", t, B[7] + 0.3, B[8] + 0.2)


def minaret(c, x, base, h, w, rgb, t):
    c.drawRect(skia.Rect.MakeLTRB(x - w / 2, base - h * 0.72, x + w / 2, base), P(rgb)); c.drawRect(skia.Rect.MakeLTRB(x - w / 2, base - h * 0.72, x - w / 4, base), P(sh(rgb, 1.5), 0.6))
    c.drawRect(skia.Rect.MakeLTRB(x - w * 0.85, base - h * 0.74, x + w * 0.85, base - h * 0.71), P(sh(rgb, 1.35)))
    c.drawRect(skia.Rect.MakeLTRB(x - w * 0.34, base - h * 0.88, x + w * 0.34, base - h * 0.74), P(rgb))
    c.drawRect(skia.Rect.MakeLTRB(x - w * 0.14, base - h * 0.84, x + w * 0.14, base - h * 0.75), P((255, 214, 130), 0.8 + 0.2 * math.sin(t * 3 + x)))
    p = skia.Path(); p.moveTo(x - w * 0.42, base - h * 0.88); p.quadTo(x - w * 0.4, base - h * 0.95, x, base - h); p.quadTo(x + w * 0.4, base - h * 0.95, x + w * 0.42, base - h * 0.88); p.close(); c.drawPath(p, P(GOLD))


def s9_adhan(c, t, u):
    g = ease(clamp(u * 1.3))
    lin(c, (0, 0, W, 1400), [(0, mix((12, 16, 46), (52, 84, 140), g)), (0.6, mix((70, 54, 100), (228, 150, 120), g)), (1, mix((150, 96, 100), (255, 216, 150), g))])
    stars(c, t, 0.9 * (1 - 0.7 * g), 900)
    radial(c, 540, 1380, 760, (255, 226, 160), 0.35 + 0.45 * g)
    c.save(); cam(c, 1.02 + 0.09 * ease(u), 0, 20 * u, 1.0)
    ta = wt(9, "words")
    for x0, y0 in ((250, 925), (830, 925)):                                     # the call going out
        for k in range(4):
            q = ((t - ta) * 0.4 + k / 4) % 1.0
            if t > ta - 0.2:
                rr = 40 + 520 * q; c.drawCircle(x0, y0, rr, P((255, 226, 160), 0.5 * (1 - q) * clamp((t - ta + 0.2) / 0.6), stroke=6))
    lin(c, (-200, 1398, W + 200, 1480), [(0, mix((90, 66, 70), (190, 140, 104), g)), (1, mix((70, 52, 62), (150, 108, 84), g))])
    houses(c, 1420, t, 0.6 - 0.3 * g, seed=21)
    rgb = mix((40, 34, 58), (112, 76, 72), g)
    d = skia.Path(); d.moveTo(370, 1290); d.cubicTo(330, 1120, 470, 1060, 540, 1000); d.cubicTo(610, 1060, 750, 1120, 710, 1290); d.close()
    c.drawPath(d, P(mix((60, 90, 84), (92, 150, 122), g))); c.drawPath(d, P(GOLD, 0.7, stroke=4)); c.drawLine(540, 1000, 540, 950, P(GOLD, 1, stroke=7))
    c.drawRect(skia.Rect.MakeLTRB(180, 1280, 900, 1480), P(rgb)); c.drawRect(skia.Rect.MakeLTRB(170, 1270, 910, 1290), P(sh(rgb, 1.4)))
    for k in range(7):
        x = 240 + k * 100; p = skia.Path(); p.moveTo(x - 32, 1480); p.lineTo(x - 32, 1390); p.quadTo(x - 28, 1345, x, 1328); p.quadTo(x + 28, 1345, x + 32, 1390); p.lineTo(x + 32, 1480); p.close()
        c.drawPath(p, P((255, 206, 120), 0.85 + 0.12 * math.sin(t * 2 + k)))
    minaret(c, 250, 1480, 640, 74, rgb, t); minaret(c, 830, 1480, 640, 74, rgb, t)
    lin(c, (-200, 1475, W + 200, H + 200), [(0, mix((70, 52, 62), (150, 108, 84), g)), (1, (30, 22, 32))])
    for k in range(7):
        x = 240 + k * 100; c.drawLine(x, 1480, x + (x - 540) * 0.5, 1800, P((255, 206, 130), 0.16, stroke=50, blur=16, blend=skia.BlendMode.kScreen))
    palm(c, 60, 1580, 560, (30, 34, 32), t, 0.4); palm(c, 1030, 1580, 520, (30, 34, 32), t, 1.7)
    for k in range(6):
        q = (t * 0.09 + k * 0.17) % 1.0; x = -80 + 1240 * q; y = 800 + 60 * math.sin(k * 2 + t * 0.6); f = 16 * math.sin(t * 8 + k)
        b = skia.Path(); b.moveTo(x - 28, y - f); b.quadTo(x - 10, y - 8, x, y); b.quadTo(x + 10, y - 8, x + 28, y - f); c.drawPath(b, P((40, 34, 50), 0.9, stroke=5))
    c.restore()
    motes(c, t, (255, 232, 180), a=0.6); veil(c, 200)
    big(c, t, wt(9, "words") - 0.3, None, "ITS WORDS LIVE", "IN EVERY ADHAN", w1=E[9] - 1.7, s1=120, s2=140)
    K.label(c, "SAHIH MUSLIM 379", t, B[8] + 0.3, B[9] + 0.2)


def ant(c, x, y, s, t, ph=0.0, rgb=(30, 18, 16), d=1):
    c.save(); c.translate(x, y); c.scale(s * d, s)
    c.drawOval(skia.Rect.MakeXYWH(-52, 26, 110, 12), P((0, 0, 0), 0.35, blur=5))
    for k, lx in enumerate((-10, 4, 18)):
        for sg in (-1, 1):
            m = 8 * math.sin(t * 11 + ph + k * 2.1 + (sg > 0) * math.pi)
            p = skia.Path(); p.moveTo(lx, 4); p.lineTo(lx + (k - 1) * 16 + m, -8 if sg < 0 else 8); p.lineTo(lx + (k - 1) * 26 + m * 1.5, 32); c.drawPath(p, P(sh(rgb, 1.0 if sg > 0 else 0.7), 1, stroke=4))
    c.drawOval(skia.Rect.MakeXYWH(-56, -18, 44, 32), P(rgb)); c.drawOval(skia.Rect.MakeXYWH(-14, -10, 34, 21), P(rgb)); c.drawOval(skia.Rect.MakeXYWH(18, -18, 30, 26), P(rgb))
    c.drawOval(skia.Rect.MakeXYWH(-48, -15, 22, 9), P((255, 220, 180), 0.35)); c.drawOval(skia.Rect.MakeXYWH(24, -15, 12, 6), P((255, 220, 180), 0.35))
    for sg in (0, 1):
        p = skia.Path(); p.moveTo(42, -14); p.lineTo(54 + sg * 6, -34); p.lineTo(72 + sg * 6, -36 + 4 * math.sin(t * 6 + sg + ph)); c.drawPath(p, P(rgb, 1, stroke=3))
    c.restore()


def s10_end(c, t, u):
    """Teaser: the valley of the ants at golden hour."""
    c.save(); cam(c, 1.02 + 0.10 * ease(u), 0, 0, 1.0)
    lin(c, (-100, -100, W + 100, 1240), [(0, (70, 92, 140)), (0.6, (226, 160, 118)), (1, (255, 220, 160))])
    radial(c, 760, 1060, 520, (255, 238, 190), 0.7); c.drawCircle(760, 1060, 72, P((255, 248, 220)))
    for x, h2, w2, k in ((60, 460, 860, 0.85), (1040, 520, 900, 0.75), (540, 170, 900, 1.0)):
        m = skia.Path(); m.moveTo(x - w2 / 2, 1245); m.quadTo(x - w2 * 0.2, 1245 - h2, x, 1245 - h2); m.quadTo(x + w2 * 0.2, 1245 - h2 * 0.9, x + w2 / 2, 1245); m.close(); c.drawPath(m, P(sh((168, 108, 84), k)))
    lin(c, (-100, 1238, W + 100, H + 100), [(0, (214, 156, 98)), (0.5, (160, 104, 64)), (1, (70, 42, 32))])
    for mx, my, ms in ((250, 1390, 0.8), (850, 1440, 1.0)):                      # their dwellings
        m = skia.Path(); m.moveTo(mx - 210 * ms, my); m.quadTo(mx - 70 * ms, my - 150 * ms, mx, my - 158 * ms); m.quadTo(mx + 70 * ms, my - 150 * ms, mx + 210 * ms, my); m.close()
        c.drawPath(m, grad(((mx - 200 * ms, my), (mx + 200 * ms, my)), [(236, 180, 118), (196, 134, 84), (120, 76, 52)], [0, 0.5, 1])); c.drawOval(skia.Rect.MakeXYWH(mx - 32 * ms, my - 64 * ms, 64 * ms, 46 * ms), P((40, 24, 20)))
    for k in range(7):
        q = (t * 0.10 + k / 7) % 1.0; ant(c, -60 + 800 * q, 1560 - 130 * q + 10 * math.sin(q * 12), 0.95 - 0.35 * q, t, k)
    for k in range(5):
        q = (t * 0.09 + k / 5 + 0.1) % 1.0; ant(c, 1140 - 760 * q, 1690 - 300 * q, 1.1 - 0.6 * q, t, k * 1.4, d=-1)
    ant(c, 470, 1770, 3.0, t, 0.5)
    c.restore()
    motes(c, t, (255, 236, 180), a=0.6)
    tf = wt(10, "Follow")
    veil(c, int(190))
    big(c, t, wt(10, "Prophet") - 0.1, tf - 0.4, "NEXT", "PROPHET SULAIMAN", s1=110, s2=130)
    d = ease(clamp((t - tf + 0.5) / 0.7))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((4, 8, 18), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 1", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "PROPHET SULAIMAN  ·  VALLEY OF THE ANTS", 540, 1420, 32, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.14)


SCENES = [s1_hook, s2_write, s3_stamp, s4_ring, s5_pass, s6_fall, s7_days, s8_dry, s9_adhan, s10_end]
exec(compile("def scene_img" + _SRC.split("def scene_img")[1], "debt_render", "exec"))
