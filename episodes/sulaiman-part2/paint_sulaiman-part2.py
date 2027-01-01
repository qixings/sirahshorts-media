"""Sulaiman Part 2, illustrated: The Bird That Was Missing (An-Naml 27:20-29).
No people drawn. Sulaiman (AS) is a glowing light only; the queen is only a palace and an empty throne,
her people are only the lamps and lit windows of a town.
  python3 paint_sulaiman-part2.py --probe 2,7,...      python3 paint_sulaiman-part2.py --out out/paint.mp4
"""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_S1 = (ROOT.parent / "sulaiman-part1/paint_sulaiman-part1.py").read_text()
exec(compile(_S1.split("\n# ------------------------------------------------------------- scenes")[0].replace("paint_sulaiman-part1.py", "paint_sulaiman-part2.py"), "sulaiman1_helpers", "exec"))

WTS = json.loads((ROOT / "word_times.txt").read_text())        # real start of every shown word


def w(i, k):
    """Film time of word k (from 0) of line i."""
    return WTS[str(i)][k]


T6 = w(6, 6) - 0.15                                            # "She has been given..."
B = [0.0] + [L[i] - 0.15 for i in (2, 3, 4, 5, 6)] + [T6] + [L[i] - 0.15 for i in (7, 8, 9, 10, 11)] + [DUR]
HOOP = (222, 152, 96); INK = (34, 26, 34); BONE = (250, 240, 220)


# ------------------------------------------------------------- pieces
def crest(c, x, y, s, up, a=1.0):
    """The hoopoe's fan of feathers, each with a dark tip. up: 0 folded back, 1 open."""
    for k in range(7):
        ang = math.radians(lerp(196 + k * 3, 186 + k * 18, up)); ln = (64 + 10 * math.sin(k * 0.55)) * s
        ex, ey = x + math.cos(ang) * ln, y + math.sin(ang) * ln; mx, my = x + math.cos(ang) * ln * 0.86, y + math.sin(ang) * ln * 0.86
        c.drawLine(x, y, ex, ey, P(mix(HOOP, (255, 214, 150), 0.25 if k % 2 else 0.0), a, stroke=12 * s)); c.drawLine(mx, my, ex, ey, P(INK, a, stroke=10 * s))


def bill(c, x, y, s, a=1.0):
    p = skia.Path(); p.moveTo(x, y - 7 * s); p.quadTo(x + 42 * s, y - 4 * s, x + 74 * s, y + 20 * s); p.quadTo(x + 38 * s, y + 10 * s, x, y + 7 * s); p.close(); c.drawPath(p, P((70, 54, 52), a))


def barred(c, path, a, n, box):
    """A dark wing crossed by pale bars."""
    x0, y0, x1, y1 = box; c.drawPath(path, P(INK, a)); c.save(); c.clipPath(path, skia.ClipOp.kIntersect, True)
    for k in range(n):
        f = (k + 0.5) / n; yy = lerp(y0, y1, f); c.drawLine(x0, yy, x1, yy + 10, P(BONE, a, stroke=abs(y1 - y0) / n * 0.42))
    c.restore()


def hoop_fly(c, x, y, s, t, face=1, a=1.0, rate=8.5, letter=0.0, rot=-6):
    """The hoopoe in flight; letter > 0 lets it carry a small rolled letter."""
    f = math.sin(t * rate)
    c.save(); c.translate(x, y + 7 * s * math.cos(t * rate)); c.scale(s * face, s); c.rotate(rot)
    far = skia.Path(); far.moveTo(-14, -8); far.cubicTo(-30, -60 * f - 20, -60, -120 * f - 10, -34, -138 * f - 8); far.cubicTo(10, -128 * f, 30, -60 * f, 24, -6); far.close(); barred(c, far, 0.85 * a, 5, (-90, -138 * f - 8, 50, -8))
    tail = skia.Path(); tail.moveTo(-44, -6); tail.lineTo(-124, -14); tail.lineTo(-120, 16); tail.lineTo(-42, 12); tail.close(); c.drawPath(tail, P(INK, a)); c.drawLine(-92, -12, -90, 14, P(BONE, a, stroke=12))
    c.drawOval(skia.Rect.MakeLTRB(-58, -22, 46, 24), P(HOOP, a)); c.drawOval(skia.Rect.MakeLTRB(-40, 2, 34, 25), P(mix(HOOP, BONE, 0.55), 0.8 * a))
    crest(c, 50, -20, 0.86, 0.35 + 0.12 * math.sin(t * 2), a); c.drawCircle(54, -15, 19, P(HOOP, a)); bill(c, 69, -15, 0.8, a); c.drawCircle(60, -18, 3.6, P(INK, a))
    near = skia.Path(); near.moveTo(-26, -2); near.cubicTo(-58, -60 * f, -100, -130 * f, -66, -154 * f); near.cubicTo(-10, -146 * f, 34, -70 * f, 30, 0); near.close(); barred(c, near, a, 6, (-120, -154 * f, 60, 0))
    if letter > 0:
        roll(c, 126, 16, 0.42, letter * a, 12)
    c.restore()


