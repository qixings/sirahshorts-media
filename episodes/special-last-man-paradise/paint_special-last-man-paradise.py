"""Sirah Shorts Special: The Last Man to Enter Paradise (Sahih al-Bukhari 6571, Sahih Muslim 186).
No person is drawn, not even as light: only a gate, a garden, a trail in the sand, worlds, a lamp and the sky.
The pictures are symbolic, not a claim about how Paradise looks. Nothing in them stands for Allah.
  python3 paint_special-last-man-paradise.py --probe 2,7,...      python3 paint_special-last-man-paradise.py --out out/paint.mp4
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_SRC = (ROOT.parent / "special-is-he-in-debt/paint_special-is-he-in-debt.py").read_text()
exec(compile(_SRC.split("# ------------------------------------------------------------- scenes")[0], "debt_helpers", "exec"))
if K.TF_SANS is not None and "Montserrat" in K.TF_SANS.getFamilyName():          # the variable font opens at Thin, set it to SemiBold
    _V = skia.FontArguments.VariationPosition
    _co = _V.Coordinates([_V.Coordinate(0x77676874, 600.0)])
    TF_SANS = K.TF_SANS = K.TF_SANS.makeClone(skia.FontArguments().setVariationDesignPosition(_V(_co)))

B = [0.0] + [L[i] - 0.15 for i in range(2, 11)] + [DUR]
BUK = "SAHIH AL-BUKHARI 6571"


# ------------------------------------------------------------- pieces
def veil(c, a=200, h=640):
    lin(c, (0, 0, W, h), [(0, (6, 8, 20, a)), (0.6, (6, 8, 20, int(a * 0.7))), (1, (6, 8, 20, 0))])


def tree(c, x, y, s, t, ph=0.0, a=1.0, fruit=True, rgb=(58, 122, 78)):
    c.drawLine(x, y, x + 4 * s, y - 150 * s, P((92, 64, 44), a, stroke=20 * s))
    sw = 6 * math.sin(t * 1.1 + ph) * s
    for dx, dy, r, k in ((-60, -180, 74, 0.8), (62, -176, 72, 0.85), (0, -150, 80, 0.75), (-30, -240, 72, 1.0), (40, -238, 66, 1.08), (4, -284, 54, 1.2)):
        c.drawCircle(x + dx * s + sw * (-dy / 200), y + dy * s, r * s, P(sh(rgb, k), a))
    if fruit:
        for k in range(9):
            fx = x + math.cos(k * 2.4) * 80 * s * ((k % 3 + 1) / 3) + sw; fy = y - 205 * s + math.sin(k * 2.4) * 70 * s
            c.drawCircle(fx, fy, 9 * s, P((255, 206, 110), a))


def pavilion(c, x, base, s, t, lit=1.0, ph=0.0, rgb=(236, 214, 178), dome=(214, 172, 96)):
    """A small domed palace; lit (0..1) is how brightly its windows are taken."""
    w, h = 170 * s, 250 * s
    d = skia.Path(); d.moveTo(x - w * 0.42, base - h); d.cubicTo(x - w * 0.56, base - h - 90 * s, x - 20 * s, base - h - 120 * s, x, base - h - 176 * s)
    d.cubicTo(x + 20 * s, base - h - 120 * s, x + w * 0.56, base - h - 90 * s, x + w * 0.42, base - h); d.close()
    c.drawPath(d, P(dome)); c.drawPath(d, P(sh(dome, 0.65), 1, stroke=3 * s))
    c.drawLine(x, base - h - 176 * s, x, base - h - 206 * s, P(dome, 1, stroke=6 * s))
    lin(c, (x - w / 2, base - h, x + w / 2, base), [(0, sh(rgb, 1.05)), (1, sh(rgb, 0.72))])
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2 - 8 * s, base - h - 8 * s, w + 16 * s, 18 * s), P(sh(dome, 0.95)))
    for r in range(2):
        for k in range(3):
            wx = x - w * 0.3 + k * w * 0.3; wy = base - h + 44 * s + r * 100 * s
            p = skia.Path(); p.moveTo(wx - 15 * s, wy + 56 * s); p.lineTo(wx - 15 * s, wy + 16 * s); p.quadTo(wx - 13 * s, wy, wx, wy - 12 * s)
            p.quadTo(wx + 13 * s, wy, wx + 15 * s, wy + 16 * s); p.lineTo(wx + 15 * s, wy + 56 * s); p.close()
            fl = lit * (0.85 + 0.15 * math.sin(t * 3 + ph + k + r * 2))
            c.drawPath(p, P(mix((96, 84, 90), (255, 214, 120), clamp(fl))))
            if lit > 0.2:
                radial(c, wx, wy + 24 * s, 60 * s, (255, 210, 120), 0.4 * fl)


def garden(c, t, lit=1.0, y=1180, dense=False):
    """Gardens beneath which rivers flow: soft light, hills, trees, pavilions, one river."""
    lin(c, (-200, -200, W + 200, y), [(0, (72, 128, 160)), (0.5, (170, 206, 200)), (0.85, (255, 232, 180)), (1, (255, 240, 206))])
    radial(c, 540, y - 220, 900, (255, 246, 214), 0.6)
    for j, (x, hh, w2, col) in enumerate(((130, 260, 900, (142, 184, 160)), (960, 320, 980, (128, 174, 150)), (540, 170, 1300, (112, 164, 130)))):
        m = skia.Path(); m.moveTo(x - w2 / 2, y + 20); m.cubicTo(x - w2 * 0.25, y - hh, x + w2 * 0.2, y - hh * 1.1, x + w2 / 2, y + 20); m.close()
        c.drawPath(m, P(col))
    c.drawRect(skia.Rect.MakeLTRB(-200, y - 2, W + 200, y + 40), P((112, 164, 130)))
    ps = [(170, 0, 0.9), (400, -46, 0.72), (690, -50, 0.74), (920, 0, 0.92)]
    if dense:
        ps = [(60, -40, 0.7), (250, -76, 0.62), (440, -92, 0.6), (640, -92, 0.6), (830, -76, 0.62), (1020, -40, 0.7), (140, 40, 0.95), (360, 10, 0.85), (730, 10, 0.85), (950, 40, 0.95)]
    for k, (x, dy, s) in enumerate(ps):
        pavilion(c, x, y + 40 + dy, s, t, lit, k * 1.3)
    lin(c, (-200, y + 30, W + 200, H + 200), [(0, (112, 170, 104)), (0.35, (74, 134, 82)), (1, (28, 70, 52))])
    rv = skia.Path(); rv.moveTo(520, y + 30); rv.cubicTo(430, y + 170, 700, y + 260, 520, y + 420); rv.cubicTo(400, y + 560, 520, y + 700, 330, H + 200)
    rv.lineTo(840, H + 200); rv.cubicTo(780, y + 700, 680, y + 560, 700, y + 420); rv.cubicTo(800, y + 260, 480, y + 170, 560, y + 30); rv.close()
    c.save(); c.clipPath(rv, skia.ClipOp.kIntersect, True)
    lin(c, (0, y + 30, W, H + 200), [(0, (255, 244, 210)), (0.3, (150, 214, 220)), (1, (50, 120, 150))])
    for k in range(34):
        yy = y + 40 + ((k * 47 + t * 40) % (H - y + 120)); xx = 560 + 130 * math.sin(k * 1.9)
        c.drawLine(xx - 46, yy, xx + 46, yy, P((255, 255, 240), 0.45, stroke=3 + 3 * (yy - y) / 700))
    c.restore()
    for x, dy, s, ph in ((70, 190, 0.9, 0), (1000, 210, 1.0, 1), (250, 330, 1.05, 2), (900, 420, 1.25, 3), (120, 560, 1.5, 4)):
        tree(c, x, y + dy, s, t, ph)


def arch(x, base, w, h):
    p = skia.Path(); p.moveTo(x - w / 2, base); p.lineTo(x - w / 2, base - h * 0.58); p.cubicTo(x - w / 2, base - h * 0.84, x - w * 0.16, base - h * 0.92, x, base - h)
    p.cubicTo(x + w * 0.16, base - h * 0.92, x + w / 2, base - h * 0.84, x + w / 2, base - h * 0.58); p.lineTo(x + w / 2, base); p.close()
    return p


def gate(c, x, base, s, t, op=1.0, glow=1.0, lit=1.0, dense=False, gy=1180):
    """A tall pearl and gold gate with the garden seen through it; op opens the two leaves."""
    w, h = 460 * s, 820 * s
    radial(c, x, base - h * 0.5, 900 * s, (255, 226, 160), 0.55 * glow)
    o = arch(x, base, w * 1.42, h * 1.2)
    q = skia.Paint(AntiAlias=True)
    q.setShader(skia.GradientShader.MakeLinear([skia.Point(x - w * 0.7, base - h), skia.Point(x + w * 0.7, base)], [skia.Color(250, 240, 218), skia.Color(214, 190, 150), skia.Color(150, 118, 86)], [0, 0.5, 1]))
    c.drawPath(o, q); c.drawPath(o, P((226, 182, 96), 1, stroke=10 * s))
    c.drawPath(arch(x, base, w * 1.2, h * 1.1), P((200, 152, 72), 1, stroke=7 * s))
    for k in range(13):                                                        # small gold stars around the arch
        an = math.pi * (0.02 + 0.96 * k / 12)
        star_orn(c, x - math.cos(an) * w * 0.62, base - h * 0.62 - math.sin(an) * h * 0.4, 11 * s, t * 0.3 + k, 0.9)
    ip = arch(x, base, w, h)
    c.save(); c.clipPath(ip, skia.ClipOp.kIntersect, True)
    z = w / 760
    c.save(); c.translate(x, base - h * 0.36); c.scale(z, z); c.translate(-540, -gy)
    garden(c, t, lit, gy, dense)
    c.restore()
    radial(c, x, base - h * 0.45, h * 0.8, (255, 246, 210), 0.35 * glow)
    lw = w / 2 * (1 - op)
    if lw > 1:
        for sgn in (-1, 1):
            x0 = x + sgn * w / 2; x1 = x0 - sgn * lw
            r = skia.Rect.MakeLTRB(min(x0, x1), base - h, max(x0, x1), base)
            c.drawRect(r, P((190, 142, 74)))
            for k in range(1, 5):
                c.drawLine(r.left(), base - h * k / 5, r.right(), base - h * k / 5, P((120, 82, 40), 1, stroke=8 * s))
            c.drawLine(x1, base - h, x1, base, P((255, 236, 180), 1, stroke=6 * s))
    c.restore()
    c.drawPath(ip, P((236, 196, 110), 1, stroke=8 * s))
    for k in range(9):                                                         # light falling out over the ground
        c.drawLine(x + (k - 4) * w * 0.11, base, x + (k - 4) * w * 0.34, base + 520 * s, P((255, 232, 170), 0.10 * glow * max(op, 0.2), stroke=70 * s, blur=20 * s, blend=skia.BlendMode.kScreen))


def plain(c, t, y=1330, top=(12, 16, 48), low=(96, 82, 130), rgb=(86, 74, 104), st=0.9):
    lin(c, (-200, -200, W + 200, y), [(0, top), (0.6, mix(top, low, 0.45)), (1, low)])
    stars(c, t, st, y - 60)
    lin(c, (-200, y, W + 200, H + 200), [(0, rgb), (1, sh(rgb, 0.28))])
    for k in range(7):
        yy = y + 50 + k * k * 16; r = skia.Path(); r.moveTo(-200, yy); r.cubicTo(250, yy - 34 - k * 4, 700, yy + 34, W + 200, yy - 14)
        c.drawPath(r, P(sh(rgb, 1.28), 0.25, stroke=4 + k))


def trail(c, pts, k, a=1.0, rgb=(34, 26, 44)):
    """A drag trail in the sand along a curve, growing with k; the only trace of the man."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    n = 34
    for j in range(n):
        q = j / (n - 1)
        if q > k:
            break
        m = 1 - q
        x = m ** 3 * x0 + 3 * m * m * q * x1 + 3 * m * q * q * x2 + q ** 3 * x3; y = m ** 3 * y0 + 3 * m * m * q * y1 + 3 * m * q * q * y2 + q ** 3 * y3
        s = 0.35 + 1.0 * clamp((y - 1300) / 560)
        for sg in (-1, 1):
            c.drawOval(skia.Rect.MakeXYWH(x + sg * 22 * s - 15 * s, y + (6 if (j + (sg > 0)) % 2 else -6) * s - 7 * s, 30 * s, 13 * s), P(rgb, 0.75 * a))
            c.drawOval(skia.Rect.MakeXYWH(x + sg * 22 * s - 15 * s, y + (6 if (j + (sg > 0)) % 2 else -6) * s + 3 * s, 30 * s, 5 * s), P((255, 230, 190), 0.28 * a))


