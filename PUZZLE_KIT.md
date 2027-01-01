# IQ Growth puzzle kit

A puzzle job is JSON:

```
{"id": "PZL-002", "kind": "puzzle", "title": "The birthday puzzle",
 "beats": [{"say": "one narration sentence", "pause": 0.6, "do": [ ...actions ]}, ...]}
```

- One beat = one spoken sentence (6 to 18 words). Its actions start when the sentence starts.
- `pause` = seconds of silence after the sentence (0.4 to 1.6). Use about 1.4 after the big question so viewers can think.
- Each action may have `"at"`: seconds after the sentence starts. Without it, actions in a beat start 0.3 s, 0.65 s, 1.0 s... apart.
- An explainer must stay under 85 seconds: about 12 to 18 beats. A challenge is 25 to 32 seconds: 8 to 10 beats.

## Screen

1080 x 1920, dark navy. The title sits at the top. Captions are drawn automatically at the bottom (never place things below y 1500).
Vertical slots: `top` (y 640), `upper` (860), `mid` (1060), `lower` (1260), `bottom` (1440). A slot may also be a number (y in pixels, 420 to 1480).
Horizontal areas for rows: `full`, `left` (x 90 to 640), `right` (x 660 to 990). Text x: `far-left`, `left`, `center`, `right`, `far-right` or a number.
A door is tall (about 330 px at size m), so a door row in `top` fills down to about y 810. Leave a slot free below it for labels and brackets.

## Actions

| Action | Example | What it does |
|---|---|---|
| row | `{"row": "doors", "slot": "top", "size": "m", "area": "full", "items": [{"type": "door", "label": "1", "hidden": "goat"}]}` | Draws a row of items, evenly spaced. Each item gets the id `doors.0`, `doors.1`... Sizes: xs, s, m, l (rows shrink to fit). |
| text | `{"text": "t1", "value": "your pick", "under": "doors.0", "color": "yellow", "size": "s"}` | Italic words. Place with `slot` + `x`, or `under` / `above` an item. Sizes: s, m, l, xl. |
| math | `{"math": "m1", "value": "P(win) = 2/3", "slot": "bottom", "size": "l", "boxed": true}` | Upright maths. Any `a/b` written with no spaces becomes a stacked fraction. `boxed` draws a box around it. |
| highlight | `{"highlight": "doors.0", "color": "yellow"}` | Glowing outline on an item, or on a whole row by its id. `unhighlight` removes it. |
| open | `{"open": "doors.2", "reveal": "goat"}` | Opens a door or lifts a cup to show what is behind it (car, goat, gift, key, cake, ball, empty, or any short word). |
| close | `{"close": "doors.2"}` | Closes it again. |
| flip | `{"flip": "coins.0", "to": "T"}` | Flips a coin (H or T) or a face-down card (`to` = what the card shows). |
| set | `{"set": "dice.0", "value": 6}` | Changes an item's value (die face, number, box text). |
| strike | `{"strike": "m1"}` | Red line through text, maths or an item (a wrong answer). |
| mark | `{"mark": "doors.1", "as": "check"}` | Green tick (`check`) or red cross (`cross`) on an item. |
| dim / undim | `{"dim": "doors.2"}` | Fades an item back so others stand out. |
| hide | `{"hide": "t1"}` | Fades out one element or a whole row. |
| clear | `{"clear": true, "at": 0}` | Fades out everything (start a new part). |
| arrow | `{"arrow": "a1", "from": "doors.0", "to": "doors.1", "label": "switch?", "color": "blue"}` | Curved arrow under two items. |
| bracket | `{"bracket": "b1", "over": ["doors.1", "doors.2"], "label": "2/3", "color": "blue"}` | Brace under (or `"below": false` above) items, with a label (fractions allowed). |
| move | `{"move": "b1", "over": ["doors.1"]}` | Slides a bracket to new items. |
| sticker | `{"sticker": "s1", "value": "BREAKS", "x": 730, "slot": 700, "color": "red", "size": "l"}` | Bold word with a dark outline that pops in. Sizes: s, m, l, xl, xxl. Optional `sub` (small word under it). The main way to put words on a challenge. |
| count | `{"count": "s1", "from": 1, "to": 100, "dur": 3}` | Makes a sticker's number run up or down. |
| zoom | `{"zoom": "doors.1", "scale": 1.5}` then `{"zoom": "out"}` | Moves the camera in on an item, a tower (add `"floor"`) or a point [x, y]; stickers and captions stay still. Always zoom out again. |
| countdown | `{"countdown": 3, "x": 540, "y": 1100}` | Big 3, 2, 1, about 330 px tall. Takes that many seconds, so the beat needs a pause of about 2. |
| tower | `{"tower": "t", "floors": 100, "x": 300, "top": 640, "bottom": 1240}` | Tall building with numbered floors. `fill` colours floors: `{"fill": "t", "from": 63, "to": 100, "color": "red"}`; `unfill` clears; `level` puts a labelled line at a floor: `{"level": "t", "floor": 63, "label": "highest safe floor"}`. |
| egg | `{"egg": "e1", "tower": "t", "spot": 1}` | An egg beside a tower. `{"lift": "e1", "floor": 50}` raises it, `{"drop": "e1", "breaks": true}` drops it. |
| world | `{"world": "cave-dark", "at": 0.8}` | Cross-fades to another world mid video (see Worlds). |
| put | `{"put": "w", "type": "wolf", "x": 180, "slot": 1010, "size": "s"}` | Places ONE item anywhere, id `w`. Takes the same options as a row item. Best for characters and props in a world. |
| go | `{"go": ["boat", "w"], "dx": 420, "dur": 1.2}` | Moves items. Use `dx`/`dy` to shift, or `x` + `slot` for a target. Characters walk while moving. |
| link | `{"link": "l1", "from": "bottles.4", "to": "mice.0", "color": "orange"}` | Coloured line from the bottom of one item to the top of another. |
| choices | `{"choices": "ch", "slot": 430, "items": ["Amy", "Ben", "Cara", "Nobody can tell"]}` | A, B, C, D answer cards, 128 px each, from `slot` down. 2 to 4 short items. Fills x 100 to 980, so clear the stage first. |
| pick | `{"pick": "ch", "n": "C", "color": "green"}` | Marks one card. Explainer only. Use color red for a ruled out card. |
| pile | `{"pile": "c", "count": 100, "heads": 10, "x": 540, "slot": 1100, "coin": 15}` | Pile of loose coins (gold = heads, blue = tails). `split`: `{"split": "c", "take": 50, "heads": 4, "rest_x": 310, "x": 770}` moves `take` coins (with that many heads) into a second pile. `turn`: `{"turn": "c", "group": 1}` flips every coin of the second pile. `merge` joins them again. |
| follow | `{"follow": true}` | The whole beat becomes the IQ Growth "follow for more puzzles" card. Use once, right after the twist. |

