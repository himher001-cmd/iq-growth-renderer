"""IQ Growth quiz Short renderer.

Turns a job (question, options, answer, facts, image, voice clips) into a
1080x1920 MP4. Timing stretches to fit the voice clips.
"""
import cairocffi as cairo, math, random, subprocess, os, json, wave
import numpy as np

W, H, FPS = 1080, 1920, 30
FONT = "Poppins"
SAFE = 830  # text lower on the screen stays clear of the like and share buttons
NAVY1, NAVY2 = (0.04, 0.11, 0.24), (0.07, 0.22, 0.40)
YEL = (1.0, 0.79, 0.24)
GREEN = (0.18, 0.80, 0.44)
WHITE = (1, 1, 1)
DARK = (0.05, 0.10, 0.22)
ACCENTS = {"YEL": YEL, "BLUE": (0.35, 0.75, 1.0), "GREEN": GREEN, "PINK": (1.0, 0.45, 0.6)}

random.seed(4)
BUBBLES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(6, 22), random.uniform(30, 90)) for _ in range(40)]


# ---------- easing and drawing helpers ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def pop(x):
    x = clamp(x); c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def rrect(c, x, y, w, h, r):
    c.new_sub_path()
    c.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    c.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    c.close_path()


def setfont(c, size):
    c.select_font_face(FONT, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    c.set_font_size(size)


def width(c, s, size):
    setfont(c, size); return c.text_extents(s)[4]


def text(c, s, x, y, size, color=WHITE, alpha=1.0, anchor="c"):
    setfont(c, size)
    xb, _, tw, _, _, _ = c.text_extents(s)
    if anchor == "c": x = x - tw / 2 - xb
    c.move_to(x, y); c.set_source_rgba(*color, alpha); c.show_text(s)


def parse_runs(s, accent=YEL):
    """'Which has *THREE* hearts' -> runs; text between asterisks is highlighted."""
    runs, hl = [], False
    for part in s.split("*"):
        if part: runs.append((part, accent if hl else WHITE))
        hl = not hl
    return runs


def runs_width(c, runs, size): return sum(width(c, s, size) for s, _ in runs)


def text_runs(c, runs, cx, y, size, alpha=1.0):
    setfont(c, size)
    x = cx - runs_width(c, runs, size) / 2
    setfont(c, size)
    for s, col in runs:
        c.move_to(x, y); c.set_source_rgba(*col, alpha); c.show_text(s)
        x += c.text_extents(s)[4]


def fit_size(c, s, size, maxw, minsize=34):
    while size > minsize and width(c, s, size) > maxw: size -= 2
    return size


def wrap(c, s, size, maxw):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        trial = (cur + " " + w_).strip()
        if width(c, trial.replace("*", ""), size) <= maxw or not cur: cur = trial
        else: lines.append(cur); cur = w_
    if cur: lines.append(cur)
    return lines


def wrap_runs_lines(c, s, size, maxw, maxlines):
    """Wrap a highlighted string, shrinking until it fits in maxlines."""
    while True:
        lines = wrap(c, s, size, maxw)
        if len(lines) <= maxlines or size <= 40: break
        size -= 4
    # keep highlight state across lines
    out, hl = [], False
    for ln in lines:
        runs = []
        for i, part in enumerate(ln.split("*")):
            if i > 0: hl = not hl
            if part: runs.append((part, YEL if hl else WHITE))
        out.append(runs)
    return out, size


def background(c, t, blue=0.0):
    g = cairo.LinearGradient(0, 0, 0, H)
    top = tuple(a + (b - a) * blue for a, b in zip(NAVY1, (0.02, 0.18, 0.45)))
    bot = tuple(a + (b - a) * blue for a, b in zip(NAVY2, (0.05, 0.40, 0.75)))
    g.add_color_stop_rgb(0, *top); g.add_color_stop_rgb(1, *bot)
    c.set_source(g); c.paint()
    for bx, by, r, sp in BUBBLES:
        y = (by - t * sp) % (H + 60) - 30
        x = bx + math.sin(t * 0.8 + by) * 12
        c.arc(x, y, r, 0, 2 * math.pi)
        c.set_source_rgba(1, 1, 1, 0.06); c.fill_preserve()
        c.set_line_width(2); c.set_source_rgba(1, 1, 1, 0.12); c.stroke()


def pill(c, s, y, alpha=1.0):
    w = width(c, s, 40) + 90
    rrect(c, W / 2 - w / 2, y - 52, w, 80, 40)
    c.set_source_rgba(*YEL, alpha); c.fill()
    text(c, s, W / 2, y, 40, DARK, alpha)


class Picture:
    """The answer image: a floating cutout if it has a transparent background, else a rounded card."""
    def __init__(self, path, kind):
        self.surf = None; self.kind = "photo"
        if path and os.path.exists(path):
            self.surf = cairo.ImageSurface.create_from_png(path)
            if self.surf.get_format() == cairo.FORMAT_ARGB32:
                data = np.frombuffer(bytes(self.surf.get_data()), np.uint8)
                if (data[3::4] < 250).mean() > 0.05: self.kind = "cartoon"

    def draw(self, c, cx, cy, size, alpha, t):
        if not self.surf or alpha <= 0 or size <= 1: return
        iw, ih = self.surf.get_width(), self.surf.get_height()
        s = size / max(iw, ih)
        bob = math.sin(t * 2.2) * 10 if self.kind == "cartoon" else 0
        c.save()
        c.translate(cx - iw * s / 2, cy - ih * s / 2 + bob)
        if self.kind == "photo":
            rrect(c, -10, -10, iw * s + 20, ih * s + 20, 44)
            c.set_source_rgba(1, 1, 1, alpha); c.fill()
            rrect(c, 0, 0, iw * s, ih * s, 36); c.clip()
        c.scale(s, s)
        c.set_source_surface(self.surf, 0, 0)
        c.paint_with_alpha(alpha)
        c.restore()


# ---------- the video ----------
class Quiz:
    def __init__(self, job, workdir):
        self.pill = job.get("pill") or "Follow for daily quizzes"   # the YouTube version says Subscribe
        self.j = job
        self.pic = Picture(os.path.join(workdir, "visual.png"), job.get("visual", {}).get("type", "cartoon"))
        self.voice = {}
        for k in ("hook", "reveal", "fact", "outro"):
            p = os.path.join(workdir, f"voice_{k}.wav")
            if os.path.exists(p): self.voice[k] = p
        d = {k: wav_len(p) for k, p in self.voice.items()}
        # timeline in seconds, stretched to fit the narration
        self.t_opts = max(2.0, d.get("hook", 0) + 0.25)
        self.t_count = self.t_opts + 1.0
        self.t_reveal = self.t_count + 3.0
        self.t_pic = self.t_reveal + max(2.4, d.get("reveal", 0) + 0.3)
        self.t_fact = self.t_pic + 1.0
        self.t_bonus = self.t_fact + max(3.6, d.get("fact", 0) + 0.3)
        self.t_outro = self.t_bonus + 3.0
        self.t_end = self.t_outro + max(3.5, d.get("outro", 0) + 0.8)
        self.opts = job["options"]
        self.ans = int(job["answer_index"])
        self.surf = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H)
        self.c = cairo.Context(self.surf)
        self._layout()

    def _layout(self):
        c = self.c
        q = self.j["question"]
        self.q_lines, self.q_size = wrap_runs_lines(c, q, 96, 960, 3)
        self.fact_lines = []
        size = 56
        for f in self.j.get("fact_lines", []):
            size = min(size, fit_size(c, f, 56, SAFE, 40))
        self.fact_size = size
        for f in self.j.get("fact_lines", []):
            self.fact_lines += wrap(c, f, size, SAFE)
        b = self.j.get("bonus", {})
        accent = ACCENTS.get(b.get("color", "YEL"), YEL)
        self.bonus_runs = parse_runs(b.get("text", ""), accent)
        self.bonus_size = 80
        while self.bonus_size > 40 and runs_width(c, self.bonus_runs, self.bonus_size) > SAFE: self.bonus_size -= 4
        self.bonus_sub = b.get("sub", "")
        self.bonus_blue = b.get("color") == "BLUE"
        self.title = self.j.get("reveal_title", self.opts[self.ans]).upper()
        self.title_size = fit_size(c, self.title, 110, 960, 60)
        self.opt_size = min(fit_size(c, o, 56, 300 if len(self.opts) == 4 else 760, 34) for o in self.opts)

    # --- scene parts ---
    def question(self, t, a=1.0):
        c = self.c
        n = len(self.q_lines)
        lh = self.q_size * 1.2
        y0 = 560 - (n - 1) * lh / 2
        for i, runs in enumerate(self.q_lines):
            k = pop((t - 0.2 - i * 0.18) / 0.5)
            c.save(); c.translate(W / 2, y0 + i * lh); s = max(k, 0.01); c.scale(s, s)
            text_runs(c, runs, 0, 0, self.q_size, a * clamp(k))
            c.restore()

    def options(self, t, reveal=-1.0):
        c = self.c
        four = len(self.opts) == 4
        for i, name in enumerate(self.opts):
            k = pop((t - self.t_opts - i * 0.15) / 0.45)
            if four:
                cx = 290 + (i % 2) * 500; cy = 960 + (i // 2) * 250; w = 450
            else:
                cx = W / 2; cy = 930 + i * 250; w = 900
            h = 200
            good = i == self.ans
            dim = 1.0
            fill = (1, 1, 1, 0.12); border = (1, 1, 1, 0.35)
            if reveal >= 0:
                r = ease(reveal / 0.4)
                if good: fill = (*GREEN, 0.12 + 0.75 * r); border = (*GREEN, 1)
                else: dim = 1 - 0.65 * r
            c.save(); c.translate(cx, cy)
            bump = 0.06 * math.sin(clamp(reveal / 0.4) * math.pi) if good and reveal >= 0 else 0
            s = max(k, 0.01) * (1 + bump); c.scale(s, s)
            rrect(c, -w / 2, -h / 2, w, h, 36)
            c.set_source_rgba(fill[0], fill[1], fill[2], fill[3] * dim); c.fill_preserve()
            c.set_line_width(5); c.set_source_rgba(border[0], border[1], border[2], border[3] * dim); c.stroke()
            c.arc(-w / 2 + 70, 0, 42, 0, 2 * math.pi); c.set_source_rgba(*YEL, dim); c.fill()
            text(c, "ABCD"[i], -w / 2 + 70, 18, 48, DARK, dim)
            text(c, name, -w / 2 + 130, 20, self.opt_size, WHITE, dim, anchor="l")
            c.restore()

    def countdown(self, t):
        if t < self.t_count or t >= self.t_reveal: return
        c = self.c
        e = t - self.t_count
        n = 3 - int(e); f = e % 1
        cx, cy, R = W / 2, 1560, 120
        c.arc(cx, cy, R, 0, 2 * math.pi); c.set_source_rgba(1, 1, 1, 0.12); c.fill()
        c.set_line_width(16); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.arc(cx, cy, R, -math.pi / 2, -math.pi / 2 + 2 * math.pi * (1 - e / 3.0))
        c.set_source_rgb(*YEL); c.stroke()
        s = 1 + 0.35 * (1 - ease(f / 0.3))
        c.save(); c.translate(cx, cy); c.scale(s, s); text(c, str(n), 0, 50, 140); c.restore()
        text(c, "Lock in your guess!", W / 2, 1780, 50, WHITE, 0.85)

    def frame(self, t):
        c = self.c
        tb = self.t_bonus
        blue = 0.0
        if self.bonus_blue and t > tb: blue = ease((t - tb) / 0.8) * (1 - ease((t - self.t_outro) / 0.6))
        background(c, t, blue)
        text(c, self.j.get("handle", "@IQGrowth"), W / 2, 1880, 34, WHITE, 0.45)
        series = self.j.get("series", "QUIZ TIME").upper()

        if t < self.t_reveal:
            pill(c, series, 230, ease(t / 0.4))
            self.question(t)
            self.options(t)
            self.countdown(t)
        elif t < self.t_fact:
            r = t - self.t_reveal
            gone = 1 - ease((t - self.t_pic) / 0.6)
            pill(c, series, 230, gone)
            self.question(99, gone)
            if t < self.t_pic:
                self.options(99, reveal=r)
                msg = self.j.get("reveal_line", f"It's {self.opts[self.ans]}!")
                text(c, msg, W / 2, 1600, fit_size(c, msg, 84, 980), GREEN, ease(r / 0.4))
            else:
                k = ease((t - self.t_pic) / 0.8)
                self.pic.draw(c, W / 2, 880, 760 * k + 1, k, t)
                text(c, self.title, W / 2, 1450, self.title_size, YEL, k)
        elif t < self.t_outro:
            r = t - self.t_fact
            text(c, self.title, W / 2, 330, fit_size(c, self.title, min(96, self.title_size), 900, 50), YEL)
            self.pic.draw(c, W / 2, 725, 600, 1.0, t)
            y = 1155
            for i, ln in enumerate(self.fact_lines):
                text(c, ln, W / 2, y + i * self.fact_size * 1.35, self.fact_size, WHITE, ease((r - 0.3 - i * 0.9) / 0.5))
            if t > tb:
                k = pop((t - tb) / 0.5)
                yb = 1155 + len(self.fact_lines) * self.fact_size * 1.35 + 150
                c.save(); c.translate(W / 2, yb); s = max(k, 0.01); c.scale(s, s)
                text_runs(c, self.bonus_runs, 0, 0, self.bonus_size, clamp(k)); c.restore()
                if self.bonus_sub:
                    text(c, self.bonus_sub, W / 2, yb + 90, fit_size(c, self.bonus_sub, 44, SAFE), WHITE, 0.75 * ease((t - tb - 0.6) / 0.5))
        else:
            r = t - self.t_outro
            k = pop(r / 0.5)
            c.save(); c.translate(W / 2, 760); s = max(k, 0.01); c.scale(s, s)
            text(c, "Did you get it?", 0, 0, 110, YEL, clamp(k)); c.restore()
            text(c, "Comment your answer", W / 2, 940, 68, WHITE, ease((r - 0.4) / 0.4))
            text(c, "before you scroll", W / 2, 1030, 68, WHITE, ease((r - 0.6) / 0.4))
            k2 = ease((r - 1.0) / 0.5)
            rrect(c, W / 2 - 330, 1200, 660, 130, 65); c.set_source_rgba(*YEL, k2); c.fill()
            text(c, self.pill, W / 2, 1284, fit_size(c, self.pill, 58, 590), DARK, k2)
        self.surf.flush()
        return self.surf

    # --- output ---
    def render_part(self, t0, t1, out):
        tmp = out[:-4] + ".part.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra",
                              "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "21",
                              "-preset", "veryfast", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
        for n in range(round(t0 * FPS), round(t1 * FPS)):
            p.stdin.write(bytes(self.frame(n / FPS).get_data()))
        p.stdin.close()
        if p.wait() != 0: raise RuntimeError("ffmpeg failed on " + out)
        os.replace(tmp, out)

    def audio(self, out):
        SR = 44100; D = self.t_end; n = int(SR * D); t = np.arange(n) / SR
        mix = np.zeros(n)
        chords = [[220, 261.6, 329.6], [174.6, 220, 261.6], [261.6, 329.6, 392], [196, 246.9, 293.7]]
        seg = 5.0
        for i in range(int(math.ceil(D / seg))):
            s, e = int(i * seg * SR), min(n, int((i + 1) * seg * SR)); tt = t[s:e] - i * seg
            env = np.minimum(1, tt / 0.6) * np.minimum(1, (seg - tt) / 0.6)
            for f in chords[i % 4]: mix[s:e] += 0.03 * env * np.sin(2 * np.pi * f * tt) * (0.8 + 0.2 * np.sin(np.pi * tt))
        for b in np.arange(0, D, 0.5):
            s = int(b * SR); L = min(int(0.08 * SR), n - s); tt = np.arange(L) / SR
            mix[s:s + L] += 0.05 * np.sin(2 * np.pi * 80 * tt) * np.exp(-tt * 40)

        def add(at, sig, gain=1.0):
            s = int(at * SR)
            if s >= n: return
            L = min(len(sig), n - s); mix[s:s + L] += gain * sig[:L]
        tick = lambda: 0.35 * np.sin(2 * np.pi * 1500 * np.arange(int(0.06 * SR)) / SR) * np.exp(-np.arange(int(0.06 * SR)) / SR * 80)
        tt = np.arange(int(1.2 * SR)) / SR
        ding = 0.25 * (np.sin(2 * np.pi * 880 * tt) + 0.6 * np.sin(2 * np.pi * 1320 * tt) + 0.3 * np.sin(2 * np.pi * 1760 * tt)) * np.exp(-tt * 3)
        L = int(0.5 * SR); nz = np.convolve(np.random.default_rng(1).standard_normal(L), np.ones(30) / 30, "same")
        whoosh = 0.25 * nz * np.sin(np.pi * np.arange(L) / L)
        tp = np.arange(int(0.12 * SR)) / SR
        popsnd = 0.3 * np.sin(2 * np.pi * np.cumsum(300 + 900 * tp / 0.12) / SR) * np.exp(-tp * 25)
        add(0.3, whoosh)
        for i in range(len(self.opts)): add(self.t_opts + i * 0.15, popsnd)
        for k in range(3): add(self.t_count + k, tick())
        add(self.t_reveal, ding); add(self.t_pic, whoosh); add(self.t_fact - 0.1, whoosh, 0.6)
        add(self.t_bonus, popsnd); add(self.t_outro, whoosh); add(self.t_outro, ding, 0.6)
        # narration, with the music ducked underneath
        starts = {"hook": 0.15, "reveal": self.t_reveal + 0.25, "fact": self.t_fact + 0.1, "outro": self.t_outro + 0.3}
        voice = np.zeros(n)
        for k, p in self.voice.items():
            v = read_wav(p, SR); s = int(starts[k] * SR); L = min(len(v), n - s)
            if L > 0: voice[s:s + L] += v[:L]
        env = np.convolve(np.abs(voice) > 0.01, np.ones(int(0.2 * SR)) / int(0.2 * SR), "same")
        mix = mix * (1 - 0.6 * np.clip(env * 3, 0, 1)) + 0.9 * voice
        mix *= np.minimum(1, (D - t) / 0.8)
        pcm = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
        w = wave.open(out, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes()); w.close()


def wav_len(p):
    w = wave.open(p); d = w.getnframes() / w.getframerate(); w.close(); return d


def read_wav(p, sr):
    w = wave.open(p); assert w.getframerate() == sr and w.getsampwidth() == 2
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    if w.getnchannels() == 2: a = a.reshape(-1, 2).mean(1)
    w.close(); return a


def render(job, workdir, out, parts=2):
    """Render the job to out (mp4). Splits the video into parts rendered in parallel processes."""
    q = Quiz(job, workdir)
    D = q.t_end
    cuts = [round(D * i / parts * FPS) / FPS for i in range(parts)] + [D]
    files = [os.path.join(workdir, f"part{i}.mp4") for i in range(parts)]
    pids = []
    for i in range(parts):
        pid = os.fork()
        if pid == 0:
            try:
                Quiz(job, workdir).render_part(cuts[i], cuts[i + 1], files[i]); os._exit(0)
            except Exception as e:
                print(e); os._exit(1)
        pids.append(pid)
    if any(os.waitpid(p, 0)[1] != 0 for p in pids): raise RuntimeError("a render part failed")
    lst = os.path.join(workdir, "parts.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(f)}'\n" for f in files))
    vid = os.path.join(workdir, "video.mp4"); aud = os.path.join(workdir, "audio.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid], check=True)
    q.audio(aud)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", vid, "-i", aud, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    return D


def still(job, workdir, t, out):
    Quiz(job, workdir).frame(t).write_to_png(out)
