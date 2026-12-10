"""Figures of DExOnto for the paper.

Run with a Python that has Pillow and ReportLab installed:
    python make_figures.py [output-directory]
Each figure is written as PDF (vector, fonts embedded), SVG (vector) and PNG.
Layouts are by hand; the model they draw is dexonto.tonto.
"""
import os
import sys
from ontouml_render import Diagram, COLOURS, SOURCES, text_width, NAME_SIZE, STEREO_SIZE
from ontouml_router import Router
from figure_lint import problems

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))


# What is reused, and from where; every other class is introduced in DExOnto.
SOURCES.update({
    **dict.fromkeys(["Agent", "Disposition", "MentalMoment", "Belief", "Desire", "Intention", "Goal"], "UFO"),
    **dict.fromkeys(["Deliberation", "Decision", "PersonalPreference"], "DMOnto"),
    **dict.fromkeys(["ValueAscription", "ValueAscriptionComponent", "Value"], "COVER, DMOnto"),
    **dict.fromkeys(["GainAscription", "LossAscription", "RiskAssessment", "Risk"], "COVER"),
    **dict.fromkeys(["FunctionalRequirement", "NonFunctionalRequirement"], "NFRO"),
})

NATURES = [("object", "Object"), ("aspect", "Mode or quality"), ("relator", "Relator"),
           ("event", "Event"), ("situation", "Situation"), ("abstract", "Abstract individual"),
           ("mixed", "Several natures")]


def legend_column(d, x, y, size=12, step=28):
    """The colours and the source line explained, in a column whose left side is `x`."""
    d.caption_text(x, y, "Colour: ontological nature", size=size)
    for i, (nature, label) in enumerate(NATURES):
        yi = y + step * (i + 1) - 4
        n = d.node("legend-" + nature, "", 0, 0, nature)
        n.name, n.stereo, n.w, n.h = "", "", 24, 15
        n.cx, n.cy = x + 12, yi
        d.caption_text(x + 34, yi + size * 0.35, label, size=size)
    return y + step * (len(NATURES) + 1)


def legend_sources(d, x, y, size=12, step=20):
    for i, line in enumerate(["Source of the class", "“from X”: reused from X", "no source: new in DExOnto"]):
        d.caption_text(x, y + step * i + (6 if i else 0), line, size=size)


def pack(nodes, x, gap):
    """Lay boxes out left to right from `x`, `gap` apart, by their real widths."""
    for n in nodes:
        n.cx = x + n.w / 2
        x += n.w + gap


def right_of(d, nid, trunk_x, gap=26):
    """Place a node so that its left side sits `gap` to the right of a trunk."""
    n = d.nodes[nid]
    n.cx = trunk_x + gap + n.w / 2


# ---------------------------------------------------------------------------
# Figure 1. Agents, dispositions and mental moments
# ---------------------------------------------------------------------------
def fig_agents_and_mental_moments():
    d = Diagram("Agents, dispositions and mental moments")
    Y0, Y1, Y2, Y3 = 40, 170, 300, 430
    agents = [d.node("Person", "kind", 0, Y1, "object"), d.node("ArtificialAgent", "kind", 0, Y1, "object")]
    pack(agents, 0, 30)
    mm_kids = [d.node(n, "intrinsicMode", 0, Y2, "aspect") for n in ("Desire", "Belief", "Intention")]
    pack(mm_kids, agents[-1].x1 + 70, 40)
    desire, belief, intention = mm_kids
    d.node("ExplanationNeed", "subkind", desire.cx, Y3, "aspect")
    kn = d.node("Knowledge", "role", belief.cx, Y3, "aspect")
    int_kids = [d.node("SupportIntention", "subkind", 0, Y3, "aspect"),
                d.node("Decision", "historicalRole", 0, Y3, "aspect"),
                d.node("ExplanationSeekingIntention", "historicalRole", 0, Y3, "aspect")]
    pack(int_kids, kn.x1 + 40, 24)
    pa_names = ["PersonalGoal", "PersonalValue", "PersonalPreference", "ExplanationSeekingDisposition",
                "AffectiveTendency"]
    pa_kids = [d.node(n, "subkind", 0, Y2, "aspect") for n in pa_names]
    pack(pa_kids, max(intention.x1, int_kids[-1].x1) + 70, 24)
    d.node("Agent", "category", (agents[0].cx + agents[-1].cx) / 2, Y0, "object")
    mm = d.node("MentalMoment", "category", belief.cx, Y1, "aspect")
    pa = d.node("PersonalAspect", "intrinsicMode", (pa_kids[0].cx + pa_kids[-1].cx) / 2, Y1, "aspect")
    d.node("Disposition", "category", (mm.cx + pa.cx) / 2, Y0, "aspect")

    d.gen_bus("Agent", ["Person", "ArtificialAgent"], Y0 + 70)
    d.gen_bus("Disposition", ["MentalMoment", "PersonalAspect"], Y0 + 70)
    d.gen_bus("MentalMoment", ["Desire", "Belief", "Intention"], Y1 + 70)
    d.gen("ExplanationNeed", "Desire")
    d.gen("Knowledge", "Belief")
    d.gen_bus("Intention", ["SupportIntention", "Decision", "ExplanationSeekingIntention"], Y2 + 66)
    d.gen_bus("PersonalAspect", pa_names, Y1 + 70)

    d.assoc(("Disposition", "l"), ("Agent", "r"), stereo="characterization", msrc="0..*", mdst="1")
    d.assoc(("Desire", "l"), ("Person", "b"), stereo="characterization", msrc="0..*", mdst="1",
            via=[(agents[0].cx, Y2)], seg=0)
    return d