LANDS = [(-0.45, -0.35, 0.42, 0.30), (-0.2, -0.05, 0.26, 0.2), (0.35, 0.1, 0.36, 0.42), (0.1, 0.62, 0.3, 0.16), (-0.6, 0.4, 0.22, 0.24), (0.5, -0.55, 0.3, 0.16)]


def world(c, x, y, r, t, a=1.0, ph=0.0, tint=(34, 104, 158)):
    """A small bright world with seas, green lands and cloud."""
    if a <= 0 or r <= 1:
        return
    radial(c, x, y, r * 1.9, (170, 220, 255), 0.45 * a)
    c.saveLayerAlpha(None, int(255 * clamp(a)))
    p = skia.Path(); p.addCircle(x, y, r); c.clipPath(p, skia.ClipOp.kIntersect, True)
    c.drawCircle(x, y, r, P(tint))
    off = ((t * 0.10 + ph) % 1.0) * 2.4
    for u0, v, w2, h2 in LANDS:
        for wr in (-2.4, 0, 2.4):
            lx = x + (u0 + off + wr) * r
            if abs(lx - x) < r * 1.6:
                for q in range(4):
                    c.drawOval(skia.Rect.MakeXYWH(lx - w2 * r * (0.8 - 0.12 * q) + q * 0.09 * r, y + (v - h2 * 0.6 + 0.12 * q) * r, w2 * r * 1.3, h2 * r * 0.9), P(mix((78, 148, 84), (206, 178, 116), (q % 3) / 3), blur=max(0.5, r * 0.035)))
    for k in range(4):
        yy = y + (-0.6 + 0.4 * k) * r; xx = x + (((t * 0.16 + k * 0.6 + ph) % 2.6) - 1.3) * r
        c.drawOval(skia.Rect.MakeXYWH(xx - r * 0.4, yy, r * 0.8, r * 0.1), P((255, 255, 255), 0.6, blur=r * 0.03))
    q = skia.Paint(AntiAlias=True)
    q.setShader(skia.GradientShader.MakeRadial(skia.Point(x - r * 0.4, y - r * 0.45), r * 1.7, [skia.Color(255, 255, 240, 80), skia.Color(0, 0, 0, 0), skia.Color(4, 6, 30, 215)], [0, 0.4, 1]))
    c.drawCircle(x, y, r, q)
    c.restore()
    c.drawCircle(x, y, r, P((190, 230, 255), 0.6 * a, stroke=max(2, r * 0.025)))


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    c.save(); cam(c, 1.02 + 0.20 * ease(u), 0, 60 * u, 1.0)
    plain(c, t)
    gate(c, 540, 1420, 0.72, t, op=0.12 + 0.55 * ease(clamp(u * 1.3)), glow=0.9)
    c.restore()
    motes(c, t, (255, 226, 170), a=0.6)
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        veil(c, int(190 * a))
        star_orn(c, 540, 150, 40, t, a)
        text(c, "SIRAH SHORTS SPECIAL", 540, 250, 40, TF_SANS, GOLD, a, 0.24)
    veil(c, int(150 * (1 - a)))
    big(c, t, 0.0 - 0.4, wt(1, "Prophet") - 0.5, "THE LAST TO", "ENTER PARADISE", s1=110, s2=134)
    big(c, t, wt(1, "Prophet") - 0.4, None, "WHO WILL", "IT BE?", s1=120, s2=150)
    K.label(c, BUK, t, 3.1, B[1] + 0.2)


