"""People who can act: they walk with real steps, turn, sit, kneel, point, reach, knock and hold things.
Used by the long stories. A person has a list of poses over time and blends smoothly from one to the next."""
import math
import cairocffi as cairo
import worlds
from worlds import W, H, INK, TAU, SKIN, LOOKS, hx, mix, fill, oval, rr, poly, glow, pine, snow, boards, sky

BASE = dict(L=(-50, 72), R=(50, 72), lean=0.0, crouch=0.0, sit=0.0, back=0.0, peek=0.0, nod=0.0, fall=0.0)
# every pose is written for someone facing right; facing left mirrors it. R is the hand on the side they face.
POSES = {"idle": {}, "sit": dict(L=(-30, 62), R=(30, 62), sit=1), "sit_shrug": dict(L=(-80, 26), R=(80, 26), sit=1), "sit_hug": dict(L=(-6, 50), R=(48, 44), sit=1), "sit_point": dict(R=(104, -24), L=(-30, 62), sit=1),
    "sit_gasp": dict(L=(-36, -42), R=(36, -42), sit=1, lean=-0.06), "hips": dict(L=(-36, 50), R=(36, 50)), "point": dict(R=(110, -10), L=(-46, 68), lean=0.05), "point_up": dict(R=(88, -62), L=(-46, 68), lean=-0.04), "point_down": dict(R=(86, 62), L=(-46, 66), lean=0.1),
    "think": dict(R=(14, -24), L=(22, 36)), "gasp": dict(L=(-36, -42), R=(36, -42), lean=-0.1), "shrug": dict(L=(-84, 24), R=(84, 24)), "hands_up": dict(L=(-70, -52), R=(70, -52), lean=-0.08),
    "cross": dict(L=(26, 32), R=(-26, 40)), "heart": dict(R=(4, 18), L=(-46, 68)), "letter": dict(L=(8, 30), R=(56, 30), nod=0.1), "show": dict(R=(98, -34), L=(-46, 68)), "high": dict(R=(76, -58), L=(-46, 66), lean=-0.05),
    "tug": dict(L=(66, 18), R=(84, 22), lean=-0.16), "push": dict(L=(-56, -56), R=(56, -56), back=1), "reach_up": dict(L=(-60, -62), R=(60, -62), back=1), "wipe": dict(L=(-46, 66), R=(74, -60), back=1),
    "search_low": dict(L=(8, 84), R=(84, 66), crouch=1, lean=0.38), "knock": dict(L=(-20, 78), R=(84, 44), crouch=0.9, lean=0.16), "listen": dict(L=(10, 84), R=(88, 30), crouch=1, lean=0.42), "lift": dict(L=(40, -34), R=(94, -44), lean=0.06),
    "sneak": dict(R=(58, -62), L=(-40, 60), lean=0.06), "hat_off": dict(R=(56, -66), L=(-46, 68)), "hat_low": dict(R=(66, 64), L=(-46, 68)), "clap": dict(L=(4, 12), R=(36, 12)), "bow": dict(R=(6, 24), L=(-84, 30), lean=0.34, nod=0.12),
    "block": dict(L=(-106, 6), R=(106, 6)), "rummage": dict(L=(-38, 62), R=(-22, 60), nod=0.2, lean=-0.04), "comfort": dict(R=(102, 6), L=(-46, 66), lean=0.12), "sway": dict(L=(-92, 2), R=(92, 30), lean=0.24), "sway_back": dict(L=(-92, 30), R=(92, 2), lean=-0.16),
    "sit_sleep": dict(L=(-22, 64), R=(22, 64), sit=1, nod=0.22, lean=0.05), "sit_give": dict(L=(34, 18), R=(96, 14), sit=1, lean=0.08), "sit_lean": dict(L=(-30, 62), R=(56, 36), sit=1, lean=0.14), "carry": dict(L=(-26, 40), R=(40, 40)), "sit_carry": dict(L=(-30, 42), R=(34, 42), sit=1), "give": dict(L=(44, 16), R=(104, 12), lean=0.08), "shake": dict(L=(-26, 30), R=(40, 30)), "pet": dict(R=(96, 30), L=(-46, 66), crouch=0.3, lean=0.2),
    "run": dict(L=(-40, 34), R=(54, 24), lean=0.3), "grab": dict(R=(108, 6), L=(-46, 60), lean=0.3), "fall": dict(L=(44, -64), R=(70, -58), fall=1), "fallen": dict(R=(74, 20), L=(20, 60), fall=0.96, nod=-0.2), "hug": dict(R=(66, 2), L=(52, 34), lean=0.1), "pick": dict(R=(80, 92), L=(-20, 70), crouch=1, lean=0.5), "held": dict(L=(-34, 64), R=(-14, 64), lean=-0.05),
    "peek": dict(L=(-60, -44), R=(60, -44), peek=1), "call": dict(R=(96, 26), L=(-46, 66), lean=0.16), "wave": dict(R=(66, -62), L=(-46, 68)), "no": dict(L=(-64, 62), R=(64, 62))}
