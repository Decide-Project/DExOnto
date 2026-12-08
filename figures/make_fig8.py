"""Figure 8: an instance diagram of the worked example (examples/energy-contract.ttl).

Run with a Python that has Pillow and ReportLab installed:
    python make_fig8.py [output-directory]
Writes fig8-application.svg and .png in the style of the class diagrams.

The figure draws the core thread of the example: the decision context with its
aspects, options, epistemic state and explanation triggers; the deliberations,
the need, the decision and the question; the request; the assistant's side;
and the explanation. Every link it draws is in the example, and r1-r4 share one
box. To keep it legible it leaves out what the triggers involve, Alex's other
personal aspects, beliefs and knowledge and their justifications, Alex's
intention to ask, Alex's part in the deliberations, and the links from Alex's
own mental moments to Alex.

Two crossings remain, drawn as bridges: "e1 supported d2" passes the links by
which n1 is created in d1 and arises from the triggers.
"""
import os
import sys
import ontouml_render as R
from figure_lint import problems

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

INDIVIDUALS = [
    # id, label, type, stereotype, nature, x, y
    ("EN", "environment", "PersonalValue", "subkind", "aspect", 110, 8),
    ("BU", "budget", "PersonalGoal", "subkind", "aspect", 300, 8),
    ("GF", "greenFlex", "Option", "roleMixin", "object", 480, 8),
    ("BF", "basicFix", "Option", "roleMixin", "object", 620, 8),
    ("c1", "c1", "DecisionContext", "situation", "situation", 250, 95),
    ("q1", "q1", "ExplanationQuestion", "abstract", "abstract", 650, 95),
    ("s1", "s1", "EpistemicState", "situation", "situation", 70, 165),
    ("ac1", "ac1", "AspectConflict", "subkind", "situation", 70, 225),
    ("kg1", "kg1", "KnowledgeGap", "subkind", "situation", 70, 285),
    ("sp1", "sp1", "Surprise", "subkind", "situation", 70, 345),
    ("d1", "d1", "Deliberation", "event", "event", 255, 175),
    ("d2", "d2", "Deliberation", "event", "event", 400, 175),
    ("dec1", "dec1", "Decision", "historicalRole", "aspect", 560, 175),
    ("n1", "n1", "ExplanationNeed", "subkind", "aspect", 440, 285),
    ("r", "r1–r4", "ExplanationRequirement", "subkind", "abstract", 790, 285),
    ("e1", "e1", "PragmaticExplanation", "subkind", "event", 470, 385),
    ("si1", "si1", "SupportIntention", "subkind", "aspect", 790, 385),
    ("as", "assistant", "ArtificialAgent", "kind", "object", 990, 385),
    ("s2", "s2", "EpistemicState", "situation", "situation", 420, 495),
    ("alex", "alex", "Person", "kind", "object", 880, 8),
    ("a1", "a1", "AskForExplanation", "event", "event", 880, 105),
    ("rr1", "rr1", "ExplanationRequestReceived", "situation", "situation", 990, 200),
]