def s2_out(c, t, u):
    c.save(); cam(c, 1.10, 130 - 210 * ease(u), 0, 1.0)
    plain(c, t, 1330, (10, 10, 30), (74, 52, 84), (78, 58, 72), 0.6)
    fl = 0.8 + 0.12 * math.sin(t * 5.1) + 0.08 * math.sin(t * 8.7)              # only a far glow, behind dark hills
    radial(c, 40, 1330, 760, (255, 110, 40), 0.75 * fl, sy=0.7)
    radial(c, 40, 1330, 380, (255, 190, 90), 0.55 * fl, sy=0.6)
    for k in range(26):
        q = (t * 0.22 + k * 0.137) % 1.0
        c.drawCircle(20 + 210 * math.sin(k * 2.3) + 40 * math.sin(t + k), 1310 - 520 * q, 4 * (1 - q) + 1, P((255, 170, 80), (1 - q) * 0.9))
    for x, w2, h2, k in ((-60, 760, 190, 0.5), (300, 620, 130, 0.65)):
        m = skia.Path(); m.moveTo(x - w2 / 2, 1345); m.lineTo(x - w2 * 0.2, 1345 - h2 * 0.8); m.lineTo(x, 1345 - h2); m.lineTo(x + w2 * 0.22, 1345 - h2 * 0.5); m.lineTo(x + w2 / 2, 1345); m.close()
        c.drawPath(m, P(sh((52, 32, 44), k)))
    radial(c, 1080, 1330, 520, (255, 232, 180), 0.4 * ease(u), sy=0.6)
    trail(c, ((210, 1370), (420, 1520), (520, 1640), (860, 1700)), 0.12 + 0.88 * ease(u))
    c.restore()
    veil(c, 170)
    big(c, t, L[2], None, "OUT OF", "THE FIRE", w1=wt(2, "Fire") - 0.6, s1=120, s2=150)
    K.label(c, BUK, t, B[1] + 0.3, B[2] + 0.2)


