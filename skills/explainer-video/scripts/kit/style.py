"""The look of every video: Selective V2, dark theme (the same design system as the study pages).

Colors are the design system's dark tokens. Every object family keeps one color across a series.
Words are set in Instrument Sans, numbers read as data in Geist Mono, formulas in LaTeX math.
Everything with an edge is square; dots are the one round shape; frames carry their title in the border.

Importing this module (explainer_lib does) sets the background, the default colors and the fonts, and
rebinds manim's color names (WHITE, BLUE, YELLOW, GREY_B...) to the nearest token, so older scenes and
helpers that name manim colors come out in the palette too."""
import shutil
from pathlib import Path

from manim import *

# ---- Tokens (Selective V2, dark) ----
PAPER = ManimColor("#171512")          # the ground of every frame
PAPER_RAISED = ManimColor("#1e1b17")   # something that floats over the picture
PAPER_SUNKEN = ManimColor("#100e0c")   # code blocks, tiles
LINE = ManimColor("#332e27")           # hairlines inside a frame, grid lines
LINE_STRONG = ManimColor("#7d7566")    # the border of every frame, box, cell and field
INK = ManimColor("#efe9dd")            # text and headings
INK_MUTED = ManimColor("#aaa08f")      # secondary text: notes, labels, axis numbers, what is done
ACCENT = ManimColor("#46c297")         # emerald, the one brand color: the key idea, the current thing, good
ACCENT_TINT = ManimColor("#143327")    # wash for the current thing (a lit box, the current row)
DANGER = ManimColor("#f08a76")         # bad: fails, rejected, wrong
WARNING = ManimColor("#e2b455")        # needs attention: a caveat, a trap
DATA = [ManimColor(c) for c in ("#7f9fcb", "#c07aab", "#a3ae5a", "#62b0bf", "#8f8cd6", "#c0906a", "#d27f9b",
                                "#86ad6c", "#a58bd0", "#6fb0cf", "#d08c6f", "#8fb8a3")]
DATA_1, DATA_2, DATA_3, DATA_4, DATA_5, DATA_6, DATA_7, DATA_8, DATA_9, DATA_10, DATA_11, DATA_12 = DATA
SLATE, PLUM, OLIVE, INDIGO, UMBER, ROSE, MOSS = (DATA[i] for i in (0, 1, 2, 4, 5, 6, 7))

# One color per object family, the same in every video of a series.
A_COL, B_COL, KEY_COL, OK_COL, BAD_COL, NOTE_COL = DATA_1, DATA_2, ACCENT, ACCENT, DANGER, WARNING
# Category colors in order (data-9..12 carry meanings in the design system, so they come last).
SERIES = DATA[:8] + DATA[8:]


def series(i):
    """The i-th color of a set of categories (bars, slices, groups), cycling."""
    return SERIES[i % len(SERIES)]


# ---- manim's color names -> nearest token (so WHITE, GREY_B, BLUE_C... used anywhere stay on palette) ----
def _shades(name, token):
    """A, B, C as the token; D and E darker (towards the paper), for gradients such as heatmaps."""
    out = {f"{name}_{s}": token for s in "ABC"}
    out.update({f"{name}_D": interpolate_color(token, PAPER, 0.25), f"{name}_E": interpolate_color(token, PAPER, 0.5),
                name: token, f"PURE_{name}": token})
    return out


_REMAP = {"WHITE": INK, "BLACK": PAPER, "GREY_A": INK, "GREY_B": INK_MUTED, "GREY_C": LINE_STRONG,
          "GREY_D": LINE_STRONG, "GREY_E": LINE, "GREY": INK_MUTED, "GRAY": INK_MUTED, "LIGHT_GREY": INK_MUTED,
          "LIGHT_GRAY": INK_MUTED, "DARK_GREY": LINE_STRONG, "DARK_GRAY": LINE_STRONG, "DARKER_GREY": LINE,
          "DARKER_GRAY": LINE, "ORANGE": UMBER, "PINK": ROSE, "LIGHT_PINK": ROSE, "LIGHT_BROWN": UMBER,
          "DARK_BROWN": UMBER, "DARK_BLUE": interpolate_color(SLATE, PAPER, 0.25)}
for _n, _t in (("BLUE", SLATE), ("TEAL", DATA_4), ("GREEN", ACCENT), ("YELLOW", WARNING), ("GOLD", WARNING),
               ("RED", DANGER), ("MAROON", PLUM), ("PURPLE", INDIGO)):
    _REMAP.update(_shades(_n, _t))
for _g in ("GRAY_A", "GRAY_B", "GRAY_C", "GRAY_D", "GRAY_E"):
    _REMAP[_g] = _REMAP["GREY_" + _g[-1]]
globals().update(_REMAP)

# ---- Fonts: Instrument Sans for words, Geist Mono for data (shipped in ./fonts, OFL) ----
FONTS = Path(__file__).resolve().parent.parent / "fonts"
SANS, MONO = "Instrument Sans", "Geist Mono"
try:
    import manimpango
    for _f in sorted(FONTS.glob("*.ttf")):
        manimpango.register_font(str(_f))
except Exception:  # fonts missing: Pango falls back to a system sans
    pass


def _tex_template():
    """Tex and the words inside MathTex (\\text{...}) in Instrument Sans via XeLaTeX; math stays LaTeX math.
    Without xelatex or the fonts, plain LaTeX with a sans serif for words."""
    if shutil.which("xelatex") and (FONTS / "InstrumentSans-Regular.ttf").exists():
        t = TexTemplate(tex_compiler="xelatex", output_format=".xdv")
        t.add_to_preamble(r"\usepackage{fontspec}" "\n"
                          rf"\setmainfont{{InstrumentSans}}[Path={FONTS.as_posix()}/, Extension=.ttf, "
                          r"UprightFont=*-Regular, BoldFont=*-Bold]" "\n"
                          rf"\setmonofont{{GeistMono}}[Path={FONTS.as_posix()}/, Extension=.ttf, UprightFont=*-Regular]")
        return t
    t = TexTemplate()
    t.add_to_preamble(r"\renewcommand{\familydefault}{\sfdefault}")
    return t


# ---- Defaults: the ground, the ink, square boxes ----
config.background_color = PAPER
config.tex_template = _tex_template()
VMobject.set_default(color=INK)
for _cls in (Dot, Rectangle, Square, Line, Arrow, Text, MarkupText):
    _cls.set_default(color=INK)
Circle.set_default(color=INK)
SurroundingRectangle.set_default(color=ACCENT, corner_radius=0)
NumberLine.set_default(color=INK_MUTED)  # axes are quiet; the data carries the color
BackgroundRectangle.set_default(color=PAPER, fill_opacity=0.9)
Text.set_default(font=SANS)
MarkupText.set_default(font=SANS)

# The type scale (manim font sizes at 720p): one name per role, as in the design system.
TYPE = {"display": 60, "title": 50, "heading": 42, "body": 34, "small": 28, "label": 28, "data": 24}


def nudge_clear(label, avoid, direction=UP, step=0.05, tries=40, margin=0.06):
    """Shift `label` along `direction` until its box no longer overlaps any mobject in `avoid`."""
    def hit(m):
        return not (label.get_right()[0] + margin < m.get_left()[0] or label.get_left()[0] - margin > m.get_right()[0]
                    or label.get_top()[1] + margin < m.get_bottom()[1] or label.get_bottom()[1] - margin > m.get_top()[1])
    for _ in range(tries):
        if not any(hit(m) for m in avoid):
            break
        label.shift(normalize(direction) * step)
    return label
