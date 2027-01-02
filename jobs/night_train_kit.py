"""Shared staging for The Night Train episodes: who sits where, voices, camera, close-ups."""
import json, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "render"))
from story import wrap
X = {"ivy": 150, "rosa": 415, "tom": 655, "gus": 895}
VOICE = {"ivy": "af_bella", "rosa": "bf_emma", "tom": "am_onyx", "gus": "am_michael"}
LOOK = {"ivy": ("ivy", None), "rosa": ("woman", "pink"), "tom": ("guard", "blue"), "gus": ("farmer", "green")}
FLOOR, CLOSE, MID = 1070, 1.5, 860
beats = []; near = [False]


def sit(p, at=-0.8, value=None, look=None):
    lk, c = LOOK[p]; d = {"put": p, "type": "actor", "look": look or lk, "x": X[p], "slot": FLOOR, "sub": p.upper(), "value": value, "badge": "sit", "at": at}
    if c: d["color"] = c
    return d


def cam(p, at=0, scale=CLOSE):
    near[0] = p is not None
    return {"zoom": [X[p], 930], "scale": scale, "at": at} if p else {"zoom": "out", "at": at}


def N(say, *do, pause=0.35, on=None, **k):
    """The narrator. on = who the camera looks at."""
    d = [cam(on)] if on else ([cam(None)] if near[0] else [])
    beats.append({"say": say, "pause": pause, **k, "do": d + list(do)})


def S(who, say, *do, pause=0.3, bubble=None, face=None, **k):
    """Someone speaks, in a bubble."""
    w = wrap(bubble or say); n = w.count("\n") + 1
    if n > 4: raise SystemExit("too long: " + say)
    beats.append({"say": say, "pause": pause, "voice": VOICE[who], "caption": False, **k, "do": [cam(who), {"set": who, "value": "talk", "at": 0},
        {"put": "bubble", "type": "bubble", "value": w, "x": min(max(X[who], 360), 720), "slot": 858 - (58 * n + 52) / 2, "tail": X[who], "at": 0}, {"hide": "bubble", "at": 99}, {"set": who, "value": face, "at": 99}] + list(do)})


def show(eid, kind, value=None, size=1.0, at=0.0, slot=MID, x=540, panel=True, **k):
    """Fill the screen with one thing."""
    return ([{"put": "panel", "type": "panel", "x": 540, "slot": 900, "at": at}] if panel else []) + [{"put": eid, "type": kind, "value": value, "size": size, "x": x, "slot": slot, "at": at, **k}]


def away(*ids, at=0.0): return [{"hide": i, "at": at} for i in ("panel", *ids)]
