"""Figure 8: an instance diagram of the application scenario.

Run with a Python that has Pillow and ReportLab installed:
    python make_fig8.py [output-directory]
Writes fig8-application.svg, .pdf and .png in the style of the class diagrams,
laid out landscape, with no crossing lines.

Layout note: q1, n1 and e1 are linked in a triangle (concerns, answered,
terminatedBy), and R1-R4 links to both q1 and n1. For no line to cross, the
assistant's side must lie inside that triangle, so "e1 answered q1" runs
around the outside: from q1 to the right edge, down, along the bottom and up
into e1's left side.
"""
import os
import sys
import ontouml_render as R

# Type sizes: 10pt bold names, 9pt stereotypes and labels.
R.NAME_SIZE = 10
R.STEREO_SIZE = 9
R.LABEL_SIZE = 9
R.PAD_X = 8
R.BOX_H = 36


def _box_texts(n):
    if not n.name and not n.stereo:
        return []
    return [(n.cx, n.cy - 3, f"«{n.stereo}»", R.STEREO_SIZE, False),
            (n.cx, n.cy + 10.5, n.name, R.NAME_SIZE, True)]


R._box_texts = _box_texts

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))

ROW = [18, 80, 140, 200, 270, 330]

# id, "name : Type", stereotype of the type, nature (fill colour), x, row
INDIVIDUALS = [
    # top row: Alex's personal aspects and the options
    ("EN", "environment : PersonalValue", "subkind", "aspect", 110, 0),
    ("BU", "budget : PersonalGoal", "subkind", "aspect", 300, 0),
    ("GF", "greenFlex : Option", "roleMixin", "object", 480, 0),
    ("BF", "basicFix : Option", "roleMixin", "object", 620, 0),
    # Alex's side
    ("c1", "c1 : DecisionContext", "situation", "situation", 250, 1),
    ("s1", "s1 : EpistemicState", "situation", "situation", 70, 2),
    ("d1", "d1 : Deliberation", "event", "event", 250, 2),
    ("k1", "k1 : Knowledge", "role", "aspect", 70, 3),
    ("alex", "alex : Person", "kind", "object", 250, 3),
    ("j1", "j1 : Justification", "relator", "relator", 70, 4),
    ("web", "website : EpistemicGround", "roleMixin", "mixed", 90, 5),
    # the question, the need and the explanation
    ("q1", "q1 : ExplanationQuestion", "abstract", "abstract", 520, 1),
    ("n1", "n1 : ExplanationNeed", "subkind", "aspect", 420, 2),
    ("e1", "e1 : PragmaticExplanation", "subkind", "event", 430, 3),
    ("s2", "s2 : EpistemicState", "situation", "situation", 430, 4),
    ("tes", "testimony : EpistemicGround", "roleMixin", "mixed", 440, 5),
    ("k2", "k2 : Knowledge", "role", "aspect", 660, 4),
    ("j2", "j2 : Justification", "relator", "relator", 660, 5),
    # the assistant's side
    ("RR", "R1–R4 : ExplanationRequirement", "subkind", "abstract", 660, 2),
    ("si1", "si1 : SupportIntention", "subkind", "aspect", 660, 3),
    ("as", "assistant : ArtificialAgent", "kind", "object", 860, 3),
    ("ka", "ka : Knowledge", "role", "aspect", 870, 4),
    ("ja", "ja : Justification", "relator", "relator", 1025, 4),
    ("stat", "statistics : EpistemicGround", "roleMixin", "mixed", 1035, 3),
    ("mix", "energyMix : EpistemicGround", "roleMixin", "mixed", 985, 5),
]