# ---------------------------------------------------------------------------
# Figure 2. Decision context, explanation triggers, explanation need and deliberation
# ---------------------------------------------------------------------------
def fig_decision_context_and_deliberation():
    d = Diagram("Decision context, explanation triggers, explanation need and deliberation")
    Y0, Y1, Y2, Y3 = 40, 190, 340, 490
    YM = (Y1 + Y2) / 2          # lane between the trigger row and the context row
    YB = Y2 + 80                # lane above the deliberation
    # triggers, and the mental moments they involve, left to right
    d.node("ExplanationTrigger", "situation", 713, Y0, "situation")
    d.node("Surprise", "subkind", 98, Y1, "situation")
    d.node("KnowledgeGap", "subkind", 402, Y1, "situation")
    d.node("AspectConflict", "subkind", 1012, Y1, "situation")
    d.node("PersonalAspect", "intrinsicMode", 1357, Y1, "aspect")
    d.node("ExplanationNeed", "subkind", 1621, Y1, "aspect")
    d.node("Belief", "intrinsicMode", 92, Y2, "aspect")
    d.node("EpistemicState", "situation", 391, Y2, "situation")
    d.node("DecisionContext", "situation", 713, Y2, "situation")
    d.node("Option", "roleMixin", 1012, Y2, "object")
    d.node("Decision", "historicalRole", 1219, Y2, "aspect")
    d.node("Person", "kind", 69, Y3, "object")
    d.node("Deliberation", "event", 891, Y3, "event", minw=1093)

    # the kinds of trigger, and what each involves
    d.gen_bus("ExplanationTrigger", ["Surprise", "KnowledgeGap", "AspectConflict"], Y0 + 75, at=678)
    d.assoc(("ExplanationTrigger", "b", 736), ("DecisionContext", "t", 736), name="isProperPartOf",
            msrc="0..*", mdst="1..*", diamond="dst", pos=0.6)
    d.assoc(("ExplanationNeed", "t"), ("ExplanationTrigger", "r"), name="arisesFrom",
            stereo="historicalDependence", msrc="0..*", mdst="1..*", via=[(1621, Y0)], seg=1)
    d.assoc(("Surprise", "b", 80), ("Belief", "t", 80), name="involvesBelief", stereo="presence",
            msrc="0..*", mdst="2..*", side="left", msrc_side="left", mdst_side="left")
    d.assoc(("KnowledgeGap", "b", 368), ("Belief", "t", 125), name="involvesBelief",
            stereo="presence", msrc="0..*", mdst="1..*", via=[(368, YM), (125, YM)], seg=1)
    d.assoc(("AspectConflict", "b"), ("Option", "t"), name="involvesOption", stereo="presence",
            msrc="0..*", mdst="2..*", pos=0.27, msrc_side="left", mdst_side="left")
    d.assoc(("AspectConflict", "r"), ("PersonalAspect", "l"), name="involvesAspect",
            stereo="presence", msrc="0..*", mdst="2..*")

    # the decision context and what it includes
    d.assoc(("EpistemicState", "r"), ("DecisionContext", "l"), name="isProperPartOf",
            msrc="1..*", mdst="0..*", diamond="dst", side="below")
    d.assoc(("EpistemicState", "l"), ("Belief", "r"), name="includesBelief", stereo="presence",
            msrc="0..*", mdst="1..*")
    d.assoc(("DecisionContext", "r"), ("Option", "l"), name="includesOption", stereo="presence",
            msrc="0..*", mdst="2..*")
    d.assoc(("DecisionContext", "t", 762), ("PersonalAspect", "b", 1322), name="includesPersonalAspect",
            stereo="presence", msrc="0..*", mdst="0..*", via=[(762, YM), (1322, YM)], seg=1,
            pos=0.68, side="below")

    # the deliberation
    d.assoc(("DecisionContext", "b"), ("Deliberation", "t", 713), name="triggers",
            stereo="triggering", msrc="1", mdst="0..*")
    d.assoc(("Belief", "b"), ("Deliberation", "t", 380), name="manifestedBy", stereo="manifestation",
            msrc="0..*", mdst="0..*", via=[(92, YB), (380, YB)], seg=1)
    d.assoc(("Deliberation", "t", 1012), ("Option", "b"), name="evaluated", msrc="0..*", mdst="2..*")
    d.assoc(("Decision", "b"), ("Deliberation", "t", 1219), name="createdIn", stereo="creation",
            msrc="0..*", mdst="1")
    d.assoc(("PersonalAspect", "b", 1391), ("Deliberation", "t", 1391), name="manifestedBy",
            stereo="manifestation", msrc="0..*", mdst="0..*")
    d.assoc(("ExplanationNeed", "b", 1598), ("Deliberation", "r", Y3 - 10), name="createdIn",
            stereo="creation", msrc="0..*", mdst="1", via=[(1598, Y3 - 10)], seg=0, side="left",
            msrc_side="left")
    d.assoc(("ExplanationNeed", "b", 1644), ("Deliberation", "r", Y3 + 12), name="manifestedBy",
            stereo="manifestation", msrc="0..*", mdst="0..*", via=[(1644, Y3 + 12)], seg=0,
            mdst_side="below")
    d.assoc(("Person", "r"), ("Deliberation", "l"), name="participatedInDeliberation",
            stereo="participation", msrc="1..*", mdst="0..*", msrc_side="below", mdst_side="below")
    below = legend_column(d, 1790, Y0 + 60)
    legend_sources(d, 1790, below + 24)
    return d