def hoop_stand(c, x, base, s, t, face=1, a=1.0, up=1.0):
    """The hoopoe standing, its crest open when it speaks."""
    bob = 4 * math.sin(t * 2.6)
    c.save(); c.translate(x, base); c.scale(s * face, s)
    for dx in (-6, 12):
        c.drawLine(dx, -34, dx + 2, 0, P((96, 74, 70), a, stroke=6))
    tail = skia.Path(); tail.moveTo(-40, -60); tail.lineTo(-122, -14); tail.lineTo(-108, 6); tail.lineTo(-26, -40); tail.close(); c.drawPath(tail, P(INK, a)); c.drawLine(-92, -32, -78, -12, P(BONE, a, stroke=11))
    c.save(); c.rotate(-26); c.drawOval(skia.Rect.MakeLTRB(-38, -92, 74, -26), P(HOOP, a)); c.drawOval(skia.Rect.MakeLTRB(6, -72, 72, -28), P(mix(HOOP, BONE, 0.5), 0.7 * a, blur=5)); c.restore()
    crest(c, 36, -122 + bob, 1.0, up, a); c.drawCircle(42, -116 + bob, 23, P(HOOP, a)); bill(c, 60, -116 + bob, 1.0, a); c.drawCircle(50, -121 + bob, 4.4, P(INK, a)); c.drawCircle(51.4, -122.4 + bob, 1.5, P((255, 255, 255), a))
    wg = skia.Path(); wg.moveTo(22, -84); wg.cubicTo(-20, -100, -66, -62, -88, -22); wg.cubicTo(-40, -18, 16, -34, 22, -84); wg.close(); barred(c, wg, a, 5, (-100, -94, 40, -18))
    c.restore()


def roll(c, x, y, s, a=1.0, rot=0.0, glow=0.0):
    """A rolled letter, tied and sealed. Nothing readable on it."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    if glow > 0:
        radial(c, 0, 0, 330, (255, 226, 160), 0.6 * glow * a)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-130, -34, 130, 34), 30, 30), P((240, 222, 180), a)); c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-130, 6, 130, 34), 16, 16), P((196, 168, 120), 0.7 * a))
    for sx in (-1, 1):
        c.drawOval(skia.Rect.MakeLTRB(sx * 126 - 13, -32, sx * 126 + 13, 32), P((214, 188, 140), a)); c.drawOval(skia.Rect.MakeLTRB(sx * 126 - 6, -18, sx * 126 + 6, 18), P((150, 118, 80), a))
    c.drawRect(skia.Rect.MakeLTRB(-12, -36, 12, 36), P((150, 52, 48), a)); c.drawCircle(0, 0, 25, P((176, 54, 48), a)); c.drawCircle(0, 0, 15, P((214, 96, 80), a, stroke=4)); c.restore()


def branch(c, x0, y0, x1, y1, rgb=(74, 52, 42), wd=26, leaves=True, t=0.0):
    p = skia.Path(); p.moveTo(x0, y0); p.quadTo((x0 + x1) / 2, min(y0, y1) - 26, x1, y1); c.drawPath(p, P(rgb, 1, stroke=wd)); c.drawPath(p, P(mix(rgb, (255, 220, 160), 0.25), 0.8, stroke=wd * 0.25))
    for k in range(5 if leaves else 0):
        f = 0.15 + k * 0.17; x = lerp(x0, x1, f); y = lerp(y0, y1, f) - 20; sw = 5 * math.sin(t * 1.5 + k)
        c.save(); c.translate(x, y); c.rotate(-50 + 24 * (k % 3) + sw); c.drawOval(skia.Rect.MakeLTRB(0, -11, 62, 11), P(mix((92, 124, 66), (220, 210, 120), (k % 3) / 7))); c.restore()


def calls(c, x0, y0, x1, y1, t, a, n=4):
    """The bird's words crossing over to the light."""
    for k in range(n):
        q = (t * 0.5 + k / n) % 1; x, y = lerp(x0, x1, q), lerp(y0, y1, q); r = 16 + 16 * math.sin(math.pi * q)
        c.drawCircle(x, y, 7, P((255, 246, 214), a * math.sin(math.pi * q))); c.drawCircle(x, y, r, P((255, 246, 214), 0.5 * a * math.sin(math.pi * q), stroke=4))


def sheba(c, t, base, s=1.0, a=1.0, glow=1.0, rgb=(176, 120, 88)):
    """A rich town of tall houses climbing to one palace with a dome and columns."""
    c.save(); c.translate(540, base); c.scale(s, s)
    town(c, -150, t, 0.8, a, mix(rgb, (230, 180, 150), 0.35), -470, 470, 8, 0.8 * glow)
    c.drawRect(skia.Rect.MakeLTRB(-215, -420, 215, 0), P(mix(rgb, (255, 226, 170), 0.35), a)); c.drawRect(skia.Rect.MakeLTRB(-240, -446, 240, -412), P(GOLD, a))
    d = skia.Path(); d.addArc(skia.Rect.MakeLTRB(-120, -560, 120, -330), 180, 180); d.close(); c.drawPath(d, P((226, 176, 96), a)); c.drawCircle(0, -572, 15, P(GOLD, a))
    for k in range(5):
        column(c, -172 + k * 86, -410, -40, 34, t, 1.0)
    for k in range(4):
        q = skia.Rect.MakeLTRB(-129 + k * 86 - 20, -270, -129 + k * 86 + 20, -60); c.drawRRect(skia.RRect.MakeRectXY(q, 20, 20), P((255, 208, 130), a * (0.75 + 0.2 * math.sin(t * 3 + k)) * glow))
    radial(c, 0, -190, 420, (255, 200, 120), 0.4 * glow * a)
    town(c, 20, t, 1.0, a, rgb, -640, 640, 12, glow); c.restore()


