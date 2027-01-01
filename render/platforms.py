"""Two versions of every video: YouTube says "subscribe", everywhere else says "follow". Only the closing words differ."""
import copy, re

CHANNEL = r"(?:us|me|along|iq growth|the channel|this channel|the page|this page|our page|our channel)"


def _like(model, word):
    return word.upper() if model.isupper() and len(model) > 1 else word[0].upper() + word[1:] if model[:1].isupper() else word


def closing(line, youtube):
    """Change the call to action in one closing line."""
    s = re.sub(r"(?i)\b(?:follow\s+(?:and|or|&)\s+subscribe|subscribe\s+(?:and|or|&)\s+follow)\b", lambda m: _like(m.group(0), "follow"), line)
    if youtube:
        s = re.sub(r"(?i)\b(?:give us a follow|hit (?:that |the )?follow(?: button)?|drop (?:us )?a follow)\b", lambda m: _like(m.group(0), "hit subscribe"), s)
        s = re.sub(r"(?i)\bfollow (iq growth)\b", lambda m: _like(m.group(0)[:6], "subscribe") + " to " + m.group(1), s)
        s = re.sub(r"(?i)(?<!you )\bfollow (?:detective )?ivy\b(?!')", lambda m: _like(m.group(0)[:6], "subscribe"), s)
        s = re.sub(r"(?i)(?<!you )\bfollow " + CHANNEL + r"\b", lambda m: _like(m.group(0)[:6], "subscribe"), s)
        return re.sub(r"(?i)(?<!you )\bfollow\b", lambda m: _like(m.group(0), "subscribe"), s)
    s = re.sub(r"(?i)\bsubscribe to (iq growth|us|the channel|this channel|our channel)\b", lambda m: _like(m.group(0)[:9], "follow") + " " + m.group(1), s)
    return re.sub(r"(?i)\bsubscribe\b", lambda m: _like(m.group(0), "follow"), s)


def version(job, youtube):
    job = copy.deepcopy(job); word = "Subscribe" if youtube else "Follow"; asks = re.compile(r"(?i)\b(follow|subscribe)\b")
    if job.get("kind") == "puzzle":
        beats = job.get("beats") or []
        ends = {len(beats) - 1} | {i for i, b in enumerate(beats) if any(isinstance(d, dict) and d.get("follow") for d in b.get("do") or [])}
        for i in ends: beats[i]["say"] = closing(beats[i]["say"], youtube)
        if not any(asks.search(beats[i]["say"]) for i in ends): beats[-1]["say"] = beats[-1]["say"].rstrip() + f" {word} for more."
        if job.get("follow_text"): job["follow_text"] = closing(job["follow_text"], youtube)
        elif youtube: job["follow_text"] = "subscribe for more puzzles"
    else:
        v = job.setdefault("voice", {}); v["outro"] = closing(v.get("outro") or "", youtube)
        if not asks.search(v["outro"]): v["outro"] = (v["outro"].rstrip() + f" {word} for more.").strip()
        job["pill"] = f"{word} for daily quizzes"
    return job