Re-using an id replaces the old element (it fades out).

## Item types

door (`label`, `hidden`), cup (`label`, `hidden`), car, goat, gift, key, cake, ball, coin (`value` H or T), die (`value` 1-6),
card (`value` text like "A" or "7", `"faceup": false` to start face down), person (`color`), box (`value` text or maths), number (`value`),
egg, bat, machine (its gear turns), tag (price tag, `value` like "$1.10"), earth (globe with a rope round it, `value` 0 = rope tight, 1 = rope floating; change it with `set`),
lake (lily pads cover a share of it, `value` 0 to 1; change it with `set`), dot, check, cross, blank (empty space). earth and lake are big (420 px), so give them a row of their own. 

Illustrated props (filled, they look good in every world): actor (a full person, 340 px tall at size m; `look`: explorer, farmer, guard, detective, grandpa, girl, boy, woman, man; `value`: "worried", "asleep" or "blindfold"; `sub` = name under the feet), bottle (`value` = text on it, `color`), mouse (`badge` = number on its side, `value` "asleep"), pill (`color`; `value` "split" = cut in two, "half" = one half), torch, boat, wolf, farmgoat, cabbage, bulb (`value` 1 = on), switch (`value` 1 = on), jug (`value` = how full, 0 to 1, animate with `set`), scale (`value` -1 left side heavy, 0 level, 1 right side heavy; 560 px wide), hat, trophy, snail (`value` "up" = climbing), well (`value` = depth in metres, 620 px tall with metre marks, bottom is 0), grid (`value` 4 = a 4 by 4 grid, 560 px), note (paper with short text, 300 px wide), piece (solid coin, `value` H or T), bar (solid block with a word or amount on it, 110 px tall; with `put` give its width as `"w": 420`; line bars up side by side to show amounts as pieces that can be taken away, matched or shared). Only use item types listed here.

