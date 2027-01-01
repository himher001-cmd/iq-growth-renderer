"""Detective Ivy mini mysteries. Turns a short script (who says what, and a few stage directions) into drawing
actions, so staging, close-ups, speech bubbles and voices are always tidy. See "Mini mysteries" in PUZZLE_KIT.md."""
import textwrap
import worlds

VOICES = {"ivy": "af_bella", "girl": "bf_emma", "woman": "af_nicole", "boy": "am_puck", "man": "am_fenrir", "grandpa": "bm_george",
          "guard": "am_onyx", "farmer": "am_michael", "explorer": "bm_daniel"}
SPARE = {"f": ["bf_emma", "af_kore", "bf_isabella"], "m": ["am_puck", "am_fenrir", "bm_daniel", "am_onyx"]}
SPOTS = {2: (300, 780), 3: (180, 540, 900), 4: (150, 415, 655, 895)}
FLOOR, BUBBLE_BOTTOM, CLOSE = 1070, 858, 1.5


def wrap(s, width=22):
    """Short, even lines: never one lonely word at the end if the lines can be balanced."""
    fit = lambda w: textwrap.wrap(str(s), w, break_long_words=False)
    best = fit(width)
    for w in range(width - 1, 9, -1):
        if len(fit(w)) > len(best) or max(map(len, fit(w))) > width: break
        best = fit(w)
    return "\n".join(best)


def on_top(it, top):
    """Height at which an item stands on the little table, whatever its size."""
    h = worlds.PROPS.get(it.get("type", "trophy"), (0, 210))[1] * float(it.get("size", 1))
    return float(it.get("slot", top - h / 2))