ease = lambda p: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, p)))


def pose(name, face):
    q = {**BASE, **POSES[name], "face": float(face)}
    if face < 0: q["L"], q["R"] = (-q["R"][0], q["R"][1]), (-q["L"][0], q["L"][1]); q["lean"] = -q["lean"]; q["nod"] = -q["nod"]; q["fall"] = -q["fall"]
    return q


def blend(a, b, p): return {k: ((a[k][0] + (b[k][0] - a[k][0]) * p, a[k][1] + (b[k][1] - a[k][1]) * p) if isinstance(a[k], tuple) else a[k] + (b[k] - a[k]) * p) for k in a}


def joint(x0, y0, x1, y1, l1, l2, want):
    """Elbow or knee between two points. want = (x, y) direction the joint should stick out."""
    dx, dy = x1 - x0, y1 - y0; d = max(1e-3, math.hypot(dx, dy)); m = l1 + l2 - 0.5
    if d > m: x1, y1 = x0 + dx * m / d, y0 + dy * m / d; dx, dy, d = x1 - x0, y1 - y0, m
    u = (l1 * l1 - l2 * l2 + d * d) / (2 * d); h = math.sqrt(max(0.0, l1 * l1 - u * u)); mx, my = x0 + dx * u / d, y0 + dy * u / d
    c1, c2 = (mx - dy * h / d, my + dx * h / d), (mx + dy * h / d, my - dx * h / d)
    return (c1 if c1[0] * want[0] + c1[1] * want[1] >= c2[0] * want[0] + c2[1] * want[1] else c2), (x1, y1)


def limb(c, pts, width, color, a):
    c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_rgba(*INK, a); c.set_line_width(width + 8); c.stroke_preserve(); c.set_source_rgba(*color, a); c.set_line_width(width); c.stroke()