def s3_go(c, t, u):
    c.save(); cam(c, 1.02 + 0.10 * ease(u), 0, 30 * u, 1.0)
    plain(c, t, 1330, (16, 24, 62), (128, 110, 150), (104, 88, 112), 0.8)
    trail(c, ((330, 1860), (380, 1680), (640, 1600), (590, 1450)), ease(u) * 0.75, rgb=(48, 38, 58))
    gate(c, 590, 1400, 0.42, t, op=0.2 + 0.8 * ease(clamp((t - wt(3, "Go")) / 1.2)), glow=0.7 + 0.5 * ease(u))
    c.restore()
    motes(c, t, (255, 232, 180), a=0.5)
    veil(c, 180)
    big(c, t, wt(3, "Go") - 0.1, None, "GO AND ENTER", "PARADISE", w1=wt(3, "Paradise") - 0.3, s1=120, s2=150)
    K.label(c, BUK, t, B[2] + 0.3, B[3] + 0.2)


def s4_full(c, t, u):
    c.save(); cam(c, 1.0 + 0.26 * ease(u), 0, 70 * u, 1.0)
    plain(c, t, 1330, (24, 34, 74), (150, 130, 160), (118, 100, 118), 0.6)
    lit = ease(clamp((t - wt(4, "seem")) / 1.6))
    gate(c, 540, 1690, 1.0, t, op=1.0, glow=1.0, lit=0.25 + 0.75 * lit, dense=True)
    c.restore()
    motes(c, t, (255, 236, 190), a=0.6)
    veil(c, 215)
    big(c, t, wt(4, "seem"), None, "IT SEEMS", "ALREADY FULL", w1=wt(4, "already") - 0.1, s1=120, s2=140)
    K.label(c, BUK, t, B[3] + 0.3, B[4] + 0.2)


