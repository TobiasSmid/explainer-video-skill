"""Words on screen, for any subject: definition cards, recap panels, checklists, callouts, split screens,
typewriter text, quotes, highlighted key words."""
from manim import *
from .style import *


def term_card(term, definition, color=KEY_COL, width=7.5, font_size=32):
    """A boxed definition: the term on top in color, the definition below (a string or a list of lines)."""
    lines = [definition] if isinstance(definition, str) else list(definition)
    body = VGroup(*[Tex(l, font_size=font_size) for l in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
    head = Tex(term, font_size=font_size + 8, color=color)
    content = VGroup(head, body).arrange(DOWN, aligned_edge=LEFT, buff=0.25)
    if content.width > width - 0.6:
        content.scale_to_fit_width(width - 0.6)
    box = RoundedRectangle(corner_radius=0.15, width=max(width, content.width + 0.6), height=content.height + 0.6,
                           stroke_color=color, stroke_width=2, fill_color=color, fill_opacity=0.06)
    content.move_to(box)
    return VGroup(box, content)


class RecapPanel(VGroup):
    """A small panel in a corner that collects the key facts as the video finds them.
    recap = RecapPanel("So far").to_corner(UR); self.play(FadeIn(recap)); recap.add_fact(self, r"$A \\cup B$ regular")"""

    def __init__(self, title="So far", font_size=26, color=GREY_B):
        super().__init__()
        self.fs = font_size
        self.title = Tex(title, font_size=font_size + 2, color=color)
        self.rule = Line(LEFT, RIGHT, color=color, stroke_width=1.5).match_width(self.title).next_to(self.title, DOWN, buff=0.08)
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


def typewriter(scene, text, font_size=30, color=WHITE, time_per_char=0.04, font="Monospace"):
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
