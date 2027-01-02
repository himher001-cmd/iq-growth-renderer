"""Handwritten math puzzles as pictures. usage: python render/math_pictures.py <how many in total>
Adds new ones to pictures/ and content/math.json; the ones already there never change.
Every "find the rule" puzzle is tested against thousands of other simple rules. If another rule that is just as simple
also fits the examples but gives a different answer, the puzzle is thrown away."""
import sys, os, json, math, random, itertools
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W, H, Z = 1080, 1350, 2
FONT = os.path.join(ROOT, "fonts", "PatrickHand-Regular.ttf")
HEADS = ["Don't use pen and paper", "Solve it in your head", "Can you find the rule?", "No calculator. No paper.", "Look closely first"]
PAPERS = {"kraft": ((203, 172, 124), dict(head=(26, 104, 150), a=(28, 48, 120), b=(18, 92, 52), line=(168, 28, 28), ask=(190, 24, 32))),
          "note": ((246, 243, 232), dict(head=(30, 84, 170), a=(28, 48, 120), b=(14, 110, 70), line=(196, 40, 40), ask=(200, 28, 40))),
          "board": ((34, 62, 54), dict(head=(255, 222, 120), a=(244, 244, 238), b=(160, 222, 255), line=(255, 150, 130), ask=(255, 222, 120)))}

# ---- rules: terms are a*a, b*b, a*b, a, b, 1 ----
TWO = {"a2-b2": ((1, -1, 0, 0, 0, 0), "{a} × {a} − {b} × {b}", "Multiply each number by itself, then subtract"), "a2+b2": ((1, 1, 0, 0, 0, 0), "{a} × {a} + {b} × {b}", "Multiply each number by itself, then add"),
       "ab+a": ((0, 0, 1, 1, 0, 0), "{a} × {b} + {a}", "Multiply the two numbers, then add the first one"), "ab+b": ((0, 0, 1, 0, 1, 0), "{a} × {b} + {b}", "Multiply the two numbers, then add the second one"),
       "ab-a": ((0, 0, 1, -1, 0, 0), "{a} × {b} − {a}", "Multiply the two numbers, then take away the first one"), "ab-b": ((0, 0, 1, 0, -1, 0), "{a} × {b} − {b}", "Multiply the two numbers, then take away the second one"),
       "ab+a+b": ((0, 0, 1, 1, 1, 0), "{a} × {b} + {a} + {b}", "Multiply the two numbers, then add both of them"), "ab-1": ((0, 0, 1, 0, 0, -1), "{a} × {b} − 1", "Multiply the two numbers, then take away 1"),
       "a2+b": ((1, 0, 0, 0, 1, 0), "{a} × {a} + {b}", "Multiply the first number by itself, then add the second"), "a2-b": ((1, 0, 0, 0, -1, 0), "{a} × {a} − {b}", "Multiply the first number by itself, then take away the second"),
       "a+b2": ((0, 1, 0, 1, 0, 0), "{b} × {b} + {a}", "Multiply the second number by itself, then add the first"), "a2+ab": ((1, 0, 1, 0, 0, 0), "{a} × ({a} + {b})", "Add the two numbers, then multiply by the first one")}
# three numbers: a*b, b*c, a*c, a, b, c, 1
THREE = {"ab+c": ((1, 0, 0, 0, 0, 1, 0), "{a} × {b} + {c}", "Multiply the top and left numbers, then add the right one"), "ab-c": ((1, 0, 0, 0, 0, -1, 0), "{a} × {b} − {c}", "Multiply the top and left numbers, then take away the right one"),
         "bc+a": ((0, 1, 0, 1, 0, 0, 0), "{b} × {c} + {a}", "Multiply the two bottom numbers, then add the top one"), "bc-a": ((0, 1, 0, -1, 0, 0, 0), "{b} × {c} − {a}", "Multiply the two bottom numbers, then take away the top one"),
         "ab+ac": ((1, 0, 1, 0, 0, 0, 0), "{a} × ({b} + {c})", "Add the two bottom numbers, then multiply by the top one")}