def fig_application():
    d = R.Diagram("Application scenario: an instance diagram")
    for nid, lb, ty, st, nat, x, y in INDIVIDUALS:
        d.node(nid, st, x, y, nat, name=f"{lb} : {ty}")
    N = d.nodes

    def L(n, y=None): return (N[n].x0, N[n].cy if y is None else y)
    def Rt(n, y=None): return (N[n].x1, N[n].cy if y is None else y)
    def T(n, x=None): return (N[n].cx if x is None else x, N[n].y0)
    def B(n, x=None): return (N[n].cx if x is None else x, N[n].y1)

    def link(pts, name, seg=None, side=None, pos=0.5, diamond=False):
        """A link along explicit points, drawn from the subject to the object."""
        d._line(pts)
        if diamond:
            d._diamond(pts[-1], pts[-2])
        d._assoc_label(pts, name, "", seg, pos, side, 0, 0, True)

    def line(pts):
        d._line(pts)

    # ---- the decision context, its aspects and options, and the question ----------
    ty = -24
    line([L("c1", 87), (-4, 87), (-4, ty), (N["BF"].cx, ty), T("BF")])
    for n in ("EN", "BU", "GF"):
        line([(N[n].cx, ty), T(n)])
    link([(N["EN"].cx, ty), (N["BU"].cx, ty)], "includesPersonalAspect")
    link([(N["GF"].cx, ty), (N["BF"].cx, ty)], "includesOption")
    link([T("q1", 600), (600, 62), (N["EN"].cx, 62), B("EN")], "relevantAspect", seg=1,
         pos=0.4, side="below")
    line([(N["BU"].cx, 62), B("BU")])
    link([T("q1", 620), (620, 40), (N["GF"].cx, 40), B("GF")], "hasTopic", seg=1, side="below")
    link([T("q1", 645), B("BF", 645)], "hasContrastClass")
    link([L("q1"), Rt("c1")], "askedIn", side="below")

    # ---- parts of c1: the epistemic state and the explanation triggers --------------
    tx = 160
    link([(tx, N["sp1"].cy), (tx, 107), L("c1", 107)], "isProperPartOf", seg=0, side="left",
         pos=0.12, diamond=True)
    for n in ("s1", "ac1", "kg1", "sp1"):
        line([Rt(n), (tx, N[n].cy)])

    # ---- the deliberations, the need and the decision -------------------------------
    link([B("c1", 235), T("d1", 235)], "triggers")
    link([B("c1", 295), (295, 137), (N["d2"].cx, 137), T("d2")], "triggers", seg=1)
    link([L("n1", 277), (260, 277), B("d1", 260)], "createdIn", seg=1, side="left")
    link([T("n1", 420), B("d2", 420)], "manifestedBy")
    link([L("dec1"), Rt("d2")], "createdIn")
    link([Rt("n1", 277), (650, 277), B("q1", 650)], "concerns", seg=1, pos=0.4)
    # the triggers the need arises from: below, and up the left edge
    ay = 445
    link([L("n1", 295), (350, 295), (350, ay), (-20, ay), (-20, N["ac1"].cy), L("ac1")],
         "arisesFrom", seg=2)
    for n in ("kg1", "sp1"):
        line([(-20, N[n].cy), L(n)])

    # ---- the assistant's side and the explanation ------------------------------------
    link([L("r", 295), Rt("n1", 295)], "addresses", side="below")
    link([T("r", 712), B("q1", 712)], "specifiesAnswerTo")
    link([T("si1"), B("r", N["si1"].cx)], "hasPropositionalContent", side="left")
    link([L("si1"), Rt("e1")], "manifestedBy")
    link([Rt("si1"), L("as")], "inheresIn")
    link([B("n1", 470), T("e1", 470)], "terminatedBy")
    link([B("as"), (N["as"].cx, 455), (530, 455), B("e1", 530)], "participatedIn", seg=1)
    link([B("e1", 420), T("s2", 420)], "created", side="left")
    xr = N["rr1"].x1 + 24
    link([B("e1", 500), (500, 535), (xr, 535), (xr, -44), (760, -44), (760, 85), Rt("q1", 85)],
         "answered", seg=1, side="below")

    # ---- the request ---------------------------------------------------------------
    link([B("alex"), T("a1")], "participatedInAskForExplanation")
    link([L("a1", 100), Rt("q1", 100)], "posed")
    link([B("a1", 935), T("rr1", 935)], "broughtAbout")
    link([T("si1", 830), (830, 330), (1000, 330), B("rr1", 1000)], "arisesFrom", seg=1)
    link([L("e1"), (335, N["e1"].cy), (335, 230), (365, 230), B("d2", 365)], "supported",
         seg=1, side="left", pos=0.3, diamond=True)

    # instance names are underlined
    for n in N.values():
        w = R.text_width(n.name, R.NAME_SIZE, True)
        y = n.cy + 12.5
        d.labels.append(("line", [(n.cx - w / 2, y), (n.cx + w / 2, y)], None))
    return d


if __name__ == "__main__":
    d = fig_application()
    found = problems(d)
    if found:
        print(f"fig8-application: NOT WRITTEN, {len(found)} layout problem(s)")
        for p in found:
            print("    " + p)
        sys.exit(1)
    W, H = d.save(os.path.join(OUT, "fig8-application"), png_width_px=4200)
    print(f"fig8-application: {W:.0f} x {H:.0f} pt")