# ---------------------------------------------------------------------------
# Figure 3. Asking for and giving a decision support explanation
# ---------------------------------------------------------------------------
def fig_explanation_process():
    d = Diagram("Asking for and giving a decision support explanation")
    Y0, Y1, Y2 = 40, 175, 310
    d.node("Deliberation", "event", 66, Y0, "event")
    d.node("ExplanationSeekingIntention", "historicalRole", 346, Y0, "aspect")
    d.node("AskForExplanation", "event", 659, Y0, "event")
    d.node("Person", "kind", 1000, Y0, "object")
    d.node("ExplanationNeed", "subkind", 66, Y1, "aspect")
    d.node("DecisionSupportExplanation", "event", 346, Y1, "event")
    d.node("SupportIntention", "subkind", 659, Y1, "aspect")
    d.node("ExplanationRequestReceived", "situation", 961, Y1, "situation")
    d.node("ArtificialAgent", "kind", 66, Y2, "object")
    d.node("EpistemicState", "situation", 400, Y2, "situation")
    d.node("ExplanationRequirement", "subkind", 659, Y2, "abstract")

    d.assoc(("ExplanationSeekingIntention", "l"), ("Deliberation", "r"), name="createdIn",
            stereo="creation", msrc="0..*", mdst="1")
    d.assoc(("ExplanationSeekingIntention", "r"), ("AskForExplanation", "l"), name="manifestedBy",
            stereo="manifestation", msrc="1", mdst="0..*", msrc_side="below",
            mdst_side="below")
    d.assoc(("Person", "l"), ("AskForExplanation", "r"), name="participatedInAskForExplanation",
            stereo="participation", msrc="1", mdst="0..*", msrc_side="below",
            mdst_side="below")
    d.assoc(("AskForExplanation", "b", 700), ("ExplanationRequestReceived", "t", 900),
            name="broughtAbout", stereo="bringingAbout", msrc="1", mdst="1",
            via=[(700, 107), (900, 107)], seg=1, msrc_side="left")
    d.assoc(("SupportIntention", "r"), ("ExplanationRequestReceived", "l"), name="arisesFrom",
            stereo="historicalDependence", msrc="0..1", mdst="1", msrc_side="below",
            mdst_side="below")
    d.assoc(("SupportIntention", "l", Y1 - 10), ("DecisionSupportExplanation", "r", Y1 - 10),
            name="manifestedBy", stereo="manifestation", msrc="1", mdst="0..*", msrc_side="below",
            mdst_side="below")
    d.assoc(("SupportIntention", "l", Y1 + 12), ("DecisionSupportExplanation", "r", Y1 + 12),
            name="terminatedBy", stereo="termination", msrc="0..1", mdst="0..1", side="below",
            msrc_side="below", mdst_side="below")
    d.assoc(("ExplanationNeed", "r"), ("DecisionSupportExplanation", "l"), name="terminatedBy",
            stereo="termination", msrc="0..1", mdst="0..1", msrc_side="below",
            mdst_side="below")
    d.assoc(("DecisionSupportExplanation", "b", 400), ("EpistemicState", "t", 400), name="created",
            stereo="bringingAbout", msrc="0..1", mdst="1")
    d.assoc(("ArtificialAgent", "r"), ("DecisionSupportExplanation", "b", 290), name="participatedIn",
            stereo="participation", msrc="1..*", mdst="0..*", via=[(290, Y2)], seg=0)
    d.assoc(("SupportIntention", "b"), ("ExplanationRequirement", "t"), name="hasPropositionalContent",
            msrc="0..*", mdst="1..*")
    return d


# ---------------------------------------------------------------------------
# Figure 4. Personal aspects and options in the decision context
# ---------------------------------------------------------------------------
def fig_personal_aspects_and_options():
    d = Diagram("Personal aspects and options in the decision context")
    Y0, Y1, Y2 = 40, 160, 300
    goal = d.node("Goal", "abstract", 0, Y2, "abstract")
    goal.cx = goal.w / 2
    kids = ["PersonalGoal", "PersonalValue", "ExplanationSeekingDisposition",
            "AffectiveTendency", "PersonalPreference"]
    pack([d.node(n, "subkind", 0, Y2, "aspect") for n in kids], goal.x1 + 200, 30)
    pp = d.nodes["PersonalPreference"]
    pa = d.node("PersonalAspect", "intrinsicMode", d.nodes["PersonalValue"].cx, Y1, "aspect")
    opt = d.node("Option", "roleMixin", pp.x1 + 150, Y1, "object")
    d.node("DecisionContext", "situation", (pa.cx + opt.cx) / 2, Y0, "situation", minw=230)

    d.assoc(("DecisionContext", "l"), ("PersonalAspect", "t"), name="includesPersonalAspect",
            stereo="presence", msrc="0..*", mdst="0..*", via=[(pa.cx, Y0)], seg=1)
    d.assoc(("DecisionContext", "r"), ("Option", "t"), name="includesOption", stereo="presence",
            msrc="0..*", mdst="2..*", via=[(opt.cx, Y0)], seg=1, side="left",
            mdst_side="left")
    d.gen_bus("PersonalAspect", kids, Y2 - 64)
    d.assoc(("PersonalPreference", "r", Y2 - 10), ("Option", "b", opt.cx - 20), name="prefers",
            msrc="0..*", mdst="1", via=[(opt.cx - 20, Y2 - 10)], seg=0, mdst_side="left")
    d.assoc(("PersonalPreference", "r", Y2 + 12), ("Option", "b", opt.cx + 20), name="over",
            msrc="0..*", mdst="1..*", via=[(opt.cx + 20, Y2 + 12)], seg=0, side="below",
            msrc_side="below")
    d.assoc(("PersonalGoal", "l"), ("Goal", "r"), name="hasPropositionalContent", msrc="0..*",
            mdst="1")
    return d


