"""Ibrahim Part 5, illustrated: Four Birds (Al-Baqarah 2:260, teaser As-Saffat 37:102-106). No people drawn.
Ibrahim (AS) is a glowing light only. The helper drawings and the render code are shared with Part 4 (its file is read here).
"""
import pathlib
ROOT = pathlib.Path(__file__).resolve().parent
_P4 = (ROOT.parent / "ibrahim-part4/paint_ibrahim-part4.py").read_text()
_CUT = "# ------------------------------------------------------------- scenes"
exec(compile(_P4.split(_CUT)[0], "part4_helpers", "exec"))

B = [0.0] + [L[i] - 0.15 for i in (2, 4, 5, 6, 8, 9, 11)] + [DUR]
BIRDS = [(214, 120, 84), (92, 150, 190), (232, 196, 110), (150, 176, 120)]   # four plain colours, no named kinds
HILLS = [(150, 1190, 460, 250), (400, 1090, 420, 230), (690, 1120, 440, 260), (940, 1200, 460, 280)]  # x, top, w, h


_big = bigtext


def bigtext(c, t, t0, t1, l1, l2, c1=CREAM, c2=GOLD, s1=110, s2=140):
    _big(c, t, t0, t1, l1, l2, c1, c2, min(s1, 100), min(s2, 168))       # keeps clear of the verse label above


# ------------------------------------------------------------- pieces
def flyer(c, x, y, s, t, ph, rgb, face=1, a=1.0, rate=9):
    """A flying bird: body, tail, head and two flapping wings."""
    f = math.sin(t * rate + ph)
    dk = mix(rgb, (20, 16, 30), 0.35); lt = mix(rgb, (255, 244, 220), 0.4)
    c.save(); c.translate(x, y); c.scale(s * face, s); c.rotate(-8)
    far = skia.Path(); far.moveTo(-6, -8); far.quadTo(-20, -60 * f - 20, -52, -112 * f - 8); far.quadTo(10, -60 * f, 26, -6); far.close()
    c.drawPath(far, P(dk, a))
    tail = skia.Path(); tail.moveTo(-44, 0); tail.lineTo(-104, -14); tail.lineTo(-96, 4); tail.lineTo(-106, 20); tail.lineTo(-40, 12); tail.close()
    c.drawPath(tail, P(dk, a))
    c.drawOval(skia.Rect.MakeLTRB(-56, -20, 50, 24), P(rgb, a))
    c.drawOval(skia.Rect.MakeLTRB(-34, 2, 36, 24), P(lt, 0.7 * a))
    c.drawCircle(54, -14, 19, P(rgb, a))
    bk = skia.Path(); bk.moveTo(70, -20); bk.lineTo(92, -11); bk.lineTo(69, -6); bk.close(); c.drawPath(bk, P((240, 180, 90), a))
    c.drawCircle(60, -18, 3.4, P((20, 16, 24), a))
    near = skia.Path(); near.moveTo(-20, -4); near.quadTo(-40, -70 * f - 10, -84, -128 * f); near.quadTo(4, -78 * f, 28, 0); near.close()
    c.drawPath(near, P(mix(rgb, lt, 0.35), a)); c.drawPath(near, P(dk, 0.6 * a, stroke=3))
    c.restore()