def s5_return(c, t, u):
    c.save(); cam(c, 1.14 - 0.10 * ease(u), 0, 0, 1.0)
    plain(c, t, 1330, (10, 16, 46), (96, 86, 134), (86, 74, 104), 1.0)
    gate(c, 800, 1370, 0.30, t, op=1.0, glow=0.7)
    trail(c, ((800, 1390), (840, 1560), (330, 1540), (260, 1860)), ease(clamp(u * 1.4)))
    c.restore()
    motes(c, t, (210, 214, 255), a=0.4)
    veil(c, 170)
    big(c, t, wt(5, "O") - 0.1, None, "O LORD, I HAVE", "FOUND IT FULL", w1=wt(5, "found") - 0.1, s1=112, s2=136)
    K.label(c, BUK, t, B[4] + 0.3, B[5] + 0.2)


def s6_worlds(c, t, u):
    tw, tt = wt(6, "equals"), wt(6, "ten")
    g = ease(clamp((t - tw + 0.9) / 1.4)); m = ease(clamp((t - tt + 0.2) / 1.6))
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 0, 1.0)
    lin(c, (-100, -100, W + 100, H + 100), [(0, (8, 12, 44)), (0.55, (40, 40, 96)), (1, (120, 86, 120))])
    for x, y, r, ph in K.STARS:
        c.drawCircle(x, y * 1.72, r, P((255, 250, 235), 0.55 + 0.45 * math.sin(t * 2 + ph)))
    radial(c, 540, 1240, 900, (255, 220, 160), 0.35 + 0.25 * m)
    if g < 1:                                                                  # the open gate first, then the gift
        c.saveLayerAlpha(None, int(255 * (1 - g)))
        gate(c, 540, 1600, 0.80 + 0.1 * u, t, op=1.0, glow=0.9)
        c.restore()
    for k in range(10):
        q = ease(clamp((t - tt + 0.1 - 0.11 * k) / 0.7))
        an = -math.pi / 2 + k * math.tau / 10 + 0.10 * (t - tt)
        world(c, 540 + math.cos(an) * 372 * q, 1240 + math.sin(an) * 430 * q, 92 * q, t, q, ph=k * 0.23, tint=mix((34, 104, 158), (60, 90, 150), (k % 3) / 2))
    world(c, 540, 1240, 300 * g * (1 - 0.32 * m), t, g)
    c.restore()
    motes(c, t, (255, 236, 190), a=0.7)
    veil(c, 160)
    big(c, t, wt(6, "Go") - 0.1, wt(6, "You") - 0.2, "GO AND ENTER", "PARADISE", s1=120, s2=150)
    big(c, t, tw - 0.1, tt - 0.2, "WHAT EQUALS", "THE WORLD", w1=wt(6, "world") - 0.2, s1=120, s2=150)
    big(c, t, tt - 0.05, None, "AND TEN TIMES", "AS MUCH", w1=wt(6, "much") - 0.3, s1=120, s2=150)
    K.label(c, BUK, t, B[5] + 0.3, B[6] + 0.2)


