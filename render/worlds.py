"""Illustrated worlds and props for IQ Growth puzzle videos. All original flat drawings, made with cairo.

WORLDS: painted backgrounds, chosen with "world" in the plan (or changed mid video with {"world": "night"}).
PROPS:  filled items with a dark outline, so they read well on any world.
"""
import math, random
import cairocffi as cairo

W, H = 1080, 1920
INK = (0.04, 0.05, 0.12)
TAU = 2 * math.pi


def hx(s): return tuple(int(s[i:i + 2], 16) / 255 for i in (0, 2, 4))
def mix(a, b, p): return tuple(x + (y - x) * p for x, y in zip(a, b))


SKIN = {"light": hx("F2C9A5"), "tan": hx("D9A074"), "brown": hx("9C6240"), "dark": hx("6B412B")}
# look: (skin, hair, shirt, hat)
LOOKS = {"explorer": ("brown", "2A1B18", "C97B3A", "cap"), "farmer": ("tan", "5A3A22", "4F8A5B", "straw"),
         "guard": ("light", "3A2A20", "B3423F", "helmet"), "detective": ("dark", "1D1512", "B08D57", "fedora"),
         "grandpa": ("light", "D9D9DE", "6C7FB5", None), "girl": ("dark", "1D1512", "E0719A", "bun"),
         "boy": ("tan", "3A2418", "3FA7A0", None), "woman": ("brown", "2A1812", "8C6BC4", "long"),
         "man": ("light", "7A4A26", "4C86D6", None),
         "farmer-bare": ("tan", "3A2A1C", "4F8A5B", None), "mom": ("brown", "5A4A48", "8C2F39", "ivy"), "mom-bare": ("brown", "B5522E", "8C2F39", "bun"), "driver": ("brown", "2A1812", "2C3A5E", "driver"), "mom-real": ("brown", "2A1812", "2C3A5E", "long"), "guard-bare": ("light", "3A2A20", "B3423F", None), "ivy": ("brown", "2A1812", "2FA9A0", "ivy")}   # Detective Ivy, the hero of the mini mysteries


def fill(c, col, a, line=4.5):
    c.set_source_rgba(*col, a)
    if line: c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(line); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
    else: c.fill()


def oval(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.new_path(); c.arc(0, 0, 1, 0, TAU); c.restore()


def rr(c, x, y, w, h, r):
    r = min(r, w / 2, h / 2); c.new_path(); c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def poly(c, pts):
    c.new_path(); c.move_to(*pts[0])
    for p in pts[1:]: c.line_to(*p)
    c.close_path()


# ---------- worlds ----------
def sky(c, *stops):
    g = cairo.LinearGradient(0, 0, 0, H)
    for p, col in stops: g.add_color_stop_rgb(p, *hx(col))
    c.set_source(g); c.paint()


def hills(c, y, amp, col, seed):
    rnd = random.Random(seed); ph = [rnd.uniform(0, TAU) for _ in range(3)]
    c.new_path(); c.move_to(0, H)
    for x in range(0, W + 30, 30):
        c.line_to(x, y - amp * (0.6 * math.sin(x / 210 + ph[0]) + 0.4 * math.sin(x / 95 + ph[1])))
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*hx(col)); c.fill()


def glow(c, x, y, r, col, a):
    g = cairo.RadialGradient(x, y, 0, x, y, r); g.add_color_stop_rgba(0, *hx(col), a); g.add_color_stop_rgba(1, *hx(col), 0)
    c.set_source(g); c.rectangle(x - r, y - r, 2 * r, 2 * r); c.fill()


def stars(c, t, ymax=900):
    rnd = random.Random(7)
    for _ in range(70):
        x, y, s, p = rnd.uniform(0, W), rnd.uniform(40, ymax), rnd.uniform(1.5, 4), rnd.uniform(0, 6)
        oval(c, x, y, s, s); c.set_source_rgba(1, 1, 1, 0.35 + 0.35 * math.sin(t * 1.5 + p)); c.fill()


def pine(c, x, y, s, col):
    for k in range(3): poly(c, [(x, y - s * (1 - k * 0.24)), (x - s * (0.18 + 0.08 * k), y - s * (0.52 - k * 0.24)), (x + s * (0.18 + 0.08 * k), y - s * (0.52 - k * 0.24))]); c.set_source_rgb(*hx(col)); c.fill()


def w_dusk(c, t):
    sky(c, (0, "2A2559"), (0.34, "8E4A86"), (0.56, "E98268"), (0.68, "F8B878"), (1, "F8B878"))
    glow(c, 800, 900, 420, "FFE3A3", 0.65); oval(c, 800, 900, 78, 78); c.set_source_rgb(*hx("FFEFC4")); c.fill()
    hills(c, 1010, 60, "9A5583", 1); hills(c, 1110, 46, "633D70", 2)
    for x, s in ((70, 190), (165, 150), (985, 210), (900, 140)): pine(c, x, 1190, s, "43305E")
    hills(c, 1210, 18, "3A2B57", 3)


def w_night(c, t):
    sky(c, (0, "070B22"), (0.45, "1B2C63"), (0.62, "39549B"), (1, "39549B")); stars(c, t)
    glow(c, 830, 520, 300, "DDE6FF", 0.35); oval(c, 830, 520, 62, 62); c.set_source_rgb(*hx("F1F4FF")); c.fill()
    for dx, dy, r in ((-18, -14, 12), (16, 10, 16), (-10, 26, 8)): oval(c, 830 + dx, 520 + dy, r, r); c.set_source_rgba(*hx("C6D0EE"), 0.8); c.fill()
    hills(c, 1010, 70, "1C2B5C", 4); hills(c, 1130, 40, "14204A", 5)
    for x, s in ((60, 210), (170, 150), (1010, 200)): pine(c, x, 1200, s, "0E1838")
    hills(c, 1215, 14, "0B142F", 6)


def w_cave(c, t, lit=True):
    sky(c, (0, "15101F"), (0.5, "33233A"), (1, "120D1A"))
    fl = 1 + 0.05 * math.sin(t * 7) + 0.03 * math.sin(t * 13)
    if lit: glow(c, 540, 900, 760 * fl, "E8964A", 0.42); glow(c, 540, 900, 330 * fl, "FFD27A", 0.28)
    rnd = random.Random(3)
    for k in range(13):
        x = k * 90 + rnd.uniform(-20, 20); h = rnd.uniform(110, 300) * (1.2 if k in (0, 1, 11, 12) else 0.55); w_ = rnd.uniform(60, 95)
        poly(c, [(x - w_, -5), (x + w_, -5), (x + rnd.uniform(-10, 10), h)]); c.set_source_rgb(*hx("1D1524")); c.fill()
    for sgn, x0 in ((1, 0), (-1, W)):
        c.new_path(); c.move_to(x0, 200)
        for y, d in ((420, 120), (640, 60), (860, 130), (1080, 70), (1240, 190)): c.line_to(x0 + sgn * d, y)
        c.line_to(x0, 1300); c.close_path(); c.set_source_rgb(*hx("1D1524")); c.fill()
    hills(c, 1230, 16, "241929", 8); hills(c, 1300, 12, "17101C", 9)
    if not lit: c.rectangle(0, 0, W, H); c.set_source_rgba(0.02, 0.02, 0.07, 0.6); c.fill()


def water(c, t, x0, x1, y, col="2F6FA8"):
    c.rectangle(x0, y, x1 - x0, H - y); c.set_source_rgb(*hx(col)); c.fill()
    for k in range(9):
        yy = y + 24 + k * 46; c.new_path()
        for x in range(int(x0), int(x1) + 12, 12): c.line_to(x, yy + 6 * math.sin(x / 42 + t * 1.6 + k * 1.3))
        c.set_source_rgba(1, 1, 1, 0.16); c.set_line_width(4); c.stroke()


def bank(c, x0, x1, y, top, side):
    d = 1 if x0 <= 0 else -1; e = x1 if d == 1 else x0
    c.new_path(); c.move_to(e - d * 340, y); c.curve_to(e - d * 80, y - 14, e, y, e, y + 44); c.curve_to(e, y + 180, e - d * 60, y + 420, e - d * 30, H)
    c.line_to(0 if d == 1 else W, H); c.line_to(0 if d == 1 else W, y); c.close_path(); c.set_source_rgb(*hx(side)); c.fill()
    rr(c, min(e, e - d * 400), y - 12, 400, 44, 22); c.set_source_rgb(*hx(top)); c.fill()


def w_river(c, t):
    sky(c, (0, "1D4E6B"), (0.45, "3E8C93"), (0.62, "9CCFA8"), (1, "9CCFA8"))
    glow(c, 250, 700, 300, "FFF2C0", 0.5); hills(c, 980, 60, "3A7F78", 11); hills(c, 1050, 40, "2B6468", 12)
    water(c, t, 0, W, 1120, "20587F")
    bank(c, 0, 335, 1100, "4E9A54", "4A3A2E"); bank(c, 745, W, 1100, "4E9A54", "4A3A2E")


def w_bridge(c, t):
    sky(c, (0, "070B22"), (0.45, "1B2C63"), (0.62, "39549B"), (1, "1A2550")); stars(c, t)
    oval(c, 860, 470, 54, 54); c.set_source_rgb(*hx("F1F4FF")); c.fill(); hills(c, 1080, 80, "1C2B5C", 4)
    c.rectangle(0, 1190, W, H); c.set_source_rgb(*hx("0A1130")); c.fill()
    for x0, x1 in ((0, 330), (750, W)):
        c.new_path(); c.rectangle(x0, 1100, x1 - x0, H); c.set_source_rgb(*hx("232B4D")); c.fill()
        c.rectangle(x0, 1088, x1 - x0, 26); c.set_source_rgb(*hx("3F6B5A")); c.fill()
    for k in range(15):
        x = 330 + k * 30; y = 1100 + 26 * math.sin(math.pi * (k + 0.5) / 14)
        rr(c, x - 2, y, 27, 16, 4); c.set_source_rgb(*hx("9A6B43")); c.fill()
    for dy in (-95, 0):
        c.new_path(); c.move_to(326, 1100 + dy); c.curve_to(450, 1134 + dy, 630, 1134 + dy, 754, 1100 + dy); c.set_source_rgb(*hx("C79A66")); c.set_line_width(6); c.stroke()
    for x in (326, 754): rr(c, x - 9, 985, 18, 120, 6); c.set_source_rgb(*hx("7A5232")); c.fill()


def w_room(c, t):
    sky(c, (0, "26365F"), (1, "324879"))
    for x in range(30, W, 90): c.rectangle(x, 0, 34, 1150); c.set_source_rgba(1, 1, 1, 0.025); c.fill()
    c.rectangle(0, 1150, W, 26); c.set_source_rgb(*hx("E2C290")); c.fill()
    c.rectangle(0, 1176, W, H); c.set_source_rgb(*hx("4A2F3B")); c.fill()
    for k in range(9): c.new_path(); c.move_to(540 + (k - 4) * 150, 1176); c.line_to(540 + (k - 4) * 420, H); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(5); c.stroke()
    oval(c, 540, 1235, 430, 44); c.set_source_rgb(*hx("7C4B62")); c.fill()