def percher(c, x, base, s, t, ph, rgb, face=1, a=1.0):
    """A standing bird with folded wings and a small head bob."""
    dk = mix(rgb, (20, 16, 30), 0.35); lt = mix(rgb, (255, 244, 220), 0.4); bob = 4 * math.sin(t * 2.4 + ph)
    c.save(); c.translate(x, base); c.scale(s * face, s)
    c.drawOval(skia.Rect.MakeLTRB(-60, -8, 60, 12), P((0, 0, 0), 0.35 * a, blur=8))
    for dx in (-8, 12):
        c.drawLine(dx, -30, dx + 2, 0, P((200, 140, 80), a, stroke=5))
    tail = skia.Path(); tail.moveTo(-40, -52); tail.lineTo(-104, -26); tail.lineTo(-96, -10); tail.lineTo(-30, -34); tail.close(); c.drawPath(tail, P(dk, a))
    c.save(); c.rotate(-22); c.drawOval(skia.Rect.MakeLTRB(-46, -84, 66, -22), P(rgb, a)); c.restore()
    c.drawCircle(38, -106 + bob, 23, P(rgb, a))
    c.drawCircle(24, -56, 20, P(lt, 0.5 * a, blur=6))
    bk = skia.Path(); bk.moveTo(58, -114 + bob); bk.lineTo(82, -103 + bob); bk.lineTo(57, -96 + bob); bk.close(); c.drawPath(bk, P((240, 180, 90), a))
    c.drawCircle(46, -111 + bob, 4, P((20, 16, 24), a))
    w = skia.Path(); w.moveTo(14, -72); w.quadTo(-36, -84, -74, -30); w.quadTo(-14, -24, 14, -72); w.close(); c.drawPath(w, P(dk, 0.9 * a))
    c.restore()


def bundle(c, x, base, s, t, a=1.0, glow=0.6):
    """A small woven basket covered with a cloth: one portion. Nothing graphic."""
    radial(c, x, base - 40 * s, 170 * s, (255, 220, 150), 0.5 * glow * a)
    b = skia.Path(); b.moveTo(x - 58 * s, base - 50 * s); b.quadTo(x - 50 * s, base, x - 34 * s, base + 4 * s); b.lineTo(x + 34 * s, base + 4 * s)
    b.quadTo(x + 50 * s, base, x + 58 * s, base - 50 * s); b.close()
    c.drawPath(b, P((150, 98, 54), a))
    for k in range(3):
        c.drawLine(x - (52 - 6 * k) * s, base - (36 - 14 * k) * s, x + (52 - 6 * k) * s, base - (36 - 14 * k) * s, P((206, 152, 92), 0.8 * a, stroke=4 * s))
    q = skia.Path(); q.moveTo(x - 66 * s, base - 46 * s); q.cubicTo(x - 50 * s, base - 88 * s, x + 50 * s, base - 88 * s, x + 66 * s, base - 46 * s)
    q.lineTo(x + 36 * s, base - 30 * s); q.lineTo(x + 8 * s, base - 46 * s); q.lineTo(x - 24 * s, base - 28 * s); q.close()
    c.drawPath(q, P((244, 232, 206), a))


def rings(c, x, y, t, t0, a=1.0, rgb=(255, 226, 160), rmax=900):
    """Soft rings going out from the light: the call."""
    if t < t0:
        return
    for k in range(4):
        q = (t - t0) * 0.45 - k * 0.25
        if q > 0:
            q = q % 1.0
            c.drawCircle(x, y, 60 + rmax * q, P(rgb, 0.45 * (1 - q) * a, stroke=6, blur=3))


def hills(c, rgb1, rgb2, put=(0, 0, 0, 0), t=0.0, glow=0.6, s=0.8):
    for k in (1, 2, 0, 3):
        x, top, w, h = HILLS[k]
        rgb = rgb1 if k in (1, 2) else rgb2
        hilltop(c, x, 1800, w * 1.55, 1800 - top, rgb)
        if put[k] > 0:
            bundle(c, x, top + 14 - 90 * (1 - ease(put[k])), s, t, ease(put[k]), glow)


