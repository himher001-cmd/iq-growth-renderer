"""Follow the light: one ball glows, goes dark, and everything swaps places. Which one was it?
The computer tracks the real ball the whole time, so the answer can never be wrong.
Five levels, from a slow 3 by 3 board to a fast, spinning 5 by 5 one.
usage: python render/follow_game.py <seed> <out.mp4> [--level=3] [--youtube]"""
import sys, os, math, random, subprocess, json
import cairocffi as cairo, numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make_video
W, H, FPS, SR = 1080, 1920, 30, 44100
NAVY, YEL, INK = (0.043, 0.118, 0.247), (1, 0.788, 0.235), (0.03, 0.06, 0.15)
# level: name, balls per side, gap between balls, rounds (title, swaps, seconds per swap, turn: 1 = half a turn, -1 = a full turn back)
LEVELS = {1: ("EASY", 3, 255, [("", 4, 1.0, 0), ("fast", 4, 0.8, 0), ("full", 6, 0.64, 0)]),
          2: ("MEDIUM", 4, 205, [("", 4, 0.95, 0), ("fast", 5, 0.74, 0), ("turn", 4, 0.8, 1), ("full", 6, 0.56, 0)]),
          3: ("HARD", 4, 205, [("", 5, 0.86, 0), ("fast", 6, 0.62, 0), ("turn", 6, 0.66, 1), ("full", 9, 0.43, -1)]),
          4: ("EXPERT", 5, 166, [("", 5, 0.78, 0), ("fast", 7, 0.56, 0), ("turn", 7, 0.58, 1), ("full", 10, 0.40, -1)]),
          5: ("GENIUS", 5, 166, [("", 6, 0.64, 1), ("fast", 8, 0.48, 0), ("turn", 8, 0.48, 1), ("full", 13, 0.34, -1)])}
LEVEL, NAME, N, GAP, ROUNDS = 3, *LEVELS[3]
def set_level(k): global LEVEL, NAME, N, GAP, ROUNDS; LEVEL = k; NAME, N, GAP, ROUNDS = LEVELS[k]
ease = lambda p: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, p)))


def plan(seed, voice_len):
    """Timeline: (start, end, pairs) for every swap. Returns everything the drawing needs."""
    rnd = random.Random(seed); at = {k: k for k in range(N * N)}   # ball -> cell
    target = rnd.choice([c for c in range(N * N) if divmod(c, N)[0] not in (0, N - 1) or divmod(c, N)[1] not in (0, N - 1)]); start = dict(at); moves = []; says = []; t = 0.0
    def say(key, gap=0.25): nonlocal t; says.append((key, t)); t += voice_len[key] + gap
    say("hook", 0.5); off = t; say("off", 0.1)
    rounds = ROUNDS; marks = []; spins = []
    for key, n, d, spin in rounds:
        if key: t += 0.15; says.append((key, t)); marks.append((key, t)); t += 0.5
        else: marks.append(("off", off))
        t0 = t
        for s in range(n):
            cells = {c: b for b, c in at.items()}; free = set(range(N * N)); pairs = []
            def nb(c):
                r, q = divmod(c, N); return [x for x in ((r - 1) * N + q if r else -1, (r + 1) * N + q if r < N - 1 else -1, c - 1 if q else -1, c + 1 if q < N - 1 else -1) if x in free]
            order = [at[target]] if (s % 4 != 3) else []; rest = list(range(N * N)); rnd.shuffle(rest); order += rest
            for c in order:
                if c not in free or len(pairs) >= {3: 3, 4: 6, 5: 9}[N]: continue
                free.discard(c); o = nb(c)
                if not o: continue
                def clash(u, v):   # two swaps side by side would bump into each other
                    (r0, q0), (r1, q1) = divmod(u, N), divmod(v, N)
                    for g, h, _ in pairs:
                        (r2, q2), (r3, q3) = divmod(at[g], N), divmod(at[h], N)
                        if r0 == r1 and r2 == r3 and abs(r0 - r2) == 1 and {q0, q1} & {q2, q3}: return True
                        if q0 == q1 and q2 == q3 and abs(q0 - q2) == 1 and {r0, r1} & {r2, r3}: return True
                    return False
                o = [v for v in o if not clash(c, v)]
                if not o: continue
                e = rnd.choice(o); free.discard(e); pairs.append((cells[c], cells[e], rnd.choice((-1, 1))))
            moves.append((t, t + d, dict(at), pairs))
            for a, b, _ in pairs: at[a], at[b] = at[b], at[a]
            t += d * 1.06
        if spin: spins.append((t0, t, spin * math.pi * (1 if spin > 0 else 2)))
    stop = t + 0.25; t = stop; num = {c: i + 1 for i, c in enumerate(sorted(at.values(), key=lambda c: turned(c, sum(s[2] for s in spins))))}
    say("pick", 0.1); count = t; t += 3.0; reveal = t; t += 0.35
    return dict(target=target, start=start, final=at, moves=moves, says=says, off=off, marks=marks, spins=spins, stop=stop, num=num, count=count, reveal=reveal, t=t, answer=num[at[target]])