def w_kitchen(c, t, party=False):
    """A cosy kitchen at night. Feet at y 1240."""
    sky(c, (0, "7A4A3C" if party else "3B4A78"), (1, "C98452" if party else "5A6FA3"))
    for y in range(760, 1150, 78):   # tiles behind the counter
        for x in range(-40 + (y // 78 % 2) * 60, W, 120): rr(c, x + 3, y + 3, 114, 72, 6); c.set_source_rgba(1, 1, 1, 0.06); c.fill()
    # window with rain
    rr(c, 610, 520, 330, 300, 14); fill(c, hx("F0DFC0"), 1, 5); c.rectangle(632, 542, 286, 256); c.set_source_rgb(*hx("121B38")); c.fill()
    c.save(); c.rectangle(632, 542, 286, 256); c.clip(); oval(c, 860, 600, 26, 26); c.set_source_rgba(1, 0.97, 0.85, 0.85); c.fill()
    for k in range(26):
        x = 620 + (k * 97) % 310; y = 530 + (k * 61 + t * 420) % 290; c.new_path(); c.move_to(x, y); c.line_to(x - 7, y + 26); c.set_source_rgba(0.7, 0.82, 1, 0.45); c.set_line_width(3); c.stroke()
    c.restore(); c.rectangle(769, 542, 12, 256); c.rectangle(632, 665, 286, 12); c.set_source_rgb(*hx("F0DFC0")); c.fill()
    # shelf with jars and plates
    rr(c, 110, 610, 380, 22, 6); fill(c, hx("8A5534"), 1)
    for x, w_, h_, cc in ((140, 54, 74, "E5746A"), (210, 48, 92, "F2B632"), (274, 58, 66, "6DBF8A"), (420, 46, 84, "7FA6D9")): rr(c, x, 610 - h_, w_, h_, 10); fill(c, hx(cc), 1); rr(c, x + 5, 602 - h_, w_ - 10, 14, 4); fill(c, hx("E9E2D2"), 1, 3)
    oval(c, 376, 576, 32, 32); fill(c, hx("F4F1EA"), 1); oval(c, 376, 576, 18, 18); c.set_source_rgba(0, 0, 0, 0.1); c.fill()
    c.rectangle(0, 1150, W, 26); c.set_source_rgb(*hx("E2C290")); c.fill(); c.rectangle(0, 1176, W, H); c.set_source_rgb(*hx("5A3540" if party else "463049")); c.fill()
    for k in range(9): c.new_path(); c.move_to(540 + (k - 4) * 150, 1176); c.line_to(540 + (k - 4) * 420, H); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(5); c.stroke()
    if party:
        glow(c, 540, 900, 760, "FFD27A", 0.5); cols = ("E5484D", "F2B632", "3FA7A0", "4C86D6", "E0719A"); n = 11
        pt = lambda u, y0: (W * u, y0 + 120 * math.sin(math.pi * u) + 4 * math.sin(t * 2 + u * 8))
        for y0 in (250,):
            c.new_path(); c.move_to(*pt(0, y0)); [c.line_to(*pt(k / 40, y0)) for k in range(1, 41)]; c.set_source_rgb(1, 1, 1); c.set_line_width(5); c.stroke()
            for k in range(n): (x, y), (x2, y2) = pt((k + 0.12) / n, y0), pt((k + 0.88) / n, y0); poly(c, [(x, y), (x2, y2), ((x + x2) / 2, (y + y2) / 2 + 84)]); fill(c, hx(cols[k % 5]), 1, 4)
        for k in range(46):   # confetti
            x = (k * 173 + 30 * math.sin(t * 2 + k)) % W; y = (k * 211 + t * 170) % 1250; c.save(); c.translate(x, y); c.rotate(t * 3 + k); c.rectangle(-8, -5, 16, 10); c.set_source_rgb(*hx(cols[k % 5])); c.fill(); c.restore()


def boards(c, y, col, band="E2C290"):
    c.rectangle(0, y, W, 26); c.set_source_rgb(*hx(band)); c.fill(); c.rectangle(0, y + 26, W, H); c.set_source_rgb(*hx(col)); c.fill()
    for k in range(9): c.new_path(); c.move_to(540 + (k - 4) * 150, y + 26); c.line_to(540 + (k - 4) * 420, H); c.set_source_rgba(0, 0, 0, 0.2); c.set_line_width(5); c.stroke()


def w_museum(c, t):
    """A museum hall at night with columns and framed pictures."""
    sky(c, (0, "3A2F4F"), (1, "6A5578"))
    for x, cc in ((215, "3FA7A0"), (540, "D9684F"), (865, "4C86D6")):
        glow(c, x, 640, 260, "FFE3A8", 0.35); rr(c, x - 105, 550, 210, 230, 6); fill(c, hx("C9962F"), 1); c.rectangle(x - 84, 571, 168, 188); c.set_source_rgb(*hx("F1E6D0")); c.fill()
        oval(c, x + 34, 620, 20, 20); c.set_source_rgb(*hx("F2B632")); c.fill(); poly(c, [(x - 84, 759), (x - 30, 655), (x + 14, 720), (x + 40, 686), (x + 84, 759)]); c.set_source_rgb(*hx(cc)); c.fill()
    for x in (38, 1042): c.rectangle(x - 46, 330, 92, 840); fill(c, hx("D8CDBB"), 1); rr(c, x - 64, 300, 128, 44, 8); fill(c, hx("EFE6D6"), 1); rr(c, x - 64, 1124, 128, 40, 8); fill(c, hx("EFE6D6"), 1)
    boards(c, 1150, "53324A", "B98A5A")


def w_library(c, t):
    """Tall shelves of books with a warm lamp."""
    sky(c, (0, "4A3226"), (1, "6B4632")); cols = ("B3423F", "3F7F76", "D2A03A", "48649E", "7C5A96", "C4714A"); r = random.Random(5)
    for y in (560, 760, 960, 1140):
        c.rectangle(0, y - 168, W, 168); c.set_source_rgba(0.08, 0.05, 0.05, 0.45); c.fill(); x = 14
        while x < W - 20:
            w, h = r.randint(22, 46), r.randint(96, 146); rr(c, x, y - h, w, h, 4); fill(c, mix(hx(cols[r.randrange(6)]), (0.16, 0.1, 0.1), 0.35), 1, 2.5); x += w + r.choice((3, 3, 4, 26))
        c.rectangle(0, y, W, 22); c.set_source_rgb(*hx("8A5534")); c.fill()
    glow(c, 540, 780, 620, "FFCE80", 0.2); boards(c, 1150, "4C2F2B")


def w_train(c, t, tunnel=False):
    """Inside a train carriage. Hills go by, or blackness in a tunnel."""
    sky(c, (0, "8C3B3B"), (1, "B85A48")); rr(c, 60, 430, 960, 300, 40); fill(c, hx("F0DFC0"), 1); c.save(); rr(c, 86, 456, 908, 248, 26); c.clip()
    if tunnel:
        c.set_source_rgb(0.03, 0.035, 0.07); c.paint()
        for k in range(4): x = (k * 360 - t * 900) % 1440 - 180; rr(c, x, 560, 90, 14, 6); c.set_source_rgba(1, 0.85, 0.5, 0.8); c.fill()
    else:
        sky(c, (0, "8FC9EC"), (0.4, "DDF0F5"))
        for amp, y, sp, cc in ((40, 610, 60, "8DBF7A"), (30, 660, 150, "5E9E57")):
            c.new_path(); c.move_to(0, H)
            for x in range(0, W + 20, 20): c.line_to(x, y + amp * math.sin((x + t * sp) / 130))
            c.line_to(W, H); c.close_path(); c.set_source_rgb(*hx(cc)); c.fill()
        for k in range(5): x = (k * 260 - t * 190) % 1300 - 110; pine(c, x, 712, 0.5, "35693F")
    c.restore()
    for x in (380, 700): c.rectangle(x - 9, 456, 18, 248); c.set_source_rgb(*hx("F0DFC0")); c.fill()
    c.rectangle(0, 330, W, 18); c.set_source_rgb(*hx("E8B23A")); c.fill()
    for x in range(90, W, 180): c.new_path(); c.move_to(x, 348); c.line_to(x + 5 * math.sin(t * 3 + x), 396); c.set_source_rgb(*hx("F0DFC0")); c.set_line_width(6); c.stroke(); oval(c, x + 5 * math.sin(t * 3 + x), 412, 17, 17); c.stroke()
    boards(c, 1150, "3E2C3C")


def w_table(c, t, blind=False):
    """A player behind a felt table. Things go on the felt, y 900 to 1290."""
    sky(c, (0, "151E33"), (1, "1C2944")); glow(c, 540, 480, 620, "FFD9A0", 0.2)
    b = 5 * math.sin(t * 1.3); sk, hair = SKIN["brown"], hx("2A1B18"); shirt = hx("D8893F")
    c.new_path(); c.move_to(270, 900); c.curve_to(280, 700 + b, 400, 640 + b, 540, 640 + b); c.curve_to(680, 640 + b, 800, 700 + b, 810, 900); c.close_path(); fill(c, shirt, 1)
    rr(c, 492, 575 + b, 96, 95, 30); fill(c, mix(sk, INK, 0.12), 1)
    oval(c, 540, 495 + b, 104, 122); fill(c, sk, 1)
    for d in (-1, 1): oval(c, 540 + d * 104, 505 + b, 18, 27); fill(c, sk, 1)
    c.new_path(); c.move_to(432, 480 + b); c.curve_to(410, 340 + b, 670, 340 + b, 648, 480 + b); c.curve_to(620, 415 + b, 470, 410 + b, 432, 480 + b); c.close_path(); fill(c, hair, 1)
    if blind:
        c.new_path(); c.move_to(434, 465 + b); c.line_to(646, 465 + b); c.line_to(644, 524 + b); c.line_to(436, 524 + b); c.close_path(); fill(c, hx("FFC93C"), 1)
        poly(c, [(646, 485 + b), (712, 462 + b), (700, 500 + b), (722, 528 + b)]); fill(c, hx("E5AC22"), 1)
    else:
        for d in (-1, 1):
            oval(c, 540 + d * 40, 495 + b, 15, 18); fill(c, (1, 1, 1), 1, 3); oval(c, 540 + d * 40 + 4 * math.sin(t * 0.9), 500 + b, 7, 9); c.set_source_rgb(*INK); c.fill()
    oval(c, 540, 540 + b, 13, 10); c.set_source_rgba(*mix(sk, INK, 0.25), 1); c.fill()
    c.new_path(); c.arc(540, 560 + b, 28, 0.25, math.pi - 0.25); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    poly(c, [(110, 845), (970, 845), (1130, 1340), (-50, 1340)]); fill(c, hx("1F6F78"), 1, 0)
    poly(c, [(110, 845), (970, 845), (985, 880), (95, 880)]); fill(c, hx("8A5534"), 1, 0)
    c.rectangle(-10, 1335, W + 20, 60); c.set_source_rgb(*hx("8A5534")); c.fill(); c.rectangle(-10, 1390, W + 20, H); c.set_source_rgb(*hx("121A2E")); c.fill()
    for d in (-1, 1):
        c.new_path(); c.move_to(540 + d * 225, 760 + b); c.curve_to(540 + d * 330, 790, 540 + d * 400, 860, 540 + d * 372, 925)
        c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgb(*INK); c.set_line_width(92); c.stroke_preserve(); c.set_source_rgb(*shirt); c.set_line_width(82); c.stroke()
        oval(c, 540 + d * 366, 958, 46, 40, d * 0.3); fill(c, sk, 1)


SEATS = (150, 415, 655, 895)   # where people sit in the night train


def snow(c, t, x0, y0, x1, y1, n, speed=90, drift=-260, size=5):
    w, h = x1 - x0, y1 - y0; rnd = random.Random(21)
    for _ in range(n):
        z, px, py, sw = rnd.uniform(0.45, 1.25), rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(0, 6)
        x = x0 + (px + drift * z * t + 14 * math.sin(t * 1.4 + sw)) % w; y = y0 + (py + speed * (0.6 + 0.5 * z) * t) % h
        oval(c, x, y, size * z, size * z); c.set_source_rgba(1, 1, 1, 0.4 + 0.35 * z); c.fill()


def w_nighttrain(c, t, tunnel=False, still=False):
    """A cosy carriage at night with four seats. Snow outside, or a black tunnel."""
    go = 3.0 if still else t
    sky(c, (0, "24343B"), (1, "35505A")); c.rectangle(0, 760, W, 400); c.set_source_rgb(*hx("5B3A2E")); c.fill(); c.rectangle(0, 752, W, 16); c.set_source_rgb(*hx("C9962F")); c.fill()
    for x in range(0, W, 180): rr(c, x + 20, 800, 140, 320, 10); c.set_source_rgba(0, 0, 0, 0.16); c.fill()
    for x0 in (60, 400, 740):
        rr(c, x0, 420, 280, 290, 26); fill(c, hx("C9A06A"), 1); c.save(); rr(c, x0 + 20, 440, 240, 250, 16); c.clip()
        if tunnel:
            c.set_source_rgb(0.02, 0.025, 0.05); c.paint(); x = (x0 * 1.3 - t * 1100) % 1500 - 200; rr(c, x, 540, 110, 12, 6); c.set_source_rgba(1, 0.8, 0.45, 0.8); c.fill()
        else:
            sky(c, (0, "0A1230"), (0.3, "1D2F66"), (0.4, "35508F")); c.new_path(); c.move_to(0, H)
            for x in range(0, W + 20, 20): c.line_to(x, 640 + 22 * math.sin((x + go * 90) / 120))
            c.line_to(W, H); c.close_path(); c.set_source_rgb(*hx("C9D6F0")); c.fill()
            for k in range(5): pine(c, (k * 270 - go * 200) % 1350 - 120, 690, 130, "14234A")
            snow(c, t, x0, 430, x0 + 280, 700, 26, drift=-40 if still else -260)
        c.restore()
        for d in (0, 1):   # curtains
            xx = x0 + 8 if d == 0 else x0 + 222; rr(c, xx, 412, 50, 306, 14); fill(c, hx("9C3B46"), 1, 3)
    for x in (370, 710): glow(c, x, 470, 190, "FFD58A", 0.5); rr(c, x - 15, 450, 30, 44, 10); fill(c, hx("FFE7B0"), 1, 4); rr(c, x - 6, 494, 12, 26, 4); fill(c, hx("C9962F"), 1, 3)
    c.rectangle(0, 330, W, 14); c.set_source_rgb(*hx("C9962F")); c.fill()
    boards(c, 1150, "3A2530", "8A5534")
    for x in SEATS:
        rr(c, x - 108, 866, 216, 300, 40); fill(c, hx("8E2F3C"), 1, 5); rr(c, x - 84, 890, 168, 190, 28); c.set_source_rgba(1, 1, 1, 0.07); c.fill()
        oval(c, x, 1236, 118, 15); c.set_source_rgba(0, 0, 0, 0.28); c.fill()
        for d in (-1, 1): rr(c, x + d * 84 - 9, 1196, 18, 42, 5); fill(c, hx("2A1A1E"), 1, 3)
        poly(c, [(x - 84, 1098), (x + 84, 1098), (x + 100, 1164), (x - 100, 1164)]); fill(c, hx("C4505F"), 1, 4)   # top of the cushion
        poly(c, [(x - 70, 1100), (x + 70, 1100), (x + 76, 1122), (x - 76, 1122)]); c.set_source_rgba(0, 0, 0, 0.2); c.fill()
        rr(c, x - 102, 1158, 204, 48, 16); fill(c, hx("9C3543"), 1, 4)                                            # its front edge
        for d in (-1, 1): rr(c, x + d * 105 - 15, 1066, 30, 128, 13); fill(c, hx("7A2733"), 1, 4); rr(c, x + d * 105 - 18, 1054, 36, 26, 12); fill(c, hx("A83A48"), 1, 4)


START = 0.0   # when the place on screen appeared (set by the scene)
TRAIN_SPEED = 300


def wheel(c, x, y, r, an):
    oval(c, x, y, r, r); fill(c, hx("3A3F57"), 1, 4)
    for k in range(3):
        b = an + k * math.pi / 3; c.new_path(); c.move_to(x - r * 0.72 * math.cos(b), y - r * 0.72 * math.sin(b)); c.line_to(x + r * 0.72 * math.cos(b), y + r * 0.72 * math.sin(b)); c.set_source_rgb(*hx("B9C2D3")); c.set_line_width(4); c.stroke()
    oval(c, x, y, r * 0.2, r * 0.2); c.set_source_rgb(*hx("E8B23A")); c.fill()


def w_trainoutside(c, t, stop=False, two=False):
    """The night train drives across the screen from left to right, over a snowy bridge."""
    u = max(0.0, t - START); went = TRAIN_SPEED * (1.5 * (1 - math.exp(-u / 1.5)) if stop else u); now = TRAIN_SPEED * (math.exp(-u / 1.5) if stop else 1); front = (330 if stop else 150) + went; jog = 1.6 * math.sin(t * 11)
    sky(c, (0, "060A1E"), (0.4, "162654"), (0.62, "33508F"), (1, "33508F")); stars(c, t); glow(c, 800, 690, 300, "DDE6FF", 0.35); oval(c, 800, 690, 64, 64); c.set_source_rgb(*hx("F1F4FF")); c.fill()
    hills(c, 980, 90, "24376E", 4); hills(c, 1090, 50, "1A2A58", 5)
    for x, s in ((60, 230), (200, 160), (930, 190), (1030, 250)): pine(c, x, 1120, s, "0F1B40")
    for k in range(13): c.rectangle(k * 100, 1150, 26, 190); c.set_source_rgb(*hx("231D30")); c.fill()
    for k in range(16):   # smoke hangs where the engine has been
        age = (t * 5 % 1 + k) / 5; x = front - 96 - now * 0.86 * age; y = 838 - 62 * age ** 0.8; q = 20 + 27 * age
        oval(c, x, y + 8 * math.sin(k * 2.1 + int(t * 5) * 1.3), q, q * 0.86); c.set_source_rgba(0.86, 0.9, 1, 0.5 * max(0, 1 - age / 3.2)); c.fill()
    if front < W + 700:   # headlight
        c.new_path(); c.move_to(front - 4, 968); c.line_to(front + 620, 880); c.line_to(front + 620, 1120); c.close_path(); g = cairo.LinearGradient(front, 0, front + 620, 0); g.add_color_stop_rgba(0, 1, 0.9, 0.6, 0.5); g.add_color_stop_rgba(1, 1, 0.9, 0.6, 0); c.set_source(g); c.fill()
    for k in range(7):    # carriages
        x = front - 470 - (k + 1) * 430
        if x > W + 20 or x < -440: continue
        c.rectangle(x + 404, 1070, 36, 12); c.set_source_rgb(*hx("1A1626")); c.fill(); yy = jog * (1 if k % 2 else -1)
        rr(c, x, 965 + yy, 412, 138, 22); fill(c, hx("8E2F3C"), 1, 5); rr(c, x + 10, 952 + yy, 392, 20, 10); fill(c, hx("5E1E2A"), 1, 4); c.rectangle(x + 8, 1058 + yy, 396, 12); c.set_source_rgb(*hx("E8B23A")); c.fill()
        for j in range(4): rr(c, x + 30 + j * 92, 990 + yy, 66, 52, 8); fill(c, hx("FFDF8E"), 1, 4); glow(c, x + 63 + j * 92, 1016 + yy, 90, "FFD27A", 0.25)
        for j in (70, 130, 290, 350): wheel(c, x + j, 1112, 23, went / 23)
    x = front - 470       # the engine
    if x < W + 20:
        yy = jog; c.rectangle(x - 26, 1070, 36, 12); c.set_source_rgb(*hx("1A1626")); c.fill()
        poly(c, [(front - 40, 1080), (front + 22, 1128), (front - 60, 1128)]); fill(c, hx("E8B23A"), 1, 4)
        rr(c, x + 150, 912 + yy, 300, 140, 62); fill(c, hx("2C5A63"), 1, 5)
        for d in (230, 310, 390): c.rectangle(x + d, 914 + yy, 10, 136); c.set_source_rgb(*hx("E8B23A")); c.fill()
        poly(c, [(x + 352, 912 + yy), (x + 396, 912 + yy), (x + 404, 852 + yy), (x + 344, 852 + yy)]); fill(c, hx("23424A"), 1, 5); rr(c, x + 336, 840 + yy, 76, 18, 7); fill(c, hx("E8B23A"), 1, 4)
        c.new_path(); c.arc(x + 262, 914 + yy, 26, math.pi, TAU); c.close_path(); fill(c, hx("E8B23A"), 1, 4)
        rr(c, x, 868 + yy, 166, 210, 14); fill(c, hx("8E2F3C"), 1, 5); rr(c, x - 12, 852 + yy, 190, 26, 10); fill(c, hx("5E1E2A"), 1, 4); rr(c, x + 34, 900 + yy, 98, 72, 8); fill(c, hx("FFDF8E"), 1, 4); glow(c, x + 83, 936 + yy, 110, "FFD27A", 0.3)
        c.save(); rr(c, x + 37, 903 + yy, 92, 66, 6); c.clip(); dx, dy = x + 88, 940 + yy   # the driver, in plain sight in every part
        rr(c, dx - 27, dy + 14, 54, 40, 14); fill(c, hx("2C3A5E"), 1, 3); oval(c, dx, dy, 15, 17); fill(c, SKIN["brown"], 1, 3); rr(c, dx - 17, dy + 5, 35, 13, 6); fill(c, hx("C2453F"), 1, 3); rr(c, dx - 17, dy - 22, 34, 14, 6); fill(c, hx("23273D"), 1, 3); rr(c, dx + 4, dy - 12, 22, 5, 2); fill(c, hx("23273D"), 1, 2)
        if two: ix = dx - 33; rr(c, ix - 20, dy + 20, 44, 40, 12); fill(c, hx("2FA9A0"), 1, 3); rr(c, ix - 17, dy - 8, 34, 34, 12); fill(c, hx("2A1812"), 1, 3); oval(c, ix, dy + 6, 13, 15); fill(c, SKIN["brown"], 1, 3); oval(c, ix, dy - 6, 21, 4); fill(c, hx("F2B632"), 1, 2); rr(c, ix - 12, dy - 20, 24, 14, 6); fill(c, hx("F2B632"), 1, 2)   # Ivy rides up front
        c.restore()
        rr(c, x + 6, 1040 + yy, 450, 42, 10); fill(c, hx("23424A"), 1, 4); oval(c, front - 20, 968 + yy, 17, 21); fill(c, hx("FFF3C4"), 1, 4)
        an = went / 40; P = [x + 70, x + 175, x + 280]
        for q in P: wheel(c, q, 1094, 40, an)
        for q in (x + 372, x + 426): wheel(c, q, 1112, 22, went / 22)
        c.new_path(); c.move_to(P[0] + 22 * math.cos(an), 1094 + 22 * math.sin(an)); c.line_to(P[2] + 22 * math.cos(an), 1094 + 22 * math.sin(an)); c.set_source_rgb(*INK); c.set_line_width(15); c.stroke_preserve(); c.set_source_rgb(*hx("D5DCE8")); c.set_line_width(8); c.stroke()
    c.rectangle(0, 1132, W, 20); c.set_source_rgb(*hx("2B2438")); c.fill()
    c.rectangle(0, 1340, W, H); c.set_source_rgb(*hx("DCE6F8")); c.fill(); hills(c, 1330, 26, "DCE6F8", 9); hills(c, 1440, 20, "BFCDE8", 10)
    snow(c, t, 0, 0, W, 1500, 110, 190, -380, 6)


def w_station(c, t):
    """A lonely snowy platform at night, seen through a frosty train window."""
    sky(c, (0, "060A1E"), (0.45, "1B2C63"), (0.62, "39549B"), (1, "39549B")); stars(c, t); hills(c, 1000, 80, "24376E", 4); hills(c, 1090, 40, "1A2A58", 5)
    for x, s in ((70, 300), (190, 210), (960, 260), (1050, 330)): pine(c, x, 1180, s, "0F1B40")
    c.rectangle(0, 1180, W, H); c.set_source_rgb(*hx("DCE6F8")); c.fill(); c.rectangle(0, 1180, W, 12); c.set_source_rgb(*hx("F6F9FF")); c.fill(); c.rectangle(0, 1330, W, 14); c.set_source_rgb(*hx("E8B23A")); c.fill(); c.rectangle(0, 1344, W, H); c.set_source_rgb(*hx("2B2438")); c.fill()
    fl = 1 + 0.03 * math.sin(t * 9); glow(c, 300, 660, 520 * fl, "FFD27A", 0.5); rr(c, 290, 690, 20, 500, 6); fill(c, hx("23273D"), 1, 4); poly(c, [(262, 700), (338, 700), (322, 610), (278, 610)]); fill(c, hx("FFE7B0"), 1, 5); rr(c, 256, 590, 88, 24, 8); fill(c, hx("23273D"), 1, 4)
    c.save(); c.translate(300, 1215); c.scale(1, 0.16); glow(c, 0, 0, 300, "FFD27A", 0.6); c.restore()
    rr(c, 770, 1080, 240, 24, 8); fill(c, hx("7A4526"), 1, 4); rr(c, 770, 1120, 240, 24, 8); fill(c, hx("7A4526"), 1, 4)
    for x in (800, 970): rr(c, x, 1076, 16, 130, 4); fill(c, hx("23273D"), 1, 3)
    snow(c, t, 0, 0, W, 1500, 120, 150, -90, 7)
    g = cairo.RadialGradient(W / 2, 900, 430, W / 2, 900, 1080); g.add_color_stop_rgba(0, 0.9, 0.95, 1, 0); g.add_color_stop_rgba(0.55, 0.9, 0.95, 1, 0.25); g.add_color_stop_rgba(1, 0.95, 0.98, 1, 0.9); c.set_source(g); c.paint()


def platform_back(c, t):
    sky(c, (0, "060A1E"), (0.45, "1B2C63"), (0.62, "39549B"), (1, "39549B")); stars(c, t, 600); hills(c, 1000, 80, "24376E", 4)
    for x, s in ((700, 300), (900, 360), (1040, 300)): pine(c, x, 1180, s, "0F1B40")


def platform_floor(c):
    c.rectangle(0, 1168, W, H); c.set_source_rgb(*hx("DCE6F8")); c.fill(); c.rectangle(0, 1168, W, 10); c.set_source_rgb(*hx("F6F9FF")); c.fill()
    for x, y, r in ((130, 1290, 70), (520, 1380, 90), (900, 1270, 60), (700, 1420, 80)): oval(c, x, y, r, 8); c.set_source_rgba(*hx("B9C9EA"), 0.6); c.fill()
    c.rectangle(0, 1455, W, 16); c.set_source_rgb(*hx("E8B23A")); c.fill(); c.rectangle(0, 1471, W, H); c.set_source_rgb(*hx("2B2438")); c.fill()


def w_platform(c, t):
    """The platform. On the left the train stands with its door open, on the right a shelter with a dry roof, and a signal showing red."""
    platform_back(c, t)
    rr(c, 560, 560, 14, 620, 4); fill(c, hx("23273D"), 1, 4); rr(c, 536, 520, 62, 130, 16); fill(c, hx("23273D"), 1, 4); glow(c, 567, 556, 150, "FF5548", 0.6 + 0.12 * math.sin(t * 4)); oval(c, 567, 556, 20, 20); fill(c, hx("FF5B4D"), 1, 3); oval(c, 567, 614, 20, 20); fill(c, hx("27443A"), 1, 3)   # the red signal
    rr(c, -60, 560, 560, 590, 40); fill(c, hx("8E2F3C"), 1, 6); rr(c, -80, 536, 600, 46, 20); fill(c, hx("5E1E2A"), 1, 5); rr(c, -80, 522, 600, 22, 11); c.set_source_rgb(*hx("EEF4FF")); c.fill(); c.rectangle(-60, 1040, 557, 16); c.set_source_rgb(*hx("E8B23A")); c.fill()
    rr(c, 92, 660, 206, 512, 14); fill(c, hx("C9962F"), 1, 5); rr(c, 108, 676, 174, 500, 8); fill(c, hx("FFD98A"), 1, 4); rr(c, 108, 900, 174, 276, 2); c.set_source_rgba(*hx("B5703C"), 0.55); c.fill(); glow(c, 195, 900, 330, "FFD27A", 0.4)
    rr(c, 340, 690, 126, 180, 14); fill(c, hx("FFDF8E"), 1, 5); c.rectangle(398, 692, 9, 176); c.set_source_rgb(*hx("5E1E2A")); c.fill(); rr(c, -30, 690, 86, 180, 14); fill(c, hx("FFDF8E"), 1, 5)
    platform_floor(c); rr(c, 84, 1166, 222, 26, 6); fill(c, hx("5B4A5E"), 1, 4)
    c.save(); c.translate(195, 1260); c.scale(1, 0.25); glow(c, 0, 0, 260, "FFD27A", 0.65); c.restore()
    snow(c, t, 0, 0, W, 1460, 120, 150, -90, 7)
    for k in range(4): rr(c, 690 + k * 110, 640, 90, 530, 4); fill(c, hx("3B5570"), 1, 4)   # the shelter: dry underneath
    for x in (668, 1040): rr(c, x, 600, 24, 600, 5); fill(c, hx("23273D"), 1, 4)
    poly(c, [(610, 616), (1130, 616), (1130, 540), (690, 540)]); fill(c, hx("7A4526"), 1, 5); poly(c, [(600, 600), (690, 512), (1130, 512), (1130, 556), (700, 556)]); fill(c, hx("F4F8FF"), 1, 4)
    c.rectangle(856, 616, 6, 40); c.set_source_rgb(*hx("23273D")); c.fill(); glow(c, 859, 690, 330, "FFD27A", 0.5); oval(c, 859, 682, 26, 28); fill(c, hx("FFE7B0"), 1, 4)
    oval(c, 870, 1330, 330, 105); c.set_source_rgba(*hx("8FA3CC"), 0.5); c.fill()


def w_engine(c, t):
    """The front end of the platform: the big engine with an open cab, where the driver climbs down."""
    platform_back(c, t); sm = t * 0.5 % 1
    for k in range(7): a = (k + sm) / 7; oval(c, 905 - 90 * a + 14 * math.sin(k * 2), 470 - 360 * a, 50 + 70 * a, 46 + 60 * a); c.set_source_rgba(0.86, 0.9, 1, 0.45 * (1 - a)); c.fill()
    rr(c, 430, 700, 640, 330, 130); fill(c, hx("2C5A63"), 1, 6)
    for x in (560, 740): c.rectangle(x, 703, 20, 324); c.set_source_rgb(*hx("E8B23A")); c.fill()
    poly(c, [(860, 704), (950, 704), (970, 560), (840, 560)]); fill(c, hx("23424A"), 1, 6); rr(c, 822, 530, 166, 40, 12); fill(c, hx("E8B23A"), 1, 5); oval(c, 1050, 800, 34, 42); fill(c, hx("FFF3C4"), 1, 5); glow(c, 1060, 800, 300, "FFE9A8", 0.55)
    rr(c, 90, 590, 370, 590, 24); fill(c, hx("8E2F3C"), 1, 6); rr(c, 60, 552, 430, 52, 20); fill(c, hx("5E1E2A"), 1, 5); rr(c, 60, 536, 430, 24, 12); c.set_source_rgb(*hx("EEF4FF")); c.fill()
    rr(c, 168, 650, 214, 530, 14); fill(c, hx("C9962F"), 1, 5); rr(c, 184, 666, 182, 520, 8); fill(c, hx("FFD08A"), 1, 4); glow(c, 275, 980, 260, "FF8A3C", 0.55)
    rr(c, 440, 1020, 640, 60, 14); fill(c, hx("23424A"), 1, 5)
    for x in (600, 800, 1000): wheel(c, x, 1120, 84, 0.4)
    platform_floor(c); rr(c, 160, 1160, 230, 26, 6); fill(c, hx("5B4A5E"), 1, 4); c.save(); c.translate(275, 1260); c.scale(1, 0.25); glow(c, 0, 0, 280, "FFB060", 0.6); c.restore()
    snow(c, t, 0, 0, W, 1460, 110, 150, -90, 7)


WORLDS = {"platform": w_platform, "engine": w_engine, "night-train": w_nighttrain, "night-stopped": lambda c, t: w_nighttrain(c, t, still=True), "night-tunnel": lambda c, t: w_nighttrain(c, t, True), "train-outside": w_trainoutside, "train-stopping": lambda c, t: w_trainoutside(c, t, True), "train-outside-two": lambda c, t: w_trainoutside(c, t, False, True), "station": w_station, "dusk": w_dusk, "night": w_night, "cave": w_cave, "cave-dark": lambda c, t: w_cave(c, t, False), "river": w_river, "bridge": w_bridge, "room": w_room, "museum": w_museum, "library": w_library, "train": w_train, "train-tunnel": lambda c, t: w_train(c, t, True), "kitchen": w_kitchen, "kitchen-party": lambda c, t: w_kitchen(c, t, True),
          "table": w_table, "table-blindfold": lambda c, t: w_table(c, t, True)}


# ---------- props: draw(c, x, y, w, h, a, t, value, color, e) centred on x, y ----------
def p_actor(c, x, y, w, h, a, t, v, col, e):
    look = LOOKS.get(getattr(e, "look", None) or "man", LOOKS["man"]); sk, hair, shirt, hat = SKIN[look[0]], hx(look[1]), col or hx(look[2]), look[3]
    walking = getattr(e, "moving", 0); bob = abs(math.sin(t * 9)) * 9 * walking + 2 * math.sin(t * 2 + x); s = h / 300
    c.save(); c.translate(x, y - bob * s); c.scale(s, s)
    tag = getattr(e, "tagtext", None); sit = tag in ("sit", "peek"); bot = 74 if sit else 104
    for d in (-1, 1) if not sit else ():
        sw = 15 * math.sin(t * 9) * d * walking; rr(c, d * 24 - 14 + sw, 82, 28, 64, 12); fill(c, hx("2D3350"), a); oval(c, d * 24 + 4 + sw, 146, 21, 11); fill(c, hx("191C30"), a)
    if sit: c.translate(0, 12)
    c.new_path(); c.move_to(-52, bot); c.curve_to(-58, 10, -40, -22, 0, -22); c.curve_to(40, -22, 58, 10, 52, bot); c.close_path(); fill(c, shirt, a)
    if tag == "sit":   # shins over the edge of the seat, then the lap coming towards us
        for d in (-1, 1): rr(c, d * 27 - 14, 84, 28, 50, 11); fill(c, hx("232842"), a); oval(c, d * 30, 136, 22, 12); fill(c, hx("191C30"), a)
        for d in (-1, 1): rr(c, d * 27 - 24, 50, 48, 54, 21); fill(c, hx("3A4268"), a); oval(c, d * 27, 88, 15, 9); c.set_source_rgba(1, 1, 1, 0.1 * a); c.fill()
    for d in (-1, 1):
        c.new_path(); c.move_to(d * 42, 6); c.curve_to(d * 66, 30, d * 64, 54, d * (38 if sit else 54), 62 if sit else 70); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.set_source_rgba(*INK, a); c.set_line_width(29); c.stroke_preserve(); c.set_source_rgba(*mix(shirt, INK, 0.1), a); c.set_line_width(21); c.stroke()
        oval(c, d * (32 if sit else 53), 66 if sit else 76, 12, 12); fill(c, sk, a)
    if hat in ("long", "ivy"): rr(c, -56, -112, 112, 110, 40); fill(c, hair, a)
    oval(c, 0, -72, 47, 52); fill(c, sk, a)
    if hat in (None, "bun", "long", "cap", "ivy"):
        c.new_path(); c.move_to(-48, -76); c.curve_to(-54, -146, 54, -146, 48, -76); c.curve_to(28, -104, -22, -106, -48, -76); c.close_path(); fill(c, hair, a)
    if hat == "bun": oval(c, 0, -138, 24, 22); fill(c, hair, a)
    if hat == "cap": c.new_path(); c.arc(0, -92, 47, math.pi, TAU); c.close_path(); fill(c, hx("E8B23A"), a); rr(c, 0, -100, 66, 14, 7); fill(c, hx("C9922A"), a); oval(c, 14, -118, 9, 9); fill(c, hx("FFF6C9"), a)
    if hat == "straw": oval(c, 0, -106, 74, 14); fill(c, hx("E6C26B"), a); c.new_path(); c.arc(0, -108, 38, math.pi, TAU); c.close_path(); fill(c, hx("E6C26B"), a)
    if hat == "helmet": c.new_path(); c.arc(0, -88, 50, math.pi, TAU); c.close_path(); fill(c, hx("B9C2D3"), a); poly(c, [(-8, -138), (8, -138), (4, -166), (-4, -166)]); fill(c, hx("D9534F"), a)
    if hat == "fedora": oval(c, 0, -102, 66, 12); fill(c, hx("6B5337"), a); rr(c, -38, -146, 76, 44, 16); fill(c, hx("6B5337"), a); c.rectangle(-38, -114, 76, 10); c.set_source_rgba(*INK, a); c.fill()
    if hat == "ivy":
        oval(c, 0, -106, 68, 12); fill(c, hx("F2B632"), a); rr(c, -38, -150, 76, 44, 18); fill(c, hx("F2B632"), a); c.rectangle(-38, -120, 76, 11); c.set_source_rgba(*hx("C2453F"), a); c.fill()
        poly(c, [(-52, 34), (-40, 20), (-6, 92), (-18, 98)]); c.set_source_rgba(*INK, a * 0.35); c.fill()   # bag strap
    if v == "blindfold": c.rectangle(-48, -84, 96, 24); fill(c, hx("FFC93C"), a)
    elif v == "asleep":
        for d in (-1, 1): c.new_path(); c.arc(d * 18, -72, 8, 0.2, math.pi - 0.2); c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
    else:
        for d in (-1, 1): oval(c, d * 18, -70, 5.5, 7.5 if (t + x) % 3.7 > 0.12 else 1); c.set_source_rgba(*INK, a); c.fill()
    if v == "talk":
        oval(c, 0, -44, 11, 3 + 8 * abs(math.sin(t * 11) * math.sin(t * 4.3 + 1))); c.set_source_rgba(*hx("7A2430"), a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(3.5); c.stroke(); c.restore(); return
    c.new_path(); c.arc(0, -52, 14, 0.3, math.pi - 0.3) if v != "worried" else c.arc(0, -36, 12, math.pi + 0.3, TAU - 0.3); c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
    c.restore()


def p_bottle(c, x, y, w, h, a, t, v, col, e):
    col = col or hx("4FB286"); k = w / 2
    rr(c, x - k * 0.34, y - h * 0.5, k * 0.68, h * 0.12, 5); fill(c, hx("B98A5A"), a)
    c.new_path(); c.move_to(x - k * 0.26, y - h * 0.4); c.line_to(x + k * 0.26, y - h * 0.4); c.line_to(x + k * 0.26, y - h * 0.14); c.curve_to(x + k * 1.1, y - h * 0.02, x + k, y + h * 0.5, x + k * 0.5, y + h * 0.5)
    c.line_to(x - k * 0.5, y + h * 0.5); c.curve_to(x - k, y + h * 0.5, x - k * 1.1, y - h * 0.02, x - k * 0.26, y - h * 0.14); c.close_path(); fill(c, col, a)
    oval(c, x - k * 0.38, y + h * 0.16, k * 0.1, h * 0.12, 0.2); c.set_source_rgba(1, 1, 1, a * 0.6); c.fill()
    if v not in (None, ""): word(c, v, x, y + h * 0.22, min(w * 0.42, 1.5 * w / max(1, len(str(v)))), (1, 1, 1), a)


def word(c, s, x, y, size, col, a, outline=True):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); xb, yb, tw, th, _, _ = c.text_extents(str(s))
    c.new_path(); c.move_to(x - tw / 2 - xb, y + size * 0.35); c.text_path(str(s))
    if outline: c.set_source_rgba(*INK, a); c.set_line_width(size * 0.22); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve()
    c.set_source_rgba(*col, a); c.fill()


def p_mouse(c, x, y, w, h, a, t, v, col, e):
    s = w / 200; asleep = v in ("asleep", 1, "1"); c.save(); c.translate(x, y + (12 * s if asleep else 0)); c.scale(s, s); g = hx("B9C0D0")
    c.new_path(); c.move_to(-70, 20); c.curve_to(-120, 30, -100, -30, -130, -20); c.set_source_rgba(*hx("E79AAE"), a); c.set_line_width(7); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    c.new_path(); c.move_to(-76, 42); c.curve_to(-90, -50, 40, -66, 62, -22); c.curve_to(82, -14, 98, 6, 100, 18); c.curve_to(94, 34, 70, 42, 40, 42); c.close_path(); fill(c, g, a)
    oval(c, 28, -42, 25, 25); fill(c, hx("E79AAE"), a); oval(c, 100, 16, 7, 6); fill(c, hx("E0607E"), a, 3)
    if asleep:
        c.new_path(); c.arc(68, 2, 8, 0.2, math.pi - 0.2); c.set_source_rgba(*INK, a); c.set_line_width(5); c.stroke()
        for k in range(3): p = (t * 0.5 + k / 3) % 1; word(c, "z", 80 + 30 * p, -40 - 70 * p, 26 + 16 * p, hx("CFE0FF"), a * (1 - p))
    else: oval(c, 68, 0, 6, 7); c.set_source_rgba(*INK, a); c.fill()
    oval(c, -16, 4, 27, 27); fill(c, col or hx("FFC93C"), a)
    if getattr(e, "tagtext", None): word(c, e.tagtext, -16, 4, 32, (1, 1, 1), a)
    c.restore()


def p_pill(c, x, y, w, h, a, t, v, col, e):
    """value 'half' shows the left half only, 'split' shows it cut in two."""
    col = col or hx("E5484D"); c.save(); c.translate(x, y); c.rotate(-0.25); r = h / 2
    gap = 14 if v == "split" else 0
    for d in ((-1,) if v == "half" else (-1, 1)):
        c.new_path(); c.arc(d * (w / 2 - r + gap), 0, r, math.pi / 2, 1.5 * math.pi) if d < 0 else c.arc(w / 2 - r + gap, 0, r, -math.pi / 2, math.pi / 2)
        c.line_to(d * gap, -r if d < 0 else r); c.line_to(d * gap, r if d < 0 else -r); c.close_path(); fill(c, col, a)
        rr(c, d * (w * 0.22 + gap) - w * 0.12, -r * 0.6, w * 0.24, r * 0.32, 6); c.set_source_rgba(1, 1, 1, a * 0.5); c.fill()
    c.restore()


def p_torch(c, x, y, w, h, a, t, v, col, e):
    glow(c, x, y - h * 0.22, h * (1.25 + 0.06 * math.sin(t * 9)), "FFC861", 0.45 * a)
    poly(c, [(x - w * 0.13, y), (x + w * 0.13, y), (x + w * 0.07, y + h * 0.5), (x - w * 0.07, y + h * 0.5)]); fill(c, hx("8A5534"), a)
    for sc, cc in ((1, "FF8A3C"), (0.58, "FFE08A")):
        f = 1 + 0.08 * math.sin(t * 11 + sc); c.new_path(); c.move_to(x, y - h * 0.5 * sc * f); c.curve_to(x + w * 0.5 * sc, y - h * 0.12 * sc, x + w * 0.24 * sc, y + h * 0.05, x, y + h * 0.05)
        c.curve_to(x - w * 0.24 * sc, y + h * 0.05, x - w * 0.5 * sc, y - h * 0.12 * sc, x, y - h * 0.5 * sc * f); c.close_path(); fill(c, hx(cc), a, 4 if sc == 1 else 0)


def p_boat(c, x, y, w, h, a, t, v, col, e):
    y += 4 * math.sin(t * 2); c.new_path(); c.move_to(x - w / 2, y - h * 0.3); c.line_to(x + w / 2, y - h * 0.3); c.curve_to(x + w * 0.42, y + h * 0.5, x + w * 0.2, y + h * 0.5, x, y + h * 0.5)
    c.curve_to(x - w * 0.2, y + h * 0.5, x - w * 0.42, y + h * 0.5, x - w / 2, y - h * 0.3); c.close_path(); fill(c, col or hx("A8683C"), a)
    c.new_path(); c.move_to(x - w * 0.44, y); c.line_to(x + w * 0.44, y); c.set_source_rgba(*INK, a * 0.4); c.set_line_width(4); c.stroke()


def beast(c, x, y, w, a, body, ear, wolf):
    s = w / 200; c.save(); c.translate(x, y); c.scale(s, s)
    for lx in (-58, -30, 28, 54): rr(c, lx - 9, 34, 18, 52, 7); fill(c, mix(body, INK, 0.15), a)
    if wolf: c.new_path(); c.move_to(-70, -6); c.curve_to(-120, -20, -128, 30, -112, 52); c.curve_to(-100, 26, -90, 24, -66, 22); c.close_path(); fill(c, body, a)
    else: oval(c, -80, -6, 14, 10, -0.6); fill(c, body, a)
    oval(c, -6, 14, 76, 40); fill(c, body, a)
    if wolf:
        poly(c, [(46, -52), (56, -92), (72, -58)]); fill(c, ear, a); poly(c, [(74, -58), (94, -92), (96, -50)]); fill(c, ear, a)
        c.new_path(); c.move_to(40, -20); c.curve_to(40, -70, 90, -74, 100, -40); c.line_to(134, -22); c.curve_to(130, -4, 96, 4, 72, 4); c.curve_to(50, 4, 40, -4, 40, -20); c.close_path(); fill(c, body, a)
        oval(c, 132, -23, 8, 6); c.set_source_rgba(*INK, a); c.fill(); poly(c, [(108, -4), (118, -6), (113, 10)]); c.set_source_rgba(1, 1, 1, a); c.fill(); oval(c, 88, -38, 6, 6)
    else:
        for d in (0, 16): c.new_path(); c.move_to(70 + d, -56); c.curve_to(66 + d, -92, 44 + d, -98, 34 + d, -88); c.set_source_rgba(*INK, a); c.set_line_width(13); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke_preserve(); c.set_source_rgba(*hx("D9C08A"), a); c.set_line_width(6); c.stroke()
        oval(c, 50, -32, 20, 9, 0.5); fill(c, ear, a); oval(c, 84, -28, 32, 24, 0.45); fill(c, body, a)
        poly(c, [(92, -8), (106, -4), (94, 22)]); fill(c, body, a); oval(c, 82, -36, 5, 6)
    c.set_source_rgba(*INK, a); c.fill(); c.restore()


def p_cabbage(c, x, y, w, h, a, t, v, col, e):
    r = w * 0.46; oval(c, x, y, r, r * 0.92); fill(c, hx("6DBF62"), a)
    for d in (-1, 1): c.new_path(); c.move_to(x, y + r * 0.9); c.curve_to(x + d * r * 1.25, y + r * 0.7, x + d * r * 1.1, y - r * 0.5, x + d * r * 0.55, y - r * 0.55); c.curve_to(x + d * r * 0.7, y + r * 0.1, x + d * r * 0.3, y + r * 0.6, x, y + r * 0.9); c.close_path(); fill(c, hx("93D67F"), a)
    c.new_path(); c.move_to(x, y + r * 0.8); c.line_to(x, y - r * 0.5)
    for d in (-1, 1):
        for k in (0.1, 0.45): c.move_to(x, y + r * (0.5 - k)); c.line_to(x + d * r * 0.34, y + r * (0.2 - k))
    c.set_source_rgba(*hx("D8F2C8"), a); c.set_line_width(5); c.stroke()


def p_bulb(c, x, y, w, h, a, t, v, col, e):
    on = str(v) in ("1", "on", "1.0")
    if on: glow(c, x, y - h * 0.1, w * 1.7, "FFD75E", 0.6 * a)
    c.new_path(); c.arc(x, y - h * 0.12, w * 0.38, 0.72 * math.pi, 2.28 * math.pi); c.line_to(x + w * 0.16, y + h * 0.26); c.line_to(x - w * 0.16, y + h * 0.26); c.close_path(); fill(c, hx("FFE27A") if on else hx("8E99B5"), a)
    for k in range(3): rr(c, x - w * 0.17, y + h * (0.27 + 0.07 * k), w * 0.34, h * 0.06, 4); fill(c, hx("AEB6C8"), a, 3)
    c.new_path(); c.move_to(x - w * 0.1, y + h * 0.2); c.line_to(x - w * 0.12, y - h * 0.1); c.line_to(x, y); c.line_to(x + w * 0.12, y - h * 0.1); c.line_to(x + w * 0.1, y + h * 0.2); c.set_source_rgba(*(hx("D9541E") if on else INK), a); c.set_line_width(4); c.stroke()


def p_switch(c, x, y, w, h, a, t, v, col, e):
    on = str(v) in ("1", "on", "1.0"); rr(c, x - w / 2, y - h / 2, w, h, 16); fill(c, hx("EEF1F7"), a)
    rr(c, x - w * 0.2, y - h * 0.3, w * 0.4, h * 0.6, 10); fill(c, hx("C5CCDC"), a)
    rr(c, x - w * 0.16, y - h * 0.27 if on else y + h * 0.01, w * 0.32, h * 0.26, 8); fill(c, hx("2ECC71") if on else hx("7D879F"), a)


def p_jug(c, x, y, w, h, a, t, v, col, e):
    f = max(0.0, min(1.0, float(v or 0))); L, R, T, B = x - w * 0.36, x + w * 0.36, y - h * 0.42, y + h * 0.5
    c.new_path(); c.arc(R + w * 0.04, y - h * 0.05, w * 0.18, -math.pi / 2, math.pi / 2); c.set_source_rgba(*INK, a); c.set_line_width(20); c.stroke_preserve(); c.set_source_rgba(*hx("CFE3F5"), a); c.set_line_width(11); c.stroke()
    rr(c, L, T, R - L, B - T, 18); c.set_source_rgba(0.82, 0.9, 0.97, a * 0.35); c.fill()
    if f > 0.005:
        c.save(); rr(c, L, T, R - L, B - T, 18); c.clip(); top = B - (B - T) * 0.94 * f; c.new_path(); c.move_to(L, B)
        for k in range(21): c.line_to(L + (R - L) * k / 20, top + 4 * math.sin(k * 0.7 + t * 3))
        c.line_to(R, B); c.close_path(); c.set_source_rgba(*(col or hx("3D9BE9")), a); c.fill(); c.restore()
    rr(c, L, T, R - L, B - T, 18); c.set_source_rgba(*INK, a); c.set_line_width(5); c.stroke()
    rr(c, L - 8, T - 12, R - L + 16, 18, 8); fill(c, hx("CFE3F5"), a)


def p_scale(c, x, y, w, h, a, t, v, col, e):
    """value -1 left side heavy, 0 level, 1 right side heavy"""
    tilt = 0.2 * float(v or 0); m = hx("D7A84A")
    poly(c, [(x - w * 0.16, y + h * 0.5), (x + w * 0.16, y + h * 0.5), (x + w * 0.03, y - h * 0.3), (x - w * 0.03, y - h * 0.3)]); fill(c, m, a)
    ax, ay = x, y - h * 0.32; ends = [(ax + d * w * 0.42 * math.cos(tilt), ay + d * w * 0.42 * math.sin(tilt)) for d in (-1, 1)]
    c.new_path(); c.move_to(*ends[0]); c.line_to(*ends[1]); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*INK, a); c.set_line_width(22); c.stroke_preserve(); c.set_source_rgba(*m, a); c.set_line_width(13); c.stroke()
    oval(c, ax, ay, 15, 15); fill(c, m, a)
    e.pans = []
    for ex, ey in ends:
        py = ey + h * 0.42; e.pans.append((ex, py))
        for d in (-1, 1): c.new_path(); c.move_to(ex, ey); c.line_to(ex + d * w * 0.16, py); c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
        c.new_path(); c.arc(ex, py, w * 0.18, 0, math.pi); c.close_path(); fill(c, m, a)


def p_hat(c, x, y, w, h, a, t, v, col, e):
    col = col or hx("E5484D"); oval(c, x, y + h * 0.36, w * 0.5, h * 0.12); fill(c, col, a); rr(c, x - w * 0.3, y - h * 0.45, w * 0.6, h * 0.8, 14); fill(c, col, a); c.rectangle(x - w * 0.3, y + h * 0.12, w * 0.6, h * 0.14); c.set_source_rgba(*INK, a * 0.6); c.fill()


def p_grid(c, x, y, w, h, a, t, v, col, e):
    n = max(1, int(float(v or 4))); s = w / n; x0, y0 = x - w / 2, y - w / 2
    c.rectangle(x0, y0, w, w); c.set_source_rgba(*hx("16264A"), a); c.fill()
    for k in range(n + 1): c.new_path(); c.move_to(x0 + k * s, y0); c.line_to(x0 + k * s, y0 + w); c.move_to(x0, y0 + k * s); c.line_to(x0 + w, y0 + k * s); c.set_source_rgba(1, 1, 1, a); c.set_line_width(6); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()


def p_trophy(c, x, y, w, h, a, t, v, col, e):
    g = hx("FFC93C")
    for d in (-1, 1): c.new_path(); c.arc(x + d * w * 0.3, y - h * 0.24, w * 0.16, 0, TAU); c.set_source_rgba(*INK, a); c.set_line_width(18); c.stroke_preserve(); c.set_source_rgba(*g, a); c.set_line_width(9); c.stroke()
    c.new_path(); c.move_to(x - w * 0.32, y - h * 0.48); c.line_to(x + w * 0.32, y - h * 0.48); c.curve_to(x + w * 0.32, y + h * 0.02, x + w * 0.12, y + h * 0.1, x, y + h * 0.1); c.curve_to(x - w * 0.12, y + h * 0.1, x - w * 0.32, y + h * 0.02, x - w * 0.32, y - h * 0.48); c.close_path(); fill(c, g, a)
    rr(c, x - w * 0.06, y + h * 0.08, w * 0.12, h * 0.22, 3); fill(c, g, a); rr(c, x - w * 0.26, y + h * 0.28, w * 0.52, h * 0.2, 8); fill(c, hx("8A5534"), a)


def p_snail(c, x, y, w, h, a, t, v, col, e):
    s = w / 160; c.save(); c.translate(x, y); c.scale(s, s)
    if v == "up": c.rotate(-math.pi / 2)
    b = hx("E9C48F"); c.new_path(); c.move_to(-72, 44); c.curve_to(-50, 20, 30, 34, 44, 4); c.curve_to(48, -34, 86, -30, 82, 6); c.curve_to(78, 40, 50, 46, 20, 46); c.close_path(); fill(c, b, a)
    for d in (56, 76): c.new_path(); c.move_to(d, -18); c.line_to(d + 6, -48); c.set_source_rgba(*INK, a); c.set_line_width(6); c.stroke(); oval(c, d + 6, -50, 7, 7); fill(c, (1, 1, 1), a, 3)
    oval(c, -10, -4, 44, 42); fill(c, col or hx("D9684F"), a); c.new_path()
    for k in range(60): an = k * 0.21; r = 36 * (1 - k / 62); (c.move_to if k == 0 else c.line_to)(-10 + r * math.cos(an), -4 + r * math.sin(an))
    c.set_source_rgba(*INK, a); c.set_line_width(5); c.stroke(); c.restore()


def p_well(c, x, y, w, h, a, t, v, col, e):
    """A cut-open well, value = depth in metres, with a mark for each metre."""
    n = int(float(v or 10)); x0, y0 = x - w / 2, y - h / 2; c.rectangle(x0, y0, w, h); c.set_source_rgba(*hx("0E1630"), a); c.fill()
    for d in (0, 1):
        bx = x0 - 34 if d == 0 else x0 + w
        c.rectangle(bx, y0 - 6, 34, h + 6); fill(c, hx("8C93A8"), a, 4)
        for k in range(1, 2 * n): c.new_path(); c.move_to(bx, y0 + h * k / (2 * n)); c.line_to(bx + 34, y0 + h * k / (2 * n)); c.set_source_rgba(*INK, a * 0.5); c.set_line_width(3); c.stroke()
    c.rectangle(x0, y0 + h - 14, w, 14); c.set_source_rgba(*hx("3D9BE9"), a); c.fill()
    for k in range(0, n + 1): word(c, str(k), x0 - 66, y0 + h - h * k / n, 28, (1, 1, 1), a * 0.9)


def p_note(c, x, y, w, h, a, t, v, col, e):
    rr(c, x - w / 2, y - h / 2, w, h, 10); fill(c, hx("FFF7E0"), a); word(c, v or "", x, y, min(h * 0.42, 1.5 * w / max(1, len(str(v or "")))), INK, a, False)


def p_piece(c, x, y, w, h, a, t, v, col, e):
    """Solid coin: H is gold, T is silver blue."""
    tails = str(v or "H").upper().startswith("T"); oval(c, x, y, w * 0.48, w * 0.48); fill(c, col or (hx("7FA6D9") if tails else hx("FFC93C")), a); word(c, "T" if tails else "H", x, y, w * 0.46, INK, a, False)


def p_bar(c, x, y, w, h, a, t, v, col, e):
    """A solid block with words on it, for showing amounts as pieces."""
    rr(c, x - w / 2, y - h / 2, w, h, 16); fill(c, col or hx("4C86D6"), a, 6); word(c, v or "", x, y, min(h * 0.5, 1.45 * w / max(1, len(str(v or "")))), (1, 1, 1), a)


def p_birthday(c, x, y, w, h, a, t, v, col, e):
    """A birthday cake. value 'lit' = candles burning, 'candles' = not lit, anything else = no candles."""
    if v == "lit": glow(c, x, y - h * 0.3, w * 1.5, "FFD75E", 0.6 * a)
    if v in ("lit", "candles"):
        for k in range(5):
            cx = x + (k - 2) * w * 0.12; rr(c, cx - 6, y - h * 0.5, 12, h * 0.26, 3); fill(c, hx(("4C86D6", "E5484D", "F2B632", "3FA7A0", "8C6BC4")[k]), a, 3)
            if v == "lit": f = 1 + 0.16 * math.sin(t * 12 + k * 2); oval(c, cx, y - h * 0.57, 7, 14 * f); c.set_source_rgba(*hx("FFB02E"), a); c.fill(); oval(c, cx, y - h * 0.55, 3.5, 7); c.set_source_rgba(1, 1, 0.85, a); c.fill()
    oval(c, x, y + h * 0.46, w * 0.56, h * 0.09); fill(c, hx("F4F1EA"), a)
    rr(c, x - w * 0.44, y - h * 0.02, w * 0.88, h * 0.46, 14); fill(c, hx("6B3F2A"), a)
    rr(c, x - w * 0.36, y - h * 0.28, w * 0.72, h * 0.3, 14); fill(c, hx("F3A6BC"), a)
    for k in range(6): oval(c, x - w * 0.36 + w * 0.72 * (k + 0.5) / 6, y + h * 0.02, w * 0.055, h * 0.07 + (k % 2) * 6); c.set_source_rgba(*hx("F3A6BC"), a); c.fill()
    for k in range(4): oval(c, x + (k - 1.5) * w * 0.2, y + h * 0.27, 8, 8); c.set_source_rgba(*hx("F2B632"), a); c.fill()


def p_stool(c, x, y, w, h, a, t, v, col, e):
    """A small round table, its top at y - h/2."""
    for d in (-1, 1): poly(c, [(x + d * w * 0.26, y - h * 0.4), (x + d * w * 0.34, y - h * 0.4), (x + d * w * 0.42, y + h * 0.5), (x + d * w * 0.34, y + h * 0.5)]); fill(c, hx("8A5534"), a)
    oval(c, x, y - h * 0.42, w * 0.52, h * 0.1); fill(c, hx("B87A48"), a)


def p_shade(c, x, y, w, h, a, t, v, col, e):
    """The lights go out: darkness over everything drawn before it."""
    c.rectangle(-200, -200, W + 400, H + 400); c.set_source_rgba(0.012, 0.018, 0.05, 0.94 * a); c.fill()
    for d in (0, 34): oval(c, x + d - 17, y, 8, 10 if (t % 2.3) > 0.12 else 1); c.set_source_rgba(1, 1, 1, a); c.fill(); oval(c, x + d - 15, y + 1, 4, 5); c.set_source_rgba(*INK, a); c.fill()


def p_bubble(c, x, y, w, h, a, t, v, col, e):
    """Speech bubble. value = words, a new line with \\n. tail = x of the speaker's head."""
    lines = str(v or "").split("\n"); size = 46; lh = 58
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    while True:
        c.set_font_size(size); tw = max(c.text_extents(q)[2] for q in lines)
        if tw <= 800 or size < 28: break
        size -= 2
    w, h = tw + 76, lh * len(lines) + 52; tx = float(getattr(e, "tail", None) or x); x = min(max(x, w / 2 + 50), W - w / 2 - 50); tx = min(max(tx, x - w / 2 + 50), x + w / 2 - 50)
    L, T, R, B, r = x - w / 2, y - h / 2, x + w / 2, y + h / 2, 30; c.new_path(); c.new_sub_path()
    c.arc(R - r, T + r, r, -math.pi / 2, 0); c.arc(R - r, B - r, r, 0, math.pi / 2); c.line_to(tx + 22, B); c.line_to(tx, B + 44); c.line_to(tx - 22, B)
    c.arc(L + r, B - r, r, math.pi / 2, math.pi); c.arc(L + r, T + r, r, math.pi, 1.5 * math.pi); c.close_path(); fill(c, (1, 1, 1), a, 7)
    for k, q in enumerate(lines): word(c, q, x, T + 26 + lh * (k + 0.5), size, col or INK, a, False)


def p_party(c, x, y, w, h, a, t, v, col, e):
    """Bunting and confetti for a happy ending, in any world."""
    cols = ("E5484D", "F2B632", "3FA7A0", "4C86D6", "E0719A"); n = 11; pt = lambda u: (W * u, 250 + 120 * math.sin(math.pi * u) + 4 * math.sin(t * 2 + u * 8))
    c.new_path(); c.move_to(*pt(0)); [c.line_to(*pt(k / 40)) for k in range(1, 41)]; c.set_source_rgba(1, 1, 1, a); c.set_line_width(5); c.stroke()
    for k in range(n): p1, p2 = pt((k + 0.12) / n), pt((k + 0.88) / n); poly(c, [p1, p2, ((p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2 + 84)]); fill(c, hx(cols[k % 5]), a, 4)
    for k in range(46): c.save(); c.translate((k * 173 + 30 * math.sin(t * 2 + k)) % W, (k * 211 + t * 170) % 1250); c.rotate(t * 3 + k); c.rectangle(-8, -5, 16, 10); c.set_source_rgba(*hx(cols[k % 5]), a); c.fill(); c.restore()


def p_umbrella(c, x, y, w, h, a, t, v, col, e):
    """A closed umbrella. value 'wet' = dripping into a puddle."""
    col = col or hx("E5484D")
    if v == "wet":
        oval(c, x, y + h * 0.5, w * 0.95, h * 0.07); c.set_source_rgba(*hx("7FC4F5"), a * 0.85); c.fill()
        for k in range(3): p = (t * 0.9 + k / 3) % 1; oval(c, x + (k - 1) * w * 0.3, y + h * (0.22 + 0.26 * p), 6, 9); c.set_source_rgba(*hx("9AD4FB"), a * (1 - p * 0.5)); c.fill()
    c.new_path(); c.move_to(x, y - h * 0.34); c.line_to(x, y - h * 0.44); c.curve_to(x, y - h * 0.56, x + w * 0.42, y - h * 0.56, x + w * 0.42, y - h * 0.42); c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_source_rgba(*INK, a); c.set_line_width(20); c.stroke_preserve(); c.set_source_rgba(*hx("B87A48"), a); c.set_line_width(11); c.stroke()
    poly(c, [(x - w * 0.16, y - h * 0.34), (x + w * 0.16, y - h * 0.34), (x + w * 0.42, y + h * 0.1), (x + w * 0.05, y + h * 0.46), (x - w * 0.05, y + h * 0.46), (x - w * 0.42, y + h * 0.1)]); fill(c, col, a)
    for d in (-0.14, 0.14): c.new_path(); c.move_to(x + d * w * 0.5, y - h * 0.32); c.line_to(x + d * w, y + h * 0.3); c.set_source_rgba(*INK, a * 0.4); c.set_line_width(4); c.stroke()


def p_necklace(c, x, y, w, h, a, t, v, col, e):
    rr(c, x - w * 0.42, y - h * 0.5, w * 0.84, h, 26); fill(c, hx("4A2340"), a)
    c.new_path(); c.arc(x, y - h * 0.2, w * 0.26, 0.05, math.pi - 0.05); c.set_source_rgba(*INK, a); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgba(*hx("F2C94C"), a); c.set_line_width(8); c.stroke()
    gy = y + h * 0.17; poly(c, [(x, gy + h * 0.2), (x - w * 0.15, gy), (x - w * 0.08, gy - h * 0.09), (x + w * 0.08, gy - h * 0.09), (x + w * 0.15, gy)]); fill(c, col or hx("35C5B5"), a)
    k = max(0, math.sin(t * 3)) ** 6; c.new_path()
    for d in range(4): an = d * math.pi / 2; c.move_to(x + w * 0.1, gy - h * 0.08); c.line_to(x + w * 0.1 + 24 * k * math.cos(an), gy - h * 0.08 + 24 * k * math.sin(an))
    c.set_source_rgba(1, 1, 1, a); c.set_line_width(5); c.stroke()


def old_coin(c, x, y, r, a, v=None, worn=False):
    """An old gold coin with a head on it. v = words stamped under the head; worn = the face is almost gone."""
    oval(c, x, y, r, r); fill(c, hx("D9A62E"), a, 6); oval(c, x, y, r * 0.84, r * 0.84); c.set_source_rgba(*hx("B98618"), a); c.set_line_width(max(3, r * 0.05)); c.stroke()
    k = a * (0.22 if worn else 1); up = r * (0.16 if v else 0); z = 0.8 if v else 1.0; c.set_source_rgba(*hx("8A5F0C"), k)
    oval(c, x, y - up - r * 0.16 * z, r * 0.25 * z, r * 0.29 * z); c.fill()
    c.new_path(); c.move_to(x - r * 0.42 * z, y - up + r * 0.56 * z); c.curve_to(x - r * 0.36 * z, y - up + r * 0.12 * z, x + r * 0.36 * z, y - up + r * 0.12 * z, x + r * 0.42 * z, y - up + r * 0.56 * z); c.close_path(); c.fill()
    if v: word(c, v, x, y + r * 0.5, r * 0.36, INK, a, False)
    c.new_path(); c.arc(x, y, r * 0.7, math.pi * 1.1, math.pi * 1.4); c.set_source_rgba(1, 1, 1, a * 0.55); c.set_line_width(max(3, r * 0.07)); c.stroke()


def p_coin(c, x, y, w, h, a, t, v, col, e):
    """One old coin. value = words stamped on it (like 44 BC), or "worn" for a face rubbed smooth."""
    old_coin(c, x, y, w * 0.48, a, None if v in (None, "worn") else v, v == "worn")


def p_coins(c, x, y, w, h, a, t, v, col, e):
    """Three old coins standing on a velvet tray, the last one worn smooth."""
    rr(c, x - w / 2, y + h * 0.26, w, h * 0.24, 12); fill(c, hx("4A2340"), a)
    for k in range(3): old_coin(c, x + (k - 1) * w * 0.31, y - h * 0.06, w * 0.15, a, None, k == 2)


def p_book(c, x, y, w, h, a, t, v, col, e):
    """A closed book standing up. value = a short word on the cover."""
    rr(c, x - w * 0.42, y - h * 0.48, w * 0.88, h * 0.96, 8); fill(c, hx("F4EEDD"), a); rr(c, x - w * 0.5, y - h * 0.5, w * 0.92, h, 10); fill(c, col or hx("B3423F"), a)
    c.rectangle(x - w * 0.5, y - h * 0.47, w * 0.13, h * 0.94); c.set_source_rgba(*INK, a * 0.25); c.fill(); rr(c, x - w * 0.28, y - h * 0.3, w * 0.6, h * 0.3, 6); c.set_source_rgba(*hx("F2C94C"), a); c.fill()
    if v: word(c, v, x + w * 0.02, y - h * 0.15, min(40, 0.9 * w / max(1, len(str(v)))), INK, a, False)


def p_painting(c, x, y, w, h, a, t, v, col, e):
    rr(c, x - w / 2, y - h / 2, w, h, 8); fill(c, hx("C9962F"), a); c.rectangle(x - w * 0.4, y - h * 0.38, w * 0.8, h * 0.76); c.set_source_rgba(*hx("BFE3F2"), a); c.fill()
    oval(c, x + w * 0.18, y - h * 0.16, w * 0.09, w * 0.09); c.set_source_rgba(*hx("F2B632"), a); c.fill(); poly(c, [(x - w * 0.4, y + h * 0.38), (x - w * 0.12, y - h * 0.1), (x + w * 0.08, y + h * 0.18), (x + w * 0.2, y), (x + w * 0.4, y + h * 0.38)]); c.set_source_rgba(*(col or hx("3FA7A0")), a); c.fill()


def p_clock(c, x, y, w, h, a, t, v, col, e):
    """A wall clock. value = time like 9:00."""
    hh, mm = (str(v or "9:00").split(":") + ["0"])[:2]; r = w * 0.48; oval(c, x, y, r, r); fill(c, col or hx("B87A48"), a, 6); oval(c, x, y, r * 0.84, r * 0.84); fill(c, (1, 1, 0.97), a)
    for k in range(12): an = k * TAU / 12; oval(c, x + r * 0.7 * math.sin(an), y - r * 0.7 * math.cos(an), 4 if k % 3 else 7, 4 if k % 3 else 7); c.set_source_rgba(*INK, a); c.fill()
    for an, ln, lw in (((int(hh) % 12 + int(mm) / 60) * TAU / 12, 0.42, 11), (int(mm) * TAU / 60, 0.62, 7)): c.new_path(); c.move_to(x, y); c.line_to(x + r * ln * math.sin(an), y - r * ln * math.cos(an)); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*INK, a); c.set_line_width(lw); c.stroke()


def p_sundial(c, x, y, w, h, a, t, v, col, e):
    st = hx("B9B3C4"); rr(c, x - w * 0.16, y - h * 0.1, w * 0.32, h * 0.5, 8); fill(c, st, a); rr(c, x - w * 0.34, y + h * 0.36, w * 0.68, h * 0.14, 8); fill(c, st, a)
    oval(c, x, y - h * 0.16, w * 0.5, h * 0.16); fill(c, hx("DAD5E2"), a); poly(c, [(x - w * 0.06, y - h * 0.14), (x + w * 0.2, y - h * 0.14), (x - w * 0.06, y - h * 0.5)]); fill(c, hx("C9962F"), a)


def p_cat(c, x, y, w, h, a, t, v, col, e):
    y -= 9 * abs(math.sin(t * 11)) * getattr(e, "moving", 0); b = col or hx("F0933E"); tl = 8 * math.sin(t * 2.5); c.new_path(); c.move_to(x + w * 0.28, y + h * 0.4); c.curve_to(x + w * 0.62, y + h * 0.4, x + w * 0.5 + tl, y - h * 0.1, x + w * 0.4 + tl, y - h * 0.18)
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_source_rgba(*INK, a); c.set_line_width(25); c.stroke_preserve(); c.set_source_rgba(*b, a); c.set_line_width(16); c.stroke()
    c.new_path(); c.move_to(x - w * 0.3, y + h * 0.48); c.curve_to(x - w * 0.34, y - h * 0.1, x + w * 0.34, y - h * 0.1, x + w * 0.3, y + h * 0.48); c.close_path(); fill(c, b, a)
    for d in (-1, 1): poly(c, [(x + d * w * 0.26, y - h * 0.26), (x + d * w * 0.25, y - h * 0.52), (x + d * w * 0.05, y - h * 0.38)]); fill(c, b, a)
    oval(c, x, y - h * 0.18, w * 0.29, h * 0.22); fill(c, b, a)
    if v == "back": return   # looking away from us
    for d in (-1, 1): oval(c, x + d * w * 0.11, y - h * 0.2, 5, 8 if (t % 3.1) > 0.12 else 1); c.set_source_rgba(*INK, a); c.fill()
    oval(c, x, y - h * 0.12, 6, 4); c.set_source_rgba(*hx("E0607E"), a); c.fill()


def p_panel(c, x, y, w, h, a, t, v, col, e):
    """A dark close-up backdrop over everything, so one thing can fill the screen."""
    c.rectangle(-300, -300, W + 600, H + 600); c.set_source_rgba(*hx("10162C"), a); c.fill()
    g = cairo.RadialGradient(W / 2, 860, 60, W / 2, 860, 760); g.add_color_stop_rgba(0, *hx("4A5A93"), a * 0.85); g.add_color_stop_rgba(1, *hx("10162C"), 0); c.set_source(g); c.rectangle(-300, -300, W + 600, H + 600); c.fill()


def star_gem(c, x, y, r, a, t, fog=0.0):
    """The Blue Star: a big cut stone. fog 0 to 1 = breath on the glass."""
    pts = [(-0.62, -0.62), (0.62, -0.62), (1, -0.18), (0, 1), (-1, -0.18)]; P = [(x + r * px, y + r * py) for px, py in pts]; poly(c, P); fill(c, hx("2F7BE0"), a, max(3, r * 0.05))
    for tri, cc in ((((-0.62, -0.62), (-0.3, -0.18), (-1, -0.18)), "6FB2FF"), (((-0.62, -0.62), (0, -0.62), (-0.3, -0.18)), "A9D3FF"), (((0, -0.62), (0.3, -0.18), (-0.3, -0.18)), "7CBBFF"), (((0, -0.62), (0.62, -0.62), (0.3, -0.18)), "C7E4FF"), (((0.62, -0.62), (1, -0.18), (0.3, -0.18)), "4E97F2"), (((-1, -0.18), (-0.3, -0.18), (0, 1)), "3A86E8"), (((-0.3, -0.18), (0.3, -0.18), (0, 1)), "5FA6F8"), (((0.3, -0.18), (1, -0.18), (0, 1)), "2566C4")):
        poly(c, [(x + r * px, y + r * py) for px, py in tri]); c.set_source_rgba(*hx(cc), a); c.fill_preserve(); c.set_source_rgba(1, 1, 1, 0.25 * a); c.set_line_width(max(1.5, r * 0.012)); c.stroke()
    if fog > 0.01:
        c.save(); poly(c, P); c.clip(); g = cairo.RadialGradient(x, y - r * 0.05, r * 0.1, x, y - r * 0.05, r * 1.15); g.add_color_stop_rgba(0, 0.93, 0.96, 1, 0.95 * fog * a); g.add_color_stop_rgba(1, 0.88, 0.92, 1, 0.66 * fog * a); c.set_source(g); c.paint(); c.restore()
    k = (1 - fog) * max(0, math.sin(t * 2.6)) ** 5
    for d in range(4): an = d * math.pi / 2; c.new_path(); c.move_to(x + r * 0.5, y - r * 0.45); c.line_to(x + r * (0.5 + 0.4 * k * math.cos(an)), y + r * (-0.45 + 0.4 * k * math.sin(an))); c.set_source_rgba(1, 1, 1, a); c.set_line_width(max(3, r * 0.04)); c.stroke()


def p_gem(c, x, y, w, h, a, t, v, col, e):
    """The stone filling the screen. value 0 = clear, 1 = foggy."""
    try: f = float(v or 0)
    except (TypeError, ValueError): f = 0.0
    star_gem(c, x, y, w * 0.48, a, t, f)


def p_bluestar(c, x, y, w, h, a, t, v, col, e):
    """The Blue Star on its gold chain."""
    c.new_path(); c.move_to(x - w * 0.42, y - h * 0.48); c.curve_to(x - w * 0.36, y + h * 0.04, x - w * 0.1, y + h * 0.1, x, y + h * 0.1); c.curve_to(x + w * 0.1, y + h * 0.1, x + w * 0.36, y + h * 0.04, x + w * 0.42, y - h * 0.48)
    c.set_source_rgba(*INK, a); c.set_line_width(w * 0.055); c.stroke_preserve(); c.set_source_rgba(*hx("F2C94C"), a); c.set_line_width(w * 0.03); c.stroke(); star_gem(c, x, y + h * 0.26, w * 0.17, a, t)


def p_jewelbox(c, x, y, w, h, a, t, v, col, e):
    """A wooden jewel box. value: shut, full (open, necklace in white wool), empty (open, wool only)."""
    wood, gold = hx("7A4526"), hx("F2C94C"); op = v in ("full", "empty")
    if op:
        rr(c, x - w * 0.5, y - h * 0.5, w, h * 0.5, w * 0.05); fill(c, mix(wood, INK, 0.2), a, w * 0.014); rr(c, x - w * 0.44, y - h * 0.44, w * 0.88, h * 0.4, w * 0.04); fill(c, hx("4A2340"), a, 0)
        for k in range(9): oval(c, x + (k - 4) * w * 0.1, y + h * 0.03 - (k % 2) * h * 0.045, w * 0.085, h * 0.1); c.set_source_rgba(*hx("F3F0E8" if k % 2 else "E3DED2"), a); c.fill()
        if v == "full":
            c.new_path(); c.arc(x, y - h * 0.17, w * 0.15, 0.1, math.pi - 0.1); c.set_source_rgba(*INK, a); c.set_line_width(w * 0.034); c.stroke_preserve(); c.set_source_rgba(*gold, a); c.set_line_width(w * 0.02); c.stroke(); star_gem(c, x, y + h * 0.0, w * 0.095, a, t)
            for k in (-1, 1): oval(c, x + k * w * 0.17, y + h * 0.04, w * 0.08, h * 0.08); c.set_source_rgba(*hx("F8F6F0"), a); c.fill()
    else: rr(c, x - w * 0.5, y - h * 0.2, w, h * 0.34, w * 0.1); fill(c, mix(wood, (1, 1, 1), 0.08), a, w * 0.014)
    rr(c, x - w * 0.5, y + h * 0.06, w, h * 0.44, w * 0.04); fill(c, wood, a, w * 0.014)
    for d in (-1, 1): rr(c, x + d * w * 0.4 - w * 0.03, y + h * 0.06, w * 0.06, h * 0.44, 3); c.set_source_rgba(*gold, a); c.fill()
    rr(c, x - w * 0.07, y + h * 0.1, w * 0.14, h * 0.2, w * 0.02); fill(c, gold, a, w * 0.01); oval(c, x, y + h * 0.17, w * 0.018, w * 0.018); c.set_source_rgba(*INK, a); c.fill(); c.rectangle(x - w * 0.007, y + h * 0.17, w * 0.014, h * 0.08); c.fill()


def p_letter(c, x, y, w, h, a, t, v, col, e):
    """Handwriting on old paper. value = lines, a new line with \\n."""
    c.save(); c.translate(x, y); c.rotate(-0.025); rr(c, -w / 2 + 10, -h / 2 + 14, w, h, 8); c.set_source_rgba(0, 0, 0, 0.35 * a); c.fill(); rr(c, -w / 2, -h / 2, w, h, 8); fill(c, col or hx("F6EBCF"), a, 5)
    lines = str(v or "").split("\n"); size = min(74, h * 0.72 / len(lines)); c.select_font_face("Latin Modern Roman", cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_NORMAL)
    while True:
        c.set_font_size(size); tw = max(c.text_extents(q)[2] for q in lines)
        if tw <= w * 0.86 or size < 20: break
        size -= 2
    lh = size * 1.32; y0 = -lh * (len(lines) - 1) / 2 + size * 0.3
    for k, q in enumerate(lines): c.new_path(); c.move_to(-tw / 2, y0 + k * lh); c.text_path(q); c.set_source_rgba(*hx("27408B"), a); c.fill_preserve(); c.set_line_width(size * 0.028); c.stroke()
    c.restore()


def p_sack(c, x, y, w, h, a, t, v, col, e):
    """A farmer's big bag. value: shut, wiggle, or cat (Biscuit looks out)."""
    b = hx("B58A55"); sh = 5 * math.sin(t * 22) if v == "wiggle" else 0; x += sh
    if v == "cat": p_cat(c, x, y - h * 0.34, w * 0.72, h * 0.8, a, t, None, None, e)
    c.new_path(); c.move_to(x - w * 0.34, y - h * 0.22); c.curve_to(x - w * 0.6, y + h * 0.1, x - w * 0.52, y + h * 0.5, x - w * 0.36, y + h * 0.5); c.line_to(x + w * 0.36, y + h * 0.5); c.curve_to(x + w * 0.52, y + h * 0.5, x + w * 0.6, y + h * 0.1, x + w * 0.34, y - h * 0.22); c.close_path(); fill(c, b, a)
    if v != "cat": poly(c, [(x - w * 0.34, y - h * 0.5), (x + w * 0.34, y - h * 0.5), (x + w * 0.2, y - h * 0.24), (x - w * 0.2, y - h * 0.24)]); fill(c, b, a)
    rr(c, x - w * (0.36 if v == "cat" else 0.24), y - h * 0.28, w * (0.72 if v == "cat" else 0.48), h * 0.09, 8); fill(c, hx("8A5534"), a); rr(c, x - w * 0.16, y + h * 0.06, w * 0.34, h * 0.24, 5); fill(c, hx("C8705A"), a, 3)


def p_eyes(c, x, y, w, h, a, t, v, col, e):
    """Two small glowing eyes in the dark."""
    for d in (-1, 1): oval(c, x + d * w * 0.24, y, w * 0.13, h * 0.3); c.set_source_rgba(*hx("C8F26B"), a); c.fill(); oval(c, x + d * w * 0.24, y, w * 0.04, h * 0.24); c.set_source_rgba(*INK, a); c.fill()


def p_helmet(c, x, y, w, h, a, t, v, col, e):
    c.new_path(); c.arc(x, y + h * 0.3, w * 0.48, math.pi, TAU); c.close_path(); fill(c, hx("B9C2D3"), a); poly(c, [(x - w * 0.07, y - h * 0.3), (x + w * 0.07, y - h * 0.3), (x + w * 0.04, y - h * 0.62), (x - w * 0.04, y - h * 0.62)]); fill(c, hx("D9534F"), a)


def p_lid(c, x, y, w, h, a, t, v, col, e):
    """The seat cushion, lifted up against the back of the seat."""
    rr(c, x - w / 2, y - h / 2, w, h, 20); fill(c, hx("C4505F"), a, 4); rr(c, x - w * 0.4, y - h * 0.36, w * 0.8, h * 0.72, 14); c.set_source_rgba(0, 0, 0, 0.14 * a); c.fill()
    rr(c, x - w * 0.49, y + h * 0.36, w * 0.98, h * 0.3, 8); c.set_source_rgba(*hx("1A0E14"), a); c.fill()


def p_seatbox(c, x, y, w, h, a, t, v, col, e):
    """The open box under a train seat, drawn in front of whoever is hiding in it."""
    rr(c, x - 102, 1118, 204, 88, 12); fill(c, hx("9C3543"), a, 4); rr(c, x - 84, 1134, 168, 52, 8); c.set_source_rgba(0, 0, 0, 0.16 * a); c.fill()
    for d in (-1, 1): rr(c, x + d * 105 - 15, 1066, 30, 140, 13); fill(c, hx("7A2733"), a, 4); rr(c, x + d * 105 - 18, 1054, 36, 26, 12); fill(c, hx("A83A48"), a, 4)


def p_plaque(c, x, y, w, h, a, t, v, col, e):
    """A small sign. value = words, a new line with \\n."""
    rr(c, x - w / 2, y - h / 2, w, h, 10); fill(c, hx("F4F1E6"), a, 4); rr(c, x - w / 2 + 7, y - h / 2 + 7, w - 14, h - 14, 6); c.set_source_rgba(*hx("C2453F"), a); c.set_line_width(3.5); c.stroke()
    ls = str(v or "").split("\n"); c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); size = (h - 30) / len(ls) * 0.9
    c.set_font_size(size); m = max(c.text_extents(q)[2] for q in ls); size = min(size, size * (w - 34) / m)
    for k, q in enumerate(ls): word(c, q, x, y + (k - (len(ls) - 1) / 2) * size * 1.16, size, INK, a, False)