def cloud(c, x, y, s, rgb, a):
    for dx, dy, r in ((-150, 20, 130), (-50, -30, 170), (70, -10, 160), (170, 30, 120)):
        c.drawCircle(x + dx * s, y + dy * s, r * s, P(rgb, a, blur=34 * s))


def great_throne(c, x, base, s, t, g):
    """A great empty throne: steps, tall back, gold and gems."""
    c.save(); c.translate(x, base); c.scale(s, s); radial(c, 0, -330, 620, (255, 206, 120), 0.6 * g)
    for k in range(4):
        ww = 400 - k * 52; c.drawRect(skia.Rect.MakeLTRB(-ww, -34 * (k + 1), ww, -34 * k), P(mix((118, 72, 62), (236, 190, 120), k / 5))); c.drawLine(-ww, -34 * (k + 1), ww, -34 * (k + 1), P(GOLD, 0.9, stroke=5))
    b = skia.Path(); b.moveTo(-170, -136); b.lineTo(-170, -560); b.quadTo(-160, -690, 0, -740); b.quadTo(160, -690, 170, -560); b.lineTo(170, -136); b.close()
    pt = skia.Paint(AntiAlias=True); pt.setShader(skia.GradientShader.MakeLinear([skia.Point(-170, 0), skia.Point(170, 0)], [skia.Color(150, 98, 46), skia.Color(244, 204, 120), skia.Color(140, 88, 42)], [0, 0.42, 1])); c.drawPath(b, pt)
    b = skia.Path(); b.moveTo(-126, -250); b.lineTo(-126, -550); b.quadTo(-116, -640, 0, -680); b.quadTo(116, -640, 126, -550); b.lineTo(126, -250); b.close(); c.drawPath(b, P((126, 34, 52)))
    for k in range(3):
        star_orn(c, 0, -570 + k * 100, 30, t + k, 0.9)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(-190, -270, 190, -200), 22, 22), P((158, 46, 62))); c.drawRect(skia.Rect.MakeLTRB(-180, -204, 180, -136), P((196, 148, 78)))
    for sx in (-1, 1):
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeLTRB(sx * 205 - 30, -370, sx * 205 + 30, -136), 18, 18), P((214, 168, 90))); c.drawCircle(sx * 205, -384, 36, P(GOLD)); c.drawCircle(sx * 170, -600, 20, P(GOLD))
    for k, (gx, gy, cc) in enumerate(((0, -712, (90, 190, 200)), (-148, -460, (200, 70, 80)), (148, -460, (200, 70, 80)), (-148, -330, (90, 190, 130)), (148, -330, (90, 190, 130)), (-205, -384, (90, 190, 200)), (205, -384, (90, 190, 200)))):
        c.drawCircle(gx, gy, 12, P(cc)); tw = max(0, math.sin(t * 2.6 + k * 1.7)) ** 3 * g
        for dx, dy in ((34, 0), (0, 34)):
            c.drawLine(gx - dx * tw, gy - dy * tw, gx + dx * tw, gy + dy * tw, P((255, 250, 226), tw, stroke=4))
    c.restore()


