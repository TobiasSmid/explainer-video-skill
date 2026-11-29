# Explainer Video

A Claude plugin that turns course material into narrated, animated explainer videos in the style of 3Blue1Brown.
Claude writes the script, animates it with [Manim](https://www.manim.community/) and narrates it with
[Kokoro](https://github.com/thewh1teagle/kokoro-onnx), a text-to-speech voice that runs locally. You get
finished 720p MP4 files with subtitles and chapters.

It is made for studying. Point it at a lecture, a set of slides or just a topic, and it explains the
definitions, constructions and proofs in the notation of your course. A big topic becomes a series of short
videos, and each one is delivered as soon as it is done, while the next is being made.

## Install

In the Claude app or on claude.ai:

1. Open **Customize > Plugins**.
2. Choose **Add > Add marketplace** and enter `TobiasSmid/explainer-video-skill`.
3. Add the **Explainer Video** plugin that now appears.
4. Turn on **Sync automatically** for this marketplace. You then get every update by yourself. Without it,
   use **Check for updates** now and then.

In Claude Code (2.1.275 or later):

```
/plugin install explainer-video --marketplace TobiasSmid/explainer-video-skill
```

The plugin has no version number: every change that is pushed to this repository is a new version.

## Using it

Ask Claude for a video, for example:

- "Make an explainer video about the union construction for regular languages."
- "Make videos of lecture 4, use the attached slides."
- `/explainer-video:explainer-video the pumping lemma, from my notes`

Claude reads the material, tells you the plan (which videos, and how long each one is) and starts right away.
You can change the plan at any time ("merge 2 and 3", "skip 5", "one long video instead").

The computing part takes about one minute per minute of video, measured on the 2 cores of Claude's cloud
workspace. The time Claude needs to write the script and the animation comes on top of that. The first video
of a session takes a few minutes longer, because the tools are installed first.

Claude cannot hear the narration, so a local speech recognizer listens back to it and flags words that came
out wrong, which Claude fixes before the final render. If a word still sounds wrong, tell Claude which word,
and it fixes the pronunciation.

## What is in the plugin

| Path | What it is |
|---|---|
| `skills/explainer-video/SKILL.md` | The instructions Claude follows: finding the material, planning the series, writing the script, building, checking and rendering the video. |
| `skills/explainer-video/references/` | Details Claude reads only when needed: the animation catalog, the scene helpers, the voice and the script style. |
| `skills/explainer-video/scripts/setup.sh` | Sets up a working folder: copies the code below into it, installs the tools at tested versions and downloads the models. Safe to run again. |
| `skills/explainer-video/scripts/speech_text.py` | The narration voice: plain Kokoro in one reading per block, with its own speed and pause settings; this file only prepares the text (math notation, pronunciation) and reports when every word is spoken. All settings are at the top. |
| `skills/explainer-video/scripts/kokoro_service.py` | Connects that voice to manim-voiceover, caches the audio and reports word timings, so animations can land on a word. |
| `skills/explainer-video/scripts/prenarrate.py` | Generates the narration of a script ahead of the render, prints the length of each part and its bookmarks, and runs the listen-back check. |
| `skills/explainer-video/scripts/listen.py` | The listen-back check: transcribes the narration and reports words that sound different from the script. |
| `skills/explainer-video/scripts/explainer_lib.py` | Scene base class (word-timed subtitles, chapters, camera), an automatic layout check, contact sheets of the draft, and helpers for formulas, automata, tapes, stacks, strings, tables and sets. |
| `skills/explainer-video/scripts/kit/` | The animation library, one module per area: text and layout, math (calculus, algebra, geometry, linear algebra), data and probability, computer science, physics, chemistry, processes/biology/history/economics, and 3D. Listed by subject in `references/catalog.md`. |
| `skills/explainer-video/scripts/finish.py` | Joins the rendered scenes into the final MP4 with a subtitle track and chapters. |
| `setup.sh` | Sets up a clone of this repository in place, for use without the plugin system. |

## Requirements

The plugin needs a Claude session that can run code and install packages. It is built for and tested in
Claude's cloud workspace (Linux, Python 3.13), where setup installs everything by itself. It was also tested
as a normal user, without root, on Linux, which is how Claude Code runs on your own machine. There, setup puts
the Python packages into a virtualenv in the working folder. If LaTeX or ffmpeg is missing, it tells you what
to install yourself, because it never uses sudo. macOS and Windows are untested.

Setup installs exactly the tested versions: manim 0.22.1, manim-voiceover 0.4.0, kokoro-onnx 0.6.1,
onnxruntime 1.29.0, misaki 0.7.4, spaCy 3.8.18, sherpa-onnx 2.0.3. A new release of any of them cannot break the
plugin; updating them is a deliberate change in `setup.sh`.

## What setup installs and downloads

`setup.sh` runs once per working folder. It fetches the following, and nothing else:

- With apt, only when it runs as root on Debian or Ubuntu (as in Claude's cloud workspace):
  `libpango1.0-dev pkg-config dvisvgm texlive-latex-extra texlive-fonts-recommended sox espeak-ng ffmpeg`.
- With pip, from PyPI, at pinned versions: `manim`, `manim-voiceover`, `kokoro-onnx`, `onnxruntime`, `soundfile`,
  `num2words`, `spacy`, `misaki`, `sherpa-onnx`.
- The spaCy English model `en_core_web_sm` 3.8.0, from the
  [spacy-models release](https://github.com/explosion/spacy-models/releases/tag/en_core_web_sm-3.8.0) on GitHub.
- The Kokoro v1.0 model (about 325 MB), from this repository's own
  [release](https://github.com/TobiasSmid/explainer-video-skill/releases/tag/kokoro-model), so it keeps working
  even if the original goes away; the original
  [kokoro-onnx release](https://github.com/thewh1teagle/kokoro-onnx/releases/tag/model-files-v1.1) is the fallback.
  Same file either way, checked against a SHA-256 checksum written in the script.
- The narration voice is not downloaded: `narrator.npz` (0.5 MB) ships with the plugin.
- The Moonshine base speech recognizer for the listen-back check (about 250 MB), from the
  [sherpa-onnx release](https://github.com/k2-fsa/sherpa-onnx/releases/tag/asr-models) on GitHub, also checked
  against a SHA-256 checksum. Without it, everything else still works.

Where the Python packages go: system-wide when setup runs as root (that is meant for a disposable container),
otherwise into the virtualenv that is active, or into a new `.venv` in the working folder.

## Data and privacy

- The narration is made on the machine where Claude runs the skill. The plugin does not send your material,
  scripts, audio or video to any service. It has no telemetry, no account and no API key.
- Only setup uses the network, for the downloads listed above. Setup also turns off Manim's own check for a
  newer version on PyPI, so making a video needs no network.
- Claude reads the material you point it to. If you only name a topic, the skill tells Claude to look for your
  material in attached files, the working folder, the Claude Project and file connectors you have connected,
  such as Google Drive.
- If the session is attached to a Claude Project, the skill tells Claude to save the scripts and scene files of
  your videos to that Project, so that a later session can continue the series. The videos themselves are
  given to you in the conversation, or as files in the working folder.
- The voice is Kokoro's stock am_liam voice (see below); no real person's voice.

## Changing the voice

There is one voice, `narrator.npz`: Kokoro's stock am_liam voice, unmodified, at Kokoro speed 0.80. Speed and pauses are Kokoro's own settings at the top of `speech_text.py`, and
mispronounced words go into `CUSTOM`. Ask Claude for a change ("a bit slower"); see
`skills/explainer-video/references/voice.md` for what is safe to change and what broke the voice before. A change
holds for the session you make it in. Only the owner of this repository can make a change permanent, by
pushing it here; everyone who installed the plugin then gets it at their next sync.

## Credits and license

MIT, see [LICENSE](LICENSE).

This project is not affiliated with or endorsed by 3Blue1Brown. It builds on
[Manim Community](https://www.manim.community/) (MIT), [manim-voiceover](https://github.com/ManimCommunity/manim-voiceover) (MIT),
[kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT) with the Kokoro-82M model (Apache 2.0),
[misaki](https://github.com/hexgrad/misaki) (Apache 2.0), [spaCy](https://spacy.io/) (MIT), and
[sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (Apache 2.0) with the Moonshine model (MIT). None of them is
included in this repository; setup downloads them.