def xy(cell): r, q = divmod(cell, N); return (q - (N - 1) / 2) * GAP, (r - (N - 1) / 2) * GAP
def turned(cell, ang):
    x, y = (2 * v / GAP for v in xy(cell)); return (round(x * math.sin(ang) + y * math.cos(ang)), round(x * math.cos(ang) - y * math.sin(ang)))   # whole steps, so rounding never mixes up a row


def place(P, t):
    cur = P["start"]; pos = {}
    for a, b, was, pairs in P["moves"]:
        if t < a: break
        cur = dict(was); 
        for p, q, _ in pairs: cur[p], cur[q] = was[q], was[p]
        if t < b:
            k = ease((t - a) / (b - a)); pos = {ball: xy(c) for ball, c in was.items()}
            for p, q, d in pairs:
                (x0, y0), (x1, y1) = xy(was[p]), xy(was[q]); mx, my = (x0 + x1) / 2, (y0 + y1) / 2; an = d * math.pi * k
                for ball, x, y in ((p, x0, y0), (q, x1, y1)): dx, dy = x - mx, y - my; pos[ball] = (mx + dx * math.cos(an) - 0.62 * dy * math.sin(an), my + 0.62 * dx * math.sin(an) + dy * math.cos(an))
            return pos
    return {ball: xy(c) for ball, c in cur.items()}


def rr(c, x, y, w, h, r):
    c.new_path(); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2); c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.close_path()


def txt(c, s, y, size, col, a=1.0):
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(size); tw = c.text_extents(s)[2]
    if tw > 980: size *= 980 / tw; c.set_font_size(size)
    xb, _, tw, *_ = c.text_extents(s); c.new_path(); c.move_to(W / 2 - tw / 2 - xb, y); c.text_path(s); c.set_source_rgba(*INK, a); c.set_line_width(size * 0.16); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke_preserve(); c.set_source_rgba(*col, a); c.fill()


TITLES = {"off": "Lights off. Don't lose it!", "fast": "Still got it? Faster!", "turn": "Now the board turns", "full": "FULL SPEED"}


