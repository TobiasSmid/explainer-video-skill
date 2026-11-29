# Animations that feel alive (3b1b style)

Read this with references/helpers.md before writing a scene. The goal: the screen is never a slide. Things
are built, they move, they run, and the eye is always guided to what the narration is about.

## Principles
- **Show the process, not just the result.** If the topic has something that runs (a machine reading a word,
  a stack growing, a derivation step, a proof case), let it run on screen. `run_word()` does this for
  automata: a token travels each edge, the edge flashes, the state glows, the tape steps along.
- **Transform, don't replace.** When an idea becomes the next idea, morph it (`morph()`, `Transform`,
  `ReplacementTransform`, moving an object to its new place). FadeOut + FadeIn breaks the thread; use it only
  between sections.
- **Build things up in front of the viewer.** `Machine.build()` pops states in, draws arrows, then labels.
  Formulas grow piece by piece with `morph()`. Never let a finished diagram just appear.
- **Every narration beat changes something.** A beat where nothing moves for 10 s feels dead. At least one
  meaningful change per beat, landed on its word with a bookmark.
- **Land animations on words.** Bookmarks for every reveal (`wait_until_bookmark`), and `marks=` in
  `run_word()` so each step happens as the narrator says that symbol.
- **Guide the eye.** `focus(self, thing)` dims everything else (unfocus to undo). `Indicate`, `Circumscribe`
  and `Flash` point at things; `zoom_to()` moves in for detail.
- **Live values.** Labels that update as things run (the pair label in run_word, a counter with
  `DecimalNumber` + `ValueTracker`, `always_redraw` for anything that follows a moving object).
- **Success and failure are visible.** Green flash on accept (OK_COL), a shake and red on reject (BAD_COL).
- **Let the viewer predict.** Before a run, ask "where will it end up?" in the narration, hold the picture
  ([pause 0.5]), then run it.
- **Keep it calm.** One thing moves at a time unless the point is that things move together (lockstep runs).
  Animations 0.5-2 s; holds between them are fine as long as each beat has its moment.

## Patterns per topic
- Automata / constructions: `Machine` for each machine, `run_word()` on example words (an accepted and a
  rejected one), several machines in lockstep for product/union/intersection constructions, a live
  pair label for the combined state.
- NFAs: run with several tokens (one per branch, your own `token()`s), fade the dead branches out.
- Pumping lemma: `cells()` + `segments()` for x y z, then animate pumping by copying the y cells in with
  `TransformFromCopy` and showing the word leaving the language.
- PDAs / Turing machines: `Stack` / `Tape` updated step by step in time with the narration.
- Proofs with cases: one visual per case, built from the previous one, with `focus()` on the case at hand.
- Formulas: build with `morph()` steps; color the same object the same everywhere (ctex colors).

## Cost
More motion renders slower (a still frame is about twice as fast as an animated one). Spend motion on the
moments that explain something (runs, constructions, reveals), not on decoration.