# ---------------------------------------------------------------------------
# Figure 5. Pragmatic explanation
# ---------------------------------------------------------------------------
def fig_pragmatic_explanation():
    d = Diagram("Pragmatic explanation")
    Y0, Y1, Y2 = 40, 175, 310
    d.node("PersonalAspect", "intrinsicMode", 250, Y0, "aspect")
    d.node("DecisionContext", "situation", 500, Y0, "situation")
    d.node("ExplanationRequirement", "subkind", 760, Y0, "abstract")
    d.node("DecisionSupportExplanation", "event", 1030, Y0, "event")
    d.node("Option", "roleMixin", 60, Y1, "object")
    d.node("ExplanationQuestion", "abstract", 500, Y1, "abstract", minw=420)
    d.node("PragmaticExplanation", "subkind", 1030, Y1, "event")
    d.node("Deliberation", "event", 1330, Y1, "event")
    d.node("ExplanationNeed", "subkind", 380, Y2, "aspect")
    d.node("AskForExplanation", "event", 620, Y2, "event")

    d.assoc(("ExplanationQuestion", "t", 300), ("PersonalAspect", "b", 300), name="relevantAspect",
            msrc="0..*", mdst="1..*")
    d.assoc(("ExplanationQuestion", "t", 500), ("DecisionContext", "b", 500), name="askedIn",
            msrc="0..*", mdst="1")
    d.assoc(("ExplanationRequirement", "b", 690), ("ExplanationQuestion", "t", 690),
            name="specifiesAnswerTo", msrc="0..*", mdst="1")
    d.assoc(("ExplanationQuestion", "l", Y1 - 10), ("Option", "r", Y1 - 10), name="hasTopic",
            msrc="0..*", mdst="1")
    d.assoc(("ExplanationQuestion", "l", Y1 + 12), ("Option", "r", Y1 + 12), name="hasContrastClass",
            msrc="0..*", mdst="1..*", side="below", msrc_side="below", mdst_side="below")
    d.assoc(("ExplanationNeed", "t"), ("ExplanationQuestion", "b", 380), name="concerns",
            msrc="0..*", mdst="1")
    d.assoc(("AskForExplanation", "t"), ("ExplanationQuestion", "b", 620), name="posed",
            msrc="0..*", mdst="1")
    d.assoc(("PragmaticExplanation", "l"), ("ExplanationQuestion", "r"), name="answered",
            msrc="0..*", mdst="1")
    d.gen("PragmaticExplanation", "DecisionSupportExplanation")
    d.assoc(("PragmaticExplanation", "r"), ("Deliberation", "l"), name="supported",
            stereo="structural", msrc="0..*", mdst="1", diamond="dst")
    return d


# ---------------------------------------------------------------------------
# Figure 6. Explanation requirements
# ---------------------------------------------------------------------------
def fig_explanation_requirements():
    d = Diagram("Explanation requirements")
    Y0, Y1, Y2, Y3 = 40, 165, 320, 425
    YL = Y1 + 55                # lane under the middle row
    d.node("Goal", "abstract", 212, Y0, "abstract")
    d.node("Requirement", "subkind", 373, Y0, "abstract")
    d.node("ExplanationNeed", "subkind", 560, Y0, "aspect")
    d.node("ExplanationQuestion", "abstract", 806, Y0, "abstract")
    d.node("SupportIntention", "subkind", 66, Y1, "aspect")
    er = d.node("ExplanationRequirement", "subkind", 373, Y1, "abstract")
    d.node("PersonalAspect", "intrinsicMode", 860, Y1, "aspect")
    bel = d.node("Belief", "intrinsicMode", 1080, Y1, "aspect")
    kids = ["ExplanatoryOutcomeRequirement", "ExplanatoryCapabilityRequirement",
            "ExplanatoryBehaviourRequirement", "ExplanatoryQualityRequirement"]
    pack([d.node(n, "subkind", 0, Y2, "abstract") for n in kids], 0, 18)
    req = d.nodes["Requirement"]
    fr = d.node("FunctionalRequirement", "subkind", d.nodes[kids[1]].cx, Y3, "abstract")
    nfr = d.node("NonFunctionalRequirement", "subkind", d.nodes[kids[3]].cx, Y3, "abstract")
    d.gen(kids[1], fr.id, src_side="b", dst_side="t")
    for k in (kids[0], kids[2]):                           # join the line above FunctionalRequirement
        n = d.nodes[k]
        d._line([(n.cx, n.y1), (n.cx, Y2 + 42), (fr.cx, Y2 + 42)])
    d.gen(kids[3], nfr.id, src_side="b", dst_side="t")
    lane_l, lane_r, lane_t = -25, bel.x1 + 25, Y0 - 55     # round the outside, to Requirement
    d.gen(fr.id, "Requirement", src_side="l", dst_side="t", dst_at=req.cx - 25,
          via=[(lane_l, Y3), (lane_l, lane_t), (req.cx - 25, lane_t)])
    d.gen(nfr.id, "Requirement", src_side="r", dst_side="t", dst_at=req.cx + 25,
          via=[(lane_r, Y3), (lane_r, lane_t), (req.cx + 25, lane_t)])
    d.gen("Requirement", "Goal", src_side="l", dst_side="r")
    d.gen("ExplanationRequirement", "Requirement")
    d.gen_bus("ExplanationRequirement", kids, Y2 - 45)
    d.assoc(("SupportIntention", "r"), ("ExplanationRequirement", "l"),
            name="hasPropositionalContent", msrc="0..*", mdst="1..*", msrc_side="below",
            mdst_side="below")
    d.assoc(("ExplanationRequirement", "r", Y1 - 18), ("ExplanationNeed", "b", 520), name="addresses",
            msrc="0..*", mdst="1", via=[(520, Y1 - 18)], seg=1, pos=0.6)
    d.assoc(("ExplanationRequirement", "r", Y1), ("ExplanationQuestion", "b", 750),
            name="specifiesAnswerTo", msrc="0..*", mdst="1", via=[(750, Y1)], seg=1,
            side="left", pos=0.45)
    d.assoc(("ExplanationNeed", "r"), ("ExplanationQuestion", "l"), name="concerns", msrc="0..*",
            mdst="1", msrc_side="below", mdst_side="below")
    d.assoc(("ExplanationQuestion", "b", 860), ("PersonalAspect", "t"), name="relevantAspect",
            msrc="0..*", mdst="1..*")
    d.assoc(("ExplanationRequirement", "r", Y1 + 16), ("PersonalAspect", "l", Y1 + 16),
            name="derivedFromAspect", msrc="0..*", mdst="0..*", side="below",
            msrc_side="below", mdst_side="below", pos=0.62)
    d.assoc(("ExplanationRequirement", "b", er.x1 - 25), ("Belief", "b"),
            name="derivedFromBelief", msrc="0..*", mdst="0..*",
            via=[(er.x1 - 25, YL), (bel.cx, YL)], seg=1, pos=0.7)
    return d