def held(c, what, x, y, a, t):
    if what == "letter": c.save(); c.translate(x, y - 14); c.rotate(-0.1); rr(c, -30, -24, 60, 44, 4); fill(c, hx("F6EBCF"), a, 3); [(c.new_path(), c.move_to(-20, -12 + 10 * k), c.line_to(18 - 8 * (k == 2), -12 + 10 * k), c.set_source_rgba(*hx("27408B"), a), c.set_line_width(3), c.stroke()) for k in range(3)]; c.restore()
    elif what == "key": oval(c, x, y - 26, 10, 10); c.set_source_rgba(*INK, a); c.set_line_width(11); c.stroke_preserve(); c.set_source_rgba(*hx("F2C94C"), a); c.set_line_width(6); c.stroke(); limb(c, [(x, y - 16), (x, y + 8)], 5, hx("F2C94C"), a); limb(c, [(x, y + 6), (x + 9, y + 6)], 5, hx("F2C94C"), a)
    elif what == "hat": oval(c, x, y + 4, 50, 11); fill(c, hx("E6C26B"), a); c.new_path(); c.arc(x, y + 2, 27, math.pi, TAU); c.close_path(); fill(c, hx("E6C26B"), a)
    elif what == "yellowhat": oval(c, x, y + 4, 46, 9); fill(c, hx("F2B632"), a); rr(c, x - 26, y - 28, 52, 30, 12); fill(c, hx("F2B632"), a); c.rectangle(x - 26, y - 6, 52, 7); c.set_source_rgba(*hx("C2453F"), a); c.fill()
    elif what == "cap": c.new_path(); c.arc(x, y + 6, 32, math.pi, TAU); c.close_path(); fill(c, hx("23273D"), a); rr(c, x - 34, y, 68, 11, 5); fill(c, hx("C2453F"), a, 4)
    elif what == "helmet": c.new_path(); c.arc(x, y + 10, 34, math.pi, TAU); c.close_path(); fill(c, hx("B9C2D3"), a); poly(c, [(x - 6, y - 24), (x + 6, y - 24), (x + 3, y - 44), (x - 3, y - 44)]); fill(c, hx("D9534F"), a)
    elif what == "necklace": worlds.p_bluestar(c, x, y + 46, 104, 104, a, t, None, None, None)
    elif what.startswith("box"): worlds.p_jewelbox(c, x, y - 18, 92, 78, a, t, what[4:] or "shut", None, None)
    elif what == "star": glow(c, x, y - 26, 120, "8CC4FF", 0.55 * a); worlds.star_gem(c, x, y - 26, 25, a, t)