def fig_application():
    d = R.Diagram("Application scenario: an instance diagram")
    for nid, name, stereo, nature, x, row in INDIVIDUALS:
        d.node(nid, stereo, x, ROW[row], nature, name=name)
    N = d.nodes

    def L(n, y=None): return (N[n].x0, N[n].cy if y is None else y)
    def Rt(n, y=None): return (N[n].x1, N[n].cy if y is None else y)
    def T(n, x=None): return (N[n].cx if x is None else x, N[n].y0)
    def B(n, x=None): return (N[n].cx if x is None else x, N[n].y1)

    def link(pts, name, seg=None, side=None, pos=0.5, dx=0, dy=0, diamond=False):
        """A link along explicit points, drawn from the subject to the object."""
        d._line(pts)
        if diamond:
            d._diamond(pts[-1], pts[-2])
        d._assoc_label(pts, name, "", seg, pos, side, dx, dy, True)

    def line(pts):
        d._line(pts)

    def note(x, y, lines, anchor="start"):
        """A quoted propositional content, on one or more lines."""
        for i, s in enumerate(lines):
            s = ("“" if i == 0 else "") + s + ("”" if i == len(lines) - 1 else "")
            d.caption_text(x, y + i * (R.LABEL_SIZE + 2), s, size=R.LABEL_SIZE, anchor=anchor)

    # ---- c1 and the top row -------------------------------------------------------
    ty = -14
    line([L("c1", 72), (-4, 72), (-4, ty), (N["BF"].cx, ty), T("BF")])
    for n in ("EN", "BU", "GF"):
        line([(N[n].cx, ty), T(n)])
    link([(N["EN"].cx, ty), (N["BU"].cx, ty)], "includesPersonalAspect")
    link([(N["GF"].cx, ty), (N["BF"].cx, ty)], "includesOption")

    # q1 relevantAspect environment, budget; hasTopic greenFlex; hasContrastClass basicFix
    fy = 52
    link([T("q1", 470), (470, fy)], "relevantAspect", side="left")
    line([(470, fy), (N["EN"].cx, fy), B("EN")])
    line([(N["BU"].cx, fy), B("BU")])
    link([T("q1", 510), B("GF", 510)], "hasTopic")
    link([T("q1", 580), B("BF", 580)], "hasContrastClass")
    link([L("q1"), Rt("c1")], "askedIn")

    # ---- Alex's side ------------------------------------------------------------
    link([B("c1"), T("d1")], "triggers")
    link([T("s1", 110), (110, 88), L("c1", 88)], "isProperPartOf", seg=1, diamond=True)
    link([T("alex"), B("d1", N["alex"].cx)], "participatedInDeliberation", side="left")
    link([B("s1"), T("k1")], "includesBelief", side="left")
    link([T("j1"), B("k1")], "mediates")
    link([B("j1", N["j1"].cx), T("web", N["j1"].cx)], "mediates")
    k = N["k1"]
    note(k.x1 + 6, k.cy - 2, ["green contracts", "cost more"])
    link([L("n1", 132), Rt("d1", 132)], "createdIn")
    link([L("e1", 190), (330, 190), (330, 150), Rt("d1", 150)], "supported", seg=1,
         diamond=True)

    # ---- the explanation ----------------------------------------------------------
    link([T("n1", 465), B("q1", 465)], "concerns")
    link([B("n1", 450), T("e1", 450)], "terminatedBy")
    xr, yb, xl = N["stat"].x1 + 20, N["mix"].y1 + 14, 345
    link([L("e1", 210), (xl, 210), (xl, yb), (xr, yb), (xr, 90), Rt("q1", 90)], "answered",
         seg=2, side="below", pos=0.45)
    link([B("e1", 400), T("s2", 400)], "created")
    link([Rt("s2"), L("k2")], "includesBelief")
    link([T("j2"), B("k2")], "mediates")
    link([L("j2"), Rt("tes")], "mediates")
    link([Rt("j2"), L("mix")], "mediates")
    k = N["k2"]
    note(k.x0 - 6, k.cy + 10, ["what the extra", "cost achieves"], anchor="end")

    # ---- the assistant's side ------------------------------------------------------
    link([L("RR"), Rt("n1")], "addresses")
    link([T("RR", 580), B("q1", 580)], "specifiesAnswerTo")
    link([T("si1"), B("RR", N["si1"].cx)], "hasPropositionalContent")
    link([L("si1"), Rt("e1")], "manifestedBy")
    link([B("as", 810), (810, 237), (470, 237), B("e1", 470)], "participatedIn", seg=1, pos=0.5)
    link([Rt("si1"), L("as")], "inheresIn")
    link([T("ka"), B("as", N["ka"].cx)], "inheresIn")
    link([L("ja"), Rt("ka")], "mediates")
    link([T("ja", 1030), B("stat", 1030)], "mediates")
    link([B("ja", 990), T("mix", 990)], "mediates", side="left")
    k = N["ka"]
    note(k.x0 - 6, k.cy - 2, ["sources and tariffs", "of both contracts"], anchor="end")

    # instance names are underlined
    for n in N.values():
        w = R.text_width(n.name, R.NAME_SIZE, True)
        y = n.cy + 12.5
        d.labels.append(("line", [(n.cx - w / 2, y), (n.cx + w / 2, y)], None))
    return d


if __name__ == "__main__":
    W, H = fig_application().save(os.path.join(OUT, "fig8-application"), png_width_px=4200)
    print(f"fig8-application: {W:.0f} x {H:.0f} pt")
