"""Make one IQ Growth Short from a job file.

    python render/make_video.py job.json out.mp4 [--offline]

Free by default:
  - narration: Kokoro, an open-source voice model that runs on the GitHub machine
  - cartoons: Pixabay illustrations (free key: PIXABAY_API_KEY)
  - every picture is looked at by Claude before use, and the finished screen is looked at again.
    Nothing passes, no video. See get_visual and final_check.
  - photos: Pixabay and Wikimedia Commons, or Pexels if PEXELS_API_KEY is set (optional)
Optional paid cartoons: set VISUAL_ENGINE=openai and OPENAI_API_KEY.
--offline skips the online steps and uses jobs/test_visual.png.
"""
import json, os, sys, base64, subprocess, shutil, tempfile, io, re, time
import requests
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import quiz
import puzzle, story, platforms

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("KOKORO_DIR", os.path.join(ROOT, "models"))
VOICE = os.environ.get("TTS_VOICE", "af_heart")
SPEED = float(os.environ.get("TTS_SPEED", "1.05"))
CARTOON_STYLE = ("Cute flat vector cartoon illustration of {subject}. Bold clean shapes, friendly expression, "
                 "bright colours, centred, whole subject visible, no text, transparent background.")
_kokoro = None
UA = "IQGrowthRenderer/1.0 (https://github.com/himher001-cmd/iq-growth-renderer)"


class Problem(RuntimeError):
    """A reason worth showing the owner on Telegram."""


