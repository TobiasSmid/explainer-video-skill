---
name: explainer-video
description: Make narrated, animated explainer videos in the style of 3Blue1Brown (3b1b) with Manim and a Kokoro text-to-speech voice that runs locally. Use when the user asks for an explainer or explanation video of any topic: a course topic in any subject (math, computer science, physics, biology, economics, history...) or anything they are curious about, optionally from material they name (slides, notes, a PDF). Big topics are split into a series of videos automatically. Use instead of generic video skills for such requests.
---

# 3b1b-style explainer videos with voiceover

The user says something like "make a video about X" (optionally "use lecture 4 / my notes / this PDF").
You deliver finished 720p MP4s with 3Blue1Brown-style animation, a narrated voiceover, subtitles and chapters.
- No length limit: a video is as long as its material needs. Cover everything; never cut content to hit a length.
- Every video is self-contained: it makes sense without the slides and without the other videos.
- Several topics become a series of smaller videos (section 2), and you make all of them.
- Do not stop to ask questions: decide, tell the user the plan, start right away. They can redirect any time.

Set up a task list if the session has one: find material, plan the split, set up tools, then one task per
video (script, scene, draft + check, final render, deliver). Give a time estimate: per minute of finished
video about 25 s of narration, 10 s of draft and 15 s of final render (2 cores), plus writing time.
When making more than one video, ALWAYS use the pipeline of section 9: the user starts watching video 1
while the next ones are still being made.

Cheap and fast (measured; keep it): never retype code that exists as a file (setup copies it, project
uploads use `local_path`); start narration in the background as soon as a beats file exists; never poll with
`sleep`, wait with one command that returns when the job ends; one draft, one look, one final render.

Reference files, read only when needed (they sit in `references/` next to this file):
- `references/catalog.md`: the animation library by subject and by what you want to show (text, math, data,
  CS, physics, chemistry, biology, history, economics, 3D). Read it before planning a video's visuals.
- `references/animation.md`: what makes animation feel alive, and a variety menu.
- `references/custom.md`: building any new animation from scratch, and previewing it before use.
- `references/helpers.md`: the core scene helpers (narration, timing, layout, automata) with examples.
- `references/script.md`: writing lively narration and pace tags.
- `references/voice.md`: how the voice works; fixing a flagged word; LISTEN flags; changing the voice.

## 1. Find the material
- If the user names material (lecture, slides, exercise sheet, attached file, working-folder file, project
  doc), use exactly that.
- The skill works for any subject; nothing in it is tied to one course. Examples below are only examples.
- If they only name a topic or course, look for their material first: attached files, project docs, the
  working folder, any connected file store (e.g. Google Drive: search the topic keywords). Prefer the newest
  version of a handout ("-v2").
- No material anywhere: use your own knowledge in standard textbook notation, and say so in the plan.
- Extract the key ideas in the material's own terms: definitions, notation, theorems, mechanisms, processes,
  arguments, examples, and the material's own worked examples. Be correct; re-verify every example you invent
  (work it out by hand: trace the algorithm, compute the numbers, check the dates and facts).

## 2. Detect topics and plan the split (no questions)
List the material's topics in its order: every definition cluster, theorem, construction, proof technique and
worked example (track internally where each comes from; never show slide numbers or page ranges).
- One narrow topic (up to roughly 12 minutes): one video.
- The user asks for one big video: one video with a chapter per topic, in the material's order.
- Otherwise a series of self-contained videos of roughly 5-15 minutes: one central idea each, titled by the
  question it answers ("Why is A ∪ B regular?", "Why does ice float?"); an idea stays with its argument and worked example;
  each video briefly (re)introduces every definition and notation it uses; ~140 spoken words per minute.
- The order is always the material's order. Never reorder, never shorten a video to make it arrive sooner.
- Send the plan (with SendUserMessage where the session has it) and start ALL videos immediately: a numbered
  list (**title**, one line on what it covers, ~N min), the total length, and how delivery works: "I'm making
  all N now, in this order, in a pipeline: while one video renders, I write the next. Video 1 arrives in about
  X min; after that a new one roughly every Y min, each sent the moment it's done."