def grid(n, r0): return np.array([g for g in itertools.product(*[range(-2, 4)] * n, range(-r0, r0 + 1)) if sum(1 for v in g if v) <= 3], dtype=np.int32)
G2, G3 = grid(5, 10), grid(6, 6); cost = lambda g: (np.abs(g) > 0).sum(-1) + (np.abs(g[..., :-1]) > 1).sum(-1) + (np.abs(g[..., -1]) > 1)
C2, C3 = cost(G2), cost(G3); T2 = lambda p: np.array([p[0] ** 2, p[1] ** 2, p[0] * p[1], p[0], p[1], 1]); T3 = lambda p: np.array([p[0] * p[1], p[1] * p[2], p[0] * p[2], *p, 1])


def only_rule(ex, ask, rule, three):
    """True when no other rule that is as simple gives another answer."""
    G, C, T = (G3, C3, T3) if three else (G2, C2, T2); M = np.stack([T(p) for p in ex], 1); rule = np.array(rule); want = rule @ M
    fits = (G @ M == want).all(1) & (C <= max(3, cost(rule))); return set((G[fits] @ T(ask)).tolist()) <= {int(rule @ T(ask))}


def rule_puzzle(rnd, three):
    while True:
        name, (rule, calc, words) = rnd.choice(list((THREE if three else TWO).items())); ps = []
        while len(ps) < 4:
            p = tuple(rnd.sample(range(2, 10), 3 if three else 2)); p = tuple(sorted(p, reverse=True)) if name == "a2-b2" else p
            if p not in ps: ps.append(p)
        T = T3 if three else T2; vals = [int(np.array(rule) @ T(p)) for p in ps]
        if min(vals) < 3 or len(set(vals)) < 4 or not only_rule(ps[:3], ps[3], rule, three): continue
        fill = lambda p: calc.format(**dict(zip("abc", p))); return ps, vals, f"{words}. {fill(ps[0])} = {vals[0]}, so {fill(ps[3])} = {vals[3]}."