def s7_king(c, t, u):
    c.save(); cam(c, 1.02 + 0.10 * ease(u), 0, 40 * u, 1.0)
    plain(c, t, 1440, (8, 14, 50), (134, 110, 156), (86, 74, 104), 1.0)
    b = skia.Path(); b.moveTo(-200, 1240); b.cubicTo(300, 900, 700, 1000, 1280, 500)
    c.drawPath(b, P((180, 180, 240), 0.20, stroke=230, blur=70, blend=skia.BlendMode.kScreen)); c.drawPath(b, P((255, 230, 210), 0.16, stroke=90, blur=36, blend=skia.BlendMode.kScreen))
    r = np.random.default_rng(12)
    for k in range(150):
        q = r.uniform(0, 1); x = -100 + 1280 * q; y = 1200 - 260 * math.sin(q * 1.7) - 330 * q * q + r.normal(0, 60)
        c.drawCircle(x, y, r.uniform(0.8, 2.6), P((255, 246, 230), 0.4 + 0.5 * math.sin(t * 2.4 + k)))
    gate(c, 250, 1475, 0.26, t, op=1.0, glow=0.9)
    trail(c, ((560, 1880), (600, 1720), (420, 1600), (270, 1490)), 1.0)
    for j in range(2):
        q = ((t - B[6]) * 0.55 + j * 0.5) % 1.0
        sx, sy = 980 - 520 * q - 120 * j, 640 + 170 * q + 200 * j
        c.drawLine(sx, sy, sx + 130, sy - 42, P((255, 250, 230), 0.8 * math.sin(math.pi * q), stroke=4))
    c.restore()
    veil(c, 150)
    big(c, t, wt(7, "Do") - 0.1, wt(7, "though") - 0.05, "DO YOU", "MOCK ME?", w1=wt(7, "mock") - 0.1, s1=130, s2=150)
    big(c, t, wt(7, "though"), None, "THOUGH YOU ARE", "THE KING?", w1=wt(7, "King") - 0.3, s1=112, s2=150)
    K.label(c, BUK, t, B[6] + 0.3, B[7] + 0.2)