def p_person(c, x, y, w, h, a, t, v, col, e):
    look = LOOKS.get(getattr(e, "look", None) or "man", LOOKS["man"]); sk, hair, shirt, hat = SKIN[look[0]], hx(look[1]), col or hx(look[2]), look[3]
    seq = getattr(e, "poses", [(-1e9, "idle", 1)]); q = pose(*seq[0][1:]); name, began = seq[0][1], seq[0][0]
    for at, nm, face in seq[1:]:
        if t < at: break
        q = blend(q, pose(nm, face), ease((t - at) / 0.38)); name, began = nm, at
    side = 1 if q["face"] >= 0 else -1; k = h / 300 * (1 + (y - 1070) * 0.0012); walk = getattr(e, "moving", 0) if q["sit"] < 0.5 else 0
    ph = getattr(e, "walked", 0.0) / (120 * k) * TAU; talk = str(v or "").startswith("talk"); mood = str(v or "").split(":")[-1] if ":" in str(v or "") else (None if talk else v)
    L, R, lean = list(q["L"]), list(q["R"]), q["lean"]; u = t - began
    # small living movements on top of the pose
    breath = math.sin(t * 2.1 + x * 0.01); L[1] += 1.5 * breath; R[1] += 1.5 * breath
    act = R if side > 0 else L
    if talk and name not in ("letter", "cross", "sit_hug", "peek"): act[1] += 6 * math.sin(t * 7.3) * math.sin(t * 2.9); act[0] += 4 * math.sin(t * 5.1)
    if name == "knock": act[0] += 14 * max(0, math.sin((u - 0.42) * TAU / 0.3)) * (u > 0.42) * (u < 1.7)
    if name == "tug": s0 = math.sin(u * 11); L[0] += 7 * s0; R[0] += 7 * s0; lean -= side * 0.07 * s0
    if name == "push": L[1] -= 7 * abs(math.sin(u * 7)); R[1] -= 7 * abs(math.sin(u * 7))
    if name == "clap": s0 = 17 * abs(math.sin(u * 4.6)); L[0] -= s0; R[0] += s0
    if name == "wipe": act[0] += 24 * math.sin(u * 8) * side; act[1] += 12 * math.cos(u * 8)
    if name == "wave": act[0] += 13 * math.sin(u * 8)
    if name == "rummage": R[1] += 9 * math.sin(u * 13); R[0] += 7 * math.cos(u * 9)
    if name == "search_low": act[0] += 12 * math.sin(u * 5)
    if name == "reach_up": L[0] += 11 * math.sin(u * 6); R[0] += 11 * math.sin(u * 6)
    if name == "shake": s0 = 8 * math.sin(u * 24) * (u > 0.3); L[0] += s0; R[0] += s0
    if name == "pet": act[1] += 9 * math.sin(u * 6); act[0] += 5 * math.cos(u * 6)
    shiver = 2.2 * math.sin(t * 47) if mood == "scared" else 0
    if walk and name in ("idle", "run"): L[0] += 24 * math.cos(ph) * side; R[0] -= 24 * math.cos(ph) * side; L[1] -= 6; R[1] -= 6
    sit, peek = q["sit"] > 0.5, q["peek"] > 0.5; dy = 12 * q["sit"] + 44 * q["crouch"] - (abs(math.sin(ph)) * 5 if walk else 0); back = q["back"] > 0.5
    c.save(); c.translate(x + shiver, y); c.scale(k, k)
    if not peek: c.save(); c.translate(0, 150); c.scale(1, 0.16); c.new_path(); c.arc(0, 0, 62, 0, TAU); c.set_source_rgba(0, 0, 0, 0.28 * a * (1 - q["sit"])); c.fill(); c.restore()
    if abs(q["fall"]) > 0.01: c.translate(0, 128); c.rotate(1.42 * q["fall"]); c.translate(0, -128 + 24 * abs(q["fall"]))
    navy, shoe = hx("3A4268"), hx("191C30")
    if not sit and not peek:
        for d in (-1, 1):
            hip = (d * 17, 72 + dy); spread = 20 + 14 * q["crouch"]; fx, fy = d * spread, 144.0
            if walk: fx = d * 6 + 30 * math.cos(ph + (math.pi if d > 0 else 0)) * side; fy -= 17 * max(0, -math.sin(ph + (math.pi if d > 0 else 0)))
            if q["crouch"] > 0.3: fx += (-26 if d == -side else 10) * side * q["crouch"]
            kn, ft = joint(hip[0], hip[1], fx, fy - 6, *((39, 39) if walk or q["crouch"] > 0.02 else (34, 34)), (side if walk or q["crouch"] > 0.3 else d * 0.6, 0.0)); limb(c, [hip, kn, ft], 20, navy, a); oval(c, ft[0] + 7 * (side if walk or abs(q["face"]) > 0.6 else d), ft[1] + 7, 20, 10); fill(c, shoe, a, 4)
    c.translate(0, 72 + dy); c.rotate(lean); c.translate(0, -72)
    def arms():
        for d, hand in ((-side, L if side > 0 else R), (side, R if side > 0 else L)):
            sh = (d * 38, 8); el, hd = joint(*sh, hand[0], hand[1], 38, 38, (d * 1.0, 0.55)); limb(c, [sh, el, hd], 20, mix(shirt, INK, 0.1), a); oval(c, hd[0], hd[1], 12, 12); fill(c, sk, a)
        it = getattr(e, "holding", None); it = it.raw(t) if it else None
        for n, one in enumerate(str(it).split("+") if it else []):   # "a+b" = a in the near hand, b in the other
            if one.startswith("box") or (one == "letter" and name == "letter"): held(c, one, (L[0] + R[0]) / 2, (L[1] + R[1]) / 2 - 2, a, t); continue
            d = side if n == 0 else -side; el, hd = joint(d * 38, 8, *(R if d > 0 else L), 38, 38, (d, 0.55)); held(c, one, hd[0] + d * 4, hd[1], a, t)
    if back: arms()
    bot = 78 if sit or peek else 94; c.new_path(); c.move_to(-46, bot); c.curve_to(-56, 10, -40, -22, 0, -22); c.curve_to(40, -22, 56, 10, 46, bot); c.curve_to(20, bot + 7, -20, bot + 7, -46, bot); c.close_path(); fill(c, shirt, a)
    if look is LOOKS["ivy"]:   # Ivy's bag
        bx = -46 * side; limb(c, [(38 * side, -8), (bx * 0.86, 54)], 5, hx("6B3F24"), a); rr(c, bx - 21, 48, 42, 34, 8); fill(c, hx("8A5534"), a); rr(c, bx - 21, 48, 42, 15, 7); fill(c, hx("A0663F"), a, 3.5)
    if look is LOOKS["guard-bare"] or look is LOOKS["guard"]:
        rr(c, -46, 62, 92, 12, 4); fill(c, hx("23273D"), a, 3); rr(c, -9, 60, 18, 16, 3); fill(c, hx("F2C94C"), a, 3)
        if not back: poly(c, [(20 * side + 9 * math.cos(i * TAU / 5 - math.pi / 2), 18 + 9 * math.sin(i * TAU / 5 - math.pi / 2)) for i in (0, 2, 4, 1, 3)]); fill(c, hx("F2C94C"), a, 2.5)
    if sit:
        for d in (-1, 1): rr(c, d * 27 - 14, 84, 28, 50, 11); fill(c, hx("232842"), a); oval(c, d * 30, 136, 22, 12); fill(c, shoe, a)
        for d in (-1, 1): rr(c, d * 27 - 24, 50, 48, 54, 21); fill(c, navy, a); oval(c, d * 27, 88, 15, 9); c.set_source_rgba(1, 1, 1, 0.1 * a); c.fill()
    # the head turns with the body
    f = q["face"]; fx = 13 * f; c.save(); c.translate(0, -24); c.rotate(q["nod"] + 0.03 * math.sin(t * 3.1 + x) * (2 if talk else 1) + (0.09 * math.sin(u * 13) * math.exp(-u * 1.2) if name == "no" else 0)); c.translate(0, 24)
    if hat in ("long", "ivy"): rr(c, -56 - 3 * f, -112, 112, 110, 40); fill(c, hair, a)
    oval(c, 0, -72, 47, 52); fill(c, hair if back else sk, a)
    if not back:
        for d in (-1, 1):
            if d * f < 0.5 and hat not in ("long", "ivy"): oval(c, d * 46 - 4 * f, -66, 8, 12); fill(c, sk, a, 4)
        if hat in (None, "bun", "long", "cap", "ivy", "driver"): c.new_path(); c.move_to(-48, -76); c.curve_to(-54, -146, 54, -146, 48, -76); c.curve_to(28 + 10 * f, -104, -22 + 10 * f, -106, -48, -76); c.close_path(); fill(c, hair, a)
        elif hat == "straw":
            for d in (-1, 1): rr(c, d * 43 - 7, -98, 14, 30, 6); fill(c, hair, a, 3)
    elif hat in ("long", "ivy"): rr(c, -54, -100, 108, 96, 38); fill(c, hair, a)
    if hat == "bun": oval(c, 0, -138, 24, 22); fill(c, hair, a)
    if hat == "straw": oval(c, 0, -106, 74, 14); fill(c, hx("E6C26B"), a); c.new_path(); c.arc(0, -108, 38, math.pi, TAU); c.close_path(); fill(c, hx("E6C26B"), a); c.rectangle(-38, -118, 76, 9); c.set_source_rgba(*hx("8A5534"), a); c.fill()
    if hat == "helmet": c.new_path(); c.arc(0, -88, 50, math.pi, TAU); c.close_path(); fill(c, hx("B9C2D3"), a); rr(c, -52, -94, 104, 12, 6); fill(c, hx("8E99AE"), a, 4); poly(c, [(-8, -138), (8, -138), (4, -166), (-4, -166)]); fill(c, hx("D9534F"), a)
    if hat == "driver": c.new_path(); c.arc(0, -96, 50, math.pi, TAU); c.close_path(); fill(c, hx("23273D"), a); rr(c, -52, -106, 104, 16, 7); fill(c, hx("C2453F"), a, 4); rr(c, -34 + 34 * f, -94, 68, 12, 6); fill(c, hx("23273D"), a, 4)
    if hat == "ivy": oval(c, 0, -106, 68, 12); fill(c, hx("F2B632"), a); rr(c, -38, -150, 76, 44, 18); fill(c, hx("F2B632"), a); c.rectangle(-38, -120, 76, 11); c.set_source_rgba(*hx("C2453F"), a); c.fill()
    if not back and mood == "asleep":
        for d in (-1, 1): c.new_path(); c.arc(d * 18 + fx, -72, 8, 0.2, math.pi - 0.2); c.set_source_rgba(*INK, a); c.set_line_width(4); c.stroke()
        c.new_path(); c.arc(fx * 1.1, -44, 6, 0, TAU); c.set_source_rgba(*hx("7A2430"), a); c.fill()
        for n in range(3): z = (t * 0.45 + n / 3) % 1; worlds.word(c, "z", 62 + 26 * z, -100 - 70 * z, 24 + 16 * z, hx("CFE0FF"), a * math.sin(math.pi * z))
    elif not back:
        wide = mood in ("shock", "scared")
        for d in (-1, 1):
            ex = d * 18 + fx
            if wide: oval(c, ex, -70, 11, 12); fill(c, (1, 1, 1), a, 3)
            oval(c, ex + (2 * f if wide else 0), -70, 5.5, 7.5 if (t + x * 0.01) % 3.7 > 0.12 else 1); c.set_source_rgba(*INK, a); c.fill()
            lift, tilt = {"worried": (-88, 5), "scared": (-92, 5), "shock": (-93, 0), "angry": (-84, -7), "smirk": (-87 - 5 * (d == side), -3)}.get(mood, (-88, 0))
            c.new_path(); c.move_to(ex - 9, lift + tilt * d * -1); c.line_to(ex + 9, lift + tilt * d); c.set_source_rgba(*mix(hair, INK, 0.3), a); c.set_line_width(5); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
        c.new_path(); c.arc(fx * 1.5, -58, 5, -0.4, math.pi * 0.8); c.set_source_rgba(*mix(sk, INK, 0.45), a); c.set_line_width(3.5); c.stroke(); mx = fx * 1.1
        if talk: oval(c, mx, -42, 11, 3 + 8 * abs(math.sin(t * 11) * math.sin(t * 4.3 + 1))); c.set_source_rgba(*hx("7A2430"), a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(3.5); c.stroke()
        elif mood == "shock": oval(c, mx, -40, 8, 10); c.set_source_rgba(*hx("7A2430"), a); c.fill_preserve(); c.set_source_rgba(*INK, a); c.set_line_width(3.5); c.stroke()
        else:
            c.new_path()
            if mood in ("worried", "scared"): c.arc(mx, -34, 11, math.pi + 0.3, TAU - 0.3)
            elif mood == "angry": c.move_to(mx - 11, -41); c.line_to(mx + 11, -41)
            elif mood == "smirk": c.move_to(mx - 12, -42); c.curve_to(mx - 2, -36, mx + 8, -38, mx + 15 * side, -48)
            else: c.arc(mx, -52, 13, 0.3, math.pi - 0.3)
            c.set_source_rgba(*INK, a); c.set_line_width(4.5); c.stroke()
    if hat == "driver" and not back: rr(c, -50, -54, 100, 40, 18); fill(c, hx("C2453F"), a); rr(c, -34 * side - 13, -24, 26, 52, 8); fill(c, hx("C2453F"), a)   # a thick scarf hides her face
    if look is LOOKS["mom-real"]: rr(c, -42, -30, 84, 24, 12); fill(c, hx("C2453F"), a); rr(c, -26 * side - 12, -14, 24, 44, 8); fill(c, hx("C2453F"), a)
    c.restore()
    if not back: arms()
    c.restore()
    tag = getattr(e, "tagtext", None)
    if tag: worlds.word(c, tag, x, y + 150 * k + 26, 34, (1, 1, 1), a)


def w_cardoor(c, t, still=False, frost=False):
    """The end of the carriage: a heavy locked door on the left, a big window on the right."""
    go = 3.0 if still else t
    sky(c, (0, "24343B"), (1, "35505A")); c.rectangle(0, 760, W, 400); c.set_source_rgb(*hx("5B3A2E")); c.fill(); c.rectangle(0, 752, W, 16); c.set_source_rgb(*hx("C9962F")); c.fill(); c.rectangle(0, 330, W, 14); c.fill()
    for x in range(480, W, 150): rr(c, x + 16, 800, 118, 330, 10); c.set_source_rgba(0, 0, 0, 0.16); c.fill()
    boards(c, 1150, "3A2530", "8A5534")
    rr(c, 84, 420, 356, 742, 16); fill(c, hx("C9962F"), 1, 5); rr(c, 104, 442, 316, 720, 10); fill(c, hx("7A2733"), 1, 5); rr(c, 150, 490, 224, 250, 14); fill(c, hx("C9962F"), 1, 4); rr(c, 164, 504, 196, 222, 8); fill(c, hx("0E1838"), 1, 4)
    for y in (790, 980): rr(c, 142, y, 240, 150, 10); c.set_source_rgba(0, 0, 0, 0.18); c.fill()
    rr(c, 366, 1030, 34, 96, 10); fill(c, hx("E8B23A"), 1, 4); oval(c, 383, 1108, 6, 6); c.set_source_rgb(*INK); c.fill(); rr(c, 372, 1060, 62, 18, 9); fill(c, hx("F2C94C"), 1, 4)
    x0, y0, w, h = 590, 660, 420, 380; rr(c, x0, y0, w, h, 28); fill(c, hx("C9A06A"), 1); c.save(); rr(c, x0 + 22, y0 + 22, w - 44, h - 44, 18); c.clip()
    sky(c, (0, "0A1230"), (0.4, "1D2F66"), (0.52, "35508F")); c.new_path(); c.move_to(0, H)
    for x in range(0, W + 20, 20): c.line_to(x, 940 + 22 * math.sin((x + go * 90) / 120))
    c.line_to(W, H); c.close_path(); c.set_source_rgb(*hx("C9D6F0")); c.fill()
    for k in range(5): pine(c, (k * 270 - go * 200) % 1350 - 120, 990, 170, "14234A")
    snow(c, t, x0, y0, x0 + w, y0 + h, 34, drift=-40 if still else -260)
    if frost:   # ice on the glass, wiped away by a hand
        c.push_group(); c.set_source_rgba(0.9, 0.95, 1, 0.93); c.paint(); u = ease((t - worlds.START - 0.5) / 1.0); c.set_operator(cairo.OPERATOR_DEST_OUT)
        for k in range(5): p = ease(u * 5 - k); oval(c, 810 + (k - 2) * 52, 850 + 18 * math.sin(k * 2.2), 84 * p + 0.1, 120 * p + 0.1); c.set_source_rgba(0, 0, 0, 1); c.fill()
        c.pop_group_to_source(); c.paint()
    c.restore()
    for xx in (x0 - 26, x0 + w - 32): rr(c, xx, y0 - 16, 60, h + 34, 16); fill(c, hx("9C3B46"), 1, 4)
    glow(c, 515, 520, 200, "FFD58A", 0.5); rr(c, 500, 496, 30, 46, 10); fill(c, hx("FFE7B0"), 1, 4); rr(c, 509, 542, 12, 28, 4); fill(c, hx("C9962F"), 1, 3)


def p_thumb(c, x, y, w, h, a, t, v, col, e):
    """Ivy's hand with the thumb out, for rubbing a letter."""
    sk = SKIN["brown"]; c.save(); c.translate(x, y); c.rotate(-0.5); rr(c, 70, 10, 330, 150, 60); fill(c, hx("2FA9A0"), a, 6); rr(c, 10, -6, 170, 150, 60); fill(c, sk, a, 6)
    for k in range(3): rr(c, 4, 42 + k * 32, 96, 32, 16); fill(c, sk, a, 5)
    c.save(); c.rotate(-0.25); rr(c, -74, -30, 150, 54, 27); fill(c, sk, a, 6); rr(c, -68, -20, 34, 32, 14); c.set_source_rgba(1, 0.9, 0.85, 0.55 * a); c.fill(); c.restore(); c.restore()


worlds.PROPS.update({"person": (170, 340, p_person), "thumb": (300, 200, p_thumb)})
worlds.WORLDS.update({"car-door": w_cardoor, "car-door-stopped": lambda c, t: w_cardoor(c, t, True), "car-door-frost": lambda c, t: w_cardoor(c, t, True, True)})