# ------------------------------------------------------------- scenes
def s1_hook(c, t, u):
    sky(c, (26, 26, 66), (150, 92, 112), (255, 186, 124))
    stars(c, t, 0.45, 700)
    c.save(); cam(c, 1.04 + 0.08 * ease(u), 0, 15 * u, 0.6)
    radial(c, 540, 1240, 620, (255, 200, 130), 0.4)
    hills(c, (112, 74, 98), (88, 58, 84))
    c.restore()
    c.save(); cam(c, 1.04 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1560, (84, 56, 68), (18, 12, 20))
    hilltop(c, 540, 1900, 1100, 400, (54, 36, 50))
    light(c, 540, 1470, 56, t, 1.25)
    for j in range(4):
        an = t * 0.75 + j * math.pi / 2
        flyer(c, 540 + 380 * math.cos(an), 1130 + 130 * math.sin(an), 0.85 + 0.18 * math.sin(an), t, j * 1.6, BIRDS[j], 1 if math.sin(an) < 0 else -1)
    motes(c, t, (255, 224, 190), a=0.45)
    c.restore()
    a = clamp((3.0 - t) / 0.5)
    if a > 0:
        lin(c, (0, 0, W, 640), [(0, (6, 6, 14, int(225 * a))), (1, (6, 6, 14, 0))])
        text(c, "STORIES OF THE PROPHETS", 540, 140, 40, TF_SANS, GOLD, a, 0.24)
        text(c, "PROPHET IBRAHIM  ·  PART 5", 540, 230, 86, TF_COND, CREAM, a, 0.06)
    lin(c, (0, 180, W, 820), DIM)
    ts = wt(1, "show")
    bigtext(c, t, 0.4, ts - 0.1, "IBRAHIM ASKED", "“MY LORD”", s1=110, s2=170)
    bigtext(c, t, ts, B[1] + 0.2, "“SHOW ME HOW YOU GIVE", "LIFE TO THE DEAD”", s1=96, s2=140)
    lab(c, "AL-BAQARAH 2:260", t, 3.1, B[1] + 0.2)


def s2_believed(c, t, u):
    g = clamp((t - B[1]) / 1.2)
    sky(c, (8, 10, 34), (34, 36, 82), (96, 74, 110))
    stars(c, t, 1.0, 1200)
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 10 * u, 0.5)
    dunes(c, HZ + 40, (40, 34, 62), 0.6, 80)
    c.restore()
    c.save(); cam(c, 1.03 + 0.14 * ease(u), 0, 30 * u, 1.0)
    ground(c, 1460, (46, 38, 62), (12, 10, 20))
    hilltop(c, 540, 2060, 1500, 620, (30, 26, 46))
    rays(c, 540, 1430, 1.1 * g + 0.15 * math.sin(t * 2), t)
    light(c, 540, 1420, 54, t, 1.05 + 0.35 * clamp((t - L[3]) / 1.5))
    motes(c, t, (230, 226, 255), a=0.45)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[1] + 0.2, L[3] - 0.15, "“HAVE YOU NOT", "BELIEVED?”", s1=120, s2=190)
    tb = wt(3, "but")
    bigtext(c, t, L[3] - 0.05, tb - 0.1, "HE SAID", "“YES”", s1=110, s2=210)
    bigtext(c, t, tb, B[2] + 0.2, "“THAT MY HEART", "MAY BE SATISFIED”", s1=110, s2=150)
    lab(c, "AL-BAQARAH 2:260", t, B[1] + 0.3, B[2] + 0.2)