def s8_smile(c, t, u):
    """A simple room in Madinah at sunrise, empty: the light grows through the window."""
    g = ease(clamp((t - wt(8, "smile") + 0.4) / 2.2))
    room(c, t, 0.75 - 0.6 * g)
    c.save(); cam(c, 1.02 + 0.10 * ease(u), 0, 20 * u, 1.0)
    win = arch(540, 1230, 420, 500)
    c.save(); c.clipPath(win, skia.ClipOp.kIntersect, True)
    lin(c, (300, 700, 780, 1240), [(0, mix((40, 50, 100), (120, 170, 210), g)), (0.7, mix((150, 100, 110), (255, 214, 140), g)), (1, (255, 232, 180))])
    radial(c, 540, 1200 - 170 * g, 360, (255, 240, 190), 0.4 + 0.6 * g); c.drawCircle(540, 1210 - 170 * g, 54, P((255, 248, 214)))
    houses(c, 1236, t, 0.0, seed=9)
    palm(c, 392, 1250, 300, (44, 56, 34), t, 0.4); palm(c, 700, 1250, 250, (44, 56, 34), t, 1.6)
    c.restore()
    c.drawPath(win, P((62, 40, 28), 1, stroke=26)); c.drawPath(win, P((206, 160, 96), 0.6, stroke=6))
    table(c, 1400, 0.4 * (1 - g))
    ray = skia.Path(); ray.moveTo(340, 1230); ray.lineTo(740, 1230); ray.lineTo(980, H + 60); ray.lineTo(100, H + 60); ray.close()
    c.drawPath(ray, P((255, 226, 160), 0.10 + 0.24 * g, blur=30, blend=skia.BlendMode.kScreen))
    oil_lamp(c, 840, 1560, 1.0, t)
    bowl = skia.Path(); bowl.moveTo(180, 1530); bowl.quadTo(210, 1650, 330, 1650); bowl.quadTo(450, 1650, 480, 1530); bowl.close()
    for k in range(9):
        c.drawOval(skia.Rect.MakeXYWH(206 + (k % 5) * 50 + (18 if k > 4 else 0), 1500 - (26 if k > 4 else 0), 54, 38), P(sh((120, 62, 36), 0.85 + 0.08 * (k % 4))))
    c.drawPath(bowl, P((156, 104, 62))); c.drawPath(bowl, P((92, 58, 34), 1, stroke=5))
    c.restore()
    motes(c, t, (255, 224, 160), a=0.4 + 0.5 * g)
    veil(c, 190)
    big(c, t, wt(8, "Prophet") - 0.1, None, "THE PROPHET", "SMILED", w1=wt(8, "smile") - 0.1, s1=120, s2=156)
    K.label(c, BUK, t, B[7] + 0.3, B[8] + 0.2)


def s9_lowest(c, t, u):
    c.save(); cam(c, 1.22 - 0.16 * ease(u), 0, 30 - 60 * u, 1.0)
    garden(c, t, 1.0, 1180)
    for k in range(5):
        q = (t * 0.11 + k * 0.2) % 1.0; x = -80 + 1240 * q; y = 880 + 70 * math.sin(k * 2 + t * 0.6) - 60 * q; f = 16 * math.sin(t * 8 + k)
        b = skia.Path(); b.moveTo(x - 30, y - f); b.quadTo(x - 10, y - 8, x, y); b.quadTo(x + 10, y - 8, x + 30, y - f); b.quadTo(x + 8, y + 4, x, y + 9); b.quadTo(x - 8, y + 4, x - 30, y - f); b.close()
        c.drawPath(b, P((255, 252, 240)))
    c.restore()
    motes(c, t, (255, 244, 200), a=0.8)
    veil(c, 215)
    big(c, t, wt(9, "lowest") - 0.2, None, "THE LOWEST PLACE", "IN PARADISE", w1=wt(9, "place") + 0.1, s1=112, s2=150)
    K.label(c, BUK, t, B[8] + 0.3, B[9] + 0.2)