def shine_hall(c, t, g=1.0, top=(44, 26, 52), bot=(112, 70, 62)):
    """A wide palace hall: tall columns, hanging lamps and a polished floor."""
    lin(c, (-120, -120, W + 120, H + 120), [(0, top), (1, bot)]); radial(c, 540, 1150, 800, (255, 190, 110), 0.35 * g)
    for x, s, sh in ((330, 62, 0.55), (750, 62, 0.55), (180, 92, 0.75), (900, 92, 0.75), (-10, 140, 0.95), (1090, 140, 0.95)):
        column(c, x, 620 - s * 2.2, 1500 + s * 1.4, s, t, sh)
    lin(c, (-120, 1560, W + 120, H + 160), [(0, (170, 116, 84)), (0.4, (116, 72, 62)), (1, (40, 24, 36))])
    for k in range(9):
        c.drawLine(540 + (k - 4) * 90, 1560, 540 + (k - 4) * 330, H + 100, P((240, 200, 140), 0.22, stroke=4))
    for k in range(4):
        yy = 1560 + 420 * ((k + 1) / 5) ** 1.7; c.drawLine(-120, yy, W + 120, yy, P((240, 200, 140), 0.2, stroke=4))


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    """One empty place in the ranks of birds, and then the hoopoe itself, flying home."""
    v = ease(u); tc = w(1, 4) - 0.25; g = ease(clamp((t - tc) / 1.5)); k = ease(clamp((t - 0.1) / 0.6))
    sky(c, (30, 44, 104), (176, 108, 124), (255, 200, 130), 1500); stars(c, t, 0.5, 600); sun(c, 800, 1500, 90, 0.9)
    c.save(); cam(c, 1.0 + 0.05 * v, 0, 0, 0.5); hills(c, 1560, (120, 80, 104), 130, 1.0); hills(c, 1690, (70, 48, 78), 110, 2.8); c.restore()
    c.save(); cam(c, 1.04 + 0.1 * v, 0, 30 * v, 1.0)
    hole = bird_rows(c, t, 880, 5, 6, 0.6, 1.0 - 0.72 * g, gap=(2, 3), dx=172, dy=130); x, y = hole
    radial(c, x, y, 200, (255, 220, 140), 0.7 * k * (1 - g)); pt = P(GOLD, k * (1 - 0.8 * g), stroke=7); pt.setPathEffect(skia.DashPathEffect.Make([18, 14], t * 26)); c.drawCircle(x, y, 76 + 5 * math.sin(t * 3), pt); c.restore()
    if g > 0:
        q = ease(clamp((t - tc) / 3.2)); bx, by = lerp(1250, 560, q), lerp(1380, 1110, q) - 90 * math.sin(math.pi * q); s = lerp(0.9, 2.7, q)
        radial(c, bx, by, 430, (255, 224, 150), 0.6 * g)
        for j in range(22):
            f = (t * 0.5 + j / 22) % 1; c.drawCircle(bx + 120 + 520 * f, by + 40 * math.sin(j * 2.4 + t) + 210 * f, 9 * (1 - f) + 2, P(WARM, 0.9 * g * (1 - f)))
        hoop_fly(c, bx, by + 14 * math.sin(t * 1.5), s, t, -1, 1.0, rate=8)
    motes(c, t, a=0.6); a = clamp((2.75 - t) / 0.4)
    if a > 0:
        lin(c, (0, 0, W, 560), [(0, (8, 6, 16, int(225 * a))), (1, (8, 6, 16, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24); text(c, "PROPHET SULAIMAN  ·  PART 2", 540, 230, 80, TF_COND, CREAM, a, 0.05)
    bigtext(c, t, 0.45, tc, "ONE BIRD", "WAS MISSING", s1=110, s2=150)
    bigtext(c, t, tc + 0.1, B[1] + 0.2, "IT CAME BACK", "WITH NEWS", s1=120, s2=210, c2=WARM); lab(c, NAML + "27:20-23", t, 2.9, B[1] + 0.2)


def s2_why(c, t, u):
    """The light passes over the perched birds, row by row, and stops at an empty perch."""
    v = ease(u); tq = w(2, 6) - 0.15; th = w(2, 12); sc = ease(clamp((t - B[1]) / (tq - B[1]))); g = ease(clamp((t - tq) / 0.8))
    sky(c, (26, 74, 112), (120, 164, 170), (246, 220, 170), 1500)
    c.save(); cam(c, 1.02 + 0.04 * v, 0, 0, 0.5); hills(c, 1480, (96, 134, 126), 150, 1.7); hills(c, 1600, (66, 100, 92), 100, 0.4); c.restore()
    c.save(); cam(c, 1.02 + 0.1 * v, 0, -10 * v, 1.0); ex, ey = 640, 1180
    for r, yy in enumerate((930, 1180, 1430)):
        branch(c, -80 if r % 2 else W + 80, yy + 26, W + 30 if r % 2 else -30, yy, wd=22, t=t)
        for k in range(5):
            x = 120 + k * 210 - 40 * (r % 2) + (0 if r % 2 else 20)
            if r == 1 and k == 3:
                ex, ey = x - 20, yy; continue
            percher(c, x, yy - 2, 0.9, t, k * 1.3 + r, COLS[(k + r * 2) % 4], 1 if (k + r) % 2 else -1, 1 - 0.45 * g)
    sx = 120 + 840 * (0.5 - 0.5 * math.cos(sc * math.pi * 3)); sy = lerp(880, 1400, sc); radial(c, lerp(sx, ex, g), lerp(sy, ey - 60, g), 300, (255, 232, 170), 0.75)
    pt = P(GOLD, g, stroke=7); pt.setPathEffect(skia.DashPathEffect.Make([18, 14], t * 26)); c.drawCircle(ex, ey - 66, 92 + 5 * math.sin(t * 3), pt)
    hilltop(c, 540, 2030, 1300, 300, (34, 52, 56)); rays(c, 540, 1690, 0.6, t, WARM); light(c, 540, 1690, 56, t, 1.15); motes(c, t, a=0.5); c.restore()      # Sulaiman (AS)
    lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[1] + 0.15, tq, "HE LOOKED", "OVER THE BIRDS", s1=120, s2=168)
    bigtext(c, t, tq + 0.05, B[2] + 0.2, "WHERE IS", "THE HOOPOE?", s1=120, s2=200, c2=WARM); lab(c, NAML + "27:20", t, B[1] + 0.2, B[2] + 0.2)


def s3_absent(c, t, u):
    """A bare empty perch under gathering clouds; one feather in the wind."""
    v = ease(u); tp = w(3, 4) - 0.1; g = ease(clamp((t - tp) / 1.4))
    sky(c, mix((52, 66, 100), (20, 20, 40), g), mix((140, 118, 130), (74, 54, 74), g), mix((220, 170, 140), (160, 92, 82), g), 1500)
    for k in range(9):
        cloud(c, (k * 211 + t * (26 + 5 * (k % 3))) % (W + 700) - 350, 760 + (k % 4) * 110, 1.0 + 0.2 * (k % 3), mix((110, 96, 116), (34, 28, 46), 0.3 + 0.7 * g), 0.55)
    c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.5); hills(c, 1500, (78, 58, 78), 150, 0.6); hills(c, 1640, (48, 36, 56), 110, 2.3); c.restore()
    c.save(); cam(c, 1.03 + 0.16 * v, 0, 0, 1.0); sw = 8 * math.sin(t * 2.1) * (0.5 + g)
    br = skia.Path(); br.moveTo(1180, 1960); br.cubicTo(1000, 1700, 960, 1500, 900, 1330 + sw); c.drawPath(br, P((38, 28, 38), 1, stroke=64)); branch(c, 950, 1420 + sw * 0.5, 170, 1330 + sw * 1.6, (44, 32, 42), 30, False, t); branch(c, 700, 1360 + sw, 520, 1170 + sw, (44, 32, 42), 15, False, t)
    branch(c, 920, 1380, 1130, 1130 + sw, (44, 32, 42), 22, False, t); radial(c, 400, 1260 + sw, 230, (255, 220, 150), 0.45)
    pt = P(GOLD, 0.9, stroke=6); pt.setPathEffect(skia.DashPathEffect.Make([18, 14], t * 26)); c.drawCircle(400, 1240 + sw, 92, pt)
    for k in range(3):
        q = (t * 0.2 + k * 0.37) % 1; c.save(); c.translate(lerp(-80, W + 80, q), 1050 + k * 190 + 90 * math.sin(q * 8 + k)); c.rotate(60 * math.sin(q * 9 + k)); fe = skia.Path(); fe.moveTo(-52, 0); fe.quadTo(0, -28, 52, 0); fe.quadTo(0, 20, -52, 0); fe.close(); c.drawPath(fe, P((232, 176, 122))); c.drawPath(skia.Path().addCircle(40, -1, 9), P(INK)); c.drawLine(-70, 2, 44, 0, P((90, 56, 44), 1, stroke=4)); c.restore()
    for k in range(16):
        q = (t * 0.9 + k * 0.23) % 1; yy = 800 + (k * 97) % 900; c.drawLine(lerp(-200, W + 200, q), yy, lerp(-200, W + 200, q) + 130, yy - 8, P((220, 210, 220), 0.22 * g * math.sin(math.pi * q), stroke=4))
    c.restore(); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[2] + 0.1, tp, "WITHOUT A", "CLEAR REASON", s1=120, s2=180)
    bigtext(c, t, tp + 0.05, B[3] + 0.2, "A SEVERE", "PUNISHMENT", s1=120, s2=200, c2=(244, 150, 110)); lab(c, NAML + "27:21", t, B[2] + 0.15, B[3] + 0.2)


