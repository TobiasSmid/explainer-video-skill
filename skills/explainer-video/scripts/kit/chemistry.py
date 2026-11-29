"""Chemistry: structural formulas (chemfig), reaction equations (mhchem), ball-and-stick molecules,
Bohr atoms with orbiting electrons, periodic-table tiles."""
from manim import *
from .style import *

_CHEM = None


def _template():
    global _CHEM
    if _CHEM is None:
        _CHEM = TexTemplate()
        _CHEM.add_to_preamble(r"\usepackage{chemfig}" "\n" r"\usepackage[version=4]{mhchem}")
    return _CHEM


def chem(code, font_size=40, color=WHITE, bond_width=2.5):
    """A structural formula in chemfig syntax: chem(r"C(-[2]H)(-[6]H)(-[4]H)-O-H") (methanol),
    chem(r"*6(=-=-=-)") (benzene). Bonds are drawn as visible lines."""
    m = Tex(r"\chemfig{" + code + "}", tex_template=_template(), font_size=font_size, color=color)
    for s in m.family_members_with_points():
        if s.get_fill_opacity() == 0 or min(s.width, s.height) < 0.02:
            s.set_stroke(color, width=bond_width)
    return m


def reaction(code, font_size=44, color=WHITE):
    """A reaction or formula in mhchem syntax: reaction("2H2 + O2 -> 2H2O"), reaction("CO2 <=> ...")."""
    return Tex(r"\ce{" + code + "}", tex_template=_template(), font_size=font_size, color=color)


ATOM_COLORS = {"H": GREY_A, "C": GREY_D, "O": RED_C, "N": BLUE_C, "Cl": GREEN_C, "Na": PURPLE_B, "S": YELLOW,
               "P": ORANGE, "F": GREEN_B}


def atom(symbol, radius=None, color=None):
    r = radius or (0.22 if symbol == "H" else 0.36)
    col = color or ATOM_COLORS.get(symbol, TEAL_C)
    return VGroup(Circle(radius=r, fill_color=col, fill_opacity=1, stroke_color=WHITE, stroke_width=1.5),
                  Text(symbol, font_size=int(r * 70), color=BLACK if col in (GREY_A, YELLOW) else WHITE))


def molecule(atoms, bonds):
    """Ball-and-stick molecule. atoms: {"O": ("O", (0, 0)), "H1": ("H", (-0.8, -0.6)), ...};
    bonds: [("O", "H1", 1), ...] (1, 2 or 3 lines). Returns VGroup(bonds, atoms) with .atoms dict."""
    A = {k: atom(sym).move_to([x, y, 0]) for k, (sym, (x, y)) in atoms.items()}
    B = VGroup()
    for a, b, order in bonds:
        p, q = A[a].get_center(), A[b].get_center()
        n = rotate_vector(normalize(q - p), PI / 2) * 0.09
        offs = [0] if order == 1 else ([-0.5, 0.5] if order == 2 else [-1, 0, 1])
        for o in offs:
            B.add(Line(p + n * o * 1.4, q + n * o * 1.4, color=GREY_B, stroke_width=5))
    g = VGroup(B, VGroup(*A.values()))
    g.atoms = A
    return g


def bohr(symbol, shells, nucleus_color=RED_C, electron_color=KEY_COL, r0=0.7, dr=0.55):
    """A Bohr model: nucleus with the symbol, circular shells, electrons spaced on each. shells = [2, 8, 1].
    Make them orbit with spin_shells(model). Returns VGroup(nucleus, rings, electron_groups)."""
    nuc = VGroup(Circle(radius=0.4, fill_color=nucleus_color, fill_opacity=0.8, stroke_width=0),
                 Text(symbol, font_size=26))
    rings, elecs = VGroup(), VGroup()
    for i, n in enumerate(shells):
        r = r0 + i * dr
        rings.add(Circle(radius=r, color=GREY_C, stroke_width=1.5))
        elecs.add(VGroup(*[Dot(r * np.array([np.cos(TAU * k / n + i), np.sin(TAU * k / n + i), 0]),
                               radius=0.07, color=electron_color) for k in range(n)]))
    return VGroup(nuc, rings, elecs)