def s10_end(c, t, u):
    """Teaser: a laden ship on a dark sea and a great shape beneath it."""
    c.save(); cam(c, 1.02 + 0.08 * ease(u), 0, 0, 1.0)
    lin(c, (-100, -100, W + 100, 1240), [(0, (8, 12, 34)), (0.7, (38, 52, 88)), (1, (84, 104, 130))])
    stars(c, t, 0.5, 900)
    radial(c, 800, 900, 420, (200, 214, 240), 0.35); c.drawCircle(800, 900, 50, P((236, 240, 250)))
    rk = 5 * math.sin(t * 1.3); yb = 1180 + 14 * math.sin(t * 1.3 + 1)
    c.save(); c.translate(430, yb); c.rotate(rk)
    c.drawLine(0, 0, 0, -330, P((70, 48, 34), 1, stroke=14))
    sl = skia.Path(); sl.moveTo(10, -320); sl.quadTo(190, -210, 14, -70); sl.close(); c.drawPath(sl, P((226, 208, 172)))
    s2 = skia.Path(); s2.moveTo(-10, -290); s2.quadTo(-130, -190, -12, -90); s2.close(); c.drawPath(s2, P((198, 178, 144)))
    for k in range(5):
        c.drawRect(skia.Rect.MakeXYWH(-150 + k * 60, -36 - (20 if k % 2 else 0), 52, 60), P(sh((150, 104, 62), 0.8 + 0.1 * (k % 3))))
    hl = skia.Path(); hl.moveTo(-240, -20); hl.quadTo(-200, 90, -90, 96); hl.lineTo(110, 96); hl.quadTo(210, 80, 250, -34); hl.quadTo(0, 30, -240, -20); hl.close()
    c.drawPath(hl, P((96, 62, 40))); c.drawPath(hl, P((52, 34, 24), 1, stroke=6))
    c.restore()
    lin(c, (-100, 1230, W + 100, H + 100), [(0, (40, 78, 108)), (0.3, (18, 46, 78)), (1, (4, 12, 30))])
    x = 1180 - 760 * ease(u); y = 1560 + 20 * math.sin(t * 0.9)                # the fish: one long dark shape
    f = skia.Path(); f.moveTo(x - 360, y + 10); f.cubicTo(x - 330, y - 130, x + 40, y - 150, x + 330, y - 20 + 12 * math.sin(t * 2)); f.lineTo(x + 450, y - 100 + 26 * math.sin(t * 2))
    f.quadTo(x + 410, y, x + 460, y + 90 + 26 * math.sin(t * 2)); f.lineTo(x + 330, y + 14 + 12 * math.sin(t * 2)); f.cubicTo(x + 40, y + 130, x - 320, y + 130, x - 360, y + 10); f.close()
    radial(c, x, y, 560, (90, 150, 190), 0.35, sy=0.5)
    c.drawPath(f, P((10, 26, 48), 0.95)); c.drawPath(f, P((120, 170, 200), 0.35, stroke=4))
    c.drawCircle(x - 270, y - 24, 8, P((200, 224, 236), 0.8))
    for k in range(9):
        yy = 1236 + k * k * 9; w = skia.Path(); w.moveTo(-100, yy)
        for j in range(8):
            xx = -100 + j * 170 + 40 * math.sin(t * 0.8 + k); w.quadTo(xx + 42, yy - 16 - k, xx + 85, yy); w.quadTo(xx + 128, yy + 10, xx + 170, yy)
        c.drawPath(w, P((190, 220, 236), 0.30 - 0.02 * k, stroke=4))
    c.restore()
    tf = wt(10, "Follow")
    big(c, t, wt(10, "Prophet") - 0.1, tf - 0.4, "NEXT", "PROPHET YUNUS", s1=110, s2=140)
    d = ease(clamp((t - tf + 0.5) / 0.7))
    if d > 0:
        c.drawRect(skia.Rect.MakeWH(W, H), P((4, 8, 18), 0.72 * d))
        star_orn(c, 540, 900, 70, t, d)
        text(c, "PART 1", 540, 1170 + 30 * (1 - d), 230, TF_COND, GOLD, d, 0.05)
        f = skia.Font(TF_COND, 96)
        bw = sum(f.measureText(ch) + 0.06 * 96 for ch in "FOLLOW") + 50
        c.drawRect(skia.Rect.MakeXYWH(540 - bw / 2, 1232, bw * ease(clamp((t - tf) / 0.35)), 100), P(GOLD, d))
        text(c, "FOLLOW", 540, 1315, 96, TF_COND, (30, 22, 14), d * clamp((t - tf - 0.1) / 0.3), 0.06)
        text(c, "PROPHET YUNUS  ·  THE GREAT FISH  ·  NEXT", 540, 1420, 32, TF_SANS, CREAM, d * clamp((t - tf - 0.3) / 0.4), 0.16)


SCENES = [s1_hook, s2_out, s3_go, s4_full, s5_return, s6_worlds, s7_king, s8_smile, s9_lowest, s10_end]
exec(compile("def scene_img" + _SRC.split("def scene_img")[1], "debt_render", "exec"))