def tts(text, out_wav, speed=None, voice=None):
    """Narration with Kokoro (free, runs locally)."""
    global _kokoro
    from kokoro_onnx import Kokoro
    import soundfile as sf
    if _kokoro is None:
        _kokoro = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    samples, sr = _kokoro.create(text, voice=voice or VOICE, speed=speed or SPEED, lang="en-us")
    raw = out_wav + ".raw.wav"
    sf.write(raw, samples, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ac", "1", "-ar", "44100", out_wav], check=True)
    os.remove(raw)


def square_png(img_bytes, out_png, keep_alpha=False):
    im = Image.open(io.BytesIO(img_bytes)).convert("RGBA")
    if keep_alpha: tile = im
    elif im.getchannel("A").getextrema()[0] < 250:
        # Cutout: trim the empty edges, then place the whole subject on a light tile.
        # (Dropping the transparency instead leaves black areas and smears.)
        im = im.crop(im.getchannel("A").point(lambda v: 255 if v > 12 else 0).getbbox() or (0, 0, *im.size))
        side = int(max(im.size) * 1.12)
        tile = Image.new("RGBA", (side, side), (226, 238, 255, 255))
        tile.alpha_composite(im, ((side - im.width) // 2, (side - im.height) // 2))
        tile = tile.convert("RGB")
    else: tile = im.convert("RGB")
    s = min(tile.size); l, t = (tile.width - s) // 2, (tile.height - s) // 2
    tile.crop((l, t, l + s, t + s)).resize((900, 900), Image.LANCZOS).save(out_png)


# ---------- finding pictures: every source returns several candidates, never just the first hit ----------
def pixabay(query, kind, n=6):
    r = requests.get("https://pixabay.com/api/", params={"key": os.environ["PIXABAY_API_KEY"], "q": query[:100],
                     "image_type": kind, "safesearch": "true", "per_page": 20, "order": "popular"}, timeout=60)
    r.raise_for_status()
    return [{"img": h.get("largeImageURL") or h["webformatURL"], "source": "Pixabay", "by": h.get("user", ""),
             "url": h.get("pageURL", "")} for h in r.json().get("hits", [])[:n]]


def pexels(query, n=6):
    r = requests.get("https://api.pexels.com/v1/search", params={"query": query, "per_page": n, "orientation": "square"},
                     headers={"Authorization": os.environ["PEXELS_API_KEY"]}, timeout=60)
    r.raise_for_status()
    return [{"img": p["src"]["large2x"], "source": "Pexels", "by": p.get("photographer", ""), "url": p.get("url", "")}
            for p in r.json().get("photos", [])]


def commons(query, n=6):
    """Wikimedia Commons, public domain and CC0 only, so no credit line is needed. Good for rare animals and space."""
    r = requests.get("https://commons.wikimedia.org/w/api.php", headers={"User-Agent": UA}, timeout=60, params={
        "action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": 30,
        "gsrsearch": query + " filetype:bitmap", "prop": "imageinfo", "iiprop": "url|extmetadata|size", "iiurlwidth": 960})
    r.raise_for_status()
    out = []
    for p in sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        i = (p.get("imageinfo") or [{}])[0]
        lic = i.get("extmetadata", {}).get("LicenseShortName", {}).get("value", "").lower()
        if min(i.get("width", 0), i.get("height", 0)) < 500 or not (lic.startswith("public domain") or lic.startswith("cc0")): continue
        out.append({"img": i.get("thumburl") or i["url"], "source": "Wikimedia Commons", "by": lic, "url": i.get("descriptionurl", "")})
    return out[:n]


def openai_cartoon(subject, out_png):
    r = requests.post("https://api.openai.com/v1/images/generations",
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": "gpt-image-1", "prompt": CARTOON_STYLE.format(subject=subject), "size": "1024x1024",
                            "background": "transparent", "quality": "medium", "output_format": "png", "n": 1}, timeout=300)
    r.raise_for_status()
    square_png(base64.b64decode(r.json()["data"][0]["b64_json"]), out_png, keep_alpha=True)
    return {"source": "OpenAI"}


def simple_query(text):
    """'a friendly pink octopus' -> 'pink octopus' for stock searches."""
    drop = {"a", "an", "the", "friendly", "cute", "cartoon", "cheerful", "colourful", "colorful", "sleepy", "of", "with"}
    words = [w for w in text.replace(",", " ").split() if w.lower() not in drop]
    return " ".join(words) or text


def ask_checker(payload):
    """Claude looks at the picture (through n8n, which holds the key). No answer means no video."""
    url = re.sub(r"[\s`\"'<>]", "", os.environ.get("N8N_WEBHOOK_URL", ""))
    if not url.startswith("https://"): url = "https://thegospelscene.app.n8n.cloud/webhook/iqg-render"
    url = url.replace("iqg-render", "iqg-check")
    err = ""
    for wait in (0, 10, 30):
        time.sleep(wait)
        try:
            r = requests.post(url, json=payload, headers={"X-IQG-Secret": os.environ.get("WEBHOOK_SECRET", "").strip()}, timeout=180)
            if r.ok and isinstance(r.json(), dict) and "verdict" in r.json(): return r.json()
            err = f"HTTP {r.status_code}"
        except Exception as e: err = type(e).__name__
    raise Problem(f"The picture checker did not answer ({err}), so no video was made.")


def jpeg64(im, q=85):
    b = io.BytesIO(); im.convert("RGB").save(b, "JPEG", quality=q); return base64.b64encode(b.getvalue()).decode()


def about(job):
    return {"id": job["id"], "question": job["question"].replace("*", ""), "answer": job["options"][int(job["answer_index"])],
            "subject": job["visual"].get("subject") or job["visual"].get("query") or ""}


def sheet(files):
    """Numbered grid of the candidates, each cropped exactly as the video would show it."""
    cell, cols = 380, 4
    rows = -(-len(files) // cols)
    s = Image.new("RGB", (cols * cell, rows * cell), "white"); d = ImageDraw.Draw(s)
    font = ImageFont.truetype(os.path.join(ROOT, "fonts", "Poppins-Bold.ttf"), 44)
    for i, f in enumerate(files):
        x, y = (i % cols) * cell, (i // cols) * cell
        s.paste(Image.open(f).convert("RGB").resize((cell - 12, cell - 12), Image.LANCZOS), (x + 6, y + 6))
        d.rectangle((x + 6, y + 6, x + 78, y + 66), fill="black"); d.text((x + 14, y + 6), str(i + 1), fill="white", font=font)
    return s


def get_visual(job, work, out_png):
    vis = job.setdefault("visual", {})
    answer = job["options"][int(job["answer_index"])]
    subject = vis.get("subject") or vis.get("query") or answer
    vis["subject"] = subject
    q = simple_query(subject)
    named = q if answer.lower() in ("true", "false") else answer
    has = lambda k: bool(os.environ.get(k, "").strip())
    if not (has("PIXABAY_API_KEY") or has("PEXELS_API_KEY")):
        raise Problem("No picture service key is set. Add PIXABAY_API_KEY in the GitHub secrets.")
    photo = vis.get("type") == "photo"
    kinds = ["photo"] if photo else ["illustration", "vector"]
    other = ["illustration"] if photo else ["photo"]
    px = lambda query, kk, n: [(lambda k=k: pixabay(query, k, n)) for k in kk] if has("PIXABAY_API_KEY") else []
    pe = lambda query, n: [lambda: pexels(query, n)] if has("PEXELS_API_KEY") else []
    rounds = [px(q, kinds, 5) + px(named, kinds, 4) + (pe(q, 4) if photo else []) + [lambda: commons(named, 4)],
              px(named, other, 6) + pe(named, 5) + [lambda: commons(named, 12), lambda: commons(q, 6)]]
    seen, notes = set(vis.get("avoid") or []), []   # pictures from versions the owner rejected are never used again
    ask = about(job)
    if vis.get("note"): ask["subject"] += ". The owner rejected an earlier video for this reason, so avoid a picture with the same problem: " + str(vis["note"])[:300]
    for sources in rounds:
        found = []
        for src in sources:
            try: found += [c for c in src()]
            except Exception as e: print("source skipped:", type(e).__name__)
        cands, files = [], []
        for c in found:
            if c["url"] in seen or len(files) == 12: continue
            seen.add(c["url"]); f = os.path.join(work, f"cand{len(seen)}.png")
            try:
                r = requests.get(c["img"], headers={"User-Agent": UA}, timeout=120); r.raise_for_status()
                square_png(r.content, f)
            except Exception as e: print("picture skipped:", type(e).__name__); continue
            cands.append(c); files.append(f)
        if not files: continue
        v = ask_checker({**ask, "mode": "pick", "count": len(files), "image": jpeg64(sheet(files))})
        print("picture check:", json.dumps(v))
        n = int(v["verdict"])
        if 1 <= n <= len(files):
            shutil.copy(files[n - 1], out_png)
            c = cands[n - 1]
            return {"source": c["source"], "by": c["by"], "url": c["url"], "shows": str(v.get("shows", ""))[:160]}
        notes.append(str(v.get("reason", ""))[:160])
    raise Problem(f"No picture clearly showed '{subject}', so no video was made. " + " ".join(notes[-1:]))


def final_check(job, work):
    """Look at the finished reveal screen, exactly as viewers will see it."""
    q = quiz.Quiz(job, work); f = os.path.join(work, "final.png")
    q.frame(q.t_outro - 0.15).write_to_png(f)
    v = ask_checker({**about(job), "mode": "final", "title": q.title, "image": jpeg64(Image.open(f).resize((720, 1280), Image.LANCZOS))})
    print("final check:", json.dumps(v))
    if str(v["verdict"]).lower() != "pass":
        raise Problem("The finished video did not pass the last check: " + str(v.get("reason", ""))[:250])


MYSTERY = (". This one is a short detective story with speech bubbles. Viewers are MEANT to hear or see the clue before the countdown, so a suspect saying or showing it "
           "is right and is not giving the answer away. Fail it if the narrator names the culprit or points at the clue before the countdown, if the clue is never clearly heard or seen "
           "before the countdown, if the explanation does not prove the named person wrong, or if another suspect's line is just as impossible. One innocent person is MEANT to look guilty before the countdown, which is fine. Lines in a bubble have no caption, which is normal. "
           "Close-ups may cut people at the sides of the screen, and the same people standing together at the end is the happy ending")


def puzzle_check(job, durs):
    """Look at one frame from every line of the finished puzzle, with the words spoken over it."""
    sc = puzzle.Scene(job, durs); lines = [f"{i + 1}. {b['say']}" for i, b in enumerate(job["beats"])]
    surf = puzzle.cairo.ImageSurface(puzzle.cairo.FORMAT_ARGB32, puzzle.W, puzzle.H); c = puzzle.cairo.Context(surf)
    cols = 5; rows = -(-len(lines) // cols); s = Image.new("RGB", (cols * 300, rows * 533)); d = ImageDraw.Draw(s)
    font = ImageFont.truetype(os.path.join(ROOT, "fonts", "Poppins-Bold.ttf"), 26)
    for i, dur in enumerate(durs):
        sc.draw(c, sc.L[i] + dur * 0.93); surf.flush()
        im = Image.frombuffer("RGBA", (puzzle.W, puzzle.H), bytes(surf.get_data()), "raw", "BGRA", 0, 1).convert("RGB").resize((292, 519), Image.LANCZOS)
        x, y = (i % cols) * 300, (i // cols) * 533; s.paste(im, (x + 4, y + 7)); d.rectangle((x + 4, y + 7, x + 46, y + 41), fill="black"); d.text((x + 9, y + 5), str(i + 1), fill="white", font=font)
    v = ask_checker({"id": job["id"], "mode": "puzzle", "part": {"B": "explainer", "S": "complete video"}.get(job["id"][-1], "challenge"), "title": job.get("title", "") + (MYSTERY if job.get("cast") else ""),
                     "answer": job.get("answer", ""), "lines": "\n".join(lines), "image": jpeg64(s, 88)})
    print("puzzle check:", json.dumps(v))
    if str(v["verdict"]).lower() != "pass": raise Problem("The puzzle video did not pass the check: " + str(v.get("reason", ""))[:300])


def youtube_name(out):
    return os.path.splitext(out)[0] + "_youtube.mp4"


def make_puzzle(job, out):
    """One narration line per beat, drawn from the visual kit. Makes the follow version and the YouTube (subscribe) version."""
    import soundfile as sf, numpy as np
    work = tempfile.mkdtemp(prefix="iqgp_"); spoken = {}; secs = 0
    for youtube in (False, True):
        plan = story.expand(platforms.version(job, youtube)); beats = plan.get("beats") or []
        if len(beats) < 4: raise RuntimeError("The puzzle plan needs at least 4 beats.")
        wavs, durs = [], []
        for b in beats:
            key = (b["say"], b.get("speed") or (1.16 if plan.get("style") == "bold" else None), b.get("voice"))
            if key not in spoken:   # the two versions share every line except the last
                w = os.path.join(work, f"line{len(spoken):02d}.wav"); tts(*key[:1], w, *key[1:])
                a, sr = sf.read(w, dtype="float32")
                idx = np.where(np.abs(a) > 0.01)[0]
                if len(idx): a = a[max(idx[0] - 1600, 0): idx[-1] + 3200]
                sf.write(w, a, sr); spoken[key] = (w, len(a) / sr)
            wavs.append(spoken[key][0]); durs.append(spoken[key][1])
        pauses = sum(float(b.get("pause", 0.6)) for b in beats); total = 0.6 + sum(durs) + pauses
        if total > 89:
            # Facebook Reels stop at 90 seconds: tighten the pauses, then fail if still too long
            scale = max(0.3, 1 - (total - 88) / max(1, pauses))
            for b in beats: b["pause"] = round(float(b.get("pause", 0.6)) * scale, 2)
            total = 0.6 + sum(durs) + sum(float(b["pause"]) for b in beats)
            if total > 89.5: raise RuntimeError(f"The puzzle is {total:.0f} seconds; keep it under 88 (Facebook limit is 90).")
        if not youtube: puzzle_check(plan, durs)
        s = puzzle.render(plan, wavs, durs, youtube_name(out) if youtube else out, work)
        if not youtube: secs = s
    shutil.rmtree(work, ignore_errors=True)
    return {"seconds": round(secs, 1), "picture": {}}


def make(job, out, offline=False):
    if job.get("kind") == "puzzle": return make_puzzle(job, out)
    if job.get("kind") == "story":   # a long episode for YouTube, and a short teaser of it for everywhere else
        import long_story; return {"seconds": round(long_story.make(job, out, youtube_name(out)), 1), "picture": {}}
    if job.get("kind") == "light":   # follow the light: no pictures to check, the answer is tracked by the computer
        import follow_game; secs = follow_game.main(int(job["seed"]), out, False, int(job["level"])); follow_game.main(int(job["seed"]), youtube_name(out), True, int(job["level"])); return {"seconds": round(secs, 1), "picture": {}}
    work = tempfile.mkdtemp(prefix="iqg_")
    credit = {}; plain, tube = platforms.version(job, False), platforms.version(job, True)
    if offline:
        test = os.path.join(ROOT, "jobs", "test_visual.png")
        if os.path.exists(test): shutil.copy(test, os.path.join(work, "visual.png"))
    else:
        credit = get_visual(plain, work, os.path.join(work, "visual.png"))
        for key, line in plain.get("voice", {}).items():
            if line: tts(line, os.path.join(work, f"voice_{key}.wav"))
        final_check(plain, work)
    secs = quiz.render(plain, work, out)
    if not offline: tts(tube["voice"]["outro"], os.path.join(work, "voice_outro.wav"))
    quiz.render(tube, work, youtube_name(out))   # same picture and voice, only the ending differs
    shutil.rmtree(work, ignore_errors=True)
    return {"seconds": round(secs, 1), "picture": credit}


if __name__ == "__main__":
    job = json.load(open(sys.argv[1]))
    try: info = make(job, sys.argv[2], offline="--offline" in sys.argv)
    except Problem as e:
        open("reason.txt", "w").write(str(e)); print("STOPPED:", e); sys.exit(1)
    except Exception as e:
        open("reason.txt", "w").write(f"The renderer had a technical problem ({type(e).__name__}: {str(e)[:120]}).") ; raise
    print(json.dumps(info))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"info={json.dumps(info)}\n")
