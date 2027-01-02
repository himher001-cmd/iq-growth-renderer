"""The Night Train, part 2, acted out. Run: python jobs/night_train_2.py > jobs/night_train_2.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_kit import *
FRONT, BACK = "Someone will take\nthe Blue Star tonight.\nHide it.", "Ivy,\ndon't trust Rosa."
SIGN = {"put": "sign", "type": "plaque", "value": "WINDOWS\nDO NOT OPEN", "z": 1, "cut": True}
def room(at=0.0, bag="cat", still=False):
    """The seats, with Gus's bag on his seat and Tom's coat on its hook."""
    return place("night-stopped" if still else "night-train", at) + [{**SIGN, "x": 880, "slot": 500, "at": at}, {"put": "coat", "type": "coat", "x": 1010, "slot": 900, "z": 1, "at": at, "cut": True}, {"put": "sack", "type": "sack", "value": bag, "x": 905, "slot": 1112, "size": 0.6, "z": 1236, "at": at, "cut": True}]
def door(at=0.0, kind="car-door"): return place(kind, at) + [{**SIGN, "x": 800, "slot": 590, "at": at}] + gone("coat", "sack", at=at)
def thuds(*ts): return [{"sound": "thud", "at": q} for q in ts]
def cat(x, at=0.0, slot=1262): return [{"put": "cat", "type": "cat", "x": x, "slot": slot, "size": 0.5, "at": at, "cut": True}]
def earlier(at=0.0): return [{"sticker": "fl", "value": "EARLIER THAT NIGHT", "x": 540, "slot": 205, "size": "m", "color": "white", "at": at}]

# ---- recap: Ivy finds the empty seat ----
N("Rosa has vanished from a locked train.", room(-0.8), gone("sign", at=-0.7), enter("ivy", 200, AISLE, "idle", 1, -0.8), enter("tom", 850, AISLE, "idle", -1, -0.8), enter("gus", 895, ROW, "sit", -1, -0.8), wide(-0.8, True),
  walk("ivy", 380, 1170, 0.05, "gasp", 1), feel("ivy", "shock", 0.6), walk("tom", 620, AISLE, 0.3, "gasp", -1), feel("tom", "shock", 0.9), act("gus", "sit_gasp", -1, 1.0), {"sound": "sting", "at": 0.9}, pause=0.5, mood="tense")
N("The famous Blue Star turned out to be glass.", show("gm", "gem", 1, 1.0, 0.0), pause=0.4)
N("And a letter, in Ivy's missing mother's handwriting, said this.", {"hide": "gm", "at": 0}, {"put": "lb", "type": "letter", "value": BACK, "x": 540, "slot": MID, "at": 0.1}, pause=0.25)
N("Ivy, don't trust Rosa.", caption=False, pause=0.7, mood="tense")
N("But somebody on this train knows exactly where Rosa is.", place("train-outside"), gone("ivy", "tom", "gus", "sack", "sign", "coat"), away("lb", at=0.05), pause=0.5)
N("The Night Train. Part two.", {"sticker": "t1", "value": "THE NIGHT TRAIN", "x": 540, "slot": 330, "size": "l", "color": "yellow", "at": 0}, {"sticker": "t2", "value": "PART 2", "x": 540, "slot": 440, "size": "m", "at": 0.8}, caption=False, pause=0.8)
# ---- the search ----
S("ivy", "Tom, check the doors.", {"hide": "t1", "at": 0}, {"hide": "t2", "at": 0}, room(), enter("ivy", 330, AISLE, "point", 1), enter("tom", 655, ROW, "sit", -1), enter("gus", 895, ROW, "sit", -1),
  walk("tom", 1240, AISLE, 0.75, speed=620), cam=480, cut=True, pause=1.0)
S("tom", "Still locked. And I have the only key.", door(), gone("ivy", "gus"), enter("tom", 540, 1085, "tug", -1), thuds(0.15, 0.4, 0.65), act("tom", "show", 1, 1.15), hold("tom", "key", 1.1), cam=440, cut=True, pause=0.5, late=0.1)
S("ivy", "What about the windows?", hold("tom", None), act("tom", "hips", 1), enter("gus", 800, 1075, "push", 1), thuds(0.3, 0.75, 1.2), enter("ivy", 200, 1200, "idle", 1), walk("ivy", 340, 1200, 0.0, "point", 1), cam=600, cut=True)
S("gus", "No good. Look. Windows do not open.", act("gus", "shrug", -1, 0.0), act("gus", "point_up", 1, 0.95), act("tom", "idle", 1), cam=760, pause=0.45)
S("ivy", "Then she never left. She's still in here.", room(), gone("gus"), enter("ivy", 360, AISLE, "think", -1), enter("tom", 900, AISLE, "idle", -1), enter("gus", 1000, 1180, "idle", -1), walk("tom", 680, AISLE, 0.1), walk("gus", 895, 1170, 0.2), act("ivy", "point_down", 1, 1.5), cam=430, cut=True, pause=0.45)
S("tom", "In here? There's nowhere to hide!", pose="shrug", look=1, cam=620)
N("They looked under the seats. They looked behind the curtains. Nothing.", wide(0.0, True), walk("ivy", 210, 1120, 0.0, "search_low", 1), walk("gus", 640, 1120, 0.0, "search_low", -1), walk("tom", 860, 1130, 0.0, "search_low", 1),
  door(1.75), gone("ivy", "gus", at=1.75), enter("tom", 650, 1080, "reach_up", 1, 1.75), enter("gus", 930, 1080, "reach_up", -1, 1.75), enter("ivy", 300, 1190, "idle", 1, 1.75), walk("ivy", 430, 1190, 1.8, "think", 1), act("tom", "shrug", -1, 3.3), act("gus", "shrug", -1, 3.45), pause=0.5)
N("Just then, Biscuit jumped down from the bag.", room(), wide(0.0, True), enter("ivy", 200, AISLE, "think", 1), enter("tom", 540, AISLE, "hips", 1), enter("gus", 750, 1160, "idle", 1), {"set": "sack", "value": "shut", "at": 0.9}, cat(905, 0.9, 1060), {"go": "cat", "x": 810, "slot": 1275, "dur": 0.5, "at": 1.0}, {"sound": "meow", "at": 1.2}, act("ivy", "idle", 1, 1.2), act("tom", "idle", 1, 1.2), pause=0.3)
N("She walked over to Rosa's empty seat, sat down, and stared at it.", {"go": "cat", "x": 430, "slot": 1268, "dur": 1.9, "at": 0.0}, {"set": "cat", "value": "back", "at": 2.0}, walk("tom", 600, 1130, 0.9, "idle", -1), act("ivy", "idle", 1, 1.0), act("gus", "idle", -1, 0.5), pause=0.4)
S("gus", "Biscuit! Come back here!", walk("gus", 800, AISLE, 0.0, "call", -1), walk("tom", 590, 1110, 0.0, "idle", -1), cam=660, pause=0.4, face="worried")
N("Biscuit didn't move.", {"sound": "meow", "at": 1.1}, shot(400, 1040, 1.5), walk("ivy", 250, 1160, 0.5, "think", 1), walk("gus", 930, 1150, 0.4, "hips", -1), pause=0.9)
N("Ivy knocked on the seat.", walk("ivy", 285, 1130, 0.0, "knock", 1), {"go": "cat", "x": 540, "slot": 1275, "dur": 0.5, "at": 0.1}, thuds(0.85, 1.15, 1.45), shot(380, 1020, 1.5), pause=0.7, mood="tense")
N("It was hollow.", act("ivy", "listen", 1), feel("ivy", "shock", 0.5), pause=0.6, mood="tense")
N("She lifted the cushion. And there was Rosa.", walk("ivy", 262, 1120, 0.0, "lift", 1), {"put": "lid", "type": "lid", "x": 415, "slot": 985, "z": 1230, "at": 0.7}, {"put": "sb", "type": "seatbox", "x": 415, "slot": 1160, "z": 1238, "at": 0.7},
  enter("rosa", 415, 1150, "peek", -1, 1.2, "scared", False), {"go": "rosa", "x": 415, "slot": 1068, "dur": 0.35, "at": 1.25}, {"sound": "sting", "at": 1.45}, act("ivy", "gasp", 1, 1.5), walk("tom", 720, 1150, 1.45, "gasp", -1), feel("tom", "shock", 1.5), {"go": "cat", "x": 600, "slot": 1275, "dur": 0.4, "at": 1.5}, pause=1.0)
where["rosa"] = (415, 1068)
S("rosa", "Please don't shout! Someone is trying to blame me.", act("ivy", "hips", 1, 0.3), feel("ivy", None, 0.3), cam=400)
# ---- the truth ----
S("ivy", "You swapped the Blue Star for glass.", gone("lid", "sb", "rosa"), enter("rosa", 500, AISLE, "hands_up", -1, 0.0, "worried"), enter("ivy", 240, AISLE, "point", 1), enter("tom", 760, 1170, "hips", -1), enter("gus", 940, 1150, "idle", -1), cat(620, 0.0, 1275), act("rosa", "heart", -1, 1.2), cam=380, cut=True)
S("rosa", "I did, before we left. Then I acted shocked, to fool the thief.", act("rosa", "shrug", -1, 0.0), act("rosa", "gasp", -1, 1.6), act("rosa", "heart", -1, 2.9), act("ivy", "cross", 1, 0.3), cam=430)
S("ivy", "What thief? Who told you that?", walk("ivy", 290, AISLE, 0.0, "shrug", 1), cam=380)
S("rosa", "Your mother.", walk("rosa", 450, AISLE, 0.0, "heart", -1), {"sound": "boom", "at": 0.5}, act("ivy", "gasp", 1, 0.8), feel("ivy", "shock", 0.8), cam=380, scale=1.5, pause=1.1, mood="tense", face="worried")
N("For a moment, Ivy couldn't speak.", walk("ivy", 150, ROW, 0.1, "sit", 1, speed=260), feel("ivy", "worried", 0.4), shot(300, 1000, 1.4), pause=0.7)
S("ivy", "My mother is alive?", act("ivy", "sit_gasp", 1), walk("rosa", 400, 1150, 0.1, "idle", -1), cam=270, pause=0.5)
S("rosa", "Yes. She has been hunting one thief for ten years.", walk("rosa", 300, 1130, 0.0, "comfort", -1), act("ivy", "sit", 1, 0.2), cam=270, pause=0.35)
S("ivy", "Ten years? Why didn't she tell me?", pose="sit_shrug", cam=270, face="worried")
S("rosa", "To keep you safe. But tonight, she warned Tom, and she warned me.", act("rosa", "heart", -1, 0.0), act("rosa", "point", 1, 1.6), act("rosa", "heart", -1, 3.0), act("ivy", "sit", 1, 0.2), cam=330, pause=0.4)
S("ivy", "Then why did she write, don't trust Rosa?", walk("ivy", 190, AISLE, 0.0, "letter", 1), hold("ivy", "letter", 0.5), walk("rosa", 440, AISLE, 0.0, "idle", -1), cam=330)
S("rosa", "She didn't. That line isn't from her.", act("rosa", "no", -1, 0.0), act("rosa", "point", -1, 1.3), cam=350, pause=0.5)
# ---- the ink ----
N("Ivy rubbed the front of the letter with her thumb. Nothing happened.", show("lt", "letter", FRONT, 1.0, 0.0), {"put": "th", "type": "thumb", "x": 420, "slot": 900, "at": 0.5}, *[{"go": "th", "x": x, "slot": 900, "dur": 0.38, "at": 0.8 + 0.42 * k} for k, x in enumerate((700, 430, 700, 430, 700))], {"hide": "th", "at": 3.1}, pause=0.4)
N("Then she rubbed the back. The ink smudged.", {"hide": "lt", "at": 0}, {"put": "lb", "type": "letter", "value": BACK, "x": 540, "slot": MID, "at": 0.1}, {"put": "th2", "type": "thumb", "x": 560, "slot": 930, "at": 0.6}, {"go": "th2", "x": 800, "slot": 930, "dur": 0.7, "at": 1.5}, {"put": "sm", "type": "smudge", "x": 660, "slot": 905, "at": 1.8}, {"sound": "whoosh", "at": 1.6}, {"go": "th2", "x": 1150, "slot": 1100, "dur": 0.5, "at": 2.3}, pause=0.6, mood="tense")
N("It was still wet. Somebody wrote that line tonight, on this train.", {"hide": "th2", "at": 0}, pause=0.5, mood="tense")
S("ivy", "Tom. Who else touched this letter?", away("lb", "sm"), gone("rosa"), enter("rosa", 180, 1150, "cross", 1, 0.0, "worried"), enter("ivy", 300, AISLE, "idle", 1, holding="letter"), enter("tom", 700, AISLE, "idle", -1), enter("gus", 895, ROW, "sit_hug", -1), cat(540, 0.0, 1275), walk("ivy", 430, AISLE, 0.05, "show", 1), cam=500, cut=True)
S("tom", "N-nobody! It was in my coat all night! On that hook, over Gus!", walk("tom", 745, AISLE, 0.0, "hands_up", -1), act("tom", "point_up", 1, 2.3), cam=730, face="scared", pause=0.5)
S("ivy", "Gus?", walk("ivy", 520, AISLE, 0.0, "hips", 1), hold("ivy", None, 0.0), walk("tom", 345, 1130, 0.0, "idle", 1, speed=560), cam=640, pause=0.45)
S("gus", "Don't look at me. I can't read or write. Never learned.", pose="sit_shrug", look=-1, cam=760, pause=0.5)
N("One of them is lying.", wide(), walk("ivy", 560, AISLE, 0.0, "think", 1), act("tom", "hands_up", 1, 0.2), act("gus", "sit", -1, 0.2), pause=0.35, mood="tense")
N("Who wrote it? You have five seconds.", {"countdown": 5, "x": 540, "y": 620, "at": 1.9}, act("ivy", "think", 1, 2.4), act("ivy", "think", -1, 4.0), act("ivy", "think", 1, 5.4), act("tom", "gasp", -1, 2.6), act("tom", "shrug", -1, 4.6), act("gus", "sit_hug", -1, 3.2), act("gus", "sit_shrug", -1, 5.2), pause=5.1, mood="tense")
# ---- the answer ----
S("ivy", "It was you, Gus.", walk("ivy", 630, AISLE, 0.0, "point", 1, speed=520), act("tom", "gasp", 1, 0.4), feel("tom", "shock"), act("gus", "sit_gasp", -1, 0.9), feel("gus", "shock", 0.9), {"sound": "sting", "at": 0.8}, cam=680, pause=0.7, face="angry")
def echo(p, text, y=None, at=0.3): x, hy = head(p); return [{"put": "bubble", "type": "bubble", "value": text, "x": x, "slot": hy - 62 - 84, "tail": x, "color": "red", "at": at}, {"hide": "bubble", "at": 99}]
N("Gus said he can't read.", act("gus", "sit_shrug", -1), feel("gus", None), feel("tom", "angry", 0.3), act("tom", "cross", 1, 0.3), echo("gus", "I can't READ\nor write."), shot(800, 960, 1.4), pause=0.4)
N("But when Ivy asked about the windows, he read the sign out loud.", door(), gone("ivy", "tom", "gus", "rosa", "cat"), earlier(), enter("gus", 760, 1075, "shrug", -1), act("gus", "point_up", 1, 1.0), {"set": "gus", "value": "talk", "at": 1.5}, {"highlight": "sign", "at": 1.6}, echo("gus", "WINDOWS\nDO NOT OPEN.", at=1.6), {"unhighlight": "sign", "at": 99}, shot(740, 920, 1.35, 0.0, True), pause=0.6)
N("And the letter was in Tom's coat, hanging right over his head.", {"set": "gus", "value": "smirk", "at": 0}, room(0.0, "shut"), gone("sack", "sign", at=0.01), enter("gus", 895, ROW, "sit", 1, 0.0, "smirk"), {"set": "coat", "value": "letter", "at": 0}, walk("gus", 930, 1060, 0.5, "sneak", 1, speed=200), hold("gus", "letter", 1.9), {"set": "coat", "value": None, "at": 1.9}, act("gus", "letter", -1, 2.4), {"sound": "whoosh", "at": 1.9}, shot(820, 960, 1.4, 0.0, True), pause=0.7, mood="tense")
S("ivy", "You copied my mother's writing, and put it back.", {"hide": "fl", "at": 0}, room(0.0, "shut"), hold("gus", None), enter("gus", 895, ROW, "sit", -1), enter("ivy", 560, AISLE, "point", 1, 0.0, "angry"), enter("tom", 380, 1140, "cross", 1, 0.0, "angry"), enter("rosa", 200, 1150, "cross", 1, 0.0, "angry"), walk("ivy", 620, AISLE, 1.0, "hips", 1), cam=700, cut=True, pause=0.5)
N("Gus smiled. He took off his hat. And his voice changed.", feel("gus", "smirk", 0.2), walk("gus", 880, 1150, 0.4, "hat_off", -1, speed=200), walk("ivy", 540, AISLE, 0.9, "idle", 1), [{"put": "gus", "type": "person", "look": "farmer-bare", "color": "green", "x": 880, "slot": 1150, "badge": "GUS", "value": "smirk", "pose": "hat_off", "face": -1, "holding": "hat", "at": 1.9, "cut": True}, {"pose": "gus", "to": "hat_low", "face": -1, "at": 2.0}], shot(780, 980, 1.4), pause=0.5, mood="tense")
LOOK["gus"][0] = "farmer-bare"; VOICE["gus"] = "bm_george"; mood["gus"] = "smirk"
S("gus", "Very good, Ivy. You're just like her.", hold("gus", None, 0.0), act("gus", "clap", -1, 0.0), act("gus", "point", -1, 1.9), cam=740, pause=0.5)
S("tom", "Wait. If you're not a farmer, who are you?", walk("ivy", 400, 1150, 0.0, "idle", 1), walk("tom", 600, AISLE, 0.0, "block", 1, speed=520), cam=680, face="angry")
S("gus", "Let's just say her mother and I are old friends.", act("gus", "bow", -1, 0.3), act("gus", "cross", -1, 2.4), cam=740, pause=0.5, mood="tense")
S("gus", "I wanted you all watching Rosa. Then nobody would watch me.", act("gus", "point", -1, 0.0), act("gus", "heart", -1, 2.3), cam=740, pause=0.4)
S("ivy", "Rosa, where is the real Blue Star?", gone("tom", "gus", "rosa"), room(0.0, "shut"), enter("ivy", 480, AISLE, "shrug", -1), enter("rosa", 230, AISLE, "idle", 1), enter("tom", 740, AISLE, "block", 1, 0.0, "angry"), enter("gus", 930, 1150, "cross", -1, 0.0, "smirk"), cam=380, cut=True)
S("rosa", "You've had it all night. I slipped it into your bag.", act("rosa", "heart", 1, 0.0), act("rosa", "point_down", 1, 1.4), act("ivy", "idle", -1, 0.4), act("ivy", "gasp", -1, 2.4), feel("ivy", "shock", 2.4), cam=370, pause=0.6)
N("Ivy reached down to the very bottom of her bag.", act("ivy", "rummage", -1), feel("ivy", None), shot(460, 1060, 1.9), show("gm", "gem", 0, 1.0, 2.1), {"sound": "ding", "at": 2.2}, pause=0.9)
N("She breathed on the stone. It went foggy.", {"set": "gm", "value": 1, "at": 1.3}, {"sound": "whoosh", "at": 1.0}, pause=0.3)
N("And this time, it cleared right away.", {"set": "gm", "value": 0, "at": 0.7}, {"sound": "ding", "at": 1.3}, pause=0.4)
N("It was the real one.", pause=0.5)
N("The Blue Star had been sitting right beside her the whole way.", away("gm"), hold("ivy", "star"), act("ivy", "high", 1), act("rosa", "clap", 1, 0.2), act("gus", "call", -1, 0.9), feel("gus", "angry", 0.9), walk("gus", 860, 1150, 0.9, "call", -1), act("tom", "block", 1, 0.9), wide(0.0, True), pause=0.5)
# ---- the end ----
N("Then the train began to slow down.", place("train-stopping"), {"zoom": "out", "cut": True, "at": 0}, gone("ivy", "rosa", "tom", "gus", "sack", "sign", "coat", "cat"), pause=1.1, mood="tense")
HALT = len(beats) - 1
S("tom", "That's strange. We're not supposed to stop here.", room(0.0, "shut", True), enter("ivy", 430, AISLE, "sway", 1, 0.0, "worried"), enter("rosa", 190, 1160, "sway", 1, 0.0, "worried"), enter("tom", 660, AISLE, "sway", 1, 0.0, "worried"), enter("gus", 920, 1150, "cross", -1, 0.0, "smirk"),
  *[act(p, "sway_back", 1, 0.45) + act(p, "idle", 1, 0.95) for p in ("ivy", "rosa", "tom")], act("tom", "shrug", -1, 1.3), cam=600, cut=True)
S("gus", "She's waiting for you.", act("gus", "point_up", 1), act("tom", "idle", 1), cam=760, pause=0.6, mood="tense")
S("ivy", "Who is?", walk("ivy", 470, AISLE, 0.0, "shrug", 1), cam=620, pause=0.35, face="worried")
N("Gus only smiled.", act("gus", "cross", -1), shot(880, 980, 1.9), pause=0.7, mood="tense")
N("Ivy wiped the frost off the window, and looked out.", door(0.0, "car-door-frost"), gone("gus", "rosa", "tom", "ivy"), enter("ivy", 560, 1110, "idle", 1, 0.0, None), walk("ivy", 740, 1085, 0.0, "wipe", 1, speed=520), shot(740, 920, 1.35, 0.0, True), place("station", 2.3, False), gone("ivy", "sign", at=2.45), {"zoom": "out", "at": 2.3}, pause=0.8, mood="tense")
N("On the platform stood a woman, in a yellow hat the same as hers.", {"put": "mom", "type": "person", "look": "mom", "x": 760, "slot": 1040, "size": 0.9, "pose": "idle", "face": -1, "at": 0.3}, {"go": "mom", "x": 560, "slot": 1060, "dur": 2.2, "at": 0.4}, {"pose": "mom", "to": "idle", "face": 0, "at": 2.5}, {"sound": "boom", "at": 1.0}, pause=0.9, mood="tense")
beats.append({"say": "Mom?", "voice": VOICE["ivy"], "pause": 1.7, "do": [{"zoom": [560, 1000], "scale": 1.7, "at": 0}, {"pose": "mom", "to": "wave", "face": -1, "at": 0.7}, {"sound": "sting", "at": 0.4}]})
N("Is it really her? Tell me what you think, and follow for part three.", {"follow": True}, {"zoom": "out", "at": 0}, pause=1.2)

json.dump({"id": "DRAMA-002", "kind": "puzzle", "style": "bold", "score": "drama", "depth": True, "title": "The Night Train, part 2", "world": "night-train", "caption_y": 1480, "hook_beats": 2, "halt": HALT,
           "hook": {"title": ["WHERE DID", "ROSA GO?"], "sub": "The Night Train, part 2"}, "follow_text": "Follow for part 3", "beats": beats}, sys.stdout, indent=1, ensure_ascii=False)