Sizes at m (width x height): actor 170x340, bottle 100x200, mouse 220x120, pill 150x66, torch 90x170, boat 300x110, wolf 220x180, farmgoat 200x170, cabbage 120x120, bulb 170x230, switch 110x170, jug 230x300, scale 560x420, trophy 170x210, snail 150x100, well 230x620, grid 560x560, note 300x110. For `put`, size may also be a number (0.8).

Any item can have `label` (above), `sub` (small text below) and `color`.

## Worlds

Set `"world"` at the top level of a plan to paint a scene instead of the plain navy screen. Pick the one that fits the story, and use the same world in both parts. Leave it out for pure maths, where the plain screen is clearer.

- `dusk`: hills at sunset. `night`: moonlit hills. Characters stand with their centre at y 1070 (size m).
- `cave`: torch-lit cave, `cave-dark`: the same with the light gone. Characters at y 1070.
- `river`: grass banks on the left (x 0 to 335) and right (x 745 to 1080), water between. Things on a bank stand with their feet at y 1100 (an actor at size s has its centre at 1000, animals at size s at 1050). The banks are narrow, so use size s for the person and xs for animals and cabbage, spread out so none overlap. A boat floats at y 1150 and moves between x 400 and x 680.
- `bridge`: night, a rope bridge from x 330 to x 750 between two cliffs. Feet at y 1100, so an actor at size s has its centre at 1000.
- `room`: a room with a floor and rug, for suspects, switches and doors. Characters at y 1070.
- `table`: a player behind a card table, `table-blindfold`: the same player blindfolded. Their head is at y 370 to 620, so keep words above y 340. Things go on the felt, y 900 to 1300.

Characters are 340 px tall at size m and 220 at size s. Give each one about 200 px of width. Never cover a face with words.

## Colours

white, dim, yellow (the viewer's choice), blue (the alternative), green (correct / win), red (wrong / lose), pink, orange.

## Story shape that works

1. Set the scene in 2 to 3 beats, drawing as you go.
2. Ask the question, then pause about 1.4 s.
3. Show the tempting answer, then strike it.
4. Reveal the surprising true answer.
5. `follow` beat.
6. Explain why, step by step, with highlights, brackets and maths. Show every case when it helps.
7. End with a short summary line, then a question for the comments.

## The two parts of every puzzle

Each puzzle is two videos. The **challenge** posts first and never gives the answer. The **explainer** posts exactly 24 hours later.

### Challenge look (`"style": "bold"`)

- Extra keys: `"hook": {"title": ["2 EGGS", "100 FLOORS"], "sub": "fewest drops?"}` (1 or 2 lines, at most 12 characters each), `"hook_beats": 2`, `"follow_text": "Answer drops tomorrow"`.
- The hook fills y 180 to 490 for the first 2 beats, so draw between y 560 and 1290 then. After that y 260 to 1290 is free.
- Captions appear word by word at y 1400. Put nothing below y 1300.
- Use stickers for words, not `text`. Keep x between 200 and 800 for stickers so phone buttons do not cover them.
- The first beat's drawing must already be there when the video starts: give its actions negative times such as `"at": -0.6`.
- Pauses are short: 0.1 to 0.4, except the countdown beat (about 2).

## Mini mysteries (Detective Ivy)

A job with a `"cast"` is a story. `render/story.py` turns each line into staging, close-ups, speech bubbles and a voice per character, so the script only says who speaks and what happens. The keys and rules are in `prompts/story_system.txt`, and `jobs/story_cake.json` is a full example.

Props made for stories: birthday (cake), stool, shade (lights out), bubble, party, umbrella, necklace, book, painting, clock, sundial, cat, oldcoin, coins. Worlds: kitchen, museum, library, train, train-tunnel. Any beat in any video may also set `"voice"` (a Kokoro voice), and `"caption": false` hides the captions for that line.