def s3_rest(c, t, u):
    k = ease(u)
    sky(c, mix((40, 44, 96), (74, 110, 170), k), mix((150, 110, 140), (220, 180, 170), k), (255, 214, 156))
    c.save(); cam(c, 1.03 + 0.06 * k, 0, 0, 0.5)
    sun(c, 540, HZ + 60 - 150 * k, 90, 0.8)
    dunes(c, HZ + 60, (150, 108, 104), 1.4, 60)
    c.restore()
    c.save(); cam(c, 1.03 + 0.16 * k, 0, 10 * u, 1.0)
    lin(c, (0, 1400, W, H), [(0, (208, 158, 134)), (0.4, (120, 96, 122)), (1, (40, 34, 66))])          # still water
    K.water(c, 1400, t, 0.35, rgb=(255, 226, 180), speed=14)
    for j in range(5):                                                                              # calm ripples
        q = ((t * 0.16) + j / 5) % 1.0
        c.drawOval(skia.Rect.MakeLTRB(540 - 80 - 560 * q, 1580 - 16 - 110 * q, 540 + 80 + 560 * q, 1580 + 16 + 110 * q), P((255, 236, 200), 0.5 * (1 - q), stroke=4, blur=2))
    light(c, 540, 1470, 74, t, 1.35)
    motes(c, t, (255, 240, 205), a=0.5)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    th = wt(4, "He", 2)
    bigtext(c, t, B[2] + 0.2, th - 0.1, "HE ALREADY", "BELIEVED", s1=120, s2=200)
    bigtext(c, t, th, B[3] + 0.2, "HE ASKED FOR", "A HEART AT REST", s1=120, s2=160)
    lab(c, "AL-BAQARAH 2:260", t, B[2] + 0.3, B[3] + 0.2)


def s4_birds(c, t, u):
    tf = wt(5, "four")
    sky(c, (70, 128, 186), (180, 200, 196), (255, 226, 164))
    c.save(); cam(c, 1.03 + 0.05 * ease(u), 0, 0, 0.5)
    hills(c, (150, 136, 126), (126, 114, 112))
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1500, (170, 138, 96), (52, 38, 32))
    palm(c, 1010, 1560, 420, (70, 74, 56), t, 1)
    light(c, 540, 1500, 62, t, 1.2)
    for j, (x1, y1, s) in enumerate(((190, 1600, 1.15), (380, 1690, 1.3), (720, 1690, 1.3), (900, 1600, 1.15))):
        ta = tf - 1.9 + j * 0.5; q = ease(clamp((t - ta) / 1.3)); fc = 1 if x1 < 540 else -1
        if q < 1:
            x0, y0 = (-260, 820 + 60 * j) if x1 < 540 else (W + 260, 820 + 30 * j)
            flyer(c, x0 + (x1 - x0) * q, y0 + (y1 - 70 - y0) * q, s, t, j * 1.6, BIRDS[j], fc, rate=12)
        else:
            percher(c, x1, y1, s, t, j * 1.7, BIRDS[j], fc)
    motes(c, t, (255, 244, 210), a=0.4)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[3] + 0.2, tf - 0.35, "ALLAH", "TOLD HIM", s1=130, s2=170)
    bigtext(c, t, tf - 0.25, B[4] + 0.2, "“TAKE", "FOUR BIRDS”", s1=130, s2=200)
    lab(c, "AL-BAQARAH 2:260", t, B[3] + 0.3, B[4] + 0.2)


def s5_hills(c, t, u):
    tp, tc = wt(6, "portion"), wt(7, "call")
    sky(c, (64, 66, 124), (206, 140, 122), (255, 204, 136))
    c.save(); cam(c, 1.03 + 0.10 * ease(u), 0, 0, 0.7)
    sun(c, 540, 1080, 80, 0.7)
    hills(c, (140, 100, 104), (110, 78, 92), [clamp((t - tp - 0.38 * k) / 0.6) for k in range(4)], t, 0.9, 1.0)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1600, (110, 76, 76), (24, 16, 24))
    hilltop(c, 540, 1960, 1100, 380, (64, 44, 56))
    rings(c, 540, 1570, t, tc, 1.0)
    light(c, 540, 1570, 54, t, 1.15 + 0.4 * clamp((t - tc) / 0.4))
    motes(c, t, (255, 226, 190), a=0.4)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[4] + 0.2, L[7] - 0.15, "“A PORTION OF THEM", "ON EACH HILL”", s1=110, s2=180)
    bigtext(c, t, L[7] - 0.05, B[5] + 0.2, "“THEN", "CALL THEM”", s1=130, s2=200)
    lab(c, "AL-BAQARAH 2:260", t, B[4] + 0.3, B[5] + 0.2)