def p_coat(c, x, y, w, h, a, t, v, col, e):
    """A guard's coat hanging on a brass hook."""
    b = hx("2F4A86"); oval(c, x, y - h * 0.5, 11, 11); fill(c, hx("E8B23A"), a, 3)
    c.new_path(); c.move_to(x - w * 0.16, y - h * 0.46); c.line_to(x + w * 0.16, y - h * 0.46); c.curve_to(x + w * 0.5, y - h * 0.3, x + w * 0.46, y + h * 0.1, x + w * 0.44, y + h * 0.5); c.line_to(x - w * 0.44, y + h * 0.5); c.curve_to(x - w * 0.46, y + h * 0.1, x - w * 0.5, y - h * 0.3, x - w * 0.16, y - h * 0.46); c.close_path(); fill(c, b, a, 4)
    c.new_path(); c.move_to(x, y - h * 0.4); c.line_to(x, y + h * 0.5); c.set_source_rgba(*INK, a); c.set_line_width(3); c.stroke()
    for k in range(3): oval(c, x + w * 0.09, y - h * 0.18 + k * h * 0.2, 5, 5); c.set_source_rgba(*hx("E8B23A"), a); c.fill()
    if v == "letter": c.save(); c.translate(x - w * 0.24, y + h * 0.08); c.rotate(-0.15); rr(c, -17, -24, 34, 34, 3); fill(c, hx("F6EBCF"), a, 3); c.restore()
    rr(c, x - w * 0.4, y + h * 0.12, w * 0.3, h * 0.2, 4); fill(c, mix(b, INK, 0.2), a, 3)


