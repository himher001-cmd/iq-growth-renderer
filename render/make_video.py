"""Make one IQ Growth Short from a job file.

    python render/make_video.py job.json out.mp4 [--offline]

Online: creates the narration with OpenAI text-to-speech and the picture with
OpenAI images (cartoon) or Pexels (photo). Needs OPENAI_API_KEY and, for
photos, PEXELS_API_KEY. --offline skips both, using jobs/test_visual.png if present.
"""
import json, os, sys, base64, subprocess, shutil, tempfile
import requests
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
import quiz

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = os.environ.get("TTS_VOICE", "nova")
VOICE_STYLE = ("Upbeat, warm quiz show host. Clear and energetic, natural pace, "
               "a little playful suspense on questions, delighted on reveals.")
CARTOON_STYLE = ("Cute flat vector cartoon illustration of {subject}. Bold clean shapes, soft shading, "
                 "friendly expression, bright saturated colours, centred, whole subject visible, "
                 "no text, no background scenery, transparent background.")


def tts(text, out_wav):
    r = requests.post("https://api.openai.com/v1/audio/speech",
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": "gpt-4o-mini-tts", "voice": VOICE, "input": text,
                            "instructions": VOICE_STYLE, "response_format": "wav"}, timeout=120)
    r.raise_for_status()
    raw = out_wav + ".raw.wav"
    open(raw, "wb").write(r.content)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", raw, "-ac", "1", "-ar", "44100", out_wav], check=True)
    os.remove(raw)


def cartoon(subject, out_png):
    r = requests.post("https://api.openai.com/v1/images/generations",
                      headers={"Authorization": f"Bearer {os.environ['OPENAI_API_KEY']}"},
                      json={"model": "gpt-image-1", "prompt": CARTOON_STYLE.format(subject=subject),
                            "size": "1024x1024", "background": "transparent", "quality": "medium",
                            "output_format": "png", "n": 1}, timeout=300)
    r.raise_for_status()
    open(out_png, "wb").write(base64.b64decode(r.json()["data"][0]["b64_json"]))


def photo(query, out_png):
    r = requests.get("https://api.pexels.com/v1/search", params={"query": query, "per_page": 5, "orientation": "square"},
                     headers={"Authorization": os.environ["PEXELS_API_KEY"]}, timeout=60)
    r.raise_for_status()
    photos = r.json().get("photos", [])
    if not photos: raise RuntimeError(f"Pexels found no photo for '{query}'")
    img = requests.get(photos[0]["src"]["large2x"], timeout=120).content
    tmp = out_png + ".jpg"; open(tmp, "wb").write(img)
    im = Image.open(tmp).convert("RGB")
    s = min(im.size); l, t = (im.width - s) // 2, (im.height - s) // 2
    im.crop((l, t, l + s, t + s)).resize((900, 900), Image.LANCZOS).save(out_png)
    os.remove(tmp)
    return photos[0].get("photographer", ""), photos[0].get("url", "")


def make(job, out, offline=False):
    work = tempfile.mkdtemp(prefix="iqg_")
    credit = {}
    vis = job.get("visual", {})
    if offline:
        test = os.path.join(ROOT, "jobs", "test_visual.png")
        if os.path.exists(test): shutil.copy(test, os.path.join(work, "visual.png"))
    else:
        for key, line in job.get("voice", {}).items():
            if line: tts(line, os.path.join(work, f"voice_{key}.wav"))
        if vis.get("type") == "photo":
            who, url = photo(vis.get("query") or vis.get("subject"), os.path.join(work, "visual.png"))
            credit = {"photographer": who, "url": url}
        else:
            cartoon(vis.get("subject") or job["options"][int(job["answer_index"])], os.path.join(work, "visual.png"))
    secs = quiz.render(job, work, out)
    shutil.rmtree(work, ignore_errors=True)
    return {"seconds": round(secs, 1), "photo_credit": credit}


if __name__ == "__main__":
    job = json.load(open(sys.argv[1]))
    info = make(job, sys.argv[2], offline="--offline" in sys.argv)
    print(json.dumps(info))
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a") as f:
            f.write(f"info={json.dumps(info)}\n")
