# Writing narration that is lively to listen to

Read this before writing any beats file. The voice reads exactly what you write, so the liveliness has to
be in the words and the rhythm. These rules come from Grant Sanderson's own advice (Summer of Math
Exposition talks and judging criteria: motivation, clarity, novelty, memorability) and from how his
narration is written.

## The genre: thinking it through together
Not a lecture, not a textbook read aloud. The narrator is discovering the idea with the viewer: "you and I",
"let's", "notice that...". The viewer should feel they could have found it themselves.
Banned textbook voice: "In this video we will...", "It can be shown that...", "We now define...",
"Recall that...", "Note that...". Say what you would say to a friend at a whiteboard instead.

## Structure that pulls the viewer along
- **Why care, within 30 seconds.** Open with the question or a small puzzle, not with background. Keep the
  intro tight: give only the setup the question needs.
- **Concrete before abstract.** A tiny example first (two 2-state machines, the word `0110`), so the general
  pattern is already sitting there when you name it.
- **Definitions feel discovered.** Before a definition, make the viewer want it: what goes wrong without it,
  what else it could have been. Then: "So here's what we'll call..."
- **Let the viewer commit.** Ask a real question and give it a moment ([pause 0.5]): "Which one do you think
  accepts more words? Take a guess." Then answer it. Questions are the main way to keep attention.
- **Suspense before a reveal.** Name the obstacle, let it hurt a little ("And here's the problem: we have to
  pick one machine before we've seen the word."), then reveal the trick.
- **Signposts and micro-recaps.** "So far, two machines and one word. Here's where it gets interesting." Short,
  every few beats, never a long summary.
- **One memorable moment per video**: a picture or phrase the viewer will remember the idea by ("the machine
  doesn't choose, it guesses").

## Rhythm (what makes it sound alive)
- **Vary sentence length on purpose.** A longer, winding sentence that carries the explanation, then a
  short one that lands it. "That's it. That's the whole trick." Monotone = every sentence the same length.
- **Reveals get ceremony**: "And this, right here, is the product construction."
- **Small honest reactions and asides**: "which, honestly, is a little surprising", "and yes, this really
  works", "it sounds like cheating, but it isn't". One or two per minute, never forced jokes.
- **Vivid contrast words**: "comically easy" vs "genuinely hard", "the machine has no memory at all".
- **Questions end with a question mark** (Kokoro raises the tone), exclamations are rare and real.
- **Don't rush.** A key step gets its own beat. Speed comes from cutting filler, not from cramming.

## Pace changes per beat
Start a beat with `[faster]` or `[slower]` to read that whole beat a little faster (x1.12) or slower (x0.92).
- `[faster]`: routine steps ("it reads a one, moves to q one, reads a zero..."), quick asides, recaps of
  what the viewer already knows, listing cases.
- no tag: normal explanation.
- `[slower]`: the key idea, a definition being built, the reveal, the final takeaway.
Mix them: a run of normal beats, a quick `[faster]` walk-through, a `[slower]` reveal. Never tag every beat,
and never two `[slower]` beats in a row (it drags). The tag must be the first thing in the beat.

## Example: the same beat, flat vs lively
Flat: "We now construct an automaton for the union. The states are pairs of states. A pair is accepting if one
of its components is accepting."

Lively: "So how do we build one machine for the union? Here's the trick: we don't pick a machine at all. We
run both of them at once, side by side." → then `[slower]` "Each state of the new machine is a pair: where the
first machine is, and where the second one is. That's it. That's the whole idea."