def p_smudge(c, x, y, w, h, a, t, v, col, e):
    """Wet blue ink, dragged sideways by a thumb."""
    for k in range(40): p = k / 39; oval(c, x - w * 0.42 + p * w * 0.86, y + math.sin(p * 5) * h * 0.05 + (k % 3 - 1) * h * 0.1, w * 0.07, h * (0.3 - 0.14 * p)); c.set_source_rgba(*hx("27408B"), a * 0.13 * (1 - 0.7 * p)); c.fill()


def p_strawhat(c, x, y, w, h, a, t, v, col, e):
    """The straw hat Gus left behind, upside down. value "ticket" = a ticket sticks out of it."""
    b = hx("E6C26B"); c.new_path(); c.arc(x, y, w * 0.28, 0, math.pi); c.close_path(); fill(c, b, a, 6); oval(c, x, y, w * 0.5, h * 0.2); fill(c, b, a, 6); oval(c, x, y, w * 0.28, h * 0.11); fill(c, hx("8A6A34"), a, 5)
    if v == "ticket": c.save(); c.rectangle(x - w, y - h * 2, 2 * w, h * 2.02); c.clip(); c.translate(x + w * 0.03, y - h * 0.1); c.rotate(0.14); rr(c, -w * 0.11, -h * 0.34, w * 0.22, h * 0.5, 6); fill(c, hx("F3E3B3"), a, 5); rr(c, -w * 0.08, -h * 0.26, w * 0.16, h * 0.06, 3); c.set_source_rgba(*hx("2C5A63"), a); c.fill(); c.restore()


