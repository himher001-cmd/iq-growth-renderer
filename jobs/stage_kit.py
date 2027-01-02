"""Staging for acted stories: people stand, walk, turn and do things. Keeps track of where everyone is, so bubbles and the camera follow them."""
import json, sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "render"))
from story import wrap
SEAT = {"ivy": 150, "rosa": 415, "tom": 655, "gus": 895}
VOICE = {"ivy": "af_bella", "rosa": "bf_emma", "tom": "am_onyx", "gus": "am_michael", "fake": "af_kore", "drv": "af_heart"}
LOOK = {"ivy": ["ivy", None], "rosa": ["woman", "pink"], "tom": ["guard-bare", "blue"], "gus": ["farmer", "green"], "fake": ["mom", None], "drv": ["driver", None]}
NAME = {"fake": "MOM?", "drv": "DRIVER"}
ROW, AISLE, MID = 1070, 1190, 860
beats, where, facing, mood = [], {}, {}, {}


def enter(p, x, y=AISLE, pose="idle", face=1, at=0.0, value=None, cut=True, holding=None):
    """Bring someone on stage."""
    where[p] = (x, y); facing[p] = face; mood[p] = value
    d = {"put": p, "type": "person", "look": LOOK[p][0], "x": x, "slot": y, "badge": NAME.get(p, p.upper()), "value": value, "pose": pose, "face": face, "holding": holding, "at": at, "cut": cut}
    if LOOK[p][1]: d["color"] = LOOK[p][1]
    return [d]


def act(p, pose, face=None, at=0.0):
    if face is not None: facing[p] = face
    return [{"pose": p, "to": pose, "face": facing[p], "at": at}]


def feel(p, v, at=0.0): mood[p] = v; return [{"set": p, "value": v, "at": at}]
def hold(p, item, at=0.0): return [{"hold": p, "item": item, "at": at}]


def walk(p, x, y=None, at=0.0, then="idle", face=None, speed=400, by="idle"):
    """Walk somewhere, turning the right way first and settling into a pose on arrival."""
    x0, y0 = where[p]; y = y0 if y is None else y; dur = max(0.35, math.hypot(x - x0, (y - y0) * 1.4) / speed * 1.15); way = facing[p] if abs(x - x0) < 15 else (1 if x > x0 else -1)
    where[p] = (x, y); facing[p] = way if face is None else face
    return [{"pose": p, "to": by, "face": way, "at": at}, {"go": p, "x": x, "slot": y, "dur": round(dur, 2), "at": at + 0.1}, {"pose": p, "to": then, "face": facing[p], "at": round(at + 0.1 + dur * 0.86, 2)}]


def head(p):
    x, y = where[p]; k = 1.133 * (1 + (y - 1070) * 0.0012); return x, y - (168 if LOOK[p][0] in ("ivy", "farmer", "guard", "mom", "mom-bare", "driver") else 140) * k


def shot(x, y=1000, scale=1.35, at=0.0, cut=False): return [{"zoom": [x, y], "scale": scale, "at": at, "cut": cut}]
def wide(at=0.0, cut=False): return [{"zoom": [540, 960], "scale": 1.12, "at": at, "cut": cut}]


def N(say, *do, pause=0.35, **k):
    """The narrator."""
    beats.append({"say": say, "pause": pause, **k, "do": [a for q in do for a in (q if isinstance(q, list) else [q])]})


def S(p, say, *do, cam=None, scale=1.35, pose=None, pause=0.3, face=None, bubble=None, cut=False, look=None, red=False, late=0.0, **k):
    """Someone speaks. do = what people do meanwhile. look = the way they face. face = expression."""
    do = [a for q in do for a in (q if isinstance(q, list) else [q])]; x, hy = head(p); cx = where[p][0] if cam is None else cam; vis = min(max(cx, 540 / scale), 1080 - 540 / scale); half = 540 / scale
    w = wrap(bubble or say); n = w.count("\n") + 1
    if n > 4: raise SystemExit("too long: " + say)
    if face is not None: mood[p] = face
    talk = "talk" + (":" + mood[p] if mood[p] else ""); bx = min(max(x, vis - half + 300), vis + half - 300)
    first = shot(cx, 1000 if where[p][1] > 1110 else 960, scale, 0.0, cut) + (act(p, pose, look, 0.0) if pose or look is not None else [])
    beats.append({"say": say, "pause": pause, "voice": VOICE[p], "caption": False, **k, "do": first + do + [{"set": p, "value": talk, "at": 0}, {"put": "bubble", "type": "bubble", "value": w, "x": bx, "slot": hy - 62 - (58 * n + 52) / 2, "tail": x, "at": late, **({"color": "red"} if red else {})},
        {"hide": "bubble", "at": 99}, {"set": p, "value": mood[p], "at": 99}]})


def show(eid, kind, value=None, size=1.0, at=0.0, slot=MID, x=540, panel=True, **k):
    """Fill the screen with one thing."""
    return ([{"zoom": "out", "at": at, "cut": True}, {"put": "panel", "type": "panel", "x": 540, "slot": 900, "at": at, "cut": panel}] if panel else []) + [{"put": eid, "type": kind, "value": value, "size": size, "x": x, "slot": slot, "at": at, "cut": panel, **k}]


def away(*ids, at=0.0): return [{"hide": i, "at": at, "cut": True} for i in ("panel", *ids)]
def gone(*ids, at=0.0): return [{"hide": i, "at": at, "cut": True} for i in ids]
def place(world, at=0.0, cut=True): return [{"world": world, "at": at, "cut": cut}]