- If the user changes the plan ("merge 2 and 3", "skip 5"), adjust and keep going.

A series shares one working folder ($EX), one scene file per video (`01_union.py`, ...), numbered outputs
(`01_union_construction.mp4`), the same colors and notation throughout.

## 3. Set up the workspace
Everything runs locally: Claude's cloud workspace (Linux; Hugging Face is blocked there, GitHub and pip work)
or the user's computer in Claude Code. No account or API key. The code ships in `${CLAUDE_SKILL_DIR}/scripts`
(if that still shows a placeholder, use the `scripts` folder in this skill's base directory). Never retype it.

Work in a folder `explainer` inside the session's working directory (cloud: usually /home/claude/explainer),
called $EX here: write the absolute path in every command (shell variables do not persist). Not in ~ in the
cloud: files there cannot be uploaded to a project by path.

Right after reading the material, start setup in the background:
```bash
mkdir -p $EX && cd $EX && bash "${CLAUDE_SKILL_DIR}/scripts/setup.sh" > setup.log 2>&1; echo "EXIT $?" >> setup.log
```
It copies the code into $EX, installs what is missing at the tested versions (LaTeX, ffmpeg, sox by apt;
Python packages by pip) and downloads the Kokoro model and the listen-back recognizer into $EX/models
(~580 MB; about a minute the first time, seconds after). setup.log ends with SETUP OK and EXIT 0. Also look for:
- `VENV <path>`: start every later command with `export PATH=<path>:$PATH;`.
- `MISSING ...`: system packages it may not install (it never uses sudo); show the user the command, rerun later.
- `KEPT <file>`: $EX holds a changed copy of a code file, left alone.
- `NO LISTEN`: the recognizer could not be downloaded; everything else works.

## 4. Write the script (3b1b style)
One beats file per video, `beats_01_union.py`, holding one dictionary, one entry per narration block in order:
`BEATS = {"setup": "Suppose A and B are regular languages. ...", "question": "Is A ∪ B regular too?", ...}`.
As soon as it is written, start the narration in the background and go on to the scene:
```bash
cd $EX && python3 prenarrate.py beats_01_union > narr_01.log 2>&1; echo "EXIT $?" >> narr_01.log
```
narr_01.log lists every beat's length and bookmark times (`@u 3.4s`), then `LISTEN` lines: stretches the
recognizer heard differently from the script (`said 'xyz', heard 'size'`). Fix each one before the final
render: reword the beat or follow references/voice.md, then run prenarrate again (it only re-makes changed
beats). Run one prenarrate at a time.

Structure of each video or chapter (roughly 10-25 beats), for any subject:
1. Hook: the question or puzzle, plainly, after only the setup it needs.
2. A small concrete example or case the viewer can hold in their head.
3. The obstacle: why it is not obvious, what goes wrong with the naive idea.
4. The key idea, in steps, revealed with a little ceremony.
5. Run the example through it step by step, with success and failure visible.
6. The general/formal version in the material's own notation or terms, built up piece by piece.
7. Conditions, caveats, exceptions.
8. Why it works: the argument, mechanism or evidence (each case or direction).
9. Conclusion tied back to the question; optionally one related idea worth exploring next.
(Example, automata: hook "Is A ∪ B regular?", example two small DFAs, key idea "run both at once". Example,
biology: hook "Where does a tree's mass come from?", example one leaf, key idea "it's mostly air".)
Not every topic needs every step (a history topic has no formal definition); never skip proofs, examples,
arguments or caveats the material has for that video. Several ideas in one video:
chapters, each starting with `title_card`.

Exercises: only work out exercises with official solutions, following them. Before each answer: show it,
say "pause the video and try it", hold ~3 s. Tell the user (not the video) which exercises were left out.

Self-contained: never mention slides, "the lecture", "last time" or "the previous video"; introduce every
definition and notation the video uses.

Voice: lively and curious, thinking it through with the viewer ("you and I", "let's"), never a textbook read
aloud. Read references/script.md before writing beats. In short: why-care in the first 30 s; concrete before
abstract; questions the viewer can answer before you do; suspense before each reveal; vary sentence length (a
long sentence, then a short one that lands it); one or two honest asides per minute; pace tags per beat
(`[faster]` for routine steps and recaps, `[slower]` for the key idea and reveals). The narration carries the
explanation; the screen shows objects and formulas, no walls of text.

Writing for the voice (it reads exactly what you write; each beat is one Kokoro reading):
- Every beat has 2-5 sentences. Never a beat of one short sentence: Kokoro rushes very short input. Join it
  with the beat before or after (use a bookmark if an animation must wait for it).
- Math as on slides: "A ∪ B", "ε-transition", "q₀", "Σ*", "aⁿbⁿ", "a^{n+1}", "|w| ≥ p", "w^R", "δ(q, a)",
  "q′", "⊇", "Γ". The normalizer turns them into words.
- Capital letters are read as letter names; "D sub A" or "D_A" both work. Letter strings: "xyz" and "xy^iz"
  are spelled; for anything else use backticks: `abba`, `0110`.
- The lowercase letter a: write it where the article is impossible ("an a", "every a it reads", "a b c",
  formulas) or in backticks. Never start a sentence with the article "A"; use "One ...", "This ...".
- Punctuation sets the pauses: Kokoro pauses after every sentence and briefly at commas, so short sentences
  give a calm rhythm. A question mark on real questions. `[pause 0.3]` adds one more sentence-length pause
  (the number is ignored), e.g. before a reveal. No ellipses. Never add audio tricks to change the voice:
  references/voice.md says why.
- Bookmarks for exact timing: `... we take the <bookmark mark='u'/>union ...` (section 5).

## 5. Build the manim scene
Pick visuals from references/catalog.md for this topic. Nothing there fits, or a better picture comes to mind?
Build it from scratch (references/custom.md): sketch it in a tiny scene, `python3 preview.py sketch.py Sketch`,
look at previews/Sketch.png, then use it. A 3D chapter extends `Explainer3D` instead of `Explainer`.
Read references/animation.md and references/helpers.md first: show the process (let things run, move,
morph and build up), vary the animations (animation.md has a menu; never the same move beat after beat),
land changes on words with bookmarks, guide the eye with focus() and highlights. One file per video in $EX, one scene class per chapter (renders stay
restartable), every class extends `Explainer`:
```python
from explainer_lib import *
from beats_01_union import BEATS as B

class UnionConstruction(Explainer):
    def construct(self):
        q = ctex(r"A \cup B \text{ regular?}", {"A": A_COL, "B": B_COL}, font_size=56)
        with self.say(B["question"]) as tr:      # one narration block; waits for the audio to finish
            self.play(Write(q), run_time=1.5)
            self.wait_until_bookmark("u")        # lands exactly on the bookmarked word
            self.play(Indicate(q), run_time=1)
```
Timing: everything inside a block must fit in `tr.duration` (see narr log); it includes the block's closing
pause, so do not add `self.wait()` between blocks. Prefer bookmarks over guessing; `self.wait_to(tr, 0.7)`
waits for a fraction of the block. Animations 0.5-2 s; every beat gets at least one meaningful change.
Visual style: Selective V2, dark (references/helpers.md, "The look"): warm dark paper, ink text, one emerald
for the key idea, square boxes as `Frame`s with their title in the border, state as `dot_word`. One color per
object family across the series (A_COL, B_COL, KEY_COL for ε / the key idea, OK_COL success, BAD_COL failure,
NOTE_COL caveats); use these and the tokens, never a hex value. MathTex/ctex for formulas, Tex for prose,
font_size 34-56; Write/Create/GrowArrow to build up, Indicate/focus() to point, the "living" helpers (run_word, traverse, walk, swap,
trace_point, live_number) for anything that runs or changes, SurroundingRectangle to group, morph() for derivation steps, zoom_to() for detail, FadeOut
between sections. Subtitles are added automatically; keep important content above y = -2.6 (two subtitle lines fit below).

## 6. Draft render and check
```bash
cd $EX && until grep -q "^EXIT" narr_01.log; do sleep 3; done; timeout 900 manim -ql --frame_rate 5 --progress_bar none 01_union.py UnionConstruction > draft_01.log 2>&1; grep -E "^(LAYOUT|TIMING|SHEET)|Traceback|Error" draft_01.log
```
About 10 s per minute of video. It prints:
- LAYOUT: text overlapping text or running off the screen, with the time. Fix every one.
- SHEET: contact sheets in sheets/ with one numbered snapshot per narration block. Open every sheet with Read:
  look for leftover labels, boxes cutting through content, misaligned columns, crowded layouts, wrong colors.
- TIMING: animated seconds of the total. More than half animated: shorten long animations.
Also fix every LISTEN line from the narr log. Re-run until clean (seconds: audio and formulas are cached).

## 7. Final render and finishing
```bash
cd $EX && manim -r 1280,720 --frame_rate 24 --encoder-option preset=veryfast --max-inflight-encoders 4 --progress_bar none 01_union.py UnionConstruction > final_01.log 2>&1; echo "EXIT $?" >> final_01.log
```
About 15 s per minute of video (twice that while another heavy job runs). 1080p (`-r 1920,1080 --frame_rate
30`, nearly twice as slow) only when asked. Keep the encoder flags; never pass `--disable_caching`. Never run
more heavy jobs (renders, prenarrate) at once than `nproc` (2 in the cloud).
A single video under ~8 minutes: final in the foreground (timeout 600000 ms). Longer videos and every video of
a series: in the background; when there is nothing else to do, wait in one command (repeat if needed):
```bash
cd $EX && until grep -q "^EXIT" final_01.log; do sleep 5; done; tail -3 final_01.log
```
Then finish it: join the chapter scenes in order (or pass the single scene), with subtitles and chapters:
```bash
cd $EX && python3 finish.py 01_union_construction.mp4 media/videos/01_union/720p24/Intro.mp4 media/videos/01_union/720p24/Union.mp4
```
It prints `FINISHED ...` with the streams, subtitle lines and chapters, and writes `01_union_construction.srt`
next to it. Subtitles are a track players can switch on; `--burn` draws them into the picture (about 5 s per minute of
video; use it when the user wants to see subtitles in a player without a subtitle switch, like the chat preview). Grab one full-res frame from the middle and look at it.

## 8. Deliver
- Hand each finished video over at once (SendUserFile, display: render, where available; else the full path).
  Send the .srt along only if the user wants subtitles in a player that needs a separate file.
- In a claude.ai Project: save each scene and beats file with project_write and `local_path`
  (`claude/<name>.py`), never pasted content, plus a short series plan `claude/<course>-video-plan.md`
  (titles, topics, status) so later sessions can continue.
- Reply briefly: one line per video, that the listen-back check passed (or what it could not settle), and
  which exercises were left for them. They can flag any odd word by its second in the video.

## 9. Several videos: the pipeline (watch one while the next is made)
1. Right after the plan: setup in the background.
2. Strictly in the material's order. Video 1: beats -> prenarrate (background) -> scene -> draft -> check ->
   fix -> final render in the background. Don't start video 2's beats before video 1's final is running.
3. While video N renders, write video N+1's beats, start its prenarrate, write its scene and draft it; start
   its final as soon as the draft is clean.
4. At most `nproc` heavy jobs at once; if all slots are busy, keep writing instead of waiting.
5. Each time a final finishes: finish.py, check, deliver at once, one line to the user ("Video 2 of 5 is
   ready: <title>. Video 3 in about N min."), tick the task, start the next queued final. Deliver in order.
6. Do not end your turn while renders run or videos are queued (cloud background jobs stop a few minutes
   after a reply ends). Wait with the `until grep` command, not `sleep`. Never stop halfway to ask.
7. If the user writes in between ("how long left"), answer from the logs and keep going.
8. One big video: the same per chapter; send finished chapters as previews; finish.py joins them at the end.
9. Afterwards: update the series plan in the project (status: done); every scene and beats file saved there.