def spin_shells(model, base_period=6.0):
    """Electrons orbit (inner shells faster) while the scene runs; stop with model[2].clear_updaters()
    on each shell."""
    c = model[0].get_center()
    for i, shell in enumerate(model[2]):
        shell.add_updater(lambda m, dt, i=i: m.rotate(TAU * dt / (base_period * (1 + 0.6 * i)), about_point=c))
    return model


def element_tile(symbol, number, name, mass=None, color=A_COL, size=1.6):
    """A periodic-table tile."""
    box = Square(size, fill_color=color, fill_opacity=0.15, stroke_color=color, stroke_width=2)
    g = VGroup(box, Text(str(number), font_size=18).move_to(box.get_corner(UL) + [0.25, -0.2, 0]),
               Text(symbol, font_size=44, weight=BOLD).move_to(box.get_center() + UP * 0.08),
               Text(name, font_size=16).move_to(box.get_bottom() + UP * 0.28))
    if mass is not None:
        g.add(Text(str(mass), font_size=14, color=GREY_B).move_to(box.get_corner(UR) + [-0.35, -0.2, 0]))
    return g


def energy_diagram(axes_size=(7, 4.5), reactants=2.0, peak=4.0, products=0.8, labels=("reactants", "products"),
                   color=A_COL, show_ea=True, show_dh=True, font_size=26):
    """A reaction energy profile: energy along the reaction path, the activation energy E_a and Delta H
    (catalysts: draw a second one with a lower peak). Returns VGroup(axes, curve, annotations)."""
    w, h = axes_size
    ax = Axes(x_range=[0, 10, 1], y_range=[0, 5, 1], x_length=w, y_length=h, tips=True,
              axis_config={"color": GREY_B, "include_ticks": False})
    xl = Tex("reaction path", font_size=font_size, color=GREY_B).next_to(ax.x_axis, DOWN, buff=0.15)
    yl = Tex("energy", font_size=font_size, color=GREY_B).rotate(PI / 2).next_to(ax.y_axis, LEFT, buff=0.15)
    def f(x):
        if x <= 2:
            return reactants
        if x >= 8:
            return products
        s = (x - 2) / 6
        base = reactants + (products - reactants) * (3 * s * s - 2 * s ** 3)
        return base + (peak - max(reactants, products)) * np.sin(PI * s) ** 2 * 1.0
    curve = ax.plot(f, x_range=[0.3, 9.7], color=color, stroke_width=4)
    notes = VGroup(Tex(labels[0], font_size=font_size).next_to(ax.c2p(1.2, reactants), UP, buff=0.12),
                   Tex(labels[1], font_size=font_size).next_to(ax.c2p(8.3, products), UP, buff=0.12))
    xs = np.linspace(2, 8, 200)
    xp = xs[np.argmax([f(x) for x in xs])]
    if show_ea:
        ea = DoubleArrow(ax.c2p(xp, reactants), ax.c2p(xp, f(xp)), buff=0, color=KEY_COL, stroke_width=3, tip_length=0.15)
        notes.add(DashedLine(ax.c2p(1.2, reactants), ax.c2p(xp, reactants), color=GREY_C), ea,
                  MathTex("E_a", color=KEY_COL, font_size=font_size + 4).next_to(ea, RIGHT, buff=0.1))
    if show_dh:
        dh = DoubleArrow(ax.c2p(9.6, reactants), ax.c2p(9.6, products), buff=0, color=B_COL, stroke_width=3, tip_length=0.15)
        notes.add(DashedLine(ax.c2p(xp, reactants), ax.c2p(9.6, reactants), color=GREY_C), dh,
                  MathTex(r"\Delta H", color=B_COL, font_size=font_size + 4).next_to(dh, RIGHT, buff=0.1))
    return VGroup(VGroup(ax, xl, yl), curve, notes)