# ---------------------------------------------------------------------------
# Figure 7. Knowledge and its justification
# ---------------------------------------------------------------------------
def fig_knowledge_and_justification():
    d = Diagram("Knowledge and its justification")
    Y0, Y1 = 40, 170
    d.node("EpistemicState", "situation", 110, Y0, "situation")
    d.node("Belief", "intrinsicMode", 400, Y0, "aspect")
    d.node("Knowledge", "role", 400, Y1, "aspect")
    d.node("Justification", "relator", 680, Y1, "relator")
    d.node("EpistemicGround", "roleMixin", 960, Y1, "mixed")

    d.assoc(("EpistemicState", "r"), ("Belief", "l"), name="includesBelief", stereo="presence",
            msrc="0..*", mdst="1..*")
    d.gen("Knowledge", "Belief")
    d.assoc(("Justification", "l"), ("Knowledge", "r"), stereo="mediation", msrc="1..*", mdst="1")
    d.assoc(("Justification", "r"), ("EpistemicGround", "l"), stereo="mediation", msrc="1..*",
            mdst="1..*")
    return d


# ---------------------------------------------------------------------------
# Figure 9. Value and risk of the options (figure 8 is drawn by make_fig8.py)
# ---------------------------------------------------------------------------
def value_and_risk(d, X0=0, Y0=0, p=""):
    """Draw how options are evaluated, at (X0, Y0), with node ids prefixed by `p`."""
    R0, R1, R2, R3 = Y0 + 40, Y0 + 190, Y0 + 340, Y0 + 480
    def N(n, x, y, minw=0):
        st, nat = STEREO[n]
        return d.node(p + n, st, X0 + x, y, nat, name=n, minw=minw)
    def A(src, dst, **kw):
        d.assoc((p + src[0],) + src[1:], (p + dst[0],) + dst[1:], **kw)
    N("Deliberation", 420, R0)
    per = N("Person", 660, R0, minw=110)
    opt = N("Option", 1080, R0, minw=110)
    N("PersonalPreference", 60, R1)
    va = N("ValueAscription", 420, R1, minw=190)
    vc = N("ValueAscriptionComponent", 900, R1, minw=230)
    N("PersonalAspect", 1260, R1)
    N("Value", 60, R2)
    ra = N("RiskAssessment", 420, R2)
    ga = N("GainAscription", 1010, R2)
    la = N("LossAscription", 790, R2)
    N("Risk", 60, R3)

    A(("ValueAscription", "t"), ("Deliberation", "b"), name="createdIn", stereo="creation",
      msrc="0..*", mdst="1", side="left")
    xa, xc = per.cx - 30, per.cx + 30
    A(("ValueAscription", "t", va.cx + 70), ("Person", "b", xa), stereo="characterization",
      msrc="0..*", mdst="1", via=[(va.cx + 70, R1 - 60), (xa, R1 - 60)], seg=1, side="below",
      mdst_side="left")
    A(("ValueAscriptionComponent", "t", vc.cx - 70), ("Person", "b", xc), stereo="characterization",
      msrc="0..*", mdst="1", via=[(vc.cx - 70, R1 - 60), (xc, R1 - 60)], seg=1)
    A(("ValueAscriptionComponent", "t", vc.cx + 90), ("Option", "b"), name="judges",
      stereo="externalDependence", msrc="0..*", mdst="1",
      via=[(vc.cx + 90, R1 - 60), (opt.cx, R1 - 60)], seg=2, pos=0.3)
    top = R0 - 60
    A(("ValueAscription", "l", R1 - 12), ("Option", "t"), name="ascribesValueTo",
      stereo="externalDependence", msrc="0..*", mdst="1",
      via=[(X0 + 250, R1 - 12), (X0 + 250, top), (opt.cx, top)], seg=2)
    A(("PersonalPreference", "r", R1 + 10), ("ValueAscription", "l", R1 + 10),
      name="comparesAscription", msrc="0..*", mdst="0..*", side="below", msrc_side="below",
      mdst_side="below")
    A(("ValueAscription", "r"), ("ValueAscriptionComponent", "l"), name="hasComponent", msrc="1",
      mdst="1..*", diamond="src")
    A(("ValueAscriptionComponent", "r"), ("PersonalAspect", "l"), name="considers", msrc="0..*",
      mdst="1..*")
    A(("Value", "r"), ("ValueAscription", "b", va.cx - 70), stereo="characterization", msrc="1",
      mdst="1", via=[(va.cx - 70, R2)], seg=0)
    A(("Risk", "r"), ("RiskAssessment", "b"), stereo="characterization", msrc="1", mdst="1",
      via=[(ra.cx, R3)], seg=0)
    A(("RiskAssessment", "r"), ("LossAscription", "l"), name="hasLossComponent", msrc="0..1",
      mdst="1..*", diamond="src")
    d.gen(p + "RiskAssessment", p + "ValueAscription")
    d.gen(p + "Risk", p + "Value")
    d.gen_bus(p + "ValueAscriptionComponent", [p + "LossAscription", p + "GainAscription"], R2 - 60)


def fig_value_and_risk():
    d = Diagram("Value and risk of the options")
    value_and_risk(d)
    return d