def s4_return(c, t, u):
    """Sunrise: a speck over the hills grows into the hoopoe."""
    v = ease(u); q = ease(clamp(u * 1.05))
    sky(c, (48, 104, 156), (244, 184, 140), (255, 228, 160), 1480); sun(c, 540, 1380, 120, 1.0); sun_rays(c, 540, 1380, 0.5, t, n=9, ln=1400)
    cloud(c, 200 - 30 * u, 900, 0.8, (255, 214, 184), 0.6); cloud(c, 900 + 30 * u, 1060, 0.7, (255, 206, 176), 0.6)
    c.save(); cam(c, 1.0 + 0.08 * v, 0, 0, 0.7); hills(c, 1480, (170, 124, 116), 120, 1.1); hills(c, 1600, (116, 92, 98), 120, 2.5); hills(c, 1750, (62, 62, 76), 100, 0.3); c.restore()
    x = 540 + 250 * math.cos(u * 3.0) * (1 - q * 0.6); y = lerp(1330, 1180, q) + 20 * math.sin(t * 2); radial(c, x, y, 120 + 380 * q, (255, 236, 180), 0.6); hoop_fly(c, x, y, lerp(0.5, 3.2, q), t, 1, 1.0, rate=10); motes(c, t, a=0.8)
    lin(c, (0, 180, W, 760), [(0, (26, 44, 70, 0)), (0.45, (26, 44, 70, 165)), (1, (26, 44, 70, 0))]); bigtext(c, t, B[3] + 0.05, B[4] + 0.2, "THEN", "IT CAME BACK", s1=120, s2=190, c2=WARM); lab(c, NAML + "27:22", t, B[3] + 0.1, B[4] + 0.2)


def s5_news(c, t, u):
    """The hoopoe speaks to the light; behind them, a golden trail leads back to a far town."""
    v = ease(u); ts = w(5, 6) - 0.2; g = ease(clamp((t - ts) / 0.8))
    sky(c, (36, 92, 140), (222, 190, 160), (255, 232, 176), 1420); c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.5); hills(c, 1180, (176, 158, 164), 130, 0.4)
    c.save(); c.translate(800, 1120); c.scale(0.28, 0.28); c.translate(-540, 0); radial(c, 540, -200, 900, (255, 214, 140), 0.9 * g); sheba(c, t, 0, 1.0, 1.0, 0.5 + 0.5 * g); c.restore()
    hills(c, 1290, (150, 136, 118), 90, 1.9); hills(c, 1400, (112, 122, 88), 100, 0.3)
    for k in range(26):                                                         # the long way it came
        f = k / 25; x = 800 - 620 * f ** 1.2 + 110 * math.sin(f * 7); y = 1130 + 340 * f ** 1.5; c.drawCircle(x, y, 4 + 8 * f, P((255, 244, 196), clamp(g * 2.2 - f) * (0.65 + 0.35 * math.sin(t * 5 - k * 0.6))))
    c.restore(); c.save(); cam(c, 1.02 + 0.12 * v, 0, 0, 1.0)
    lin(c, (-120, 1520, W + 120, H + 140), [(0, (110, 128, 72)), (0.5, (76, 94, 56)), (1, (34, 46, 36))]); hilltop(c, 780, 2000, 1100, 330, (60, 78, 50)); rays(c, 780, 1580, 0.6, t, WARM); light(c, 780, 1580, 66, t, 1.15)      # Sulaiman (AS)
    branch(c, -80, 1720, 480, 1650, t=t); hoop_stand(c, 290, 1652, 2.0, t, 1, 1.0, 0.6 + 0.4 * math.sin(t * 3.2) ** 2); calls(c, 470, 1450, 700, 1560, t, 1.0); tufts(c, t, [(980, 1890, 1.5), (560, 1910, 1.2)]); motes(c, t, a=0.5); c.restore()
    lin(c, (0, 180, W, 760), [(0, (16, 40, 60, 0)), (0.45, (16, 40, 60, 165)), (1, (16, 40, 60, 0))])
    bigtext(c, t, B[4] + 0.1, ts + 0.9, "“I HAVE COME", "FROM SHEBA”", s1=120, s2=200); bigtext(c, t, ts + 0.95, B[5] + 0.2, "WITH", "CERTAIN NEWS", s1=120, s2=184, c2=WARM); lab(c, NAML + "27:22", t, B[4] + 0.15, B[5] + 0.2)


