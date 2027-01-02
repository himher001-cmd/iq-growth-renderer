"""The Night Train, part 1, acted out. Run: python jobs/night_train_1.py > jobs/night_train_1.json"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stage_kit import *
LOOK["tom"][0] = "guard"
FRONT = "Someone will take\nthe Blue Star tonight.\nHide it."
def room(at=0.0, bag="shut", world="night-train", lap=True):
    """The seats. Gus hugs the bag on his lap; Tom's coat hangs over Gus's seat all night (that matters in part 2)."""
    return place(world, at) + [{"put": "sign", "type": "plaque", "value": "WINDOWS\nDO NOT OPEN", "z": 1, "x": 880, "slot": 500, "at": at, "cut": True}, {"put": "coat", "type": "coat", "x": 1010, "slot": 900, "z": 1, "at": at, "cut": True},
        {"put": "sack", "type": "sack", "value": bag, "x": 905, "slot": 1130, "size": 0.62, "z": 1241 if lap else 1236, "at": at, "cut": True}]
def thuds(*ts): return [{"sound": "thud", "at": q} for q in ts]
def earlier(at=0.0): return [{"sticker": "fl", "value": "EARLIER THAT NIGHT", "x": 540, "slot": 205, "size": "m", "color": "white", "at": at}]
def echo(p, text, at=0.3): x, hy = head(p); return [{"put": "bubble", "type": "bubble", "value": text, "x": min(max(x, 330), 750), "slot": hy - 62 - 84, "tail": x, "color": "red", "at": at}, {"hide": "bubble", "at": 99}]

# ---- cold open ----
N("A priceless necklace just vanished from a locked box.", show("bb", "jewelbox", "shut", 3.0, -0.8), {"set": "bb", "value": "empty", "at": 1.9}, {"sound": "sting", "at": 1.9}, {"world": "train-outside", "at": 2.4}, pause=0.5)
N("Nobody got on this train. And nobody got off.", away("bb"), pause=0.45)
N("So the thief is still on board.", {"sound": "boom", "at": 1.0}, pause=0.8, mood="tense")
N("One hour earlier.", {"sticker": "t1", "value": "THE NIGHT TRAIN", "x": 540, "slot": 330, "size": "l", "color": "yellow", "at": 0}, {"sticker": "t2", "value": "PART 1", "x": 540, "slot": 440, "size": "m", "at": 0.3}, pause=1.1)
# ---- the box ----
N("Detective Ivy was on her way home.", {"hide": "t1", "at": 0}, {"hide": "t2", "at": 0}, room(), wide(0.0, True), enter("rosa", 415, ROW, "sit_carry", 1, holding="box"), enter("tom", 655, AISLE, "hips", -1), enter("gus", 895, ROW, "sit_hug", 1), enter("ivy", -60, AISLE, "idle", 1),
  walk("ivy", 150, ROW, 0.0, "sit", 1, speed=230), act("tom", "point_down", -1, 0.9), act("tom", "hips", -1, 1.9), act("rosa", "sit_carry", -1, 1.4), pause=0.6)
N("Next to her sat Rosa, who worked for a museum.", shot(300, 960, 1.45), walk("tom", 740, 1160, 0.2, "hips", 1), act("ivy", "sit_lean", 1, 0.6), act("rosa", "sit_carry", -1, 0.3), pause=0.35)
S("rosa", "Would you like to see something special?", act("rosa", "sit_give", -1, 0.3), cam=310, scale=1.45)
N("It was called the Blue Star.", show("bb", "jewelbox", "full", 3.2, 0.0), {"sound": "ding", "at": 0.4}, pause=0.6)
S("rosa", "They say it's the finest blue diamond in the world.", away("bb"), hold("rosa", "box_full"), act("ivy", "sit_gasp", 1, 0.3), act("rosa", "sit_carry", -1, 1.2), act("rosa", "sit_give", -1, 2.0), cam=310, scale=1.45, cut=True)
S("ivy", "It's beautiful. Is it safe in there?", act("ivy", "sit_lean", 1, 0.0), act("ivy", "sit_point", 1, 1.0), act("rosa", "sit_carry", -1, 0.5), cam=310, scale=1.45)
S("rosa", "Very. I wrapped it so tight in wool, it can't move at all.", act("ivy", "sit", 1, 0.1), cam=330, scale=1.45)
N("She locked the box. There is only one key, and it went into her pocket.", show("bb", "jewelbox", "full", 3.2, 0.0), {"set": "bb", "value": "shut", "at": 0.45}, thuds(0.7), away("bb", at=1.5), shot(415, 960, 1.6, 1.5, True), hold("rosa", "key", 1.4), act("rosa", "sit_point", 1, 1.4), act("rosa", "sit_hug", 1, 2.7), hold("rosa", None, 3.1), act("rosa", "sit", 1, 3.3), pause=0.5)
N("Then she gave the box to Tom, the guard.", hold("rosa", "box"), walk("rosa", 500, AISLE, 0.0, "give", 1), act("tom", "give", -1, 0.9), hold("rosa", None, 1.4), hold("tom", "box", 1.4), act("rosa", "heart", 1, 1.6), act("tom", "carry", -1, 1.7), shot(620, 1000, 1.35), pause=0.5)
S("tom", "Both doors are locked, madam. Nobody gets in or out.", act("tom", "carry", 1, 0.8), act("tom", "carry", -1, 1.7), walk("rosa", 415, ROW, 1.0, "sit", 1), cam=640)
N("In the corner sat Gus, a farmer. He was hugging a very big bag.", walk("tom", 560, AISLE, 0.0, "carry", 1), act("gus", "sit_hug", -1, 0.5), act("gus", "sit_hug", 1, 1.6), act("gus", "sit_hug", -1, 2.5), shot(860, 980, 1.6), pause=0.35)
S("ivy", "That looks heavy. Can I help you with it?", enter("tom", 290, 1130, "carry", 1, holding="box"), enter("ivy", 560, AISLE, "idle", 1), walk("ivy", 690, AISLE, 0.0, "call", 1), cam=720, cut=True)
S("gus", "N-no! Please don't touch my bag!", act("gus", "sit_hug", 1, 0.0), walk("ivy", 600, AISLE, 0.5, "hands_up", 1), cam=760, face="scared", pause=0.45)
# ---- the tunnel ----
N("It got late. Even Rosa fell asleep.", room(), enter("ivy", 150, ROW, "sit", 1), enter("rosa", 415, ROW, "sit", 1), enter("tom", 655, ROW, "sit_carry", 1, holding="box"), enter("gus", 895, ROW, "sit_hug", -1), wide(0.0, True), act("ivy", "sit_lean", 1, 1.2), feel("rosa", "asleep", 0.9), act("rosa", "sit_sleep", 1, 0.9), act("tom", "sit_carry", -1, 1.3), pause=0.9)
N("Then the train went into a long, dark tunnel.", {"world": "night-tunnel", "at": 0.9}, {"sound": "whoosh", "at": 0.7}, act("ivy", "sit", -1, 1.1), act("tom", "sit_carry", 1, 1.3), act("gus", "sit_hug", 1, 1.0), mood="tense")
N("And all the lights went out.", {"put": "dark", "type": "shade", "x": 158, "slot": 1000, "at": 0.9}, {"sound": "boom", "at": 0.95}, pause=0.6, mood="tense")
N("Something small ran across the floor.", {"put": "eyes", "type": "eyes", "x": 930, "slot": 1290, "at": 0.1}, {"go": "eyes", "x": 240, "slot": 1290, "dur": 1.1, "at": 0.5}, {"go": "eyes", "x": 930, "slot": 1290, "dur": 1.0, "at": 1.9}, pause=0.9, mood="tense")
N("One minute later, the lights came back.", {"hide": "eyes", "at": 0}, feel("rosa", None), act("rosa", "sit_gasp", 1, 0.9), {"hide": "dark", "at": 0.9}, {"world": "night-train", "at": 0.7}, walk("ivy", 200, 1120, 0.9, "idle", 1), feel("rosa", "shock", 0.9), feel("gus", "worried", 0.0), pause=0.45)
S("rosa", "The box! Quick, let me check the box!", walk("rosa", 520, 1150, 0.0, "call", 1, speed=520), walk("tom", 720, 1150, 0.3, "give", -1), walk("ivy", 330, AISLE, 0.3, "idle", 1), cam=560, face="worried")
N("It was still locked. Rosa turned the key.", hold("rosa", "key"), act("rosa", "point", 1, 0.1), shot(600, 1020, 1.7), show("bb", "jewelbox", "shut", 3.2, 1.3), thuds(1.9, 2.2), pause=0.6, mood="tense")
N("The box was empty.", {"set": "bb", "value": "empty", "at": 0.15}, {"sound": "sting", "at": 0.3}, pause=1.0)
S("rosa", "It's gone! The Blue Star is gone!", away("bb"), hold("rosa", None), hold("tom", "box_empty"), act("tom", "carry", -1, 0.0), feel("tom", "shock"), act("rosa", "gasp", -1, 0.0), act("rosa", "gasp", 1, 1.1), walk("ivy", 290, AISLE, 0.2, "gasp", 1), feel("ivy", "shock", 0.2), cam=560, cut=True, face="worried")
S("ivy", "Then one of you knows where it is.", walk("rosa", 250, 1130, 0.0, "heart", 1), walk("ivy", 500, AISLE, 0.0, "hips", 1), act("ivy", "point", -1, 1.3), act("ivy", "hips", 1, 2.0), cam=540, pause=0.6, face="angry")
# ---- the questions ----
N("Ivy started with Gus.", walk("tom", 480, 1130, 0.0, "carry", 1), feel("tom", None), walk("ivy", 690, AISLE, 0.0, "hips", 1), feel("ivy", None), shot(760, 1000, 1.45), pause=0.35)
S("ivy", "What's in the bag, Gus?", pose="point_down", look=1, cam=760, scale=1.45)
S("gus", "Please, no. You'll throw us off the train!", act("gus", "sit_hug", 1, 0.0), act("gus", "sit_hug", -1, 1.2), act("ivy", "hips", 1, 0.3), cam=780, scale=1.45, face="scared")
S("ivy", "Us?", pose="think", look=1, cam=760, scale=1.45, pause=0.5)
N("The bag moved.", {"set": "sack", "value": "wiggle", "at": 0.2}, act("ivy", "call", 1, 0.3), shot(850, 1020, 1.75), pause=0.8)
N("And then it meowed.", {"set": "sack", "value": "cat", "at": 0.7}, {"sound": "meow", "at": 0.95}, walk("ivy", 650, AISLE, 0.9, "gasp", 1), feel("ivy", "shock", 0.9), shot(800, 1010, 1.55), pause=0.9)
S("gus", "This is Biscuit. She has no ticket. She got out in the dark.", act("gus", "sit_hug", -1, 0.0), act("gus", "sit_shrug", -1, 1.5), act("gus", "sit_point", -1, 2.9), feel("ivy", None, 0.6), act("ivy", "idle", 1, 0.6), cam=780, scale=1.45, face="worried")
N("So that was the thing on the floor. It was only a cat.", walk("ivy", 745, 1180, 0.0, "pet", 1), feel("gus", None), act("gus", "sit", -1, 0.3), shot(850, 1020, 1.6), {"sound": "meow", "at": 2.2}, pause=0.5)
S("ivy", "Rosa. You have the only key.", enter("rosa", 200, 1160, "heart", 1, 0.0, "worried"), enter("tom", 745, 1160, "carry", -1, holding="box_empty"), enter("ivy", 560, AISLE, "idle", -1), walk("ivy", 430, AISLE, 0.0, "point", -1), cam=340, cut=True)
S("rosa", "Yes, but I was asleep! I never left my seat!", hold("rosa", "key"), act("rosa", "show", 1, 0.0), act("rosa", "point", 1, 1.6), hold("rosa", None, 1.5), act("ivy", "cross", -1, 0.2), cam=330)
S("ivy", "And you, Tom?", walk("ivy", 540, AISLE, 0.0, "hips", 1), act("rosa", "heart", 1, 0.2), cam=620)
S("tom", "I held that box the whole time. I even heard the necklace rattling.", act("tom", "carry", -1, 0.0), act("tom", "shake", -1, 2.1), act("tom", "carry", -1, 3.6), cam=720, pause=0.5)
N("Ivy went quiet. She thought about every word she had heard tonight.", enter("gus", 895, ROW, "sit", -1), walk("ivy", 380, AISLE, 0.2, "think", -1, speed=190), walk("ivy", 520, AISLE, 2.3, "think", 1, speed=190), shot(500, 1000, 1.4), pause=0.45, mood="tense")
N("One of them just told a lie.", wide(), act("rosa", "heart", 1, 0.1), act("tom", "carry", 1, 0.5), act("gus", "sit_hug", -1, 0.4), pause=0.3, mood="tense")
N("Who was it? You have five seconds.", {"countdown": 5, "x": 540, "y": 620, "at": 1.9}, act("ivy", "think", -1, 2.4), act("ivy", "think", 1, 4.0), act("rosa", "shrug", 1, 2.8), act("rosa", "heart", 1, 4.6), act("tom", "carry", -1, 3.4), act("gus", "sit_shrug", -1, 3.0), act("gus", "sit_hug", -1, 5.0), pause=5.1, mood="tense")
# ---- the lie ----
S("ivy", "It was you, Tom.", walk("ivy", 560, AISLE, 0.0, "point", 1, speed=520), act("tom", "carry", -1, 0.0), feel("tom", "shock", 0.8), walk("tom", 775, 1160, 0.8, "carry", -1, speed=200), act("rosa", "gasp", 1, 0.9), {"sound": "sting", "at": 0.9}, cam=720, pause=0.7, face="angry")
N("Remember what Rosa said about the necklace.", feel("tom", "scared"), act("ivy", "hips", 1, 0.2), shot(740, 1000, 1.6), pause=0.35)
N("It was wrapped so tight in wool that it couldn't move at all.", room(), earlier(), gone("tom", "gus"), enter("ivy", 150, ROW, "sit", 1), enter("rosa", 415, ROW, "sit_carry", -1, 0.0, "talk", holding="box_full"), echo("rosa", "It CAN'T MOVE\nat all."), shot(330, 950, 1.45, 0.0, True), pause=0.45)
N("If it can't move, it can't rattle.", gone("rosa", "sign"), {"set": "sack", "value": "cat", "at": 0}, enter("gus", 895, ROW, "sit", -1), enter("ivy", 540, AISLE, "hips", 1), enter("tom", 745, 1160, "shake", -1, 0.0, "talk", holding="box_empty"), echo("tom", "I even heard the\nnecklace RATTLING."), shot(680, 1000, 1.4, 0.0, True), pause=0.6)
N("Tom made that up, because he knew the box was already empty.", {"hide": "fl", "at": 0}, room(0.0, "cat"), enter("gus", 895, ROW, "sit_gasp", -1, 0.0, "shock"), enter("rosa", 250, 1160, "hips", 1, 0.0, "angry"), enter("ivy", 560, AISLE, "point", 1, 0.0, "angry"), enter("tom", 790, 1160, "carry", -1, 0.0, "scared", holding="box_empty"), walk("ivy", 600, AISLE, 1.3, "cross", 1), wide(0.0, True), pause=0.4)
beats.append({"say": "You borrowed the key while Rosa was asleep.", "voice": VOICE["ivy"], "pause": 0.6, "mood": "tense", "do": room(0.0, "shut") + gone("sign", at=0.01) + earlier() + gone("ivy") + enter("gus", 895, ROW, "sit_hug", 1) + enter("rosa", 415, ROW, "sit_sleep", -1, 0.0, "asleep") + enter("tom", 790, 1150, "idle", -1, 0.0, "smirk", holding=None)
  + walk("tom", 560, 1130, 0.0, "call", -1, speed=250) + hold("tom", "key", 1.5) + act("tom", "show", -1, 1.6) + shot(520, 980, 1.45, 0.0, True)})
S("tom", "I did. But I'm not a thief! I was trying to save it!", {"hide": "fl", "at": 0}, room(0.0, "cat"), enter("gus", 895, ROW, "sit", -1), enter("rosa", 250, 1160, "cross", 1, 0.0, "angry"), enter("ivy", 540, AISLE, "cross", 1, 0.0, "angry"), enter("tom", 760, AISLE, "shrug", -1, 0.0, "worried"), act("tom", "hands_up", -1, 0.8), act("tom", "heart", -1, 2.0), cam=660, cut=True, face="worried")
LOOK["tom"][0] = "guard-bare"
N("He took off his helmet. And there it was.", act("tom", "hat_off", -1, 0.1), [{"put": "tom", "type": "person", "look": "guard-bare", "color": "blue", "x": 760, "slot": AISLE, "badge": "TOM", "value": "worried", "pose": "hat_off", "face": -1, "holding": "helmet", "at": 0.9, "cut": True}, {"pose": "tom", "to": "hat_low", "face": -1, "at": 1.0}],
  hold("tom", "necklace+helmet", 1.7), act("tom", "show", -1, 1.7), {"sound": "ding", "at": 1.9}, act("ivy", "gasp", 1, 1.9), feel("ivy", "shock", 1.9), act("rosa", "gasp", 1, 2.0), shot(660, 1000, 1.45), pause=0.9)
S("ivy", "Save it? From who?", hold("ivy", "necklace", 0.3), hold("tom", None, 0.3), act("tom", "idle", -1, 0.3), act("ivy", "show", 1, 0.0), act("ivy", "shrug", 1, 1.0), cam=620, face="worried")
S("tom", "I don't know! This letter came this morning.", act("tom", "shrug", -1, 0.0), walk("tom", 955, 1120, 0.9, "sneak", 1, speed=620), act("gus", "sit_gasp", 1, 1.2), hold("tom", "letter", 2.0), act("tom", "show", -1, 2.2), {"sound": "whoosh", "at": 2.0}, cam=760, pause=0.9)
N("Someone will take the Blue Star tonight. Hide it.", show("lt", "letter", FRONT, 1.0, 0.0), caption=False, pause=0.9, mood="tense")
# ---- the glass ----
N("Ivy held the necklace up to the light. Something felt wrong.", away("lt"), enter("ivy", 480, AISLE, "show", 1, 0.0, None, holding="necklace"), act("ivy", "high", 1, 0.2), enter("rosa", 250, 1150, "heart", 1, 0.0, "worried"), enter("tom", 740, 1160, "idle", -1, 0.0, "worried"), act("gus", "sit", -1, 0.0), shot(500, 1000, 1.5, 0.0, True), show("gm", "gem", 0, 1.0, 1.9), pause=0.5)
N("She breathed on the stone. It went foggy.", {"set": "gm", "value": 1, "at": 1.3}, {"sound": "whoosh", "at": 1.0}, pause=0.5)
N("And it stayed foggy. A real diamond clears almost right away.", pause=0.5)
S("ivy", "This isn't a diamond. It's glass.", away("gm"), act("ivy", "high", 1, 0.0), act("ivy", "show", 1, 1.2), act("tom", "gasp", -1, 1.3), feel("tom", "shock", 1.3), cam=500, cut=True, pause=0.5, face="worried")
S("rosa", "Glass? That's impossible!", act("rosa", "gasp", 1, 0.0), act("rosa", "shrug", 1, 1.0), act("ivy", "idle", -1, 0.2), cam=370, pause=0.35, face="worried")
N("Somebody had swapped it, before the box was ever locked.", wide(), act("ivy", "think", -1, 0.3), act("ivy", "think", 1, 1.8), act("tom", "point", -1, 1.0), act("rosa", "no", 1, 1.5), act("gus", "sit_shrug", -1, 2.0), pause=0.7, mood="tense")
# ---- the letter ----
N("Then Ivy looked at the letter again. Her hands began to shake.", hold("ivy", "letter"), act("ivy", "letter", 1, 0.0), feel("ivy", "worried"), feel("ivy", "scared", 1.6), act("rosa", "heart", 1, 0.0), act("tom", "hips", -1, 0.0), shot(480, 1020, 1.7), pause=0.5)
N("She knew that handwriting.", show("lt", "letter", FRONT, 1.0, 0.0), pause=0.5)
N("She pulled an old birthday card out of her bag.", away("lt"), act("ivy", "rummage", -1, 0.0), feel("ivy", "worried"), shot(480, 1040, 1.8, 0.0, True), show("lt2", "letter", FRONT, 1.0, 1.7, 640), {"put": "card", "type": "letter", "value": "Happy birthday, Ivy.\nLove, Mom", "size": 0.86, "x": 540, "slot": 1130, "color": "pink", "at": 1.9}, pause=0.8)
N("It was the same. The letter was from her mother.", pause=0.6, mood="tense")
N("And her mother has been missing for ten years.", away("lt2", "card"), act("ivy", "letter", 1, 0.0), walk("tom", 690, 1170, 0.6, "heart", -1), act("rosa", "gasp", 1, 0.5), shot(480, 1010, 1.55, 0.0, True), {"sound": "boom", "at": 1.7}, pause=1.2, mood="tense")
S("tom", "I never even turned it over. There's something on the back!", act("tom", "shrug", -1, 0.0), act("tom", "point", -1, 1.7), act("ivy", "letter", 1, 0.0), walk("rosa", 120, 1120, 0.8, "idle", -1, speed=170), feel("rosa", "worried", 0.0), cam=620)
N("Ivy, don't trust Rosa.", show("lb", "letter", "Ivy,\ndon't trust Rosa.", 1.0, 0.0), gone("rosa", at=0.5), {"sound": "sting", "at": 0.2}, caption=False, pause=1.2, mood="tense")
# ---- the end ----
N("Ivy looked up.", away("lb"), feel("ivy", "shock", 0.2), hold("ivy", None, 0.4), act("ivy", "idle", -1, 0.4), act("tom", "idle", -1, 0.5), shot(480, 980, 1.9, 0.0, True), pause=0.6, mood="tense")
N("Rosa's seat was empty.", act("ivy", "gasp", -1, 0.7), walk("tom", 660, 1160, 0.2, "gasp", -1), feel("tom", "shock", 0.6), {"sound": "boom", "at": 0.8}, shot(415, 980, 1.35), pause=0.9, mood="tense")
N("The doors were still locked. And the train had never stopped.", place("car-door"), {"put": "sign", "type": "plaque", "value": "WINDOWS\nDO NOT OPEN", "x": 800, "slot": 590, "z": 1, "at": 0, "cut": True}, gone("coat", "sack", "gus"), enter("tom", 540, 1085, "tug", -1, 0.0, "worried"), thuds(0.3, 0.6, 0.9), enter("ivy", 800, AISLE, "gasp", -1, 0.0, "shock"), shot(520, 950, 1.35, 0.0, True),
  place("train-outside", 1.9), gone("tom", "ivy", "sign", at=1.9), {"zoom": "out", "at": 1.9, "cut": True}, pause=0.8, mood="tense")
N("So where did Rosa go? Tell me what you think, and follow for part two.", {"follow": True}, pause=1.2)

json.dump({"id": "DRAMA-001", "kind": "puzzle", "style": "bold", "score": "drama", "depth": True, "title": "The Night Train, part 1", "world": "train-outside", "caption_y": 1480, "hook_beats": 3,
           "hook": {"title": ["WHO TOOK", "THE BLUE STAR?"], "sub": "a Detective Ivy mystery"}, "follow_text": "Follow for part 2", "beats": beats}, sys.stdout, indent=1, ensure_ascii=False)