# ---------------------------------------------------------------------------
# The whole conceptual model, in three panels:
#   (a) the taxonomy: every class and every specialization;
#   (b) the relations: every association not in (c), among the classes that take
#       part in one;
#   (c) the associations of the parts reused from DMOnto, COVER and NFRO.
# Panel (b) positions (REL_POS) were chosen to keep line crossings few; its
# lines are routed automatically by ontouml_router.
# ---------------------------------------------------------------------------
STEREO = {"Agent":("category","object"),"Person":("kind","object"),"ArtificialAgent":("kind","object"),
 "Disposition":("category","aspect"),"MentalMoment":("category","aspect"),"PersonalAspect":("intrinsicMode","aspect"),
 "Belief":("intrinsicMode","aspect"),"Desire":("intrinsicMode","aspect"),"Intention":("intrinsicMode","aspect"),
 "PersonalGoal":("subkind","aspect"),"PersonalValue":("subkind","aspect"),"PersonalPreference":("subkind","aspect"),
 "ExplanationSeekingDisposition":("subkind","aspect"),"AffectiveTendency":("subkind","aspect"),
 "Knowledge":("role","aspect"),"Justification":("relator","relator"),"EpistemicGround":("roleMixin","mixed"),
 "ExplanationNeed":("subkind","aspect"),"Decision":("historicalRole","aspect"),
 "ExplanationSeekingIntention":("historicalRole","aspect"),"SupportIntention":("subkind","aspect"),
 "EpistemicState":("situation","situation"),"DecisionContext":("situation","situation"),
 "ExplanationRequestReceived":("situation","situation"),"ExplanationTrigger":("situation","situation"),
 "AspectConflict":("subkind","situation"),"KnowledgeGap":("subkind","situation"),"Surprise":("subkind","situation"),
 "Option":("roleMixin","object"),
 "Deliberation":("event","event"),"AskForExplanation":("event","event"),
 "DecisionSupportExplanation":("event","event"),"PragmaticExplanation":("subkind","event"),
 "ExplanationQuestion":("abstract","abstract"),"Goal":("abstract","abstract"),"Requirement":("subkind","abstract"),
 "ExplanationRequirement":("subkind","abstract"),"ExplanatoryOutcomeRequirement":("subkind","abstract"),
 "ExplanatoryCapabilityRequirement":("subkind","abstract"),"ExplanatoryBehaviourRequirement":("subkind","abstract"),
 "ExplanatoryQualityRequirement":("subkind","abstract"),
 "FunctionalRequirement":("subkind","abstract"),"NonFunctionalRequirement":("subkind","abstract"),
 "ValueAscription":("extrinsicMode","aspect"),"ValueAscriptionComponent":("extrinsicMode","aspect"),
 "GainAscription":("subkind","aspect"),"LossAscription":("subkind","aspect"),
 "RiskAssessment":("subkind","aspect"),"Value":("quality","aspect"),"Risk":("subkind","aspect")}
COLW, ROWH = 345, 180
REL_MINW = {"DecisionContext": 200, "Deliberation": 200, "ExplanationQuestion": 200,
            "DecisionSupportExplanation": 220, "ExplanationNeed": 160, "PersonalAspect": 160, "Option": 130}

REL_POS = {
    "Justification": (0, 0),
    "Knowledge": (1, 0),
    "ExplanationRequirement": (3, 0),
    "Disposition": (5, 0),
    "Agent": (6, 0),
    "EpistemicGround": (0, 1),
    "ExplanationQuestion": (1, 1),
    "PragmaticExplanation": (2, 1),
    "ExplanationNeed": (3, 1),
    "DecisionSupportExplanation": (4, 1),
    "SupportIntention": (5, 1),
    "ExplanationRequestReceived": (6, 1),
    "AspectConflict": (2, 0),
    "ExplanationTrigger": (4, 0),
    "KnowledgeGap": (1, 2),
    "PersonalAspect": (2, 2),
    "ArtificialAgent": (4, 2),
    "ExplanationSeekingDisposition": (5, 2),
    "AffectiveTendency": (6, 2),
    "PersonalPreference": (0, 3),
    "Option": (1, 3),
    "DecisionContext": (2, 3),
    "Deliberation": (3, 3),
    "ExplanationSeekingIntention": (4, 3),
    "PersonalGoal": (5, 3),
    "Goal": (6, 3),
    "Decision": (3, 4),
    "AskForExplanation": (4, 4),
    "EpistemicState": (2, 5),
    "Belief": (3, 5),
    "Person": (4, 5),
    "Desire": (5, 5),
    "Surprise": (3, 6),
}


def full_model_taxonomy(d, X0=0, Y0=0):
    def N(n, x, y):
        st, nat = STEREO[n]
        node = d.node("T:" + n, st, X0 + x, Y0 + y, nat, name=n)
        return node
    def right_of(n, trunk, gap=26):
        node = d.nodes["T:" + n]; node.cx = X0 + trunk + gap + node.w / 2
    N("Agent", 120, 40); N("Person", 60, 170); N("ArtificialAgent", 200, 170)
    N("Disposition", 560, 40); N("MentalMoment", 420, 170); N("PersonalAspect", 760, 170)
    N("Desire", 300, 300); N("Belief", 420, 300); N("Intention", 545, 300)
    N("ExplanationNeed", 300, 420); N("Knowledge", 420, 420)
    for i, n in enumerate(["SupportIntention", "Decision", "ExplanationSeekingIntention"]):
        N(n, 0, 420 + 62 * i); right_of(n, 545)
    for i, n in enumerate(["PersonalGoal", "PersonalValue", "PersonalPreference",
                           "ExplanationSeekingDisposition", "AffectiveTendency"]):
        N(n, 0, 250 + 62 * i); right_of(n, 760)
    N("DecisionSupportExplanation", 1100, 40); N("PragmaticExplanation", 1100, 170)
    N("ExplanationTrigger", 1680, 40); N("AspectConflict", 1550, 170)
    N("KnowledgeGap", 1680, 170); N("Surprise", 1810, 170)
    N("Goal", 1390, 40); N("Requirement", 1390, 170); N("ExplanationRequirement", 1390, 300)
    kids = ["ExplanatoryOutcomeRequirement", "ExplanatoryCapabilityRequirement",
            "ExplanatoryBehaviourRequirement", "ExplanatoryQualityRequirement"]
    for i, n in enumerate(kids):
        N(n, 0, 390 + 58 * i); right_of(n, 1320)
    T = lambda n: "T:" + n
    d.gen_bus(T("Agent"), [T("Person"), T("ArtificialAgent")], Y0 + 110)
    d.gen_bus(T("Disposition"), [T("MentalMoment"), T("PersonalAspect")], Y0 + 110)
    d.gen_bus(T("MentalMoment"), [T("Desire"), T("Belief"), T("Intention")], Y0 + 240)
    d.gen(T("ExplanationNeed"), T("Desire")); d.gen(T("Knowledge"), T("Belief"))
    d.gen_trunk(T("Intention"), [T("SupportIntention"), T("Decision"), T("ExplanationSeekingIntention")], X0 + 545)
    d.gen_trunk(T("PersonalAspect"), [T("PersonalGoal"), T("PersonalValue"), T("PersonalPreference"),
                                      T("ExplanationSeekingDisposition"), T("AffectiveTendency")], X0 + 760)
    d.gen(T("PragmaticExplanation"), T("DecisionSupportExplanation"))
    d.gen_bus(T("ExplanationTrigger"), [T("AspectConflict"), T("KnowledgeGap"), T("Surprise")], Y0 + 110)
    d.gen(T("Requirement"), T("Goal"))
    N("FunctionalRequirement", 1610, 300); N("NonFunctionalRequirement", 1815, 300)
    d.gen_bus(T("Requirement"), [T("ExplanationRequirement"), T("FunctionalRequirement"),
                                 T("NonFunctionalRequirement")], Y0 + 240)
    d.gen(T(kids[2]), T("FunctionalRequirement"), src_side="r", dst_at=X0 + 1660,
          via=[(X0 + 1660, Y0 + 506)])
    for k in kids[:2]:                                     # join that line
        n = d.nodes[T(k)]
        d._line([(n.x1, n.cy), (X0 + 1660, n.cy)])
    d.gen(T(kids[3]), T("NonFunctionalRequirement"), src_side="r", via=[(X0 + 1815, Y0 + 564)])
    N("ValueAscription", 2010, 300); N("RiskAssessment", 2010, 420)
    N("ValueAscriptionComponent", 2230, 300); N("GainAscription", 2160, 420); N("LossAscription", 2300, 420)
    N("Value", 2420, 300); N("Risk", 2420, 420)
    d.gen(T("RiskAssessment"), T("ValueAscription")); d.gen(T("Risk"), T("Value"))
    d.gen_bus(T("ValueAscriptionComponent"), [T("GainAscription"), T("LossAscription")], Y0 + 370)
    d.gen_trunk(T("ExplanationRequirement"), [T(k) for k in kids], X0 + 1320)
    # the characterizations belong to the taxonomy of mental moments too, but are drawn in (b)