def s6_silence(c, t, u):
    k = ease(u)
    sky(c, (18, 22, 52), (66, 66, 108), (150, 124, 140))
    stars(c, t, 0.7, 900)
    for d, (y, rgb, sp) in enumerate(((1130, (92, 84, 122), 60), (1260, (70, 62, 98), 130), (1420, (48, 42, 72), 240))):
        c.save(); c.translate(110 - sp * k, 0)
        for j in range(5):
            x = -120 + j * 400 + d * 130; h = 200 + 60 * math.sin(j * 2.1 + d)
            hilltop(c, x, y + 260, 620, 260 + h, rgb)
            bundle(c, x, y - h + 12, 0.42 + 0.2 * d, t, 1.0, 0.7 + 0.3 * math.sin(t * 2 + j + d))
        c.restore()
        fx = 60 * math.sin(t * 0.3 + d)
        c.drawOval(skia.Rect.MakeLTRB(-200 + fx, y + 60, W + 200 + fx, y + 200), P((190, 186, 214), 0.16, blur=40))   # mist
    ground(c, 1640, (52, 46, 76), (14, 12, 24))
    light(c, 540, 1690, 48, t, 1.1)
    motes(c, t, (220, 220, 250), a=0.4)
    lin(c, (0, 180, W, 820), DIM)
    tw = wt(8, "What")
    bigtext(c, t, B[5] + 0.2, tw - 0.1, "HILL", "AFTER HILL", s1=130, s2=190)
    bigtext(c, t, tw, B[6] + 0.2, "WHAT COULD", "ANSWER A CALL?", s1=120, s2=170, c2=(200, 214, 255))
    lab(c, "AL-BAQARAH 2:260", t, B[5] + 0.3, B[6] + 0.2)


def s7_haste(c, t, u):
    tw = wt(9, "They"); k = ease(clamp((t - tw) / 3.5))
    sky(c, mix((40, 48, 100), (74, 136, 200), k), mix((150, 116, 140), (220, 196, 176), k), (255, 216, 144))
    c.save(); cam(c, 1.03 + 0.06 * ease(u), 0, 0, 0.6)
    sy = 1240 - 160 * k
    for j in range(18):
        an = 2 * math.pi * j / 18 + t * 0.05
        c.drawLine(540, sy, 540 + math.cos(an) * 1500, sy + math.sin(an) * 1500, P((255, 236, 180), 0.12 * k, stroke=56, blur=20))
    sun(c, 540, sy, 120, 0.9)
    hills(c, mix((112, 86, 104), (170, 136, 118), k), mix((90, 68, 90), (140, 110, 104), k))
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1600, mix((96, 70, 74), (166, 122, 90), k), (34, 24, 28))
    hilltop(c, 540, 1960, 1100, 400, mix((60, 42, 54), (112, 78, 66), k))
    lx, ly = 540, 1540
    for j in range(4):
        x0, y0 = HILLS[j][0], HILLS[j][1] - 20
        q = clamp((t - tw + 0.1 - j * 0.12) / 2.1); q = q * q * (2.2 - 1.2 * q)
        sd = -1 if x0 < 540 else 1
        x1, y1 = lx + sd * (190 + 150 * (j in (0, 3))), ly - 60 - 210 * (j in (1, 2))
        bx = x0 + (x1 - x0) * q + 90 * sd * math.sin(math.pi * q); by = y0 + (y1 - y0) * q - 120 * math.sin(math.pi * q) + 12 * math.sin(t * 3 + j)
        s = 0.55 + 0.65 * q
        if 0 < q < 1:                                                          # streaks of haste
            for m in range(3):
                c.drawLine(bx + sd * 70 * s, by + (m - 1) * 18, bx + sd * (190 + 50 * m) * s, by + (m - 1) * 26 - 30, P((255, 244, 214), 0.5, stroke=5, blur=3))
        flyer(c, bx, by, s, t, j * 1.6, BIRDS[j], -sd, rate=13)
    light(c, lx, ly, 62, t, 1.4)
    motes(c, t, (255, 244, 210), a=0.55)
    c.restore()
    lin(c, (0, 180, W, 820), DIM)
    te = wt(10, "Exalted")
    bigtext(c, t, tw - 0.1, L[10] - 0.1, "“THEY WILL COME TO YOU", "IN HASTE”", s1=96, s2=210)
    bigtext(c, t, L[10], B[7] + 0.2, "“ALLAH IS EXALTED IN", "MIGHT, AND WISE”", s1=106, s2=160)
    lab(c, "AL-BAQARAH 2:260", t, B[6] + 0.3, B[7] + 0.2)