def p_ticket(c, x, y, w, h, a, t, v, col, e):
    """A paper ticket. value = lines, a new line with \\n; the last line is the name."""
    c.save(); c.translate(x, y); c.rotate(-0.04); rr(c, -w / 2 + 10, -h / 2 + 14, w, h, 20); c.set_source_rgba(0, 0, 0, 0.35 * a); c.fill(); rr(c, -w / 2, -h / 2, w, h, 20); fill(c, hx("F3E3B3"), a, 6)
    for d in (-1, 1): oval(c, d * w / 2, 0, 26, 26); fill(c, hx("1C2547"), a, 5)
    rr(c, -w / 2 + 44, -h / 2 + 26, w - 88, h * 0.27, 10); c.set_source_rgba(*hx("2C5A63"), a); c.fill(); ls = str(v or "").split("\n")
    for q, yy, s, cc in zip(ls, (-h * 0.235, h * 0.05, h * 0.33), (h * 0.16, h * 0.13, h * 0.19), ((1, 1, 1), INK, hx("B3373F"))): word(c, q, 0, yy, s, cc, a, False)
    c.restore()


PROPS = {"strawhat": (560, 400, p_strawhat), "ticket": (800, 430, p_ticket), "lid": (186, 150, p_lid), "seatbox": (204, 90, p_seatbox), "plaque": (196, 84, p_plaque), "coat": (104, 150, p_coat), "smudge": (330, 110, p_smudge), "panel": (40, 40, p_panel), "gem": (600, 600, p_gem), "bluestar": (300, 300, p_bluestar), "jewelbox": (200, 170, p_jewelbox), "letter": (860, 520, p_letter), "sack": (190, 210, p_sack), "eyes": (70, 40, p_eyes), "helmet": (116, 74, p_helmet), "oldcoin": (190, 190, p_coin), "coins": (330, 150, p_coins), "party": (40, 40, p_party), "umbrella": (110, 260, p_umbrella), "necklace": (210, 230, p_necklace), "book": (160, 210, p_book), "painting": (250, 210, p_painting),
         "clock": (200, 200, p_clock), "sundial": (200, 240, p_sundial), "cat": (190, 200, p_cat), "birthday": (240, 220, p_birthday), "stool": (320, 190, p_stool), "shade": (40, 40, p_shade), "bubble": (600, 160, p_bubble), "bar": (300, 110, p_bar), "actor": (170, 340, p_actor), "bottle": (100, 200, p_bottle), "mouse": (220, 120, p_mouse), "pill": (150, 66, p_pill), "torch": (90, 170, p_torch),
         "boat": (300, 110, p_boat), "wolf": (220, 180, lambda c, x, y, w, h, a, t, v, col, e: beast(c, x, y, w, a, hx("7E879C"), hx("5B6479"), True)),
         "farmgoat": (200, 170, lambda c, x, y, w, h, a, t, v, col, e: beast(c, x, y, w, a, hx("F1ECE0"), hx("E3C9B0"), False)),
         "cabbage": (120, 120, p_cabbage), "bulb": (170, 230, p_bulb), "switch": (110, 170, p_switch), "jug": (230, 300, p_jug), "scale": (560, 420, p_scale),
         "hat": (150, 120, p_hat), "grid": (560, 560, p_grid), "trophy": (170, 210, p_trophy), "snail": (150, 100, p_snail), "well": (230, 620, p_well),
         "note": (300, 110, p_note), "piece": (110, 110, p_piece)}