# ---- drawing ----
class Page:
    def __init__(s, kind, rnd):
        s.rnd, s.kind = rnd, kind; base, s.ink = PAPERS[kind]; r = np.random.default_rng(rnd.randrange(1 << 30)); n = np.zeros((H, W), np.float32)
        for k, amp in ((2, 5), (5, 4), (60, 7), (240, 9)): q = Image.fromarray((r.random((H // k + 2, W // k + 2)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC); n += (np.asarray(q, np.float32) / 255 - .5) * 2 * amp * (0.45 if kind != "kraft" else 1)
        y, x = np.mgrid[0:H, 0:W]; n -= 26 * (((x - W * .45) / W) ** 2 + ((y - H * .4) / H) ** 2); im = np.clip(np.array(base, np.float32) + n[..., None], 0, 255).astype(np.uint8)
        s.im = Image.fromarray(im).resize((W * Z, H * Z), Image.BICUBIC); s.d = ImageDraw.Draw(s.im)
        if kind == "note": [s.d.line([(0, yy * Z), (W * Z, yy * Z)], fill=(190, 208, 228), width=3) for yy in range(118, H, 62)]; s.d.line([(96 * Z, 0), (96 * Z, H * Z)], fill=(232, 160, 160), width=4)
        s.layer = Image.new("RGBA", s.im.size); s.l = ImageDraw.Draw(s.layer)
    def line(s, x0, y0, x1, y1, col, w=9):
        n = 24; off = s.rnd.uniform(-5, 5); pts = []
        for k in range(n + 1): p = k / n; b = math.sin(p * math.pi) * off; L = math.hypot(x1 - x0, y1 - y0) or 1; pts.append((x0 + (x1 - x0) * p - (y1 - y0) / L * b + s.rnd.uniform(-.6, .6), y0 + (y1 - y0) * p + (x1 - x0) / L * b + s.rnd.uniform(-.6, .6)))
        for k, (x, y) in enumerate(pts[:-1]):
            for j in range(8): q = j / 8; X, Y = x + (pts[k + 1][0] - x) * q, y + (pts[k + 1][1] - y) * q; r = w / 2 * (1 + .16 * math.sin(k * .9 + off)); s.l.ellipse([(X - r) * Z, (Y - r) * Z, (X + r) * Z, (Y + r) * Z], fill=col)
    def width(s, t, size): return ImageFont.truetype(FONT, size * Z).getlength(t) / Z * 1.03
    def text(s, t, x, y, size, col, most=980):
        t = str(t); tw = s.width(t, size)
        if tw > most: size = int(size * most / tw); tw = s.width(t, size)
        f = ImageFont.truetype(FONT, size * Z); cx = x - tw / 2
        for ch in t:
            w = f.getlength(ch) / Z * 1.03
            if ch != " ":
                b = Image.new("L", (int(size * Z * 1.6),) * 2); q = ImageDraw.Draw(b); q.text((b.width / 2, b.height / 2), ch, font=f, fill=255, anchor="mm", stroke_width=max(1, size * Z // 46)); b = b.rotate(s.rnd.uniform(-3.5, 3.5), Image.BICUBIC)
                s.layer.paste(Image.new("RGBA", b.size, (*col, 255)), (int((cx + w / 2) * Z - b.width / 2), int((y + s.rnd.uniform(-2.5, 2.5)) * Z - b.height / 2)), b)
            cx += w
    def shape(s, kind, x, y, r, col):
        if kind == "circle": P = [(x + r * math.cos(a * math.tau / 40), y + r * math.sin(a * math.tau / 40)) for a in range(40)]
        elif kind == "square": P = [(x - r * .88, y - r * .88), (x + r * .88, y - r * .88), (x + r * .88, y + r * .88), (x - r * .88, y + r * .88)]
        elif kind == "triangle": P = [(x, y - r), (x + r, y + r * .8), (x - r, y + r * .8)]
        else: P = [(x + (r * 1.08 if k % 2 == 0 else r * .46) * math.sin(k * math.pi / 5), y - (r * 1.08 if k % 2 == 0 else r * .46) * math.cos(k * math.pi / 5)) for k in range(10)]
        s.l.polygon([(a * Z, b * Z) for a, b in P], fill=(*col, 70)); m = len(P); [s.line(*P[k], *P[(k + 1) % m], col, 7) if kind != "circle" else s.l.line([(P[k][0] * Z, P[k][1] * Z), (P[(k + 1) % m][0] * Z, P[(k + 1) % m][1] * Z)], fill=col, width=7 * Z) for k in range(m)]
    def save(s, path):
        a = np.asarray(s.layer.filter(ImageFilter.GaussianBlur(.8)), np.float32); r = np.random.default_rng(5).random((H * Z // 3 + 1, W * Z // 3 + 1)); g = np.asarray(Image.fromarray((r * 255).astype(np.uint8)).resize(s.layer.size, Image.BICUBIC), np.float32) / 255
        al = a[..., 3:] / 255 * (.94 - .2 * g[..., None] * (1 if s.kind != "board" else 1.6)); base = np.asarray(s.im, np.float32); Image.fromarray(np.clip(base * (1 - al) + a[..., :3] * al, 0, 255).astype(np.uint8)).resize((W, H), Image.LANCZOS).save(path, quality=92)


def draw(kind, paper, rnd, path):
    g = Page(paper, rnd); I = g.ink; head = rnd.choice(HEADS if kind in ("vees", "sums", "tri") else ["Don't use pen and paper", "Solve it in your head", "No calculator. No paper.", "Look closely first"]); g.text(head, W / 2, 150, 92, I["head"], 900); tint = lambda k: I["ask"] if k == 3 else I["a"] if k % 2 == 0 else I["b"]
    if kind == "vees":
        ps, v, why = rule_puzzle(rnd, False); ans = v[3]
        for k, (p, n) in enumerate(zip(ps, v)):
            x, y = (295, 785)[k % 2], (345, 850)[k // 2]; c = I["a"] if k % 2 == 0 else I["b"]; g.text(p[0], x - 105, y, 118, c); g.text(p[1], x + 105, y, 118, c); g.line(x - 96, y + 70, x - 4, y + 262, I["line"]); g.line(x + 98, y + 70, x + 4, y + 264, I["line"]); g.text("??" if k == 3 else n, x, y + 330, 122, I["ask"] if k == 3 else c)
        q = ", ".join(f"{a} and {b} make {n}" for (a, b), n in zip(ps[:3], v)) + f". What do {ps[3][0]} and {ps[3][1]} make?"
    elif kind == "sums":
        ps, v, why = rule_puzzle(rnd, False); ans = v[3]
        for k, (p, n) in enumerate(zip(ps, v)): g.text(f"{p[0]} + {p[1]} = {'??' if k == 3 else n}", W / 2, 370 + k * 225, 160, tint(k))
        q = ", ".join(f"{a} + {b} = {n}" for (a, b), n in zip(ps[:3], v)) + f", {ps[3][0]} + {ps[3][1]} = ?"
    elif kind == "tri":
        ps, v, why = rule_puzzle(rnd, True); ans = v[3]
        for k, (p, n) in enumerate(zip(ps, v)):
            x, y = (300, 785)[k % 2], (470, 960)[k // 2]; A, B, C = (x, y - 130), (x - 150, y + 120), (x + 150, y + 120); [g.line(*a, *b, I["line"]) for a, b in ((A, B), (B, C), (C, A))]; c = I["a"] if k % 2 == 0 else I["b"]
            g.text(p[0], x, y - 185, 84, c); g.text(p[1], x - 190, y + 130, 84, c); g.text(p[2], x + 190, y + 130, 84, c); g.text("?" if k == 3 else n, x, y + 48, 96, I["ask"] if k == 3 else c)
        q = "Triangles (top, left, right = middle): " + ", ".join(f"{p} = {n}" for p, n in zip(ps[:3], v)) + f", {ps[3]} = ?"
    elif kind == "shapes":
        S = rnd.sample(["circle", "square", "triangle", "star"], 3); col = dict(zip(S, rnd.sample([I["line"], I["b"], I["a"] if paper != "board" else (200, 170, 255)], 3))); a, b, c_ = rnd.sample(range(2, 11), 3); V = dict(zip(S, (a, b, c_))); rows = [([S[0], "+", S[0], "+", S[0]], 3 * a), ([S[0], "+", S[1], "+", S[1]], a + 2 * b), ([S[1], "+", S[2], "+", S[2]], b + 2 * c_)]
        last, ans, calc = rnd.choice([([S[2], "+", S[0], "×", S[1]], c_ + a * b, f"{c_} + {a} × {b}"), ([S[0], "+", S[1], "×", S[2]], a + b * c_, f"{a} + {b} × {c_}"), ([S[1], "+", S[2], "×", S[0]], b + c_ * a, f"{b} + {c_} × {a}")]); rows.append((last, "??"))
        for k, (r, n) in enumerate(rows):
            y = 385 + k * 225; x = 150; dark = I["a"]
            for it in r: (g.shape(it, x, y, 62, col[it]) if it in col else g.text(it, x, y, 110, dark)); x += 125
            g.text("=", x, y, 120, dark); g.text(n, x + 150, y, 140, I["ask"] if n == "??" else dark)
        why = f"One {S[0]} is {a}, one {S[1]} is {b} and one {S[2]} is {c_}. Multiply before you add: {calc} = {ans}."; q = "; ".join(" ".join(r) + f" = {n}" for r, n in rows)
    elif kind == "next":
        t = rnd.choice(["gaps", "double", "fib", "two"]); s0 = rnd.randint(1, 6)
        if t == "gaps": d, st = rnd.randint(2, 5), rnd.randint(1, 3); seq = [s0]; [seq.append(seq[-1] + d + st * k) for k in range(6)]; why = f"The gap grows by {st} each time: " + ", ".join(f"+{d + st * k}" for k in range(5)) + "."
        elif t == "double": m = rnd.choice([1, 2, 3]); seq = [s0 + 1]; [seq.append(seq[-1] * 2 + m) for _ in range(6)]; why = f"Double the number, then add {m}."
        elif t == "fib": seq = [s0, s0 + rnd.randint(1, 4)]; [seq.append(seq[-1] + seq[-2]) for _ in range(5)]; why = "Add the last two numbers to get the next one."
        else: u, m = rnd.randint(4, 7), rnd.randint(1, 3); seq = [s0 + 2]; [seq.append(seq[-1] + (u if k % 2 == 0 else -m)) for k in range(6)]; why = f"It goes up {u}, then down {m}, over and over."
        seq = seq[:6]; ans = seq[5]; why += f" So {seq[4]} is followed by {ans}."
        for k, n in enumerate(seq): x, y = (230, 540, 850)[k % 3], (500, 850)[k // 3]; g.text("??" if k == 5 else n, x, y, 170, I["ask"] if k == 5 else I["a"] if k % 2 == 0 else I["b"]); (g.line(x + 112, y + 6, x + 188, y + 2, I["line"]), g.line(x + 188, y + 2, x + 166, y - 18, I["line"]), g.line(x + 188, y + 2, x + 168, y + 24, I["line"])) if k % 3 < 2 else None
        g.text("What comes next?", W / 2, 1110, 92, I["head"]); q = ", ".join(map(str, seq[:5])) + ", ?"
    else:
        a, b, c_, d = rnd.randint(4, 12), rnd.randint(2, 9), rnd.randint(2, 6), rnd.randint(2, 9); f = rnd.randrange(4)
        ex, mid = [(f"{a} + {b} × {c_} − {d}", f"{a} + {b * c_} − {d}"), (f"{a} × {c_} + {d} × 0 + {b}", f"{a * c_} + 0 + {b}"), (f"{b * c_} ÷ {c_} + {a} × {d}", f"{b} + {a * d}"), (f"{a + b * c_} − {b} × {c_} + {d}", f"{a + b * c_} − {b * c_} + {d}")][f]; ans = eval(ex.replace("×", "*").replace("−", "-").replace("÷", "//"))
        g.text(ex, W / 2, 560, 190, I["a"], 900); g.text("= ??", W / 2, 800, 190, I["ask"]); g.text("Do not rush this one", W / 2, 1050, 76, I["b"]); why = f"Multiply and divide before you add and subtract: {mid} = {ans}."; q = ex + " = ?"
    g.text("IQ Growth", W / 2, 1285, 46, I["head"]); g.save(path); return q, ans, why


def main(total):
    path = os.path.join(ROOT, "content", "math.json"); L = json.load(open(path)) if os.path.exists(path) else []; kinds = ["vees", "shapes", "sums", "order", "tri", "next"]; seen = {m["question"] for m in L}
    while len(L) < total:
        n = len(L) + 1; rnd = random.Random(f"{n}-{len(seen)}"); kind = kinds[(n - 1) % 6]; paper = ["kraft", "note", "board"][((n - 1) + (n - 1) // 6) % 3]; f = f"pictures/math-{n:03d}.jpg"; q, ans, why = draw(kind, paper, rnd, os.path.join(ROOT, f))
        if q in seen: seen.add(f"{q}#{len(seen)}"); continue
        seen.add(q); ask = rnd.choice(["Comment your answer before you check.", "What did you get? Tell us in the comments.", "Drop your answer first, then check yourself."])
        L.append({"id": f"PZL-MATH-{n:03d}", "image": f, "kind": kind, "question": q, "answer": ans, "why": why, "caption": f"{ask}\n.\n.\n.\n.\nAnswer: {ans}\n{why}\n\nFollow IQ Growth for a new one.\n#mathpuzzle #brainteaser #mathriddle #iqtest"})
    json.dump(L, open(path, "w"), indent=1, ensure_ascii=False); print(len(L), "pictures")


if __name__ == "__main__": main(int(sys.argv[1]))