def s6_sheba(c, t, u):
    """The rich town of Sheba at golden hour, its palace above the roofs, water and palms before it."""
    v = ease(clamp(u * 1.0))
    sky(c, (44, 62, 130), (236, 148, 120), (255, 214, 140), 1260); sun(c, 200, 1000, 60, 0.9)
    c.save(); cam(c, 1.0 + 0.16 * v, 0, 0, 1.0); hills(c, 1200, (176, 112, 116), 170, 0.8); sheba(c, t, 1420, 1.0, 1.0, 1.0)
    for x, h, ph in ((60, 330, 0), (190, 250, 1), (900, 290, 2), (1030, 360, 3)):
        palm(c, x, 1480, h, (70, 66, 50), t, ph)
    lin(c, (-120, 1450, W + 120, H + 140), [(0, (226, 160, 120)), (0.3, (112, 108, 130)), (1, (26, 34, 66))]); K.water(c, 1460, t, 1.0, (255, 226, 170), 26, 90); radial(c, 540, 1560, 420, (255, 206, 130), 0.5, sy=0.6); tufts(c, t, [(40, 1900, 1.8), (980, 1910, 1.8)], rgb=(60, 84, 60)); c.restore()
    hoop_fly(c, lerp(1180, 620, v), 900 + 24 * math.sin(t * 2), 1.0, t, -1, 1.0); motes(c, t, a=0.6); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[5] + 0.1, B[6] + 0.2, "A WOMAN", "RULING THEM", s1=120, s2=190); lab(c, NAML + "27:23", t, B[5] + 0.15, B[6] + 0.2)


def s6_throne(c, t, u):
    """Inside the palace: treasures gleam, and the great throne stands empty in the light."""
    v = ease(u); tt = w(6, 12) - 0.15; g = ease(clamp((t - B[6]) / 1.4)); g2 = ease(clamp((t - tt) / 0.9))
    c.save(); cam(c, 1.0 + 0.1 * v + 0.05 * g2, 0, 30 * v, 1.0); shine_hall(c, t, g); great_throne(c, 540, 1660, 0.92 + 0.06 * g2, t, 0.5 + 0.5 * g2)
    if g2 > 0:
        spark_rings(c, 540, 1260, t, 0.8 * g2, r1=620)
    for x, y, s in ((170, 1760, 1.0), (910, 1770, 1.0), (60, 1880, 1.3), (1030, 1890, 1.3)):
        coins_pile(c, x, y, s, 1.0, t)
    motes(c, t, a=0.9); c.restore(); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[6] + 0.1, tt, "GIVEN OF", "ALL THINGS", s1=120, s2=210); bigtext(c, t, tt + 0.05, B[7] + 0.2, "AND", "A GREAT THRONE", s1=110, s2=170, c2=WARM); lab(c, NAML + "27:23", t, B[6] + 0.15, B[7] + 0.2)


def s7_sun(c, t, u):
    """A huge sun over the town; its lamps all sink low toward it."""
    v = ease(u); tb = w(7, 5) - 0.1; ti = w(7, 9) - 0.15; g = ease(clamp((t - tb) / 1.3)); g2 = ease(clamp((t - ti) / 0.9))
    sky(c, mix((96, 34, 50), (40, 22, 44), g2), mix((210, 84, 54), (130, 54, 54), g2), mix((255, 180, 90), (210, 110, 70), g2), 1300); r = 300 + 30 * v
    radial(c, 540, 1130, 900, (255, 170, 80), 0.6 * (1 - 0.4 * g2)); c.drawCircle(540, 1130, r, P((255, 190, 90))); c.drawCircle(540, 1130, r * 0.84, P((255, 222, 140), 0.8, blur=30))
    for k in range(6):
        yy = 1010 + k * 46; c.drawLine(540 - 420, yy + 6 * math.sin(t + k), 540 + 420, yy, P((206, 84, 58), 0.24, stroke=8))
    c.save(); cam(c, 1.02 + 0.08 * v, 0, 0, 1.0); hills(c, 1310, (110, 44, 50), 50, 1.1); c.save(); c.translate(540, 1390); c.scale(0.62, 0.62); c.translate(-540, 0); sheba(c, t, 0, 1.0, 1.0, 0.6, (88, 44, 50)); c.restore()
    town(c, 1470, t, 0.8, 1.0, (70, 36, 46), -60, W + 60, 31, 0.6); lin(c, (-120, 1480, W + 120, H + 140), [(0, (134, 62, 54)), (0.4, (72, 34, 46)), (1, (22, 14, 28))])
    for r_ in range(4):
        n = 9 - r_; yy = 1560 + r_ * 88
        for k in range(n):
            x = lerp(70, W - 70, (k + 0.5 * (r_ % 2)) / (n - 0.5)); s = 0.42 + 0.14 * r_; d = ease(clamp(g * 1.5 - 0.06 * k)); lx, ly = x, yy - 74 * s * (1 - d)
            c.drawLine(x, yy + 20, x - 30 * s * d, yy + 20 + 160 * s, P((14, 8, 18), 0.45, stroke=26 * s, blur=8)); lantern(c, lx, ly, s, t + k, 1.0)
    c.restore(); motes(c, t, a=0.4); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[7] + 0.15, ti, "THEY BOW", "TO THE SUN", s1=120, s2=210, c2=(255, 190, 110)); bigtext(c, t, ti + 0.05, B[8] + 0.2, "INSTEAD", "OF ALLAH", s1=120, s2=220); lab(c, NAML + "27:24", t, B[7] + 0.2, B[8] + 0.2)