def expand(job):
    """Returns the job with plain drawing actions. Jobs without a cast come back untouched."""
    if not job.get("cast") or job.get("directed"): return job
    job = {**job, "directed": True}; job.setdefault("caption_y", 1480); job.setdefault("world", "room")
    cast = [dict(p) for p in job["cast"]]
    if not any(p["id"] == "ivy" for p in cast): cast.insert(0, {"id": "ivy"})
    cast.sort(key=lambda p: p["id"] != "ivy")
    if not 3 <= len(cast) <= 4: raise RuntimeError("A mystery needs Ivy and 2 or 3 suspects.")
    taken = set()
    for p, x in zip(cast, SPOTS[len(cast)]):
        if p["id"] == "ivy": p.update(look="ivy", name="IVY")
        p["x"] = x; p["name"] = str(p.get("name") or p["id"]).upper()
        v = VOICES.get(p.get("look"), "am_puck")
        if v in taken: v = next((q for q in SPARE["f" if p.get("look") in ("girl", "woman") else "m"] if q not in taken), v)
        taken.add(v); p["voice"] = v
    who = {p["id"]: p for p in cast}; here = set(); talking = None; close = False; staged = False; lamp = False; marked = False
    last = len(job["beats"]) - 1; finale = False; out = []

    def person(p, x, at, value=None, name=True, eid=None):
        return {"put": eid or p["id"], "type": "actor", "look": p.get("look", "man"), "x": x, "slot": FLOOR, "sub": p["name"] if name else None, "value": value, "at": at,
                **({"color": p["color"]} if p.get("color") else {})}

    def extras(p, at):   # a prop that stands next to the person, such as a wet umbrella
        h = p.get("holds")
        return [{"put": p["id"] + "_item", "type": h["type"], "value": h.get("value"), "x": p["x"] + 92, "slot": h.get("slot", 1160), "size": h.get("size", 0.6), "at": at}] if h else []

    for i, b in enumerate(job["beats"]):
        do, nb = [], {"say": b["say"], "pause": float(b.get("pause", 0.3))}
        first = -0.8 if i == 0 else 0.0
        if talking and not finale: do.append({"set": talking, "value": None, "at": 0}); talking = None
        if lamp: do.append({"hide": "dark", "at": 0}); lamp = False
        if b.get("world"): do.append({"world": b["world"], "at": 0.2})   # the train goes into a tunnel, night falls
        st = b.get("stage")
        if st:   # Ivy next to the thing that will go missing
            do.append(person(who["ivy"], 250, first)); here.add("ivy"); staged = True
            it = st.get("item") or {}
            do.append({"put": "stand", "type": "stool", "x": 690, "slot": 1145, "at": first})
            do.append({"put": "thing", "type": it.get("type", "trophy"), "value": it.get("value"), "x": 690, "slot": on_top(it, 1080), "size": float(it.get("size", 1)), "at": first,
                       **({"color": it["color"]} if it.get("color") else {})})
        if b.get("blackout"): do += [{"put": "dark", "type": "shade", "x": 250, "slot": 985, "at": 0.55}, {"hide": "thing", "at": 1.6}]; lamp = True
        if b.get("vanish"): do.append({"hide": "thing", "at": 0.5})
        if b.get("gone"):
            do += [{"hide": "thing", "at": 0.4}, {"set": "ivy", "value": "worried", "at": 0.3}, {"sticker": "gone", "value": str(b["gone"]) if isinstance(b["gone"], str) else "GONE!", "x": 690, "slot": 960, "color": "red", "size": "l", "at": 1.0}]
        if b.get("enter"):
            do += [{"hide": "gone", "at": 0}] if staged else []
            if staged: do += [{"hide": "stand", "at": 0.1}, {"hide": "thing", "at": 0.1}, {"set": "ivy", "value": None, "at": 0.2}, {"go": "ivy", "x": who["ivy"]["x"], "slot": FLOOR, "dur": 1.0, "at": 0.3}]; staged = False
            elif "ivy" not in here: do.append(person(who["ivy"], who["ivy"]["x"], first)); here.add("ivy")
            ids = [q["id"] for q in cast if q["id"] not in here] if b["enter"] in (True, "all") else [q for q in b["enter"] if q in who and q not in here]
            for k, q in enumerate(ids): do.append(person(who[q], who[q]["x"], 1.4 + 0.4 * k)); do += extras(who[q], 1.6 + 0.4 * k); here.add(q)
        if b.get("calm") and marked:
            do += [{"unhighlight": marked, "at": 0}] + [{"undim": q, "at": 0} for q in here if q != marked]; marked = False
        target = b.get("by") or (b.get("replay") or {}).get("who") or b.get("accuse") or b.get("focus")
        if b.get("by"):
            p = who[b["by"]]; nb.update(voice=p["voice"], caption=False)
            words = wrap(b.get("bubble") or b["say"]); tone = None
            do.append({"set": p["id"], "value": "talk", "at": 0}); talking = p["id"]
        elif b.get("replay"):
            p = who[b["replay"]["who"]]; words = wrap(b["replay"]["text"]); tone = b["replay"].get("color")
        else: words = None
        if words:
            n = words.count("\n") + 1
            if n > 4: raise RuntimeError(f"Line {i + 1} is too long for a speech bubble")
            at = float((b.get("replay") or {}).get("at", 0.5)) if not b.get("by") else 0.0
            do += [{"put": "bubble", "type": "bubble", "value": words, "x": min(max(p["x"], 360), 720), "slot": BUBBLE_BOTTOM - (58 * n + 52) / 2, "tail": p["x"], "at": at, **({"color": tone} if tone else {})},
                   {"hide": "bubble", "at": 99}]
        if b.get("accuse"):
            a = b["accuse"]; marked = a
            do += [{"highlight": a, "color": "yellow", "at": 0.1}, {"set": a, "value": "worried", "at": 0.2}] + [{"dim": q, "at": 0.1} for q in here if q not in (a, "ivy")]
        if target in who and not b.get("finale"):
            do.append({"zoom": [who[target]["x"], 930], "scale": CLOSE, "at": 0}); close = True
        elif close: do.append({"zoom": "out", "at": 0}); close = False
        if b.get("countdown"): do.append({"countdown": 3, "x": 540, "y": 650, "at": float(b.get("countdown_at", 1.3))}); nb["pause"] = max(nb["pause"], 2.6)
        fin = b.get("finale")
        if fin:   # everyone together for the happy ending
            fin = fin if isinstance(fin, dict) else {}; finale = True; close = False
            do = [{"clear": True, "at": 0}, {"zoom": "out", "at": 0}]
            if fin.get("world"): do.append({"world": fin["world"], "at": 0})
            if fin.get("party"): do.append({"put": "party", "type": "party", "x": 540, "slot": 600, "at": 0.3})
            it = fin.get("item"); crowd = cast + [dict(e, name="") for e in fin.get("extra", [])][:2]
            slots = len(crowd) + (1.45 if it else 0); step = 960 / slots; x = 60 + step / 2; half = (len(crowd) + 1) // 2; people = []
            for k, q in enumerate(crowd):
                if it and k == half:
                    cx = x + step * 0.225; x += step * 1.45
                    do += [{"put": "fstand", "type": "stool", "x": cx, "slot": 1160, "size": 0.85, "at": 0.3},
                           {"put": "fthing", "type": it.get("type", "trophy"), "value": it.get("value"), "x": cx, "slot": on_top(it, 1108), "size": float(it.get("size", 1)), "at": 0.3, **({"color": it["color"]} if it.get("color") else {})}]
                people.append(person(q, x, 0.35, "talk" if k % 2 == 0 else None, name=False, eid=f"f{k}")); x += step
            do += people
            sp = b.get("by") or "ivy"; nb.update(voice=who[sp]["voice"] if sp in who else None); nb.pop("caption", None); nb["pause"] = max(nb["pause"], 1.3)
        if i == last: do.append({"follow": True})
        nb["do"] = do + list(b.get("do", [])); out.append(nb)
    return {**job, "beats": out}