def full_model_assocs(r):
    A = r.add
    A("Disposition", "Agent", stereo="characterization", msrc="0..*", mdst="1")
    A("Desire", "Person", stereo="characterization", msrc="0..*", mdst="1")
    A("Justification", "Knowledge", stereo="mediation", msrc="1..*", mdst="1")
    A("Justification", "EpistemicGround", stereo="mediation", msrc="1..*", mdst="1..*")
    A("EpistemicState", "Belief", name="includesBelief", stereo="presence", msrc="0..*", mdst="1..*")
    A("EpistemicState", "DecisionContext", name="isProperPartOf", msrc="1..*", mdst="0..*", diamond="dst")
    A("DecisionContext", "PersonalAspect", name="includesPersonalAspect", stereo="presence", msrc="0..*", mdst="0..*")
    A("DecisionContext", "Option", name="includesOption", stereo="presence", msrc="0..*", mdst="2..*")
    A("DecisionContext", "Deliberation", name="triggers", stereo="triggering", msrc="1", mdst="0..*")
    A("ExplanationNeed", "Deliberation", name="createdIn", stereo="creation", msrc="0..*", mdst="1")
    A("ExplanationNeed", "Deliberation", name="manifestedBy", stereo="manifestation", msrc="0..*", mdst="0..*")
    A("PersonalAspect", "Deliberation", name="manifestedBy", stereo="manifestation", msrc="0..*", mdst="0..*")
    A("Belief", "Deliberation", name="manifestedBy", stereo="manifestation", msrc="0..*", mdst="0..*")
    A("ExplanationSeekingDisposition", "Deliberation", name="manifestedBy", stereo="manifestation", msrc="0..*", mdst="0..*")
    A("Deliberation", "Option", name="evaluated", msrc="0..*", mdst="2..*")
    A("Person", "Deliberation", name="participatedInDeliberation", stereo="participation", msrc="1..*", mdst="0..*")
    A("Decision", "Deliberation", name="createdIn", stereo="creation", msrc="0..*", mdst="1")
    A("ExplanationSeekingIntention", "Deliberation", name="createdIn", stereo="creation", msrc="0..*", mdst="1")
    A("ExplanationSeekingIntention", "AskForExplanation", name="manifestedBy", stereo="manifestation", msrc="1", mdst="0..*")
    A("Person", "AskForExplanation", name="participatedInAskForExplanation", stereo="participation", msrc="1", mdst="0..*")
    A("AskForExplanation", "ExplanationRequestReceived", name="broughtAbout", stereo="bringingAbout", msrc="1", mdst="1")
    A("SupportIntention", "ExplanationRequestReceived", name="arisesFrom", stereo="historicalDependence", msrc="0..1", mdst="1")
    A("SupportIntention", "DecisionSupportExplanation", name="manifestedBy", stereo="manifestation", msrc="1", mdst="0..*")
    A("SupportIntention", "DecisionSupportExplanation", name="terminatedBy", stereo="termination", msrc="0..1", mdst="0..1")
    A("ExplanationNeed", "DecisionSupportExplanation", name="terminatedBy", stereo="termination", msrc="0..1", mdst="0..1")
    A("ExplanationNeed", "ExplanationTrigger", name="arisesFrom", stereo="historicalDependence", msrc="0..*", mdst="1..*")
    A("ExplanationTrigger", "DecisionContext", name="isProperPartOf", msrc="0..*", mdst="1..*", diamond="dst")
    A("AspectConflict", "PersonalAspect", name="involvesAspect", stereo="presence", msrc="0..*", mdst="2..*")
    A("AspectConflict", "Option", name="involvesOption", stereo="presence", msrc="0..*", mdst="2..*")
    A("KnowledgeGap", "Belief", name="involvesBelief", stereo="presence", msrc="0..*", mdst="1..*")
    A("Surprise", "Belief", name="involvesBelief", stereo="presence", msrc="0..*", mdst="2..*")
    A("DecisionSupportExplanation", "EpistemicState", name="created", stereo="bringingAbout", msrc="0..1", mdst="1")
    A("ArtificialAgent", "DecisionSupportExplanation", name="participatedIn", stereo="participation", msrc="1..*", mdst="0..*")
    A("SupportIntention", "ExplanationRequirement", name="hasPropositionalContent", msrc="0..*", mdst="1..*")
    A("PersonalGoal", "Goal", name="hasPropositionalContent", msrc="0..*", mdst="1")
    A("PersonalPreference", "Option", name="prefers", msrc="0..*", mdst="1")
    A("PersonalPreference", "Option", name="over", msrc="0..*", mdst="1..*")
    A("ExplanationQuestion", "Option", name="hasTopic", msrc="0..*", mdst="1")
    A("ExplanationQuestion", "Option", name="hasContrastClass", msrc="0..*", mdst="1..*")
    A("ExplanationQuestion", "PersonalAspect", name="relevantAspect", msrc="0..*", mdst="1..*")
    A("ExplanationQuestion", "DecisionContext", name="askedIn", msrc="0..*", mdst="1")
    A("ExplanationNeed", "ExplanationQuestion", name="concerns", msrc="0..*", mdst="1")
    A("AskForExplanation", "ExplanationQuestion", name="posed", msrc="0..*", mdst="1")
    A("PragmaticExplanation", "ExplanationQuestion", name="answered", msrc="0..*", mdst="1")
    A("PragmaticExplanation", "Deliberation", name="supported", stereo="structural", msrc="0..*", mdst="1", diamond="dst")
    A("ExplanationRequirement", "ExplanationNeed", name="addresses", msrc="0..*", mdst="1")
    A("ExplanationRequirement", "ExplanationQuestion", name="specifiesAnswerTo", msrc="0..*", mdst="1")
    A("ExplanationRequirement", "PersonalAspect", name="derivedFromAspect", msrc="0..*", mdst="0..*")
    A("ExplanationRequirement", "Belief", name="derivedFromBelief", msrc="0..*", mdst="0..*")