def s8_lord(c, t, u):
    """The vast night sky, star upon star, over one tiny palace. Nothing above is given a shape."""
    v = ease(u); tl = w(8, 7) - 0.15; g = ease(clamp((t - B[8]) / 2.2)); g2 = ease(clamp((t - tl) / 1.2))
    sky(c, (4, 8, 30), (18, 30, 76), (70, 72, 120), 1640); rg = np.random.default_rng(14); c.save(); c.translate(540, 1000); c.rotate(-24 + 5 * u); z = 1 + 0.1 * v; c.scale(z, z)
    for k in range(16):
        radial(c, -1000 + k * 133, 40 * math.sin(k * 1.3), 300, ((120, 110, 200), (200, 130, 170), (110, 160, 220))[k % 3], (0.14 + 0.14 * g2) * g)
    for k in range(420):
        x = rg.uniform(-1150, 1150); y = rg.normal(0, 150) if k % 3 else rg.uniform(-1100, 1000); r = rg.uniform(1.4, 4.6); tw = 0.6 + 0.4 * math.sin(t * 2.4 + k); c.drawCircle(x, y, r, P((255, 250, 232), tw * clamp(g * 2 - (k % 20) / 20)))
    c.restore()
    for k in range(7):
        q = (t * 0.16 + k * 0.29) % 1; x0, y0 = 100 + k * 150, 760 + (k * 137) % 500; radial(c, x0, y0, 60 + 30 * math.sin(t * 2 + k), (255, 240, 200), 0.8 * g)
    lin(c, (0, 1100, W, 1700), [(0, (255, 220, 160, 0)), (1, (255, 214, 150, int(90 * g2)))])
    c.save(); cam(c, 1.06 - 0.05 * v, 0, 0, 0.6); hills(c, 1710, (34, 34, 70), 90, 0.6); c.save(); c.translate(540, 1760); c.scale(0.2, 0.2); c.translate(-540, 0); sheba(c, t, 0, 1.0, 1.0, 0.9, (84, 64, 84)); c.restore(); hills(c, 1830, (14, 16, 38), 60, 2.0); c.restore()
    motes(c, t, a=0.6); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[8] + 0.2, tl, "THERE IS NO GOD", "BUT HIM", s1=130, s2=230); bigtext(c, t, tl + 0.05, B[9] + 0.2, "THE LORD OF", "THE GREAT THRONE", s1=120, s2=148, c2=WARM); lab(c, NAML + "27:26", t, B[8] + 0.25, B[9] + 0.2)


def s9_truth(c, t, u):
    """The light, the hoopoe, and a balance that has not yet settled."""
    v = ease(u); to = w(9, 8) - 0.1; g = ease(clamp((t - to) / 0.8))
    sky(c, (24, 50, 88), (120, 116, 140), (232, 190, 150), 1480); c.save(); cam(c, 1.02 + 0.05 * v, 0, 0, 0.5); hills(c, 1460, (92, 92, 116), 150, 2.1); hills(c, 1580, (62, 68, 86), 110, 0.5); c.restore()
    c.save(); cam(c, 1.02 + 0.12 * v, 0, 0, 1.0); lin(c, (-120, 1660, W + 120, H + 140), [(0, (84, 84, 80)), (1, (26, 28, 40))])
    hilltop(c, 260, 2010, 1000, 400, (48, 54, 64)); rays(c, 260, 1540, 0.7, t, WARM); light(c, 260, 1540, 70, t, 1.2)      # Sulaiman (AS)
    c.save(); c.translate(500, 900); c.scale(1.35, 1.35); balance(c, 0, 0, t, 0.2 * math.sin((t - B[9]) * 1.9)); c.restore(); radial(c, 560, 1100, 420, (255, 224, 160), 0.35)
    branch(c, W + 90, 1740, 640, 1690, t=t); hoop_stand(c, 850, 1690, 1.9, t, -1, 1.0, 0.25 + 0.3 * math.sin(t * 1.7) ** 2); motes(c, t, a=0.6); c.restore(); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[9] + 0.15, to, "“WE WILL SEE”", "THE TRUTH", s1=130, s2=210); bigtext(c, t, to + 0.05, B[10] + 0.2, "OR", "A LIE", s1=130, s2=230, c2=WARM); lab(c, NAML + "27:27", t, B[9] + 0.2, B[10] + 0.2)


