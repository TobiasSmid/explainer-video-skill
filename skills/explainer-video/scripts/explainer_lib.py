"""Shared building blocks for explainer scenes: narration, subtitles, chapters, colors, text layout,
layout check, camera, and helpers for automata, formulas, tapes, stacks, strings, tables and sets."""
import json
import re
from contextlib import contextmanager
from pathlib import Path

from manim import *
from manim_voiceover import VoiceoverScene
from manim_voiceover.helper import remove_bookmarks
from PIL import Image, ImageDraw, ImageFont

from kokoro_service import KokoroService
from speech_text import PAUSE

# One color per object family, the same in every video of a series (defined in kit/style.py).
from kit.style import *

CAPTION_CHARS = 64  # longest subtitle line


def caption_text(text: str) -> str:
    """What a viewer reads: no bookmarks, pause markers, pronunciation markup or spelling backticks."""
    text = PAUSE.sub(" ", remove_bookmarks(text))
    text = re.sub(r"\[([^\]]+)\]\(/[^)]*/\)", r"\1", text).replace("`", "")
    return " ".join(text.split())


class _Narrated(VoiceoverScene):
    """Narration, subtitles, chapters, layout check and contact sheets; shared by Explainer and Explainer3D.

        with self.say(B["hook"]) as tr:     # one narration block; it waits for the audio to finish
            self.play(Write(title), run_time=1.5)
            self.wait_until_bookmark("u")   # hold until the word after <bookmark mark='u'/> is spoken
            self.play(Indicate(title))
            self.wait_to(tr, 0.8)           # or: hold until 80% of the block has played

    A still picture renders about twice as fast as an animated one, so hold stills between short
    animations. In the 5 fps draft every block ends with a layout check (log lines starting with
    LAYOUT) and a snapshot; the snapshots are saved as numbered contact sheets (lines starting with
    SHEET), and a TIMING line says how many seconds are animated. Subtitles follow the words
    exactly, and title_card() marks a chapter; finish.py puts both into the final MP4.
    """

    def setup(self):
        super().setup()
        self.set_speech_service(KokoroService(), create_subcaption=False)  # say() makes word-timed ones
        self.animated, self._seen, self._shots, self.chapters = 0.0, set(), [], []

    @contextmanager
    def say(self, text):
        with self.voiceover(text=text) as tr:
            self._captions(tr)
            yield tr
        if config.frame_rate <= 10:
            layout_check(self)
            self._shots.append((" ".join(caption_text(text).split()[:4]),
                                Image.fromarray(self.renderer.get_frame()).convert("RGB")))

    def _captions(self, tr):
        """Subtitles for one block, cut at sentence and comma ends, each shown while it is spoken."""
        if config.save_last_frame:
            return
        script = remove_bookmarks(tr.data["input_text"])
        bounds = sorted((b["text_offset"], b["audio_offset"] / 10_000_000) for b in tr.data.get("word_boundaries") or [])
        if len(bounds) < 2:
            self.add_subcaption(caption_text(script), duration=tr.duration)
            return
        at = dict(bounds)
        words = [(m.start(), m.group()) for m in re.finditer(r"\S+", PAUSE.sub(lambda m: " " * len(m.group()), script))]
        lines, cur = [], []
        for off, w in words:
            cur.append((off, w))
            text = caption_text(" ".join(x for _, x in cur))
            if w[-1] in ".?!" or (w[-1] in ",;:" and len(text) > CAPTION_CHARS * 0.6) or len(text) >= CAPTION_CHARS:
                lines.append(cur)
                cur = []
        if cur:
            lines.append(cur)
        merged = []  # a short tail ("either one.") goes back onto the line before it
        for line in lines:
            short = len(caption_text(" ".join(w for _, w in line))) < 16
            prev_open = merged and merged[-1][-1][1][-1] not in ".?!"
            if short and prev_open and len(caption_text(" ".join(w for _, w in merged[-1] + line))) <= CAPTION_CHARS + 20:
                merged[-1] = merged[-1] + line
            else:
                merged.append(line)
        lines = merged
        speech_end = bounds[-1][1]
        starts = [at.get(line[0][0], None) for line in lines]
        for i, line in enumerate(lines):
            t0 = starts[i] if starts[i] is not None else (starts[i - 1] if i else 0.0)
            t1 = next((s for s in starts[i + 1:] if s is not None), speech_end)
            if t1 - t0 > 0.05:
                self.add_subcaption(caption_text(" ".join(w for _, w in line)), duration=t1 - t0 - 0.02, offset=t0)

    def wait_to(self, tr, frac):
        """Wait until `frac` (0-1) of the current narration block has played."""
        self.wait(max(tr.start_t + tr.duration * frac - self.renderer.time, 1 / config.frame_rate))

    def play(self, *args, **kwargs):
        before = self.renderer.time
        super().play(*args, **kwargs)
        if not all(isinstance(a, Wait) for a in args):
            self.animated += self.renderer.time - before

    def tear_down(self):
        print(f"TIMING {type(self).__name__}: animated {self.animated:.0f}s of {self.renderer.time:.0f}s", flush=True)
        for n in range(0, len(self._shots), 16):       # contact sheets: 4 x 4 snapshots, one per block
            sheet = Image.new("RGB", (1920, 1080))
            for i, (label, shot) in enumerate(self._shots[n:n + 16]):
                tile = shot.resize((480, 270))
                ImageDraw.Draw(tile).text((6, 4), f"{n + i + 1}: {label}", fill=(255, 220, 0), font=ImageFont.load_default(18))
                sheet.paste(tile, (i % 4 * 480, i // 4 * 270))
            path = Path("sheets") / f"{type(self).__name__}_{n // 16 + 1:02d}.png"
            path.parent.mkdir(exist_ok=True)
            sheet.save(path)
            print(f"SHEET {path}", flush=True)
        if self.chapters and not config.save_last_frame:  # read by finish.py
            movie = Path(self.renderer.file_writer.movie_file_path)
            movie.parent.mkdir(parents=True, exist_ok=True)
            movie.with_suffix(".chapters.json").write_text(json.dumps(self.chapters))
        super().tear_down()


class Explainer(_Narrated, MovingCameraScene):
    """Base class for every 2D scene (all of the above, plus a movable camera: zoom_to, zoom_reset)."""


class Explainer3D(_Narrated, ThreeDScene):
    """Base class for a 3D chapter: self.set_camera_orientation(phi=65 * DEGREES, theta=-45 * DEGREES),
    ThreeDAxes, surface(), turn_camera(self). Text that must stay flat on screen: self.add_fixed_in_frame_mobjects(t)."""


def _texts(mobs):
    out = []
    for m in mobs:
        if isinstance(m, (SingleStringMathTex, Text)):
            if m.family_members_with_points():
                out.append(m)
        else:
            out += _texts(m.submobjects)
    return out


def layout_check(scene):
    """Print text that is partly off-screen or that overlaps other text (each problem once)."""
    frame = scene.camera.frame if hasattr(scene.camera, "frame") else None
    cx, cy = (frame.get_center()[:2] if frame is not None else (0, 0))
    fw = (frame.width if frame is not None else config.frame_width) / 2
    fh = (frame.height if frame is not None else config.frame_height) / 2
    name = lambda m: repr((getattr(m, "tex_string", None) or getattr(m, "text", ""))[:32])
    box = lambda m: (m.get_left()[0], m.get_right()[0], m.get_bottom()[1], m.get_top()[1])
    texts = [(m, box(m)) for m in _texts(scene.mobjects)]
    found = []
    for i, (m, (l, r, b, t)) in enumerate(texts):
        if l < cx - fw or r > cx + fw or b < cy - fh or t > cy + fh:
            found.append(f"off-screen: {name(m)}")
        for n, (l2, r2, b2, t2) in texts[i + 1:]:
            w, h = min(r, r2) - max(l, l2), min(t, t2) - max(b, b2)
            if w > 0 and h > 0 and w * h > 0.2 * min((r - l) * (t - b), (r2 - l2) * (t2 - b2)):
                found.append(f"overlap: {name(m)} and {name(n)}")
    for msg in found:
        if msg not in scene._seen:
            scene._seen.add(msg)
            print(f"LAYOUT t={scene.renderer.time:.0f}s {msg}", flush=True)


# ---- Text layout ----
_TEX_PLAIN = {r"\cup": "∪", r"\cap": "∩", r"\Sigma": "Σ", r"\varepsilon": "ε", r"\epsilon": "ε",
              r"\delta": "δ", r"\subseteq": "⊆", r"\supseteq": "⊇", r"\in": "∈", r"\to": "→",
              r"\emptyset": "∅", r"\times": "×", r"\circ": "∘", r"\leq": "≤", r"\geq": "≥", r"\neq": "≠",
              r"\Gamma": "Γ", r"\lambda": "λ", r"\vdash": "⊢", r"\mathbb{N}": "ℕ", r"\setminus": "∖"}


def plain(tex: str) -> str:
    """TeX -> readable text for chapter names: $A \\cup B$ -> A ∪ B."""
    for k, v in sorted(_TEX_PLAIN.items(), key=lambda kv: -len(kv[0])):
        tex = tex.replace(k, v)
    tex = re.sub(r"\\[A-Za-z]+\{([^{}]*)\}", r"\1", tex)  # \text{x}, \mathcal{A} -> x, A
    tex = re.sub(r"\\[A-Za-z]+|[${}]", "", tex).replace("_", "")
    return " ".join(tex.split())


def title_card(scene, text, sub=None, hold=1.0):
    """Chapter title in display type, ending in the emerald stop, with an optional muted line below:
    fade in, hold, fade out. Also marks a chapter for the final MP4."""
    if hasattr(scene, "chapters"):
        scene.chapters.append([plain(text), float(scene.renderer.time)])
    g = VGroup(with_stop(Tex(r"\textbf{" + text + "}", font_size=TYPE["display"])))
    if sub:
        g.add(Tex(sub, font_size=TYPE["body"], color=INK_MUTED))
    g.arrange(DOWN, buff=0.35, aligned_edge=LEFT).move_to(ORIGIN)
    scene.play(FadeIn(g, shift=UP * 0.3), run_time=0.8)
    scene.wait(hold)
    scene.play(FadeOut(g), run_time=0.6)


def para(*lines, font_size=34, color=WHITE, buff=0.12):
    """Left-aligned multi-line prose: one Tex per line (a multi-line Tex would center its lines)."""
    return VGroup(*[Tex(x, font_size=font_size, color=color) for x in lines]).arrange(DOWN, aligned_edge=LEFT, buff=buff)


def rows(pairs, font_size=40, gap=0.8, buff=0.32, note_color=GREY_B):
    """Two-column formulas. pairs = [(left_tex, right_tex or None), ...] -> VGroup with one row each;
    the right column is left-aligned at a shared x. Position the returned group as a whole."""
    lefts = [MathTex(left, font_size=font_size) for left, _ in pairs]
    VGroup(*lefts).arrange(DOWN, aligned_edge=LEFT, buff=buff)
    x = max(m.get_right()[0] for m in lefts) + gap
    out = VGroup()
    for left, (_, right) in zip(lefts, pairs):
        row = VGroup(left)
        if right:
            r = MathTex(right, font_size=font_size, color=note_color)
            row.add(r.move_to([x + r.width / 2, left.get_center()[1], 0]))
        out.add(row)
    return out


# ---- Formulas ----
def ctex(tex, colors=None, font_size=44, **kwargs):
    """MathTex with the series colors on pieces: ctex(r"A \\cup B", {"A": A_COL, "B": B_COL}).
    Every occurrence of a key is colored, also inside commands (\\mathcal{A}); lowercase keys are
    separate from uppercase ones. Use the same colors in morph() so a derivation keeps them."""
    return MathTex(tex, tex_to_color_map=dict(colors or {}), font_size=font_size, **kwargs)


def morph(scene, eq, tex, colors=None, run_time=1.2, **kwargs):
    """One step of a derivation: the pieces that stay the same glide into place, the rest fades.
    eq = morph(self, eq, r"...")  -> returns the new formula (already on screen, where eq was)."""
    new = ctex(tex, colors, font_size=kwargs.pop("font_size", eq.font_size if hasattr(eq, "font_size") else 44),
               **kwargs).move_to(eq)
    scene.play(TransformMatchingTex(eq, new), run_time=run_time)
    return new


# ---- Camera ----
def zoom_to(scene, mob, margin=1.6, run_time=1.2):
    """Move the camera onto `mob` (it then fills about 1/margin of the frame width)."""
    frame = scene.camera.frame
    scene.play(frame.animate.move_to(mob).set(width=max(mob.width * margin, mob.height * margin * 16 / 9)),
               run_time=run_time)


def zoom_reset(scene, run_time=1.0):
    scene.play(scene.camera.frame.animate.move_to(ORIGIN).set(width=config.frame_width), run_time=run_time)


# ---- Strings, tapes, stacks ----
def cells(symbols, size=0.7, color=GREY_B, font_size=40):
    """A row of boxes with one symbol each (a word, a tape). symbols: a string or a list of TeX strings.
    Returns a VGroup of cells; each cell is VGroup(square, symbol)."""
    syms = list(symbols)
    row = VGroup(*[VGroup(Square(size, color=color, stroke_width=2),
                          MathTex(s, font_size=font_size) if s.strip() else VMobject()) for s in syms])
    for c in row:
        c[1].move_to(c[0])
    return row.arrange(RIGHT, buff=0)


def segments(row, parts, direction=DOWN, buff=0.12):
    """Braces under parts of a cells() row, e.g. the pumping-lemma split w = xyz:
    segments(row, [(0, 2, "x", A_COL), (2, 4, "y", KEY_COL), (4, 7, "z", B_COL)])  (end exclusive).
    Colors the cells too. Returns a VGroup of (brace, label) pairs."""
    out = VGroup()
    for lo, hi, label, color in parts:
        part = VGroup(*row[lo:hi])
        for c in part:
            c[0].set_stroke(color, width=3)
            c[1].set_color(color)
        brace = Brace(part, direction, buff=buff, color=color)
        out.add(VGroup(brace, brace.get_tex(label).set_color(color)))
    return out


class Tape(VGroup):
    """Turing-machine tape with a head. tape = Tape("0110", blanks=2); tape.head_to(3) and
    tape.write(3, "1") return animations; tape.head is the head marker."""

    def __init__(self, symbols, blanks=1, size=0.7, head_color=KEY_COL, **kwargs):
        syms = [r"\sqcup"] * blanks + list(symbols) + [r"\sqcup"] * blanks
        self.row = cells(syms, size=size, **kwargs)
        self.offset, self.pos = blanks, 0
        self.head = Triangle(color=head_color, fill_opacity=1).scale(0.14).rotate(PI)
        super().__init__(self.row, self.head)
        self.head.next_to(self.row[self.offset], UP, buff=0.08)

    def head_to(self, i):
        self.pos = i
        return self.head.animate.next_to(self.row[self.offset + i], UP, buff=0.08)

    def write(self, i, sym, color=WHITE):
        cell = self.row[self.offset + i]
        return Transform(cell[1], MathTex(sym, font_size=40, color=color).move_to(cell[0]))


class Stack(VGroup):
    """PDA stack, top at the top. st = Stack(["\\$"]); self.play(st.push("a")); self.play(st.pop())."""

    def __init__(self, items=(), width=1.4, height=0.65, color=GREY_B, font_size=40):
        super().__init__()
        self.w, self.h, self.color, self.fs = width, height, color, font_size
        self.base = Line(LEFT * width / 2, RIGHT * width / 2, color=color)
        self.add(self.base)
        self.items = []
        for s in items:
            self._place(self._box(s))

    def _box(self, s):
        return VGroup(Rectangle(width=self.w, height=self.h, color=self.color, stroke_width=2),
                      MathTex(s, font_size=self.fs))

    def _place(self, box):
        top = self.items[-1] if self.items else self.base
        box.next_to(top, UP, buff=0)
        self.items.append(box)
        self.add(box)
        return box

    def push(self, s, color=WHITE):
        box = self._box(s)
        box[1].set_color(color)
        self._place(box)
        return FadeIn(box, shift=DOWN * 0.4)

    def pop(self):
        box = self.items.pop()
        self.remove(box)
        return FadeOut(box, shift=UP * 0.4)


# ---- Tables, sets, number lines ----
def grid(data, col_labels=None, row_labels=None, font_size=44, **kwargs):
    """A table of TeX entries (a transition table, a truth table, a DP table). data: list of rows.
    Returns a manim MathTable: grid.get_cell((r, c)) and grid.get_entries((r, c)) are 1-based."""
    t = MathTable([[str(x) for x in row] for row in data],
                  col_labels=[MathTex(c) for c in col_labels] if col_labels else None,
                  row_labels=[MathTex(r) for r in row_labels] if row_labels else None,
                  include_outer_lines=True, line_config={"stroke_width": 1.5, "color": GREY_B},
                  element_to_mobject_config={"font_size": font_size}, **kwargs)
    return t.scale_to_fit_height(min(t.height, 6.4))


def venn(labels=("A", "B"), colors=(A_COL, B_COL), radius=1.5, gap=1.6):
    """Two overlapping sets. Returns VGroup(a, b, label_a, label_b); use venn_region() to shade."""
    a = Circle(radius, color=colors[0]).shift(LEFT * gap / 2)
    b = Circle(radius, color=colors[1]).shift(RIGHT * gap / 2)
    la = MathTex(labels[0], color=colors[0]).next_to(a, UL, buff=-0.3)
    lb = MathTex(labels[1], color=colors[1]).next_to(b, UR, buff=-0.3)
    return VGroup(a, b, la, lb)


def venn_region(v, which="A&B", color=KEY_COL, opacity=0.45):
    """Shaded region of a venn(): "A&B", "A|B", "A-B" or "B-A"."""
    a, b = v[0], v[1]
    op = {"A&B": lambda: Intersection(a, b), "A|B": lambda: Union(a, b),
          "A-B": lambda: Difference(a, b), "B-A": lambda: Difference(b, a)}[which]()
    return op.set_fill(color, opacity).set_stroke(width=0)


def numline(lo, hi, step=1, length=10, **kwargs):
    """A number line with numbers; numline(0, 10).n2p(3) is the point for 3."""
    return NumberLine(x_range=[lo, hi, step], length=length, include_numbers=True,
                      font_size=28, color=GREY_B, **kwargs)


# ---- Automata (DFA / NFA / PDA-style diagrams) ----
R = 0.42  # state radius

def state(label, accepting=False, color=WHITE):
    g = VGroup(Circle(radius=R, color=color, stroke_width=3))
    if accepting:
        g.add(Circle(radius=R - 0.08, color=color, stroke_width=3))
    g.add(MathTex(label, font_size=36).set_z_index(6))  # stays readable when a token sits on the state
    return g

def _tipped(path, color, size=0.2):
    """The drawn arrow for a path: the curve itself plus a hand-placed head. (manim's add_tip reshapes a
    curved path to make room for the head, so the drawn loop no longer matched the path: labels placed
    against the path then sat on the drawn line.)"""
    end = path.get_end()
    d = normalize(end - path.point_from_proportion(0.97))
    base, side = end - d * size, rotate_vector(d, PI / 2) * size * 0.5
    head = Polygon(end, base + side, base - side, color=color, fill_opacity=1, stroke_width=0)
    keep = max(0.5, 1 - size * 0.7 / max(path.get_arc_length(), 1e-6))
    line = VMobject().pointwise_become_partial(path, 0, keep).set_stroke(color, width=3).set_fill(opacity=0)
    return VGroup(line, head)

def edge(s1, s2, angle=0.0, color=GREY_B):
    """Returns (path, arrow). angle>0 bends to the left of travel (s1->s2 rightward = arc on top).
    The arrow is drawn exactly along `path`; use `path` for MoveAlongPath."""
    d = normalize(s2.get_center() - s1.get_center())
    p1 = s1.get_center() + R * rotate_vector(d, angle / 2)
    p2 = s2.get_center() + R * rotate_vector(-d, -angle / 2)
    path = ArcBetweenPoints(p1, p2, angle=-angle) if angle else Line(p1, p2)
    return path, _tipped(path, color)

def loop(s, color=GREY_B, direction=UP):
    """A self-edge on the `direction` side of the state (UP, DOWN, LEFT, RIGHT or any vector)."""
    c, a = s.get_center(), angle_of_vector(direction)
    p1 = c + R * np.array([np.cos(a + 35 * DEGREES), np.sin(a + 35 * DEGREES), 0])
    p2 = c + R * np.array([np.cos(a - 35 * DEGREES), np.sin(a - 35 * DEGREES), 0])
    path = ArcBetweenPoints(p1, p2, angle=-1.5 * PI)
    return path, _tipped(path, color, size=0.18)

def _samples(mob, n=60):
    """Points along every curve in mob (for keeping labels clear of lines)."""
    pts = []
    for m in mob.family_members_with_points():
        if isinstance(m, Polygon):
            pts += list(m.get_vertices())
        else:
            pts += [m.point_from_proportion(x) for x in np.linspace(0, 1, n)]
    return np.array(pts) if pts else np.zeros((0, 3))

def clear_of(label, obstacles, direction, margin=0.07, step=0.04, tries=40):
    """Move `label` along `direction` until no line of `obstacles` (mobjects) passes through it."""
    pts = np.vstack([_samples(o) for o in obstacles]) if obstacles else np.zeros((0, 3))
    d = normalize(direction)
    for _ in range(tries):
        l, r = label.get_left()[0] - margin, label.get_right()[0] + margin
        b, tp = label.get_bottom()[1] - margin, label.get_top()[1] + margin
        if not len(pts) or not np.any((pts[:, 0] > l) & (pts[:, 0] < r) & (pts[:, 1] > b) & (pts[:, 1] < tp)):
            break
        label.shift(d * step)
    return label

def elabel(path, text, direction=UP, buff=0.12, color=WHITE, avoid=()):
    """An edge label next to the middle of `path`; also kept clear of the mobjects in `avoid`."""
    lab = MathTex(text, font_size=30, color=color).next_to(path.point_from_proportion(0.5), direction, buff=buff)
    return clear_of(lab, [path, *avoid], direction)

def start_arrow(s, length=0.8):
    end = s.get_left()
    return Arrow(end + LEFT * length, end, buff=0, stroke_width=3, max_tip_length_to_length_ratio=0.3)

def token(color):
    return Dot(radius=0.11, color=color).set_z_index(5)


# ---- Living automata: build a machine from its table, then let it run ----
class Machine(VGroup):
    """A whole DFA/NFA diagram from its table, laid out by you, drawn and run by the helper.

        m = Machine({"e": (-5, 1.5), "o": (-2, 1.5)},                 # state -> position
                    {("e", "1"): "o", ("o", "1"): "e", ("e", "0"): "e", ("o", "0"): "o"},
                    start="e", accept={"o"}, color=A_COL, labels={"e": r"q_e", "o": r"q_o"})
        m.build(self)                      # states pop in, arrows draw themselves, labels fade in
        ok = m.run(self, "0110", tape=row) # a token travels the edges, the state glows, the tape steps along

    Edges between the same two states share one arrow ("0,1"); opposite edges bend apart; a state's own
    edges become a loop above it, or below/beside it when other edges come in from above (or say where:
    loops={"q": DOWN}). Every label is pushed clear of every line. An NFA: give a set of targets, e.g. {("q", "a"): {"q", "r"}} (drawn,
    but run() follows the first target only; show branching with your own tokens).
    """

    def __init__(self, positions, delta, start, accept=(), color=WHITE, labels=None, font_size=30, loops=None):
        super().__init__()
        self.color, self.start, self.accept = color, start, set(accept)
        self.delta = {k: (v if isinstance(v, str) else sorted(v)[0]) for k, v in delta.items()}
        labels = labels or {}
        self.states = {q: state(labels.get(q, q), q in self.accept, color).move_to(np.array([*p, 0]))
                       for q, p in positions.items()}
        pairs = {}
        for (src, sym), dst in delta.items():
            for d in ([dst] if isinstance(dst, str) else sorted(dst)):
                pairs.setdefault((src, d), []).append(sym)
        self.paths, self.arrows, self.elabels = {}, VGroup(), VGroup()
        self.start_arrow = start_arrow(self.states[start], length=0.6).set_color(color)
        loops, places = dict(loops or {}), []
        for (src, dst), syms in pairs.items():  # edges between states first, so loops can avoid them
            if src == dst:
                continue
            s1, s2 = self.states[src], self.states[dst]
            path, arrow = edge(s1, s2, angle=0.5 if (dst, src) in pairs else 0.0)
            side = rotate_vector(normalize(s2.get_center() - s1.get_center()), PI / 2)  # arcs bulge this way
            self.paths[(src, dst)] = (path, arrow)
            places.append(((src, dst), ",".join(syms), path.point_from_proportion(0.5) + side * 0.22, side))
        for (src, dst), syms in pairs.items():
            if src != dst:
                continue
            s = self.states[src]
            path, arrow = loop(s, direction=loops.get(src, self._free_side(src, pairs, s)))
            out = normalize(path.point_from_proportion(0.5) - s.get_center())
            self.paths[(src, src)] = (path, arrow)
            places.append(((src, src), ",".join(syms), path.point_from_proportion(0.5) + out * 0.22, out))
        self.arrows.add(*[a for _, a in self.paths.values()])
        lines = [*self.arrows, self.start_arrow, *[st[0] for st in self.states.values()]]
        self.labels_of = {}
        for key, text, at, out in places:
            lab = clear_of(MathTex(text, font_size=font_size).move_to(at), lines, out)
            self.labels_of[key] = lab
            self.elabels.add(lab)
        self.add(*self.states.values(), self.arrows, self.elabels, self.start_arrow)

    def _free_side(self, q, pairs, s):
        """UP unless edges (or the start arrow) come in near the top; then the emptiest of the 4 sides."""
        dirs = [self.states[b if a == q else a].get_center() - s.get_center()
                for a, b in pairs if (a == q) != (b == q)]
        if q == self.start:
            dirs.append(LEFT)
        angles = [angle_of_vector(d) for d in dirs]
        gap = lambda side: min([abs((angle_of_vector(side) - a + PI) % TAU - PI) for a in angles] or [PI])
        if gap(UP) >= 60 * DEGREES:
            return UP
        return max([DOWN, RIGHT, LEFT, UP], key=gap)

    def build(self, scene, run_time=2.4):
        """Draw the machine: states pop in one by one, arrows draw themselves, labels fade in."""
        t = run_time / 3
        scene.play(LaggedStart(*[GrowFromCenter(s) for s in self.states.values()], lag_ratio=0.25), run_time=t)
        scene.play(GrowArrow(self.start_arrow), LaggedStart(*[Create(a) for a in self.arrows], lag_ratio=0.15),
                   run_time=t)
        scene.play(LaggedStart(*[FadeIn(l, shift=UP * 0.1) for l in self.elabels], lag_ratio=0.1), run_time=t)

    def glow(self, q, on=True):
        """Animation: fill state q with the machine's color (on) or empty it again (off)."""
        return self.states[q][0].animate.set_fill(self.color, opacity=0.35 if on else 0)

    def run(self, scene, word, tape=None, step=0.7, **kwargs):
        """Run one word; returns True if accepted. See run_word() for running machines side by side."""
        return run_word(scene, [self], word, tape=tape, step=step, **kwargs)[0]


def _trip(m, src, dst):
    """The path a token takes from the center of src to the center of dst, along the drawn edge."""
    path = m.paths[(src, dst)][0]
    trip = Line(m.states[src].get_center(), path.get_start())
    trip.append_vectorized_mobject(path.copy())
    trip.append_vectorized_mobject(Line(path.get_end(), m.states[dst].get_center()))
    return trip


def run_word(scene, machines, word, tape=None, step=0.7, pair=None, verdict=True, keep_tokens=False, marks=None):
    """Run several machines on the same word in lockstep: this is what makes a construction visible.

    Every step: the tape cell being read lights up, each machine's token travels its edge while the edge
    flashes, and the new state glows. `pair`: a mobject (e.g. ctex(r"(q_e, p)")) whose position gets a live
    label of the current states, `pair=(mob, fmt)` with fmt(states) -> TeX to choose the text. `verdict`:
    flash the accepting machines green and shake the rejecting ones at the end. `marks`: one bookmark name per
    symbol, so each step starts exactly when the narration says that symbol. Returns one bool per machine.
    A bright ring marks the current state of each machine and travels with its token; the label of each
    edge taken lights up as it is used. Tokens and rings fade out at the end unless keep_tokens (then they
    are in scene.tokens)."""
    cur = [m.start for m in machines]
    toks = [token(m.color).move_to(m.states[m.start]) for m in machines]
    # "you are here": a bright ring around the current state that travels with the token
    halos = [Circle(radius=R + 0.13, color=KEY_COL, stroke_width=5).move_to(m.states[m.start]).set_z_index(4)
             for m in machines]
    fmt, label = None, None
    if pair is not None:
        label, fmt = pair if isinstance(pair, tuple) else (pair, None)
        fmt = fmt or (lambda qs: "(" + ", ".join(qs) + ")")
    scene.play(*[FadeIn(t, scale=0.5) for t in toks], *[m.glow(q) for m, q in zip(machines, cur)],
               *[GrowFromCenter(h) for h in halos], run_time=0.4)
    if label is not None and label in scene.mobjects:
        live = label                     # the label is already on screen: it starts counting from there
    elif label is not None:
        live = MathTex(fmt(cur), font_size=getattr(label, "font_size", 44)).move_to(label)
        scene.play(FadeIn(live), run_time=0.3)
    for i, sym in enumerate(word):
        if marks and i < len(marks) and marks[i]:
            scene.wait_until_bookmark(marks[i])
        nxt = [m.delta[(q, sym)] for m, q in zip(machines, cur)]
        anims = []
        if tape is not None:
            cell = tape[i]
            anims += [cell[0].animate.set_stroke(KEY_COL, width=5), cell[1].animate.set_color(KEY_COL)]
            if i:
                anims += [tape[i - 1][0].animate.set_stroke(GREY_B, width=2), tape[i - 1][1].animate.set_color(GREY_C)]
        for m, t, h, q, n in zip(machines, toks, halos, cur, nxt):
            arrow = m.paths[(q, n)][1]
            lab = m.labels_of.get((q, n))
            if lab is not None:  # the label of the edge taken lights up: this is WHY it goes this way
                anims.append(Indicate(lab, color=KEY_COL, scale_factor=1.35))
            anims += [MoveAlongPath(t, _trip(m, q, n), rate_func=smooth),
                      MoveAlongPath(h, _trip(m, q, n), rate_func=smooth),
                      ShowPassingFlash(arrow.copy().set_stroke(m.color, width=7), time_width=0.6),
                      *([m.glow(q, False)] if q != n else []), m.glow(n)]
        scene.play(*anims, run_time=step)
        cur = nxt
        if label is not None:
            new = MathTex(fmt(cur), font_size=getattr(live, "font_size", 44)).move_to(live)
            scene.play(Transform(live, new), run_time=min(0.3, step / 2))
    if tape is not None and word:
        scene.play(tape[len(word) - 1][0].animate.set_stroke(GREY_B, width=2),
                   tape[len(word) - 1][1].animate.set_color(GREY_C), run_time=0.2)
    ok = [q in m.accept for m, q in zip(machines, cur)]
    if verdict:
        scene.play(*[Flash(m.states[q], color=OK_COL, flash_radius=R + 0.25) if good
                     else Wiggle(m.states[q], scale_value=1.1) for m, q, good in zip(machines, cur, ok)],
                   *[m.states[q][0].animate.set_stroke(OK_COL if good else BAD_COL) for m, q, good in zip(machines, cur, ok)],
                   run_time=0.8)
    if keep_tokens:
        scene.tokens = VGroup(*toks, *halos)
    else:
        scene.play(*[FadeOut(t) for t in toks], *[FadeOut(h) for h in halos], run_time=0.3)
    if label is not None:
        scene.pair_label = live  # the live label stays on screen; FadeOut(scene.pair_label) when done
    return ok


def reset(machines):
    """Animation list: empty the glowing states and give every state its own color back."""
    return [s[0].animate.set_fill(opacity=0).set_stroke(m.color) for m in machines for s in m.states.values()]


# ---- Attention: dim everything except what the narration is about ----
def focus(scene, *keep, amount=0.75, run_time=0.6):
    """Dim every other object on screen so the eye goes to `keep` (3b1b's favourite move).
    Call unfocus(scene) before changing the dimmed objects (it restores their saved state)."""
    keep_ids = {id(x) for k in keep for x in k.get_family()}
    scene._dimmed = [m for m in scene.mobjects if id(m) not in keep_ids
                     and not any(id(x) in keep_ids for x in m.get_family())]
    for m in scene._dimmed:
        m.save_state()
    if scene._dimmed:
        scene.play(*[m.animate.fade(amount) for m in scene._dimmed], run_time=run_time)


def unfocus(scene, run_time=0.6):
    dimmed = getattr(scene, "_dimmed", [])
    if dimmed:
        scene.play(*[Restore(m) for m in dimmed], run_time=run_time)
    scene._dimmed = []


# ---- General "living" helpers: any topic ----
def live_number(tracker, label=None, num_decimal_places=2, font_size=40, color=WHITE):
    """A number that always shows tracker's value (with an optional TeX label in front, e.g. "x ="):
    v = ValueTracker(0); n = live_number(v, "x =").to_corner(UR); self.add(n); self.play(v.animate.set_value(3))."""
    num = DecimalNumber(tracker.get_value(), num_decimal_places=num_decimal_places, font_size=font_size, color=color)
    num.add_updater(lambda m: m.set_value(tracker.get_value()))
    if label is None:
        return num
    lab = MathTex(label, font_size=font_size, color=color)
    return VGroup(lab, num).arrange(RIGHT, buff=0.15)  # .arrange keeps them side by side while the number changes


def trace_point(axes, f, tracker, color=KEY_COL, lines=True, tangent=False, tangent_len=2.5):
    """A dot riding on the graph of f at x = tracker (plus dashed lines to both axes, and optionally the
    tangent line). Returns a VGroup that redraws itself; animate tracker to move it."""
    def build():
        x = tracker.get_value()
        p = axes.c2p(x, f(x))
        g = VGroup(Dot(p, color=color, radius=0.08).set_z_index(5))
        if lines:
            g.add(DashedLine(axes.c2p(x, 0), p, color=color, stroke_width=2),
                  DashedLine(axes.c2p(0, f(x)), p, color=color, stroke_width=2))
        if tangent:
            h = 1e-4
            slope = (f(x + h) - f(x - h)) / (2 * h)
            d = normalize(axes.c2p(x + 1, f(x) + slope) - axes.c2p(x, f(x)))
            g.add(Line(p - d * tangent_len / 2, p + d * tangent_len / 2, color=color, stroke_width=3))
        return g
    return always_redraw(build)


def swap(scene, row, i, j, run_time=0.8, color=KEY_COL):
    """Swap the contents of cells i and j of a cells() row along arcs (sorting, permutations). The row's
    list order is swapped too, so row[i] keeps meaning 'the cell at position i'."""
    a, b = row[i][1], row[j][1]
    scene.play(a.animate.set_color(color), b.animate.set_color(color), run_time=0.2)
    scene.play(a.animate(path_arc=-PI / 2).move_to(row[j][0]), b.animate(path_arc=-PI / 2).move_to(row[i][0]),
               run_time=run_time)
    row[i].remove(a); row[j].remove(b)
    row[i].add(b); row[j].add(a)
    scene.play(a.animate.set_color(WHITE), b.animate.set_color(WHITE), run_time=0.2)


def node_graph(vertices, edges, layout="kamada_kawai", labels=True, directed=False, color=WHITE, **kwargs):
    """A graph or tree (networks, search, trees, dependencies) with readable labels:
    g = node_graph([1, 2, 3, 4], [(1, 2), (1, 3), (3, 4)], layout="tree", root_vertex=1).
    layout: "kamada_kawai", "circular", "tree" (pass root_vertex=...), or a dict {v: (x, y)}."""
    if isinstance(layout, dict):
        layout = {v: np.array([*p, 0]) for v, p in layout.items()}
    if labels is True:  # manim's own labels come out black on these vertices: make readable ones
        labels = {v: MathTex(str(v), font_size=30, color=WHITE).set_z_index(6) for v in vertices}
    cfg = {"layout": layout, "labels": labels,
           "vertex_config": {"radius": 0.3, "color": BLACK, "stroke_color": color, "stroke_width": 3, "fill_opacity": 1},
           "edge_config": {"stroke_color": GREY_B, "stroke_width": 3}}
    if layout == "tree" and "root_vertex" in kwargs:
        cfg["layout_config"] = {"root_vertex": kwargs.pop("root_vertex")}
    cfg.update(kwargs)
    return (DiGraph if directed else Graph)(vertices, edges, **cfg)


def traverse(scene, g, order, color=KEY_COL, step=0.6, marks=None, label_visits=False):
    """Visit vertices of a node_graph() in `order` (BFS, DFS, a path, an algorithm's steps): a token travels
    each edge used, the vertex lights up, and optionally gets its visit number. `marks`: one bookmark per
    visit, so each one lands on its word. Returns the token (FadeOut when done)."""
    tok = token(color).move_to(g.vertices[order[0]])
    nums = VGroup()
    for k, v in enumerate(order):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        anims = [g.vertices[v].animate.set_fill(color, opacity=0.35).set_stroke(color)]
        if k == 0:
            anims.append(FadeIn(tok, scale=0.5))
        else:
            u = order[k - 1]
            e = g.edges.get((u, v)) or g.edges.get((v, u))
            anims.append(MoveAlongPath(tok, Line(g.vertices[u].get_center(), g.vertices[v].get_center()),
                                       rate_func=smooth))
            if e is not None:
                anims.append(e.animate.set_stroke(color, width=5))
        if label_visits:
            n = MathTex(str(k + 1), font_size=26, color=color).next_to(g.vertices[v], UR, buff=0.02)
            nums.add(n)
            anims.append(FadeIn(n, scale=0.6))
        scene.play(*anims, run_time=step)
    scene.visit_numbers = nums
    return tok


def flowchart(steps, direction=RIGHT, width=2.6, font_size=28, color=GREY_B, buff=0.6):
    """Boxes with arrows between them for any process (a pipeline, a biological cycle, cause -> effect,
    the steps of an algorithm). steps: list of short texts. Returns VGroup(boxes, arrows); for a long list
    use direction=DOWN or two rows."""
    boxes = VGroup()
    for s in steps:
        t = Tex(s, font_size=font_size)
        if t.width > width - 0.3:
            t.scale_to_fit_width(width - 0.3)
        boxes.add(VGroup(Rectangle(width=width, height=max(0.9, t.height + 0.4),
                                          color=color, stroke_width=2), t))
    boxes.arrange(direction, buff=buff)
    arrows = VGroup(*[Arrow(a.get_edge_center(direction), b.get_edge_center(-direction), buff=0.08,
                            stroke_width=3, color=color, max_tip_length_to_length_ratio=0.35)
                      for a, b in zip(boxes, boxes[1:])])
    return VGroup(boxes, arrows)


def walk(scene, chart, color=KEY_COL, step=0.7, marks=None, upto=None):
    """Light up a flowchart() step by step: a pulse runs along each arrow, the next box lights up.
    `marks`: one bookmark per step. `upto`: stop after that many boxes."""
    boxes, arrows = chart
    n = len(boxes) if upto is None else upto
    for k in range(n):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        anims = [boxes[k][0].animate.set_stroke(color, width=4).set_fill(color, opacity=0.12)]
        if k:
            anims += [ShowPassingFlash(arrows[k - 1].copy().set_stroke(color, width=6), time_width=0.6),
                      boxes[k - 1][0].animate.set_stroke(GREY_B, width=2).set_fill(opacity=0)]
        scene.play(*anims, run_time=step)


# ---- The animation library (kit/): text, math, data, CS, physics, chemistry, processes, 3D ----
from kit import *  # noqa: E402  (references/catalog.md lists everything)
