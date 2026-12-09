"""Words on screen, for any subject: definition cards, recap panels, checklists, callouts, split screens,
typewriter text, quotes, highlighted key words."""
from manim import *
from .style import *


def term_card(term, definition, color=INK, width=7.5, font_size=32):
    """A definition in a frame: the term sits in the frame's top border, the definition inside
    (a string or a list of lines). Returns a Frame (.box, .title, .body)."""
    lines = [definition] if isinstance(definition, str) else list(definition)
    body = VGroup(*[Tex(l, font_size=font_size) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    if body.width > width - 0.8:
        body.scale_to_fit_width(width - 0.8)
    return Frame(body, title=term, width=max(width, body.width + 0.8), title_color=color)


TEXT_SCALE = 0.8


# ---- Selective V2 parts: words in the type scale, frames, dot-and-word states, meters, the stop ----
def words(text, kind="body", color=None, **kwargs):
    """Plain words (no TeX) in the design system's type: kind = display, title, heading, body, small,
    label (bold, for names of things) or data (Geist Mono, for numbers, times, counts, codes)."""
    weight = BOLD if kind in ("display", "title", "heading", "label") else NORMAL
    color = color or (INK_MUTED if kind in ("small", "data") else INK)
    size = kwargs.pop("font_size", TYPE[kind]) * TEXT_SCALE  # Text sets larger than Tex at the same size
    return Text(text, font=MONO if kind == "data" else SANS, font_size=size,
                weight=weight, color=color, **kwargs)


def _in_border(mob, at, pad=0.14):
    """mob centred on a border line at `at`, with a paper-colored gap behind it that cuts the line."""
    mob.move_to(at)
    gap = Rectangle(width=mob.width + 2 * pad, height=mob.height + 0.08, stroke_width=0,
                    fill_color=PAPER, fill_opacity=1).move_to(mob)
    return VGroup(gap, mob)


class Frame(VGroup):
    """The one container of the design system: a square box with a thin line_strong border and no fill.
    Its title sits in the top border on the left, up to a few facts (a count, a dot_word, a meter) in the
    top border on the right; the inside is content only.

        f = Frame(ctex(r"A \cup B"), title="Union", data="2 machines").to_edge(LEFT)
        self.play(Create(f.box), FadeIn(f.chrome), FadeIn(f.body))      # or simply FadeIn(f)

    The frame is drawn around `content` where it stands (so a Machine keeps its paths); move the frame after.
    title: TeX text (math allowed) or a mobject; data: a string (set as data type) or a mobject.
    Give width/height to make several frames the same size. Don't put a frame inside a frame inside a frame."""

    def __init__(self, content=None, title=None, data=None, width=None, height=None, pad=0.45,
                 color=LINE_STRONG, title_color=INK, stroke_width=2):
        super().__init__()
        body = content if content is not None else VGroup()
        w = width or max(body.width + 2 * pad, 2.5)
        h = height or max(body.height + 2 * pad + 0.1, 1.0)
        self.box = Rectangle(width=w, height=h, stroke_color=color, stroke_width=stroke_width, fill_opacity=0)
        if content is not None:  # the frame is drawn around the content where it stands
            self.box.move_to(body).shift(UP * 0.05)
        self.body, self.chrome = body, VGroup()
        top_left, top_right = self.box.get_corner(UL), self.box.get_corner(UR)
        if title is not None:
            t = title if isinstance(title, Mobject) else Tex(r"\textbf{" + title + "}", font_size=TYPE["label"],
                                                             color=title_color)
            self.title = t
            self.chrome.add(_in_border(t, top_left + RIGHT * (0.35 + t.width / 2)))
        self.data_slot = VGroup()
        if data is not None:
            self.data_slot = self._data(data)
            self.chrome.add(self.data_slot)
        self.add(self.box, self.chrome, body)

    def _data(self, data):
        d = data if isinstance(data, Mobject) else words(data, "data")
        self.data = d
        return _in_border(d, self.box.get_corner(UR) + LEFT * (0.35 + d.width / 2))

    def set_data(self, data, run_time=0.6):
        """Animation: replace the facts in the top border, e.g. with the verdict once a run is over:
        self.play(fa.set_data(dot_word("Accepted", OK_COL, font_size=TYPE["data"])))"""
        old, new = self.data_slot, self._data(data)
        self.chrome.remove(old)
        self.chrome.add(new)
        self.data_slot = new
        return AnimationGroup(FadeOut(old, shift=UP * 0.15), FadeIn(new, shift=UP * 0.15), run_time=run_time)


def dot_word(word, color=ACCENT, ring=False, font_size=None):
    """A state as the design system shows it: a small dot in a meaning color and a plain word in ink
    ("Accepted" with OK_COL, "Rejected" with BAD_COL, "Idle" with ring=True). Never a colored word alone."""
    t = words(word, "body", font_size=font_size or TYPE["body"]) if isinstance(word, str) else word
    r = 0.075 * t.height / 0.25 if t.height else 0.08
    r = min(max(r, 0.06), 0.11)
    d = (Circle(radius=r, stroke_color=color, stroke_width=2.5) if ring
         else Dot(radius=r, color=color))
    return VGroup(d, t).arrange(RIGHT, buff=0.14)


class Meter(VGroup):
    """Progress or capacity as a row of dots: filled for what is done, rings for what is not.
    m = Meter(5, 2); self.play(m.fill_to(4))"""

    def __init__(self, total, filled=0, color=ACCENT, radius=0.08, buff=0.12):
        super().__init__()
        self.color = color
        for k in range(total):
            self.add(Dot(radius=radius, color=color if k < filled else PAPER)
                     .set_stroke(color if k < filled else LINE_STRONG, width=2))
        self.arrange(RIGHT, buff=buff)

    def fill_to(self, n, run_time=0.6):
        return AnimationGroup(*[d.animate.set_fill(self.color if k < n else PAPER).set_stroke(
            self.color if k < n else LINE_STRONG) for k, d in enumerate(self)], lag_ratio=0.1, run_time=run_time)


def with_stop(title, color=ACCENT):
    """A title followed by the round emerald stop, as page titles end in the design system. Use it once
    per chapter title, nowhere else."""
    h = title.height
    dot = Dot(radius=max(0.055, min(0.11, h * 0.09)), color=color)
    dot.next_to(title, RIGHT, buff=h * 0.08).align_to(title, DOWN)
    return VGroup(title, dot)


def group_heading(text, width=4.0, color=INK_MUTED):
    """A heading for part of a frame or panel: label type and a thin rule after it."""
    t = Tex(r"\textbf{" + text + "}", font_size=TYPE["label"] - 2, color=color)
    rule = Line(ORIGIN, RIGHT * max(width - t.width - 0.2, 0.3), color=LINE_STRONG, stroke_width=1.5)
    return VGroup(t, rule).arrange(RIGHT, buff=0.2)


class RecapPanel(VGroup):
    """A small panel in a corner that collects the key facts as the video finds them.
    recap = RecapPanel("So far").to_corner(UR); self.play(FadeIn(recap)); recap.add_fact(self, r"$A \\cup B$ regular")"""

    def __init__(self, title="So far", font_size=26, color=INK_MUTED):
        super().__init__()
        self.fs = font_size
        self.title = Tex(r"\textbf{" + title + "}", font_size=font_size + 2, color=color)
        self.rule = Line(LEFT, RIGHT, color=LINE_STRONG, stroke_width=1.5).match_width(self.title).next_to(self.title, DOWN, buff=0.08)
        self.facts = VGroup()
        self.add(self.title, self.rule, self.facts)

    def add_fact(self, scene, tex, color=WHITE, run_time=0.6):
        item = Tex(r"$\bullet$\ " + tex, font_size=self.fs, color=color)
        last = self.facts[-1] if len(self.facts) else self.rule
        item.next_to(last, DOWN, aligned_edge=LEFT, buff=0.12)
        if not len(self.facts):
            item.align_to(self.title, LEFT)
        self.facts.add(item)
        over_x = self.get_right()[0] - (config.frame_width / 2 - 0.25)
        over_y = (-config.frame_height / 2 + 0.25) - self.get_bottom()[1]
        fix = LEFT * max(over_x, 0) + UP * max(over_y, 0)
        if np.linalg.norm(fix) > 0:   # keep the whole panel on screen as it grows
            item.shift(fix)
            scene.play(VGroup(self.title, self.rule, *self.facts[:-1]).animate.shift(fix), run_time=0.3)
        scene.play(FadeIn(item, shift=LEFT * 0.3), run_time=run_time)
        return item


def bullets(items, font_size=32, buff=0.25):
    """Left-aligned bullet list (a VGroup of rows); reveal with reveal()."""
    return VGroup(*[Tex(r"$\bullet$\ " + s, font_size=font_size) for s in items]).arrange(DOWN, aligned_edge=LEFT, buff=buff)


def reveal(scene, mobs, marks=None, shift=RIGHT * 0.3, run_time=0.6):
    """Show the mobjects one by one, each on its bookmark (marks) or right after each other."""
    for k, m in enumerate(mobs):
        if marks and k < len(marks) and marks[k]:
            scene.wait_until_bookmark(marks[k])
        scene.play(FadeIn(m, shift=shift), run_time=run_time)


class Checklist(VGroup):
    """Items with an empty box each; tick(scene, i) draws a check (or a cross with ok=False).
    Proof cases, requirements, steps done."""

    def __init__(self, items, font_size=32, buff=0.3):
        super().__init__()
        self.rows = VGroup()
        for s in items:
            box = Square(0.38, stroke_width=2, color=GREY_B)
            self.rows.add(VGroup(box, Tex(s, font_size=font_size)).arrange(RIGHT, buff=0.25))
        self.rows.arrange(DOWN, aligned_edge=LEFT, buff=buff)
        self.add(self.rows)

    def tick(self, scene, i, ok=True, run_time=0.5):
        box = self.rows[i][0]
        c, s = box.get_center(), box.width / 2
        if ok:
            mark = VMobject(color=OK_COL, stroke_width=6).set_points_as_corners(
                [c + np.array([-0.6 * s, 0, 0]), c + np.array([-0.15 * s, -0.55 * s, 0]), c + np.array([0.75 * s, 0.7 * s, 0])])
        else:
            mark = Cross(box, stroke_color=BAD_COL, stroke_width=5, scale_factor=0.7)
        self.rows[i].add(mark)
        scene.play(Create(mark), self.rows[i][1].animate.set_color(OK_COL if ok else BAD_COL), run_time=run_time)


def callout(target, text, direction=UR, color=KEY_COL, font_size=30, distance=1.2):
    """A label with an arrow pointing at `target` ("this is the key step"). Show it with show_callout()."""
    lab = Tex(text, font_size=font_size, color=color).next_to(target, direction, buff=distance)
    start = lab.get_critical_point(-np.sign(direction))
    end = target.get_critical_point(np.sign(direction))
    arrow = Arrow(start, end, buff=0.1, color=color, stroke_width=3, max_tip_length_to_length_ratio=0.25)
    return VGroup(lab, arrow)


def show_callout(scene, c, run_time=0.8):
    scene.play(FadeIn(c[0], shift=-c[1].get_vector() * 0.1), GrowArrow(c[1]), run_time=run_time)


def split_screen(left_title, right_title, color=GREY_B, font_size=36):
    """Two panels side by side (compare two methods, before/after, case 1 vs case 2).
    Returns (frame_group, left_center, right_center): put your content at the two centers."""
    div = DashedLine(UP * 3.3, DOWN * 2.4, color=color, stroke_width=2)
    lt = Tex(left_title, font_size=font_size).move_to([-3.55, 3.1, 0])
    rt = Tex(right_title, font_size=font_size).move_to([3.55, 3.1, 0])
    return VGroup(div, lt, rt), np.array([-3.55, 0.3, 0]), np.array([3.55, 0.3, 0])


def key_text(text, colors, font_size=36):
    """Prose with key words colored: key_text("Energy is conserved", {"Energy": KEY_COL}).
    Point at a word later with emphasize(scene, t, "Energy")."""
    return Tex(text, substrings_to_isolate=list(colors), tex_to_color_map=dict(colors), font_size=font_size)


def emphasize(scene, tex, key, color=KEY_COL, run_time=0.8):
    part = tex.get_part_by_tex(key)
    scene.play(Indicate(part, color=color, scale_factor=1.2), run_time=run_time)
    scene.play(Create(Underline(part, color=color, buff=0.05)), run_time=0.4)


def typewriter(scene, text, font_size=30, color=WHITE, time_per_char=0.04, font=MONO):
    """Text typed out letter by letter (commands, messages, code-like text). Returns the Text."""
    t = Text(text, font_size=font_size, color=color, font=font)
    scene.play(AddTextLetterByLetter(t, time_per_char=time_per_char))
    return t


def quote_card(text, who, font_size=34, color=GREY_B):
    """A quotation with its source, for history, philosophy, literature."""
    q = Tex(r"``" + text + r"''", font_size=font_size)
    if q.width > 10:
        q.scale_to_fit_width(10)
    w = Tex(r"--- " + who, font_size=font_size - 6, color=color).next_to(q, DOWN, buff=0.3).align_to(q, RIGHT)
    bar = Line(UP, DOWN, color=KEY_COL, stroke_width=4).match_height(VGroup(q, w)).next_to(VGroup(q, w), LEFT, buff=0.3)
    return VGroup(bar, q, w)