def s10_letter(c, t, u):
    """A sealed letter before the light; then the hoopoe is away with it, over the land."""
    tl = w(10, 7) - 0.25; g = ease(clamp((t - B[10]) / 0.9)); q = clamp((t - tl) / (B[11] - tl)); e = ease(q); v = ease(u)
    sky(c, (40, 88, 140), (236, 176, 140), (255, 226, 166), 1420); sun(c, 880, 1180, 62, 0.9); cloud(c, 180 + 60 * u, 880, 0.7, (255, 218, 190), 0.55); cloud(c, 820 - 200 * e, 1010, 0.6, (255, 210, 180), 0.55)
    c.save(); cam(c, 1.02 + 0.05 * v, -60 * e, 30 * e, 0.6); hills(c, 1400, (168, 132, 126), 130, 0.9); hills(c, 1520, (120, 112, 96), 110, 2.4); c.restore()
    c.save(); cam(c, 1.03 + 0.08 * v, -170 * e, 130 * e, 1.0); lin(c, (-400, 1640, W + 500, H + 300), [(0, (116, 118, 76)), (1, (40, 46, 40))]); hilltop(c, 330, 2040, 1300, 430, (72, 80, 56)); rays(c, 330, 1540, 0.7, t, WARM); light(c, 330, 1540, 66, t, 1.2); tufts(c, t, [(880, 1880, 1.5), (60, 1900, 1.3)]); c.restore()      # Sulaiman (AS)
    if q <= 0:
        a = clamp((tl - t) / 0.25 + 0.0) if t > tl - 0.25 else 1.0; roll(c, 560, 1130 + 10 * math.sin(t * 1.6) + 60 * (1 - g), 1.55 * (0.7 + 0.3 * g), g, -8 + 3 * math.sin(t), 1.0)
        spark_rings(c, 560, 1130, t, 0.7 * g * a, r1=420); hoop_fly(c, lerp(1320, 800, ease(clamp((t - B[10]) / 2.0))), 1330 + 14 * math.sin(t * 2), 1.7, t, -1, 1.0)
    else:
        x, y = lerp(560, 760, e), 1180 - 190 * math.sin(e * 1.5) + 14 * math.sin(t * 2); radial(c, x, y, 380, (255, 234, 180), 0.5); hoop_fly(c, x, y, lerp(2.7, 1.7, e), t, 1, 1.0, letter=1.0, rate=9, rot=-12)
    motes(c, t, a=0.6); lin(c, (0, 180, W, 760), [(0, (20, 40, 60, 0)), (0.45, (20, 40, 60, 165)), (1, (20, 40, 60, 0))])
    bigtext(c, t, B[10] + 0.1, tl + 0.1, "TAKE", "THIS LETTER", s1=120, s2=210); bigtext(c, t, tl + 0.15, B[11] + 0.2, "SEE WHAT", "THEY ANSWER", s1=120, s2=190, c2=WARM); lab(c, NAML + "27:28", t, B[10] + 0.15, B[11] + 0.2)


def s11_queen(c, t, u):
    """Night in the palace: the letter lies in a pool of light before the empty throne."""
    v = ease(u); tq = w(11, 6) - 0.15; tf = w(11, 10); g = ease(clamp((t - B[11]) / 1.0))
    c.save(); cam(c, 1.0 + 0.16 * v, 0, -40 * v, 1.0); shine_hall(c, t, 0.6, (16, 14, 42), (60, 44, 70)); great_throne(c, 540, 1560, 0.72, t, 0.35)
    lin(c, (-120, -120, W + 120, H + 160), [(0, (10, 10, 34, 120)), (0.6, (10, 10, 34, 60)), (1, (10, 10, 34, 130))])
    bm = skia.Path(); bm.moveTo(760, 560); bm.lineTo(860, 560); bm.lineTo(760, 1800); bm.lineTo(330, 1800); bm.close(); c.drawPath(bm, P((180, 200, 255), 0.16 * g, blur=24)); radial(c, 540, 1745, 380, (255, 226, 170), 0.8 * g, sy=0.45)
    f = ease(clamp((t - B[11]) / 1.1)); roll(c, 540 + 60 * (1 - f) * math.sin(t * 5), lerp(1350, 1740, f), 1.35, 1.0, -10 + 30 * (1 - f), 0.8)
    spark_rings(c, 540, 1740, t, 0.5 * g, r1=360); motes(c, t, a=0.7); c.restore(); lin(c, (0, 180, W, 760), DIM)
    bigtext(c, t, B[11] + 0.1, tq, "THE LETTER", "REACHED HER", s1=120, s2=200); bigtext(c, t, tq + 0.05, tf - 0.4, "WHAT WOULD", "SHE DO?", s1=120, s2=230, c2=WARM)
    if end_card(c, t, tf, "PART 3", "THE QUEEN’S GIFT  ·  NEXT") <= 0:
        lab(c, NAML + "27:29", t, B[11] + 0.15, tf - 0.5)


SCENES = [s1_hook, s2_why, s3_absent, s4_return, s5_news, s6_sheba, s6_throne, s7_sun, s8_lord, s9_truth, s10_letter, s11_queen]
exec(compile("def scene_img" + _SRC.split("\ndef scene_img", 1)[1], "nuh_render", "exec"))
