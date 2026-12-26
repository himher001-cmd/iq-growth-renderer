# IQ Growth puzzle kit

A puzzle job is JSON:

```
{"id": "PZL-002", "kind": "puzzle", "title": "The birthday puzzle",
 "beats": [{"say": "one narration sentence", "pause": 0.6, "do": [ ...actions ]}, ...]}
```

- One beat = one spoken sentence (6 to 18 words). Its actions start when the sentence starts.
- `pause` = seconds of silence after the sentence (0.4 to 1.6). Use about 1.4 after the big question so viewers can think.
- Each action may have `"at"`: seconds after the sentence starts. Without it, actions in a beat start 0.3 s, 0.65 s, 1.0 s... apart.
- The whole video must stay under 85 seconds: about 14 to 20 beats.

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
| follow | `{"follow": true}` | The whole beat becomes the IQ Growth "follow for more puzzles" card. Use once, right after the twist. |

Re-using an id replaces the old element (it fades out).

## Item types

door (`label`, `hidden`), cup (`label`, `hidden`), car, goat, gift, key, cake, ball, coin (`value` H or T), die (`value` 1-6),
card (`value` text like "A" or "7", `"faceup": false` to start face down), person (`color`), box (`value` text or maths), number (`value`),
dot, check, cross, blank (empty space). Any item can have `label` (above), `sub` (small text below) and `color`.

## Colours

white, dim, yellow (the viewer's choice), blue (the alternative), green (correct / win), red (wrong / lose), pink, orange.

## Story shape that works

1. Set the scene in 2 to 3 beats, drawing as you go.
2. Ask the question, then pause about 1.4 s.
3. Show the answer most people give, then strike it.
4. Reveal the surprising true answer.
5. `follow` beat.
6. Explain why, step by step, with highlights, brackets and maths. Show every case when it helps.
7. End with a short summary line, then a question for the comments.
