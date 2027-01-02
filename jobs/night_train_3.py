"""The Night Train, the final part, acted out. Run: python jobs/night_train_3.py > jobs/night_train_3.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_kit import *
FRONT, BACK = "Someone will take\nthe Blue Star tonight.\nHide it.", "Ivy,\ndon't trust Rosa."
LOOK["gus"][0] = "farmer-bare"; VOICE["gus"] = "bm_george"
SIGN = {"put": "sign", "type": "plaque", "value": "WINDOWS\nDO NOT OPEN", "z": 1, "cut": True}
ALL = ("ivy", "rosa", "tom", "gus", "fake", "drv", "cat", "star", "sign", "coat")
def room(at=0.0, still=True): return gone(*[q for q in ALL if q in used], at=at) + place("night-stopped" if still else "night-train", at) + [{**SIGN, "x": 880, "slot": 500, "at": at}, {"put": "coat", "type": "coat", "x": 1010, "slot": 900, "z": 1, "at": at, "cut": True}]
def outside(at=0.0, kind="platform"): return gone(*[q for q in ALL if q in used], at=at) + place(kind, at)
used = {"sign", "coat"}
def on(p, *a, **k): used.add(p); return enter(p, *a, **k)
def cat(x, at=0.0, slot=1262, v=None): used.add("cat"); return [{"put": "cat", "type": "cat", "x": x, "slot": slot, "size": 0.5, "value": v, "at": at, "cut": True}]
def star(x, y, at=0.0, size=0.11): used.add("star"); return [{"put": "star", "type": "gem", "x": x, "slot": y, "size": size, "at": at, "cut": True, "z": y + 40}]
def crowd(at=0.0, ivy=None, fake=None):
    """Everyone on the platform: Rosa, Tom and Gus by the train, Ivy in the middle, the woman under the roof."""
    return outside(at) + on("rosa", 90, 1120, "idle", 1, at, "worried") + on("tom", 215, 1140, "hips", 1, at) + on("gus", 340, 1180, "held", 1, at, "smirk") + on("ivy", *(ivy or (530, AISLE, "idle", 1, at, "worried"))) + on("fake", *(fake or (850, 1170, "idle", -1, at)))

# ---- who is she? ----
N("Ivy's mother has been missing for ten years.", place("platform", -0.8), on("fake", 980, 1150, "idle", 1, -0.8), walk("fake", 850, 1170, 0.5, "idle", -1, speed=170), shot(800, 1000, 1.25, -0.8, True), pause=0.35, mood="tense")
N("And tonight, here she is.", act("fake", "wave", -1), shot(850, 1000, 1.5), pause=0.5)
N("Or is she?", act("fake", "cross", -1, 0.1), feel("fake", "smirk", 0.3), {"sound": "sting", "at": 0.3}, shot(850, 960, 1.8), pause=1.0, mood="tense")
N("The Night Train. The final part.", outside(0.0, "train-stopping"), {"zoom": "out", "at": 0, "cut": True}, {"sticker": "t1", "value": "THE NIGHT TRAIN", "x": 540, "slot": 330, "size": "l", "color": "yellow", "at": 0}, {"sticker": "t2", "value": "THE FINAL PART", "x": 540, "slot": 440, "size": "m", "at": 0.9}, caption=False, pause=0.8)
# ---- on the train ----
N("So far, Ivy has found the real Blue Star.", {"hide": "t1", "at": 0}, {"hide": "t2", "at": 0}, room(), on("rosa", 190, 1160, "idle", 1), on("ivy", 430, AISLE, "high", 1, holding="star"), on("tom", 690, AISLE, "hips", 1), on("gus", 920, 1150, "cross", -1, 0.0, "smirk"), act("rosa", "clap", 1, 0.2), shot(420, 1000, 1.35, 0.0, True), pause=0.3)
N("And she caught Gus, a thief dressed as a farmer.", hold("ivy", None), act("ivy", "point", 1), walk("tom", 800, AISLE, 0.1, "cross", 1), feel("tom", "angry"), act("gus", "bow", -1, 1.1), act("gus", "cross", -1, 2.3), shot(780, 1000, 1.35), pause=0.3)
N("Then the train stopped, where no train should stop.", walk("ivy", 540, 1085, 0.0, "push", 1), walk("rosa", 400, 1110, 0.2, "idle", 1), act("tom", "shrug", 1, 1.0), wide(), pause=0.4, mood="tense")
S("ivy", "Rosa, is that her?", act("rosa", "idle", 1), feel("rosa", "worried"), pose="point_up", look=1, cam=480, face="worried")
S("rosa", "I can't tell. She only ever wrote to me. I never saw her face.", act("rosa", "shrug", 1, 0.0), act("rosa", "letter", 1, 1.1), act("rosa", "no", 1, 2.6), act("ivy", "idle", -1), cam=430)
S("ivy", "I was so little when she left. All I remember is the yellow hat.", walk("ivy", 560, AISLE, 0.0, "heart", -1), act("ivy", "sneak", -1, 2.3), cam=500, pause=0.5)
S("tom", "I'll open the door. Gus, you walk in front of me.", outside(0.0, "car-door-stopped"), {**SIGN, "x": 800, "slot": 590, "at": 0}, on("tom", 560, 1120, "point", -1, 0.0, None, True, "key"), on("gus", 830, 1150, "held", -1, 0.0, "smirk"), act("tom", "tug", -1, 0.7), {"sound": "thud", "at": 1.0}, act("tom", "point", 1, 1.6), walk("gus", 690, 1170, 1.9, "held", -1, speed=300), shot(600, 960, 1.3, 0.0, True), cam=600, scale=1.3)
N("Ivy stepped out into the snow.", outside(), on("fake", 850, 1170, "idle", -1), on("ivy", 195, 1060, "idle", 1, 0.0, "worried"), walk("ivy", 440, AISLE, 0.1, "idle", 1, speed=260), on("rosa", 195, 1040, "idle", 1, 1.3, "worried"), walk("rosa", 90, 1120, 1.4, "idle", 1, speed=300), wide(0.0, True), pause=0.9, mood="tense")
# ---- the woman under the roof ----
S("fake", "Ivy! Look at you. You're all grown up.", crowd(0.0, (440, AISLE, "idle", 1, 0.0, "worried")), walk("fake", 800, AISLE, 0.0, "wave", -1), act("fake", "heart", -1, 1.4), cam=720, pause=0.4)
S("ivy", "Is it really you?", walk("ivy", 530, AISLE, 0.1, "idle", 1, speed=240), act("fake", "idle", -1), cam=600, pause=0.4)
S("fake", "It's me. Stay back, Rosa! Ivy, come here, where it's safe.", on("rosa", 90, 1235, "idle", 1, 0.0, "worried"), walk("rosa", 255, 1245, 0.0, "idle", 1, speed=330), act("fake", "heart", -1, 0.0), act("fake", "point", -1, 0.9), walk("rosa", 90, 1225, 1.5, "hands_up", 1, speed=330), act("fake", "give", -1, 2.3), cam=560, scale=1.12, pause=0.4)
S("ivy", "Where have you been, all this time?", walk("ivy", 580, AISLE, 0.0, "shrug", 1, speed=240), act("fake", "idle", -1), act("rosa", "idle", 1), cam=620)
S("fake", "Chasing one thief, for ten years. I stayed away to protect you.", act("fake", "point", -1, 0.2), act("gus", "shrug", 1, 0.8), act("gus", "held", 1, 1.9), act("fake", "heart", -1, 2.2), act("ivy", "idle", 1), cam=720)
S("ivy", "And how did you stop the train?", pose="think", look=1, cam=620)
S("fake", "I turned the signal red. I've been waiting here for an hour.", act("fake", "point_up", -1, 0.0), act("fake", "sit_shrug" if False else "shrug", -1, 2.0), act("ivy", "idle", 1), cam=740)
S("tom", "An hour? Then why is there no snow on her hat?", act("tom", "point", 1, 0.3), act("fake", "sneak", -1, 1.6), feel("fake", "shock", 1.6), cam=300, pause=0.4)
S("ivy", "Look up, Tom. She's standing under a roof.", act("ivy", "point_up", 1, 0.0), act("tom", "shrug", 1, 1.3), act("fake", "idle", -1, 0.3), feel("fake", None, 0.3), cam=640, scale=1.2)
S("fake", "Clever girl. Now, give me the Blue Star. I'll keep it safe.", act("fake", "clap", -1, 0.0), walk("fake", 790, 1170, 1.0, "give", -1, speed=240), act("ivy", "idle", 1), cam=720, pause=0.5)
N("Ivy took out the diamond. She wanted so badly to believe her.", act("ivy", "rummage", 1), act("fake", "idle", -1), feel("ivy", None), act("ivy", "give", 1, 1.0), hold("ivy", "star", 1.0), {"sound": "ding", "at": 1.0}, feel("ivy", "worried", 2.0), shot(650, 1020, 1.6), pause=0.4, mood="tense")
N("Then she stopped.", walk("ivy", 500, AISLE, 0.1, "think", 1), hold("ivy", None, 0.1), shot(540, 1000, 1.7), pause=0.5, mood="tense")
N("This woman had just given herself away, with one thing she said.", act("fake", "shrug", -1, 0.5), feel("fake", "worried", 0.5), wide(), pause=0.3, mood="tense")
N("What was it? You have five seconds.", {"countdown": 5, "x": 540, "y": 430, "at": 1.9}, act("ivy", "cross", 1, 1.0), act("fake", "heart", -1, 2.2), act("fake", "give", -1, 4.0), act("fake", "hips", -1, 5.6), act("gus", "shrug", 1, 3.0), act("gus", "held", 1, 4.4), act("rosa", "think", 1, 2.0), act("tom", "think", 1, 2.6), pause=5.1, mood="tense")
# ---- the answer ----
S("ivy", "You're not my mother.", walk("ivy", 580, AISLE, 0.0, "point", 1), act("fake", "gasp", -1, 0.9), feel("fake", "shock", 0.9), {"sound": "sting", "at": 0.9}, cam=650, pause=0.7, face="angry")
S("fake", "Ivy! How can you say that?", act("fake", "heart", -1), act("ivy", "cross", 1, 0.2), cam=740, face="worried")
S("ivy", "You told Rosa to stay back. But my mother trusts Rosa.", act("ivy", "point", 1, 0.0), act("ivy", "point", -1, 1.7), walk("rosa", 150, 1110, 1.6, "heart", 1), cam=520, scale=1.2, pause=0.4)
N("Her mother wrote to Rosa for help. She trusted her with the Blue Star.", on("rosa", 130, 1235, "letter", 1, holding="letter"), on("tom", 250, 1130, "idle", -1), on("gus", 385, 1170, "held", 1, 0.0, "smirk"), act("rosa", "heart", 1, 1.9), act("ivy", "idle", -1), shot(230, 1030, 1.5, 0.0, True), pause=0.4)
N("Only one line ever said, don't trust Rosa. And Gus wrote it.", hold("rosa", None), show("lb", "letter", BACK), away("lb", at=2.75), shot(330, 980, 1.6, 2.75, True), act("gus", "shrug", 1, 2.9), act("tom", "point", 1, 2.9), feel("tom", "angry", 2.9), pause=0.6, mood="tense")
S("ivy", "So you're not chasing Gus. You're working with him!", act("ivy", "point", -1, 0.0), act("ivy", "point", 1, 1.6), act("tom", "hips", 1), cam=600, scale=1.25, face="angry", pause=0.5)
N("The woman stopped smiling. And off came the hat.", feel("ivy", None), feel("fake", "angry", 0.2), act("fake", "hat_off", -1, 1.0),
  [{"put": "fake", "type": "person", "look": "mom-bare", "x": 770, "slot": AISLE, "badge": "???", "value": "angry", "pose": "hat_off", "face": -1, "holding": "yellowhat", "at": 1.7, "cut": True}, {"pose": "fake", "to": "hat_low", "face": -1, "at": 1.9}], act("ivy", "gasp", 1, 1.9), feel("ivy", "shock", 1.9), {"sound": "boom", "at": 1.7}, shot(720, 980, 1.5), pause=0.7, mood="tense")
LOOK["fake"][0] = "mom-bare"; NAME["fake"] = "???"; mood["fake"] = "angry"
S("gus", "Well done, Ivy. But a good thief always has a second plan.", act("gus", "clap", 1, 0.0), act("gus", "point_up", 1, 1.7), act("ivy", "idle", -1, 0.3), feel("ivy", "worried", 0.3), act("ivy", "give", -1, 1.0), hold("ivy", "star", 1.0), cam=430, face="smirk", pause=0.3)
# ---- the chase ----
N("He snatched the diamond, and ran!", walk("gus", 450, AISLE, 0.0, "grab", 1, speed=700), act("tom", "gasp", 1, 0.3), feel("tom", "shock", 0.3), hold("ivy", None, 0.6), hold("gus", "star", 0.6), {"sound": "whoosh", "at": 0.6}, act("ivy", "gasp", 1, 0.7), feel("ivy", "shock", 0.7), walk("gus", 690, 1235, 1.0, "run", 1, speed=420, by="run"), act("rosa", "gasp", 1, 0.8), feel("rosa", "shock", 0.8), wide(), pause=0.1, mood="tense")
N("But somebody small was faster.", cat(195, 0.0, 1290), {"go": "cat", "x": 800, "slot": 1375, "dur": 1.0, "at": 0.1}, {"sound": "meow", "at": 0.7}, {"pose": "gus", "to": "run", "face": 1, "at": 0}, {"go": "gus", "x": 750, "slot": 1235, "dur": 0.6, "at": 0.5}, act("gus", "fall", 1, 1.0), feel("gus", "shock", 0.9), {"sound": "thud", "at": 1.35}, hold("gus", None, 1.1), star(840, 1180, 1.1), {"go": "star", "x": 1000, "slot": 1340, "dur": 0.5, "at": 1.12}, {"go": "star", "x": 1180, "slot": 1352, "dur": 0.8, "at": 1.65}, act("fake", "gasp", 1, 1.3), {"go": "cat", "x": 560, "slot": 1375, "dur": 0.8, "at": 1.5}, shot(650, 1060, 1.2), pause=0.9)
where["gus"] = (750, 1235)
NAME["drv"] = ""
N("The Blue Star rolled across the snow, and stopped at somebody's boots.", outside(0.0, "engine"), on("drv", 640, AISLE, "idle", -1), star(120, 1340), {"go": "star", "x": 560, "slot": 1345, "dur": 2.3, "at": 0.1}, {"zoom": [330, 1350], "scale": 3.6, "at": 0, "cut": True}, shot(590, 1350, 3.6, 0.9), {"sound": "ding", "at": 2.5}, pause=0.7, mood="tense")
NAME["drv"] = "DRIVER"
S("tom", "That's our new driver!", on("drv", 640, AISLE, "idle", -1), on("tom", 90, 1160, "run", 1, 0.0, "shock"), walk("tom", 190, 1160, 0.0, "point", 1), act("drv", "pick", -1, 0.3), gone("star", at=0.75), hold("drv", "star", 0.75), act("drv", "high", -1, 1.1), cam=420, scale=1.15, cut=True, pause=0.4, late=0.1)
S("drv", "Going somewhere, Gus?", gone("tom"), on("gus", 235, 1235, "fallen", 1, 0.0, "worried"), act("drv", "high", -1, 0.0), act("drv", "hips", -1, 1.0), hold("drv", None, 1.1), cam=560, scale=1.2, pause=0.4)
S("gus", "No! Not you!", walk("gus", 250, AISLE, 0.0, "hands_up", 1, speed=300), cam=430, scale=1.25, face="scared", pause=0.4)
N("This time, Tom held on tight.", on("tom", 60, 1150, "idle", 1, 0.0, "angry"), walk("tom", 150, 1150, 0.0, "grab", 1, speed=500), act("gus", "held", 1, 0.5), feel("gus", "angry", 0.5), walk("gus", -140, AISLE, 1.1, "held", -1, speed=330), walk("tom", -240, 1150, 1.1, "idle", -1, speed=330), shot(330, 1000, 1.3), pause=0.5)
# ---- the driver ----
S("ivy", "Who are you?", gone("tom", "gus"), on("ivy", 90, AISLE, "idle", 1, 0.0), walk("ivy", 380, AISLE, 0.0, "shrug", 1, speed=520), act("drv", "idle", -1), cam=460, scale=1.3, pause=0.5)
S("drv", "All night long, nobody asked who was driving the train.", act("drv", "point", 1, 0.9), act("drv", "hips", -1, 2.4), act("ivy", "think", 1, 0.3), cam=560, pause=0.6)
N("The driver pulled down her scarf, and took off her cap.", act("drv", "heart", -1, 0.1), act("drv", "hat_off", -1, 1.3), act("ivy", "idle", 1),
  [{"put": "drv", "type": "person", "look": "mom-real", "x": 640, "slot": AISLE, "badge": "DRIVER", "value": None, "pose": "hat_off", "face": -1, "holding": "cap", "at": 2.1, "cut": True}, {"pose": "drv", "to": "hat_low", "face": -1, "at": 2.3}], {"sound": "ding", "at": 2.2}, act("ivy", "gasp", 1, 2.5), feel("ivy", "shock", 2.5), shot(560, 980, 1.5), pause=1.4, mood="tense")
LOOK["drv"][0] = "mom-real"
S("drv", "Hello, Ivy.", hold("drv", None), pose="heart", cam=560, scale=1.5, pause=1.5)
N("Ivy had been fooled once tonight. So she asked just one question.", act("ivy", "think", 1), feel("ivy", "worried"), act("drv", "idle", -1), shot(470, 1000, 1.4), pause=0.3)
S("ivy", "Should I trust Rosa?", walk("ivy", 430, AISLE, 0.0, "cross", 1, speed=240), cam=520, scale=1.4, pause=0.6)
S("drv", "Always. Why do you think I sat her next to you?", act("drv", "heart", -1, 0.0), act("drv", "give", -1, 1.0), feel("ivy", None, 1.8), act("ivy", "gasp", 1, 2.0), cam=560, scale=1.4, pause=0.5)
NAME["drv"] = "MOM"
N("And that was the right answer.", on("drv", 640, AISLE, "give", -1), walk("ivy", 500, AISLE, 0.1, "hug", 1, speed=420), walk("drv", 610, 1188, 0.4, "hug", -1), shot(555, 1000, 1.6), {"sound": "ding", "at": 1.0}, pause=2.3)
S("ivy", "You were here the whole time?", walk("ivy", 440, AISLE, 0.0, "idle", 1, speed=300), act("drv", "idle", -1), cam=520, scale=1.4)
S("drv", "Every mile. Then I saw a red light, and a stranger in my hat.", act("drv", "point", 1, 0.0), act("drv", "point_up", -1, 1.1), act("drv", "sneak", -1, 2.5), cam=560, scale=1.4, pause=0.4)
S("ivy", "Why didn't you come home?", pose="shrug", cam=520, scale=1.4, face="worried", pause=0.4)
S("drv", "Gus said he would come after you next. I couldn't, until he was caught.", walk("drv", 560, AISLE, 0.0, "comfort", -1, speed=300), act("ivy", "idle", 1), cam=520, scale=1.4, pause=0.5)
S("ivy", "Well, now he's caught.", pose="hips", cam=500, scale=1.4, face=None, pause=1.0)
# ---- everyone gets what they deserve ----
mood["ivy"] = None
S("tom", "Every door is locked. And I have the only key.", room(0.0, False), on("gus", 655, ROW, "sit_hug", -1, 0.0, "angry"), on("fake", 895, ROW, "sit_hug", -1, 0.0, "angry"), on("tom", 400, AISLE, "show", 1, 0.0, None, True, "key"), cat(770, 0.0, 1290, "back"), act("tom", "point", 1, 1.0), act("tom", "high", 1, 1.9), act("fake", "sit_shrug", -1, 1.2), act("gus", "sit_shrug", 1, 1.6), act("fake", "sit_hug", -1, 2.4), cam=560, scale=1.2, cut=True, pause=0.5)
N("Rosa got her diamond back.", gone("gus", "fake", "cat", "tom"), on("rosa", 430, AISLE, "high", 1, holding="star"), on("tom", 660, AISLE, "clap", -1), shot(520, 1000, 1.4, 0.0, True), {"sound": "ding", "at": 0.5}, pause=0.4)
N("Biscuit finally got a ticket.", hold("rosa", None), act("rosa", "clap", 1), cat(545, 0.0, 1330), act("rosa", "idle", 1, 0.9), walk("tom", 700, 1200, 0.0, "pet", -1), show("tk", "ticket", "NIGHT TRAIN\nOne cat\nBISCUIT", 1.0, 1.1), {"sound": "meow", "at": 1.3}, pause=0.9)
N("And Ivy rode the rest of the way up front, with her mother.", away("tk"), outside(0.0, "train-outside-two"), {"zoom": [400, 960], "scale": 1.3, "at": 0, "cut": True}, {"zoom": [620, 950], "scale": 2.1, "at": 1.5}, pause=0.8)
N("But in the straw hat Gus left behind, she found one more ticket.", show("sh", "strawhat", "ticket", 1.25, 0.0, 980), pause=0.3, mood="tense")
N("It was for tomorrow night. And it had her name on it.", {"hide": "sh", "at": 0, "cut": True}, {"put": "tk2", "type": "ticket", "value": "NIGHT FERRY\nTomorrow, 9 pm\nIVY", "x": 540, "slot": MID, "at": 0.05, "cut": True}, {"sound": "sting", "at": 1.9}, pause=1.8, mood="tense")
N("Case closed. For now. Did you spot the clue? Tell me, and follow for more Detective Ivy.", {"follow": True}, away("tk2"), place("night-train"), {"zoom": "out", "at": 0, "cut": True}, pause=1.2)

json.dump({"id": "DRAMA-003", "kind": "puzzle", "style": "bold", "score": "drama", "depth": True, "title": "The Night Train, the final part", "world": "platform", "caption_y": 1480, "hook_beats": 2, "halt": 0,
           "hook": {"title": ["IS THAT REALLY", "HER MOTHER?"], "sub": "The Night Train, the final part"}, "follow_text": "Follow for more Detective Ivy", "beats": beats}, sys.stdout, indent=1, ensure_ascii=False)
