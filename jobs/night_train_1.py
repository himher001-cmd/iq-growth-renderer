"""The Night Train, part 1. A long Detective Ivy story (over 3 minutes). Run: python jobs/night_train_1.py > jobs/night_train_1.json"""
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


# ---- cold open ----
N("A priceless necklace just vanished from a locked box.", *show("bb", "jewelbox", "shut", 3.0, -0.8), {"set": "bb", "value": "empty", "at": 1.9}, {"sound": "sting", "at": 1.9}, {"world": "train-outside", "at": 2.4}, pause=0.5)
N("Nobody got on this train. And nobody got off.", *away("bb"), pause=0.45)
N("So the thief is still on board.", {"sound": "boom", "at": 1.0}, pause=0.8, mood="tense")
N("One hour earlier.", {"sticker": "t1", "value": "THE NIGHT TRAIN", "x": 540, "slot": 330, "size": "l", "color": "yellow", "at": 0}, {"sticker": "t2", "value": "PART 1", "x": 540, "slot": 440, "size": "m", "at": 0.3}, pause=1.1)
# ---- the box ----
N("Detective Ivy was on her way home.", {"hide": "t1", "at": 0}, {"hide": "t2", "at": 0}, {"world": "night-train", "at": 0}, sit("ivy", 0.1), sit("rosa", 0.1), sit("tom", 0.1), sit("gus", 0.1), {"put": "sack", "type": "sack", "value": "shut", "x": 948, "slot": 1122, "size": 0.54, "at": 0.15})
N("Next to her sat Rosa, who worked for a museum.", on="rosa")
S("rosa", "Would you like to see something special?")
N("It was called the Blue Star.", *show("bb", "jewelbox", "full", 3.2, 0.0), {"sound": "ding", "at": 0.4}, pause=0.6)
S("rosa", "They say it's the finest blue diamond in the world.", *away("bb"))
S("ivy", "It's beautiful. Is it safe in there?")
S("rosa", "Very. I wrapped it so tight in wool, it can't move at all.")
N("She locked the box. There is only one key, and it went into her pocket.", *show("bb", "jewelbox", "full", 3.2, 0.0), {"set": "bb", "value": "shut", "at": 0.45}, {"sound": "thud", "at": 0.7}, pause=0.4)
N("Then she gave the box to Tom, the guard.", *away("bb"), {"put": "box", "type": "jewelbox", "value": "shut", "x": 655, "slot": 1106, "size": 0.6, "at": 0.3}, on="tom")
S("tom", "Both doors are locked, madam. Nobody gets in or out.")
N("In the corner sat Gus, a farmer. He was hugging a very big bag.", on="gus")
S("ivy", "That looks heavy. Can I help you with it?")
S("gus", "N-no! Please don't touch my bag!", face="worried")
# ---- the tunnel ----
N("It got late. Even Rosa fell asleep.", {"set": "rosa", "value": "asleep", "at": 0.9}, {"set": "gus", "value": None, "at": 0}, pause=0.7)
N("Then the train went into a long, dark tunnel.", {"world": "night-tunnel", "at": 0.9}, {"sound": "whoosh", "at": 0.7}, mood="tense")
N("And all the lights went out.", {"put": "dark", "type": "shade", "x": 150, "slot": 1018, "at": 0.9}, {"sound": "boom", "at": 0.95}, pause=0.6, mood="tense")
N("Something small ran across the floor.", {"put": "eyes", "type": "eyes", "x": 930, "slot": 1290, "at": 0.1}, {"go": "eyes", "x": 240, "slot": 1290, "dur": 1.1, "at": 0.5}, {"go": "eyes", "x": 930, "slot": 1290, "dur": 1.0, "at": 1.9}, pause=0.9, mood="tense")
N("One minute later, the lights came back.", {"hide": "eyes", "at": 0}, {"hide": "dark", "at": 0.9}, {"world": "night-train", "at": 0.7}, {"set": "rosa", "value": None, "at": 0.8})
S("rosa", "The box! Quick, let me check the box!", face="worried")
N("It was still locked. Rosa turned the key.", *show("bb", "jewelbox", "shut", 3.2, 0.0), pause=0.5, mood="tense")
N("The box was empty.", {"set": "bb", "value": "empty", "at": 0.15}, {"sound": "sting", "at": 0.3}, pause=1.0)
S("rosa", "It's gone! The Blue Star is gone!", *away("bb"), {"set": "box", "value": "empty", "at": 0}, {"set": "tom", "value": "worried", "at": 0}, face="worried")
S("ivy", "Then one of you knows where it is.", pause=0.5)
# ---- the questions ----
N("Ivy started with Gus.", on="gus", pause=0.25)
S("ivy", "What's in the bag, Gus?")
S("gus", "Please, no. You'll throw us off the train!", face="worried")
S("ivy", "Us?", pause=0.45)
N("The bag moved.", {"set": "sack", "value": "wiggle", "at": 0.2}, on="gus", pause=0.8)
N("And then it meowed.", {"set": "sack", "value": "cat", "at": 0.7}, {"sound": "meow", "at": 0.95}, on="gus", pause=0.9)
S("gus", "This is Biscuit. She has no ticket. She got out in the dark.")
N("So that was the thing on the floor. It was only a cat.", pause=0.4)
S("ivy", "Rosa. You have the only key.")
S("rosa", "Yes, but I was asleep! I never left my seat!")
S("ivy", "And you, Tom?")
S("tom", "I held that box the whole time. I even heard the necklace rattling.", pause=0.5)
N("Ivy went quiet. She thought about every word she had heard tonight.", on="ivy", mood="tense")
N("One of them just told a lie.", mood="tense", pause=0.3)
N("Who was it? You have five seconds.", {"countdown": 5, "x": 540, "y": 620, "at": 1.9}, pause=5.1, mood="tense")
# ---- the lie ----
S("ivy", "It was you, Tom.", {"sound": "sting", "at": 0.9}, pause=0.7)
N("Remember what Rosa said about the necklace.", {"highlight": "tom", "at": 0}, {"set": "tom", "value": "worried", "at": 0}, {"dim": "gus", "at": 0}, {"dim": "sack", "at": 0}, on="tom")
N("It was wrapped so tight in wool that it couldn't move at all.", {"put": "bubble", "type": "bubble", "value": "It CAN'T MOVE\nat all.", "x": 415, "slot": 774, "tail": 415, "color": "red", "at": 0.3}, {"hide": "bubble", "at": 99}, {"unhighlight": "tom", "at": 0}, on="rosa")
N("If it can't move, it can't rattle.", {"put": "bubble", "type": "bubble", "value": "I even heard the\nnecklace RATTLING.", "x": 655, "slot": 774, "tail": 655, "color": "red", "at": 0.3}, {"hide": "bubble", "at": 99}, on="tom", pause=0.5)
N("Tom made that up, because he knew the box was already empty.", on="tom")
S("ivy", "You borrowed the key while Rosa was asleep.", {"undim": "gus", "at": 0}, {"undim": "sack", "at": 0})
S("tom", "I did. But I'm not a thief! I was trying to save it!", face="worried")
N("He took off his helmet. And there it was.", sit("tom", 0.9, look="guard-bare"), {"put": "helm", "type": "helmet", "x": 722, "slot": 1128, "at": 0.9}, {"put": "nk", "type": "bluestar", "x": 645, "slot": 1120, "size": 0.4, "at": 1.5}, {"hide": "box", "at": 0.9}, {"sound": "ding", "at": 1.6}, on="tom", pause=0.7)
S("ivy", "Save it? From who?", bubble="Save it? From who?")
S("tom", "I don't know! This letter came this morning.", {"hide": "nk", "at": 0}, {"hide": "helm", "at": 0})
N("Someone will take the Blue Star tonight. Hide it.", *show("lt", "letter", "Someone will take\nthe Blue Star tonight.\nHide it.", 1.0, 0.0), caption=False, pause=0.9, mood="tense")
# ---- the glass ----
N("Ivy held the necklace up to the light. Something felt wrong.", *away("lt"), *show("gm", "gem", 0, 1.0, 0.0), pause=0.4)
N("She breathed on the stone. It went foggy.", {"set": "gm", "value": 1, "at": 1.3}, {"sound": "whoosh", "at": 1.0}, pause=0.5)
N("And it stayed foggy. A real diamond clears almost right away.", pause=0.5)
S("ivy", "This isn't a diamond. It's glass.", *away("gm"), pause=0.5)
S("rosa", "Glass? That's impossible!", pause=0.35, face="worried")
N("Somebody had swapped it, before the box was ever locked.", pause=0.7, mood="tense")
# ---- the letter ----
N("Then Ivy looked at the letter again. Her hands began to shake.", *show("lt", "letter", "Someone will take\nthe Blue Star tonight.\nHide it.", 1.0, 0.0), pause=0.5)
N("She knew that handwriting.", pause=0.5)
N("She pulled an old birthday card out of her bag.", {"go": "lt", "x": 540, "slot": 640, "dur": 0.7, "at": 0}, {"put": "card", "type": "letter", "value": "Happy birthday, Ivy.\nLove, Mom", "size": 0.86, "x": 540, "slot": 1130, "color": "pink", "at": 0.9}, pause=0.5)
N("It was the same. The letter was from her mother.", pause=0.6, mood="tense")
N("And her mother has been missing for ten years.", {"sound": "boom", "at": 1.7}, pause=1.2, mood="tense")
S("tom", "I never even turned it over. There's something on the back!", *away("lt", "card"), {"set": "rosa", "value": None, "at": 0})
N("Ivy, don't trust Rosa.", *show("lb", "letter", "Ivy,\ndon't trust Rosa.", 1.0, 0.0), {"sound": "sting", "at": 0.2}, caption=False, pause=1.2, mood="tense")
# ---- the end ----
N("Ivy looked up.", *away("lb"), {"hide": "rosa", "at": 0}, {"set": "ivy", "value": "worried", "at": 0}, {"set": "tom", "value": "worried", "at": 0}, on="ivy", pause=0.5, mood="tense")
N("Rosa's seat was empty.", {"sound": "boom", "at": 0.8}, on="rosa", pause=0.9, mood="tense")
N("The doors were still locked. And the train had never stopped.", {"world": "train-outside", "at": 1.9}, *[{"hide": i, "at": 1.9} for i in ("ivy", "tom", "gus", "sack")], pause=0.8, mood="tense")
N("So where did Rosa go? Tell me what you think, and follow for part two.", {"follow": True}, pause=1.2)

json.dump({"id": "DRAMA-001", "kind": "puzzle", "style": "bold", "score": "drama", "title": "The Night Train, part 1", "world": "train-outside", "caption_y": 1480, "hook_beats": 3,
           "hook": {"title": ["WHO TOOK", "THE BLUE STAR?"], "sub": "a Detective Ivy mystery"}, "follow_text": "Follow for part 2", "beats": beats}, sys.stdout, indent=1, ensure_ascii=False)