def draw(c, P, t, end):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.03, 0.08, 0.19); g.add_color_stop_rgb(0.5, 0.07, 0.18, 0.37); g.add_color_stop_rgb(1, 0.03, 0.08, 0.19); c.set_source(g); c.paint()
    spin = sum(s[2] * ease((t - s[0]) / (s[1] - s[0])) for s in P["spins"]); tilt = 0.5 - 0.1 * math.sin(t * 0.5); ct, st = math.cos(tilt), math.sin(tilt); zoom = (1 + 0.16 * (1 - ease(t / 1.6))) * (1 - 0.2 * math.sin(2 * spin) ** 2); cx, cy = W / 2, 960
    def pr(x, y, z=0):
        X, Y = x * math.cos(spin) - y * math.sin(spin), x * math.sin(spin) + y * math.cos(spin); Y2, Z = Y * ct - z * st, Y * st + z * ct; f = 1900 / (1900 - Z) * zoom; return cx + X * f, cy + Y2 * f, f, Z
    U = GAP / 205   # the board: a thick rounded tray
    pts = []
    for qx, qy, a0 in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for k in range(9): an = math.radians(a0 + k * 90 / 8); pts.append((qx * (GAP * (N - 1) / 2 + 22 * U) + 105 * U * math.cos(an), qy * (GAP * (N - 1) / 2 + 22 * U) + 105 * U * math.sin(an)))
    for dz, col in ((-46, (0.02, 0.05, 0.13)), (0, (0.10, 0.24, 0.46))):
        c.new_path(); [c.line_to(*pr(x, y, dz)[:2]) for x, y in pts]; c.close_path(); c.set_source_rgb(*col); c.fill_preserve(); c.set_source_rgb(*(YEL if dz == 0 else INK)); c.set_line_width(7); c.stroke()
    for k in range(N * N):
        x, y = xy(k); c.new_path(); [c.line_to(*pr(x + 60 * U * math.cos(a), y + 60 * U * math.sin(a))[:2]) for a in (j * math.pi / 14 for j in range(28))]; c.close_path(); c.set_source_rgba(0.02, 0.06, 0.15, 0.75); c.fill()
    lit = 1 - ease((t - P["off"]) / 0.5); lit = max(lit * (0.82 + 0.18 * math.sin(t * 7)), ease((t - P["reveal"]) / 0.25)); nums = ease((t - P["stop"] - 0.1) / 0.4); pos = place(P, t); after = ease((t - P["reveal"]) / 0.4)
    rows = sorted(((b, *pr(x, y, 40)) for b, (x, y) in pos.items()), key=lambda q: q[4])
    for b, x, y, f, _ in rows: sx, sy, *_ = pr(*pos[b], 0); c.save(); c.translate(sx + 10, sy + 12); c.scale(1, 0.6); c.new_path(); c.arc(0, 0, 57 * U * f, 0, 7); c.set_source_rgba(0, 0, 0, 0.35); c.fill(); c.restore()
    for b, x, y, f, _ in rows:
        r = 56 * U * f; L = lit if b == P["target"] else 0
        if L > 0.02:
            g = cairo.RadialGradient(x, y, r * 0.6, x, y, r * 3.2); g.add_color_stop_rgba(0, *YEL, 0.75 * L); g.add_color_stop_rgba(1, *YEL, 0); c.set_source(g); c.new_path(); c.arc(x, y, r * 3.2, 0, 7); c.fill()
        dim = 1 - 0.5 * after * (b != P["target"]); base = [0.93 * dim, 0.95 * dim, 1.0 * dim]; hot = (1, 0.82, 0.3); g = cairo.RadialGradient(x - r * 0.35, y - r * 0.42, r * 0.08, x, y, r)
        m = lambda q, k: tuple(q[i] * (1 - L) + k[i] * L for i in range(3)); g.add_color_stop_rgb(0, *m([min(1, v * 1.08) for v in base], (1, 0.97, 0.8))); g.add_color_stop_rgb(0.6, *m([v * 0.84 for v in base], hot)); g.add_color_stop_rgb(1, *m([v * 0.52 for v in base], (0.93, 0.56, 0.08))); c.set_source(g); c.new_path(); c.arc(x, y, r, 0, 7); c.fill()
        if nums > 0:
            s = str(P["num"][P["final"][b]]); c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD); c.set_font_size(56 * U * f); xb, yb, tw, th, *_ = c.text_extents(s); c.move_to(x - tw / 2 - xb, y - th / 2 - yb); c.set_source_rgba(*INK, nums); c.show_text(s)
    # words
    txt(c, f"LEVEL {LEVEL}: {NAME}", 185, 50, (0.49, 0.83, 0.99))
    if t < P["off"]: txt(c, "ONLY ONE LIGHTS UP", 290, 84, (1, 1, 1)); txt(c, "Can you follow it?", 385, 74, YEL)
    elif t < P["stop"]:
        key, t0 = [m for m in P["marks"] if t >= m[1] - 0.01][-1]; txt(c, TITLES[key], 340, 74 + 10 * (1 - ease((t - t0) / 0.3)), YEL if key in ("fast", "full") else (1, 1, 1))
        for k in range(len(ROUNDS)): rr(c, W / 2 - 55 * len(ROUNDS) + 6 + k * 110, 400, 98, 12, 6); c.set_source_rgba(*(YEL if k < len([m for m in P["marks"] if t >= m[1] - 0.01]) else (1, 1, 1)), 1 if k < len([m for m in P["marks"] if t >= m[1] - 0.01]) else 0.2); c.fill()
    elif t < P["reveal"]:
        txt(c, "WHICH ONE IS IT?", 290, 88, (1, 1, 1)); txt(c, "Pick a number", 385, 70, YEL)
        if t >= P["count"]: u = t - P["count"]; txt(c, str(3 - int(u)), 1680, 190 + 40 * (1 - ease((u % 1) / 0.3)), YEL)
    else: txt(c, f"IT WAS NUMBER {P['answer']}", 290, 88, YEL, after); txt(c, "Did you keep up?", 385, 70, (1, 1, 1), after)
    c.select_font_face("Poppins", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    if t < P["count"] or t >= P["reveal"]: txt(c, "IQ Growth", 1640, 44, (0.75, 0.83, 0.97), 0.8)


def sound(P, wavs, end, out):
    n = int(end * SR); a = np.zeros(n, np.float32); rng = np.random.default_rng(1)
    def add(t, seg): s = int(t * SR); m = min(len(seg), n - s); a[s:s + m] += seg[:m].astype(np.float32) if m > 0 else 0
    tone = lambda f, d, k, g: g * np.sin(2 * np.pi * f * np.arange(int(d * SR)) / SR) * np.exp(-np.arange(int(d * SR)) / SR * k)
    notes = [220, 261.63, 329.63, 392, 440, 523.25]
    for i, (t0, t1, _, _) in enumerate(P["moves"]):
        add(t0, tone(62, 0.3, 14, 0.34)); add(t0, tone(notes[i % 6] * (1 + i // 12), 0.5, 7, 0.07)); d = int((t1 - t0) * SR); k = np.arange(d) / d; add(t0, np.convolve(rng.standard_normal(d), np.ones(30) / 30, "same") * np.sin(np.pi * k) ** 2 * 0.12)
    for k in range(3): add(P["count"] + k, tone(880, 0.25, 16, 0.2))
    for f in (523.25, 659.25, 783.99): add(P["reveal"], tone(f, 1.6, 3, 0.11))
    add(0.05, tone(784, 1.2, 4, 0.1)); add(P["off"], tone(196, 0.8, 5, 0.18))
    duck = np.ones(n, np.float32)
    for (key, t) in P["says"]: w, _ = sf.read(wavs[key], dtype="float32"); s = int(t * SR); duck[s:s + len(w)] = 0.55
    a *= np.convolve(duck, np.ones(2000) / 2000, "same")
    for (key, t) in P["says"]: w, _ = sf.read(wavs[key], dtype="float32"); add(t, w * 1.0)
    sf.write(out, np.tanh(a), SR)


def main(seed, out, youtube=False, level=3):
    set_level(level)
    work = out + ".work"; os.makedirs(work, exist_ok=True); word = "Subscribe" if youtube else "Follow"
    def voice(key, line):
        f = f"{work}/{key}.wav"; make_video.tts(line, f, 1.12); w, sr = sf.read(f, dtype="float32"); i = np.where(np.abs(w) > 0.01)[0]; w = w[max(0, i[0] - 800): i[-1] + 2500]; sf.write(f, w, sr); return f, len(w) / sr
    lines = {"hook": f"Level {LEVEL}. Only one of these lights up. Can you follow it?", "off": "Lights off. Don't lose it.", "fast": "Still got it? Faster.", "turn": "Now the board turns.", "full": "Full speed!", "pick": "Stop! Which one is it? Pick a number."}
    wavs, ln = {}, {}
    for k, v in lines.items(): wavs[k], ln[k] = voice(k, v)
    P = plan(seed, ln); wavs["end"], ln["end"] = voice("end", f"It was number {P['answer']}. " + (f"Did you keep up? {word} for level {LEVEL + 1}." if LEVEL < 5 else f"If you kept up with that, your focus is amazing. {word} for more.")); P["says"].append(("end", P["t"])); end = P["t"] + ln["end"] + 0.9
    # proof: walk the real ball through every swap again, by itself
    cell = P["start"][P["target"]]
    for _, _, was, pairs in P["moves"]:
        assert was[P["target"]] == cell
        for a, b, _ in pairs:
            if P["target"] in (a, b): cell = was[b if a == P["target"] else a]
    assert P["num"][cell] == P["answer"], "answer check failed"
    sound(P, wavs, end, work + "/a.wav"); s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-i", work + "/a.wav", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "44100", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    for f in range(int(end * FPS)): draw(c, P, f / FPS, end); s.flush(); p.stdin.write(bytes(s.get_data()))
    p.stdin.close(); assert p.wait() == 0
    print(json.dumps({"seconds": round(end, 1), "level": LEVEL, "swaps": len(P["moves"]), "answer": P["answer"], "reveal": round(P["reveal"], 1), "marks": P["marks"]})); return end


if __name__ == "__main__": main(int(sys.argv[1]), sys.argv[2], "--youtube" in sys.argv, next((int(a[8:]) for a in sys.argv if a.startswith("--level=")), 3))
