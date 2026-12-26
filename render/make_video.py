"""Make one IQ Growth Short from a job file.

    python render/make_video.py job.json out.mp4 [--offline]

Free by default:
  - narration: Kokoro, an open-source voice model that runs on the GitHub machine
  - cartoons: Pixabay illustrations (free key: PIXABAY_API_KEY)
  - photos: Pixabay photos, or Pexels if PEXELS_API_KEY is set (optional)
Optional paid cartoons: set VISUAL_ENGINE=openai and OPENAI_API_KEY.
--offline skips the online steps and uses jobs/test_visual.png.
"""
import json, os, sys, base64, subprocess, shutil, tempfile
import requests
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import quiz
import puzzle

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODELS = os.environ.get("KOKORO_DIR", os.path.join(ROOT, "models"))
VOICE = os.environ.get("TTS_VOICE", "af_heart")
SPEED = float(os.environ.get("TTS_SPEED", "1.05"))
CARTOON_STYLE = ("Cute flat vector cartoon illustration of {subject}. Bold clean shapes, friendly expression, "
                 "bright colours, centred, whole subject visible, no text, transparent background.")
_kokoro = None


def tts(text, out_wav, speed=None):
    """Narration with Kokoro (free, runs locally)."""
    global _kokoro
    from kokoro_onnx import Kokoro
    import soundfile as sf
    if _kokoro is None:
        _kokoro = Kokoro(os.path.join(MODELS, "kokoro-v1.0.onnx"), os.path.join(MODELS, "voices-v1.0.bin"))
    samples, sr = _kokoro.create(text, voice=VOICE, speed=speed or SPEED, lang="en-us")
    raw = out_wav + ".raw.wav"
    sf.write(raw, samples, sr)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ac", "1", "-ar", "44100", out_wav], check=True)
    os.remove(raw)


def square_png(img_bytes, out_png, keep_alpha=False):
    tmp = out_png + ".src"; open(tmp, "wb").write(img_bytes)
    im = Image.open(tmp)
    im = im.convert("RGBA") if keep_alpha else im.convert("RGB")
    s = min(im.size); l, t = (im.width - s) // 2, (im.height - s) // 2
    im.crop((l, t, l + s, t + s)).resize((900, 900), Image.LANCZOS).save(out_png)
    os.remove(tmp)


def pixabay(query, out_png, kind="illustration"):
    r = requests.get("https://pixabay.com/api/", params={"key": os.environ["PIXABAY_API_KEY"], "q": query[:100],
                     "image_type": kind, "safesearch": "true", "per_page": 10, "order": "popular"}, timeout=60)
    r.raise_for_status()
    hits = r.json().get("hits", [])
    if not hits: return None
    h = hits[0]
    square_png(requests.get(h.get("largeImageURL") or h["webformatURL"], timeout=120).content, out_png)
    return {"source": "Pixabay", "by": h.get("user", ""), "url": h.get("pageURL", "")}


def pexels(query, out_png):
    r = requests.get("https://api.pexels.com/v1/search", params={"query": query, "per_page": 5, "orientation": "square"},
                     headers={"Authorization": os.environ["PEXELS_API_KEY"]}, timeout=60)
    r.raise_for_status()
    photos = r.json().get("photos", [])
    if not photos: return None
    p = photos[0]
    square_png(requests.get(p["src"]["large2x"], timeout=120).content, out_png)
    return {"source": "Pexels", "by": p.get("photographer", ""), "url": p.get("url", "")}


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


def get_visual(job, out_png):
    vis = job.get("visual", {})
    subject = vis.get("subject") or vis.get("query") or job["options"][int(job["answer_index"])]
    q = simple_query(vis.get("query") or subject)
    has = lambda k: bool(os.environ.get(k, "").strip())
    tries = []
    if vis.get("type") == "photo":
        if has("PEXELS_API_KEY"): tries.append(lambda: pexels(q, out_png))
        if has("PIXABAY_API_KEY"): tries.append(lambda: pixabay(q, out_png, "photo"))
    elif os.environ.get("VISUAL_ENGINE") == "openai" and has("OPENAI_API_KEY"):
        tries.append(lambda: openai_cartoon(subject, out_png))
    if not tries or vis.get("type") != "photo":
        if has("PIXABAY_API_KEY"):
            tries += [lambda: pixabay(q, out_png, "illustration"), lambda: pixabay(q, out_png, "vector")]
        if has("PEXELS_API_KEY"): tries.append(lambda: pexels(q, out_png))
    if not tries: raise RuntimeError("No picture service key is set. Add PIXABAY_API_KEY in the GitHub secrets.")
    for t in tries:
        got = t()
        if got: return got
    raise RuntimeError(f"No picture found for '{q}'. Try a simpler Visual subject.")


def make_puzzle(job, out):
    """Puzzle explainer: one narration line per beat, drawn from the visual kit."""
    import soundfile as sf
    work = tempfile.mkdtemp(prefix="iqgp_")
    beats = job.get("beats") or []
    if len(beats) < 4: raise RuntimeError("The puzzle plan needs at least 4 beats.")
    wavs, durs = [], []
    for i, b in enumerate(beats):
        w = os.path.join(work, f"beat{i:02d}.wav"); tts(b["say"], w, 1.16 if job.get("style") == "bold" else None)
        a, sr = sf.read(w, dtype="float32")
        import numpy as np
        idx = np.where(np.abs(a) > 0.01)[0]
        if len(idx): a = a[max(idx[0] - 1600, 0): idx[-1] + 3200]
        sf.write(w, a, sr); wavs.append(w); durs.append(len(a) / sr)
    total = 0.6 + sum(durs) + sum(float(b.get("pause", 0.6)) for b in beats)
    if total > 89:
        # Facebook Reels stop at 90 seconds: tighten the pauses, then fail if still too long
        scale = max(0.3, 1 - (total - 88) / max(1, sum(float(b.get("pause", 0.6)) for b in beats)))
        for b in beats: b["pause"] = round(float(b.get("pause", 0.6)) * scale, 2)
        total = 0.6 + sum(durs) + sum(float(b["pause"]) for b in beats)
        if total > 89.5: raise RuntimeError(f"The puzzle is {total:.0f} seconds; keep it under 88 (Facebook limit is 90).")
    secs = puzzle.render(job, wavs, durs, out, work)
    shutil.rmtree(work, ignore_errors=True)
    return {"seconds": round(secs, 1), "picture": {}}


def make(job, out, offline=False):
    if job.get("kind") == "puzzle": return make_puzzle(job, out)
    work = tempfile.mkdtemp(prefix="iqg_")
    credit = {}
    if offline:
        test = os.path.join(ROOT, "jobs", "test_visual.png")
        if os.path.exists(test): shutil.copy(test, os.path.join(work, "visual.png"))
    else:
        for key, line in job.get("voice", {}).items():
            if line: tts(line, os.path.join(work, f"voice_{key}.wav"))
        credit = get_visual(job, os.path.join(work, "visual.png"))
    secs = quiz.render(job, work, out)
    shutil.rmtree(work, ignore_errors=True)
    return {"seconds": round(secs, 1), "picture": credit}


if __name__ == "__main__":
    job = json.load(open(sys.argv[1]))
    info = make(job, sys.argv[2], offline="--offline" in sys.argv)
    print(json.dumps(info))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"info={json.dumps(info)}\n")
