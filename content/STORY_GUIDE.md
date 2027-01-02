# How to make a new Detective Ivy story

A story has 2 or 3 parts of about 3 minutes. Each part is a script, `jobs/<name>_<part>.py`, that prints `jobs/<name>_<part>.json`.
Copy the way `jobs/night_train_3.py` is built: it uses `jobs/stage_kit.py` (N = narrator, S = someone speaks, on/enter, walk, act, feel, hold, shot, wide, show, away, place).

## The owner's rules
- The characters act out the story. They walk, turn, point, hide, grab and fall, and their movement matches the words. Never leave them sitting or standing through a scene.
- People never pop in or out of a shot. They walk in and walk off, or the picture cuts to a new place.
- Every scene must connect to the one before it. If a line, object or joke is not needed for the story, leave it out. No loose teasers at the end.
- The mystery is a bit of a challenge, never obvious. The clue is fair: viewers can see or hear it before the countdown. Give the first suspect a decoy, and make sure the decoy has an explanation, so only one answer is right.
- Blind test the mystery before drawing: give the script up to the countdown to fresh readers who have not seen the answer. About 20 to 50 in 100 should solve it.
- Explanations never skip a step. Every part ends its own mystery. The last part answers every open question.
- A picture must show exactly what the words say. Never use a stand in for an object.
- Original characters, places and plots only. Nothing from films, books or real people. Family friendly, no gore.
- No dashes in any words people read. Say "follow" in the script; the YouTube version changes it to "subscribe" by itself.
- Vary the place and the kind of mystery from story to story. The narrator is the default voice, Ivy is af_bella.

## Steps
1. Read `content/stories.json` so the new story is different from the old ones.
2. Write all the parts, then blind test and fix.
3. Draw what is missing: places in `render/worlds.py`, people and poses in `render/people.py`. Use new names, and never change what an old name draws.
4. `pip install -r render/requirements.txt`, get the voice model (see `.github/workflows/render.yml`) and set `KOKORO_DIR`.
5. `python render/long_story.py stills jobs/x.json /tmp/s --youtube` and look at every sheet. It must say `skipped []`. Check overlaps, cut off people, hidden objects, and that each movement fits the words.
6. Choose the teaser's last line (`stop`): a cliffhanger, with the teaser at most 86 seconds. Test it with `python render/long_story.py teaser jobs/x.json /tmp/t.mp4 --stop="..."`.
7. Add the story to the end of `content/stories.json` with new IDs (`PZL-STORY-02-1` and so on), commit and push to main.

That is all. The n8n workflow "IQG 7. Stories, light and math" reads that file every morning, and renders the new parts. Emmanuel sees them in the Saturday morning review (IQG 9) with the rest of the week. A story starts posting once all its parts are approved, one part a day.
To remake a part after a change, set its Status to `Redo` in the question bank.

Math pictures: `python render/math_pictures.py 90` adds new ones until there are 90 in total. The old ones never change.