def fig_full_model(pos=None, legend=True):
    pos = pos or REL_POS
    d = Diagram("DExOnto: the whole conceptual model")
    full_model_taxonomy(d, 40, 40)
    tax_bottom = max(n.y1 for n in d.nodes.values())
    Y0 = tax_bottom + 120
    X0 = 120
    for n, (x, y) in pos.items():
        st, nat = STEREO[n]
        d.node(n, st, X0 + x * COLW, Y0 + y * ROWH, nat, minw=REL_MINW.get(n, 0))
    d.caption_text(20, 20, "(a) Taxonomy: every class and every specialization", size=15)
    d.caption_text(20, Y0 - 70, "(b) Relations: every association not in (c) (classes as in (a))", size=15)
    # separator
    d.ops.append(("line", [(10, Y0 - 95), (X0 + 7 * COLW, Y0 - 95)], None))
    if legend:
        # the router's grid starts at the topmost box, the first swatch: moving it reroutes (b)
        legend_column(d, 2000, 36.5)
        legend_sources(d, 2230, 36.5)
    r = Router(d)
    r.mark_existing_lines()
    # keep the relation lines out of the taxonomy panel
    for i in range(r._gx(0), r._gx(2600) + 1):
        for j in range(r._gy(-200), r._gy(Y0 - 100) + 1):
            r.blocked.add((i, j))
    full_model_assocs(r)
    r.route_all()
    # panel (c), under everything that (b) draws
    Y1 = Y0 + 7 * ROWH + 40
    d.ops.append(("line", [(10, Y1), (X0 + 7 * COLW, Y1)], None))
    d.caption_text(20, Y1 + 25, "(c) Relations of the parts reused from DMOnto, COVER and NFRO", size=15)
    value_and_risk(d, 120, Y1 + 110, "C:")
    for n, x, y in (("Intention", 1800, 150), ("Goal", 2150, 150), ("EpistemicState", 2150, 300)):
        d.node("C:" + n, *[STEREO[n][0], x, Y1 + y, STEREO[n][1]], name=n)
    d.assoc(("C:Intention", "r"), ("C:Goal", "l"), name="hasPropositionalContent", msrc="0..*", mdst="1..*")
    d.assoc(("C:EpistemicState", "t"), ("C:Goal", "b"), name="satisfies", msrc="0..*", mdst="0..*")
    return d


# ---------------------------------------------------------------------------
# Legend
# ---------------------------------------------------------------------------
def fig_legend():
    d = Diagram("Colour legend")
    items = [("object", "Object (kind, role, category)"), ("aspect", "Mode or quality"),
             ("relator", "Relator"), ("event", "Event"), ("situation", "Situation"),
             ("abstract", "Abstract individual"), ("mixed", "Several natures")]
    x = 0
    for nature, label in items:
        n = d.node(label, "", 0, 0, nature)
        n.name, n.stereo = "", ""
        n.w, n.h = 22, 14
        n.cx, n.cy = x + 11, 0
        d.caption_text(x + 28, 4, label, size=11)
        x += 28 + text_width(label, 11) + 22
    return d


FIGURES = [
    ("fig1-agents-and-mental-moments", fig_agents_and_mental_moments),
    ("fig2-decision-context-and-deliberation", fig_decision_context_and_deliberation),
    ("fig3-explanation-process", fig_explanation_process),
    ("fig4-personal-aspects-and-options", fig_personal_aspects_and_options),
    ("fig5-pragmatic-explanation", fig_pragmatic_explanation),
    ("fig6-explanation-requirements", fig_explanation_requirements),
    ("fig7-knowledge-and-justification", fig_knowledge_and_justification),
    ("fig9-value-and-risk-of-options", fig_value_and_risk),
    ("legend", fig_legend),
    ("full-model", fig_full_model),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    broken = {}
    for stem, make in FIGURES:
        d = make()
        found = problems(d)
        if found:
            broken[stem] = found
            print(f"{stem}: NOT WRITTEN, {len(found)} layout problem(s)")
            for p in found:
                print("    " + p)
            continue
        W, H = d.save(os.path.join(OUT, stem), png_width_px=10000 if stem == "full-model" else 4200)
        print(f"{stem}: {W:.0f} x {H:.0f} pt")
    if broken:
        sys.exit(1)