def tent(c, x, base, s, t):
    """A plain tent with lamplight inside; no one shown."""
    p = skia.Path(); p.moveTo(x - 300 * s, base); p.quadTo(x - 120 * s, base - 170 * s, x, base - 330 * s); p.quadTo(x + 120 * s, base - 170 * s, x + 300 * s, base); p.close()
    radial(c, x, base - 100 * s, 460 * s, (255, 186, 110), 0.35)
    c.drawPath(p, P((104, 76, 74)))
    for dx in (-190, -100, 100, 190):
        c.drawLine(x, base - 326 * s, x + dx * s, base, P((70, 50, 56), 0.8, stroke=5 * s))
    d = skia.Path(); d.moveTo(x - 66 * s, base); d.quadTo(x - 24 * s, base - 120 * s, x, base - 230 * s); d.quadTo(x + 24 * s, base - 120 * s, x + 66 * s, base); d.close()
    c.drawPath(d, P((255, 204, 128), 0.85 + 0.08 * math.sin(t * 5)))


def s8_next(c, t, u):
    sky(c, (6, 8, 30), (28, 30, 74), (78, 62, 104))
    stars(c, t, 1.1, 1250)
    c.save(); cam(c, 1.03 + 0.08 * ease(u), 0, 10 * u, 0.5)
    moon(c, 800, 960, 84, 0.95)
    dunes(c, HZ + 50, (44, 38, 68), 1.1, 80)
    c.restore()
    c.save(); cam(c, 1.03 + 0.12 * ease(u), 0, 25 * u, 1.0)
    ground(c, 1480, (52, 42, 66), (12, 10, 20))
    tent(c, 640, 1620, 1.15, t)
    light(c, 190, 1610, 50, t, 1.15)
    for j in range(9):                                                         # a drift of dream light rising into the stars
        q = (t * 0.12 + j / 9) % 1.0
        c.drawCircle(270 + 330 * q + 50 * math.sin(6 * q + j), 1500 - 560 * q, 16 * (1 - q) + 5, P((214, 220, 255), 0.55 * math.sin(math.pi * q), blur=7))
    motes(c, t, (214, 218, 255), a=0.4)
    c.restore()
    tf = wt(11, "Follow"); tt = wt(11, "test")
    lin(c, (0, 180, W, 820), DIM)
    bigtext(c, t, B[7] + 0.2, tt - 0.5, "NEXT, IBRAHIM SEES", "A DREAM", s1=100, s2=210)
    bigtext(c, t, tt - 0.4, tf - 0.4, "IT WILL TEST HIM", "AND HIS SON", s1=120, s2=180)
    if end_card(c, t, tf, "PART 6", "THE DREAM  ·  NEXT") <= 0:
        lab(c, "AS-SAFFAT 37:102", t, B[7] + 0.3, tf - 0.6)


SCENES = [s1_hook, s2_believed, s3_rest, s4_birds, s5_hills, s6_silence, s7_haste, s8_next]
exec(compile("def scene_img" + _P4.split("def scene_img", 1)[1], "part4_render", "exec"))
