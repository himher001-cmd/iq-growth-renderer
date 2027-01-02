"""Long stories (2 to 4 minutes), made from a staged script in jobs/.
GitHub: make(job, out, youtube_out) makes the full episode for YouTube and a teaser of under 88 seconds for the other platforms.
By hand: python render/long_story.py stills|render|teaser jobs/x.json out [--youtube] [--stop="last line of the teaser"]
Telegram only hands files of up to 20 MB back to n8n, so the full episode is squeezed to fit under that."""
import sys, os, json, hashlib, subprocess, tempfile
from multiprocessing import Process
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(ROOT, "render"))
import puzzle, platforms, make_video, numpy as np, soundfile as sf
CACHE = os.environ.get("VOICE_CACHE", os.path.join(tempfile.gettempdir(), "voices")); MAX_MB = 18.6


def voices(job):
    os.makedirs(CACHE, exist_ok=True); ws, ds = [], []
    for b in job["beats"]:
        w = f"{CACHE}/{hashlib.md5(json.dumps([b['say'], b.get('voice'), 1.02]).encode()).hexdigest()}.wav"
        if not os.path.exists(w):
            make_video.tts(b["say"], w, 1.02, b.get("voice")); a, sr = sf.read(w, dtype="float32"); i = np.where(np.abs(a) > .01)[0]; sf.write(w, a[max(i[0] - 1600, 0): i[-1] + 3200], sr)
        a, sr = sf.read(w); ws.append(w); ds.append(len(a) / sr)
    return ws, ds


def teaser(job, stop):
    """The episode up to one line, then where to see the rest."""
    beats = job["beats"]; n = next(i for i, b in enumerate(beats) if b["say"] == stop) + 1
    end = {"say": "What happens next? The full episode is on YouTube, on IQ Growth. Follow us for more Detective Ivy.", "pause": 1.0, "do": [{"follow": True}, {"zoom": "out", "at": 0}]}
    return {**{k: v for k, v in job.items() if k != "halt" or v < n}, "beats": beats[:n] + [end], "follow_text": "Full episode on YouTube"}


def render(job, out):
    ws, ds = voices(job); sc = puzzle.Scene(job, ds); work = tempfile.mkdtemp(prefix="iqgs_"); J = os.cpu_count() or 2; n = int(sc.end * 30)
    if sc.skipped: raise RuntimeError("The story has steps that cannot be drawn: " + str(sc.skipped)[:200])
    puzzle.make_audio(sc, ws, work + "/a.wav")
    def part(j):
        s2 = puzzle.Scene(job, ds); surf = puzzle.cairo.ImageSurface(puzzle.cairo.FORMAT_ARGB32, 1080, 1920); c = puzzle.cairo.Context(surf)
        p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", "1080x1920", "-r", "30", "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", f"{work}/p{j}.mp4"], stdin=subprocess.PIPE)
        for f in range(n * j // J, n * (j + 1) // J): s2.draw(c, f / 30); surf.flush(); p.stdin.write(bytes(surf.get_data()))
        p.stdin.close(); assert p.wait() == 0
    ps = [Process(target=part, args=(j,)) for j in range(J)]; [p.start() for p in ps]; [p.join() for p in ps]
    if any(p.exitcode for p in ps): raise RuntimeError("A piece of the story did not render")
    open(work + "/l.txt", "w").write("".join(f"file 'p{j}.mp4'\n" for j in range(J)))
    rate = min(2600, int(MAX_MB * 8000 / sc.end - 112)); joined = ["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", work + "/l.txt"]; video = ["-c:v", "libx264", "-preset", "slow", "-tune", "animation", "-b:v", f"{rate}k", "-maxrate", f"{rate * 2}k", "-bufsize", f"{rate * 4}k", "-pix_fmt", "yuv420p", "-passlogfile", work + "/log"]
    subprocess.run([*joined, *video, "-pass", "1", "-an", "-f", "null", "-"], check=True)
    subprocess.run([*joined, "-i", work + "/a.wav", *video, "-pass", "2", "-map", "0:v", "-map", "1:a", "-af", "loudnorm=I=-15:TP=-1.5", "-ar", "44100", "-c:a", "aac", "-b:a", "112k", "-shortest", "-movflags", "+faststart", out], check=True)
    if os.path.getsize(out) > 19.9e6: raise RuntimeError("The episode is too big to send back from Telegram")
    return sc.end


def make(order, out, youtube_out):
    name = os.path.basename(order["file"]); job = json.load(open(os.path.join(ROOT, "jobs", name))); short = platforms.version(teaser(job, order["stop"]), False)
    secs = puzzle.Scene(short, voices(short)[1]).end
    if secs > 88: raise RuntimeError(f"The teaser is {secs:.0f} seconds; stop it at an earlier line (Facebook limit is 90).")
    render(platforms.version(job, True), youtube_out); return render(short, out)


if __name__ == "__main__":
    mode, jf, out = sys.argv[1:4]; yt = "--youtube" in sys.argv; job = json.load(open(jf)); stop = next((a[7:] for a in sys.argv if a.startswith("--stop=")), None)
    job = platforms.version(teaser(job, stop) if mode == "teaser" else job, yt)
    if mode == "stills":
        from PIL import Image, ImageDraw
        ds = voices(job)[1]; sc = puzzle.Scene(job, ds); print("seconds", round(sc.end, 1), "skipped", sc.skipped); surf = puzzle.cairo.ImageSurface(puzzle.cairo.FORMAT_ARGB32, 1080, 1920); c = puzzle.cairo.Context(surf); L = sc.L + [sc.end]; T = [(i, L[i] + f * (L[i + 1] - L[i])) for i in range(len(ds)) for f in (.2, .5, .85)]
        for p in range(0, len(T), 45):   # three moments per line: read them in order to check the movement
            o = Image.new("RGB", (15 * 150, 3 * 267))
            for k, (i, t) in enumerate(T[p:p + 45]): sc.draw(c, t); surf.flush(); im = Image.frombuffer("RGBA", (1080, 1920), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((150, 267)); ImageDraw.Draw(im).text((4, 2), str(i + 1), fill="yellow", font_size=20); o.paste(im, (k % 15 * 150, k // 15 * 267))
            o.save(f"{out}{p // 45 + 1}.jpg", quality=90)
    else: print("seconds", round(render(job, out), 1))
