"""The Night Train, part 2. Run: python jobs/night_train_2.py > jobs/night_train_2.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from night_train_kit import *
OUT = "farmer-bare"
FRONT, BACK = "Someone will take\nthe Blue Star tonight.\nHide it.", "Ivy,\ndon't trust Rosa."
def replay(who, text, at=0.3): return [{"put": "bubble", "type": "bubble", "value": text, "x": min(max(X[who], 360), 720), "slot": 858 - (58 * (text.count("\n") + 1) + 52) / 2, "tail": X[who], "color": "red", "at": at}, {"hide": "bubble", "at": 99}]

# ---- recap ----
N("Rosa has vanished from a locked train.", sit("ivy", value="worried"), sit("tom", value="worried", look="guard-bare"), sit("gus"),
  {"put": "coat", "type": "coat", "x": 1012, "slot": 832, "at": -0.8},
  {"put": "sack", "type": "sack", "value": "cat", "x": 948, "slot": 1122, "size": 0.54, "at": -0.8}, {"sound": "sting", "at": 0.9}, pause=0.5, mood="tense")
N("The famous Blue Star turned out to be glass.", *show("gm", "gem", 1, 1.0, 0.0), pause=0.4)
N("And a letter, in Ivy's missing mother's handwriting, said this.", {"hide": "gm", "at": 0}, {"put": "lb", "type": "letter", "value": BACK, "x": 540, "slot": MID, "at": 0.1}, pause=0.25)
N("Ivy, don't trust Rosa.", caption=False, pause=0.7, mood="tense")
N("But somebody on this train knows exactly where Rosa is.", {"world": "train-outside", "at": 0}, *[{"hide": i, "at": 0} for i in ("ivy", "tom", "gus", "sack", "sign", "coat")], *away("lb", at=0.15), pause=0.5)
N("The Night Train. Part two.", {"sticker": "t1", "value": "THE NIGHT TRAIN", "x": 540, "slot": 330, "size": "l", "color": "yellow", "at": 0}, {"sticker": "t2", "value": "PART 2", "x": 540, "slot": 440, "size": "m", "at": 0.8}, caption=False, pause=0.8)
# ---- the search ----
S("ivy", "Tom, check the doors.", {"hide": "t1", "at": -0.3}, {"hide": "t2", "at": -0.3}, {"world": "night-train", "at": -0.3}, sit("ivy", -0.2, "talk"), sit("tom", -0.2, look="guard-bare"), sit("gus", -0.2),
  {"put": "sign", "type": "plaque", "value": "WINDOWS\nDO NOT OPEN", "x": 880, "slot": 500, "at": -0.2}, {"put": "coat", "type": "coat", "x": 1012, "slot": 832, "at": -0.2}, {"put": "sack", "type": "sack", "value": "cat", "x": 948, "slot": 1122, "size": 0.54, "at": -0.2})
S("tom", "Still locked. And I have the only key.")
S("ivy", "What about the windows?")
S("gus", "No good. Look. Windows do not open.", pause=0.4)
S("ivy", "Then she never left. She's still in here.", pause=0.4)
S("tom", "In here? There's nowhere to hide!")
N("They looked under the seats. They looked behind the curtains. Nothing.", pause=0.4)
N("Just then, Biscuit jumped down from the bag.", {"set": "sack", "value": "shut", "at": 0.9}, {"put": "cat", "type": "cat", "x": 940, "slot": 1060, "size": 0.5, "at": 0.9}, {"go": "cat", "x": 840, "slot": 1262, "dur": 0.5, "at": 1.1}, {"sound": "meow", "at": 1.2}, pause=0.3)
N("She walked over to Rosa's empty seat, sat down, and stared at it.", {"go": "cat", "x": 440, "slot": 1262, "dur": 1.6, "at": 0.1}, {"set": "cat", "value": "back", "at": 1.9}, pause=0.4)
S("gus", "Biscuit! Come back here!", pause=0.3)
N("Biscuit didn't move.", {"sound": "meow", "at": 1.1}, on="rosa", pause=0.9)
N("Ivy knocked on the seat.", {"sound": "thud", "at": 0.5}, {"sound": "thud", "at": 0.8}, {"sound": "thud", "at": 1.1}, {"sound": "thud", "at": 1.4}, on="rosa", pause=0.5, mood="tense")
N("It was hollow.", on="rosa", pause=0.5, mood="tense")
N("She lifted the cushion. And there was Rosa.", {"hide": "cat", "at": 0.5}, {"put": "lid", "type": "lid", "x": 415, "slot": 985, "at": 0.7}, {"put": "rosa", "type": "actor", "look": "woman", "color": "pink", "x": 415, "slot": 1070, "sub": "ROSA", "value": "worried", "badge": "peek", "at": 1.3}, {"put": "sb", "type": "seatbox", "x": 415, "slot": 1160, "at": 1.3}, {"sound": "sting", "at": 1.5}, on="rosa", pause=1.0)
S("rosa", "Please don't shout! Someone is trying to blame me.", face="worried")
# ---- the truth ----
S("ivy", "You swapped the Blue Star for glass.", {"hide": "lid", "at": 0}, {"hide": "sb", "at": 0}, sit("rosa", 0.1, "worried"), {"put": "cat", "type": "cat", "x": 285, "slot": 1262, "size": 0.5, "at": 0.3})
S("rosa", "I did, before we left. Then I acted shocked, to fool the thief.")
S("ivy", "What thief? Who told you that?")
S("rosa", "Your mother.", {"sound": "boom", "at": 0.5}, pause=1.1, mood="tense")
N("For a moment, Ivy couldn't speak.", {"set": "ivy", "value": "worried", "at": 0}, on="ivy", pause=0.6)
S("ivy", "My mother is alive?", pause=0.5)
S("rosa", "Yes. She has been hunting one thief for ten years.", pause=0.35)
S("ivy", "Ten years? Why didn't she tell me?", face="worried")
S("rosa", "To keep you safe. But tonight, she warned Tom, and she warned me.", pause=0.4)
S("ivy", "Then why did she write, don't trust Rosa?")
S("rosa", "She didn't. That line isn't from her.", pause=0.5)
# ---- the ink ----
N("Ivy rubbed the front of the letter with her thumb. Nothing happened.", *show("lt", "letter", FRONT, 1.0, 0.0), pause=0.4)
N("Then she rubbed the back. The ink smudged.", {"hide": "lt", "at": 0}, {"put": "lb", "type": "letter", "value": BACK, "x": 540, "slot": MID, "at": 0.1}, {"put": "sm", "type": "smudge", "x": 660, "slot": 905, "at": 1.9}, {"sound": "whoosh", "at": 1.8}, pause=0.6, mood="tense")
N("It was still wet. Somebody wrote that line tonight, on this train.", pause=0.5, mood="tense")
S("ivy", "Tom. Who else touched this letter?", *away("lb", "sm"))
S("tom", "N-nobody! It was in my coat all night! On that hook, over Gus!", bubble="N-nobody! It was in my coat all night! On that hook, over Gus!", face="worried", pause=0.4)
S("ivy", "Gus?", pause=0.3)
S("gus", "Don't look at me. I can't read or write. Never learned.", pause=0.5)
N("One of them is lying.", mood="tense", pause=0.35)
N("Who wrote it? You have five seconds.", {"countdown": 5, "x": 540, "y": 620, "at": 1.9}, pause=5.1, mood="tense")
# ---- the answer ----
S("ivy", "It was you, Gus.", {"sound": "sting", "at": 0.8}, pause=0.6)
N("Gus said he can't read.", *replay("gus", "I can't READ\nor write."), {"set": "tom", "value": None, "at": 0}, on="gus", pause=0.4)
N("But when Ivy asked about the windows, he read the sign out loud.", *replay("gus", "Look. WINDOWS\nDO NOT OPEN."), {"highlight": "sign", "at": 0.6}, {"unhighlight": "sign", "at": 99}, on="gus", pause=0.5)
N("And the letter was in Tom's coat, hanging right over his head.", {"highlight": "coat", "at": 0.5}, {"set": "coat", "value": "letter", "at": 0.6}, {"unhighlight": "coat", "at": 99}, on="gus", pause=0.4)
S("ivy", "You copied my mother's writing, and put it back.", {"set": "coat", "value": None, "at": 0}, pause=0.5)
N("Gus smiled. He took off his hat. And his voice changed.", sit("gus", 1.1, look=OUT), {"put": "sack", "type": "sack", "value": "shut", "x": 948, "slot": 1122, "size": 0.54, "at": 1.1}, on="gus", pause=0.5, mood="tense")
VOICE["gus"] = "bm_george"
S("gus", "Very good, Ivy. You're just like her.", pause=0.5)
S("tom", "Wait. If you're not a farmer, who are you?", face="worried")
S("gus", "Let's just say her mother and I are old friends.", pause=0.5, mood="tense")
S("gus", "I wanted you all watching Rosa. Then nobody would watch me.", pause=0.4)
S("ivy", "Rosa, where is the real Blue Star?")
S("rosa", "You've had it all night. I slipped it into your bag.", pause=0.5)
N("Ivy reached down to the very bottom of her bag.", *show("gm", "gem", 0, 1.0, 1.0), {"sound": "ding", "at": 1.3}, pause=0.4)
N("She breathed on the stone. It went foggy.", {"set": "gm", "value": 1, "at": 1.3}, {"sound": "whoosh", "at": 1.0}, pause=0.3)
N("And this time, it cleared right away.", {"set": "gm", "value": 0, "at": 0.7}, {"sound": "ding", "at": 1.3}, pause=0.4)
N("It was the real one.", pause=0.5)
N("The Blue Star had been sitting right beside her the whole way.", pause=0.5)
# ---- the end ----
N("Then the train began to slow down.", *away("gm"), {"world": "train-stopping", "at": 0}, *[{"hide": i, "at": 0} for i in ("ivy", "rosa", "tom", "gus", "sack", "sign", "coat", "cat")], pause=1.1, mood="tense")
HALT = len(beats) - 1
S("tom", "That's strange. We're not supposed to stop here.", {"world": "night-stopped", "at": -0.3}, sit("ivy", -0.2, "worried"), sit("rosa", -0.2, "worried"), sit("tom", -0.2, "talk", look="guard-bare"), sit("gus", -0.2, look=OUT),
  {"put": "sign", "type": "plaque", "value": "WINDOWS\nDO NOT OPEN", "x": 880, "slot": 500, "at": -0.2}, {"put": "coat", "type": "coat", "x": 1012, "slot": 832, "at": -0.2}, {"put": "sack", "type": "sack", "value": "shut", "x": 948, "slot": 1122, "size": 0.54, "at": -0.2}, face="worried")
S("gus", "She's waiting for you.", pause=0.6, mood="tense")
S("ivy", "Who is?", pause=0.3, face="worried")
N("Gus only smiled.", on="gus", pause=0.7, mood="tense")
N("Ivy wiped the frost off the window, and looked out.", {"world": "station", "at": 0.9}, *[{"hide": i, "at": 0.9} for i in ("ivy", "rosa", "tom", "gus", "sack", "sign", "coat")], pause=0.5, mood="tense")
N("On the platform stood a woman, in a yellow hat the same as hers.", {"put": "mom", "type": "actor", "look": "mom", "x": 540, "slot": 1060, "size": 1.05, "at": 0.9}, {"sound": "boom", "at": 1.0}, pause=0.9, mood="tense")
beats.append({"say": "Mom?", "voice": VOICE["ivy"], "pause": 1.5, "do": [{"zoom": [540, 1000], "scale": 1.7, "at": 0}, {"sound": "sting", "at": 0.4}]}); near[0] = True
N("Is it really her? Tell me what you think, and follow for part three.", {"follow": True}, pause=1.2)

json.dump({"id": "DRAMA-002", "kind": "puzzle", "style": "bold", "score": "drama", "title": "The Night Train, part 2", "world": "night-train", "caption_y": 1480, "hook_beats": 2, "halt": HALT,
           "hook": {"title": ["WHERE DID", "ROSA GO?"], "sub": "The Night Train, part 2"}, "follow_text": "Follow for part 3", "beats": beats}, sys.stdout, indent=1, ensure_ascii=False)
