"""Figures of DExOnto for the paper.

Run with a Python that has Pillow and ReportLab installed:
    python make_figures.py [output-directory]
Each figure is written as PDF (vector, fonts embedded), SVG (vector) and PNG.
Layouts are by hand; the model they draw is dexonto.tonto.
"""
import os
import sys
from ontouml_render import Diagram, COLOURS, text_width, NAME_SIZE, STEREO_SIZE
from ontouml_router import Router

OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))


def right_of(d, nid, trunk_x, gap=26):
    """Place a node so that its left side sits `gap` to the right of a trunk."""
    n = d.nodes[nid]
    n.cx = trunk_x + gap + n.w / 2


# ---------------------------------------------------------------------------
# Figure 1. Agents, dispositions and mental moments
# ---------------------------------------------------------------------------
def fig_agents_and_mental_moments():
    d = Diagram("Agents, dispositions and mental moments")
    d.node("Agent", "category", 120, 40, "object")
    d.node("Person", "kind", 60, 170, "object")
    d.node("ArtificialAgent", "kind", 200, 170, "object")
    d.node("Disposition", "category", 560, 40, "aspect")
    d.node("MentalMoment", "category", 420, 170, "aspect")
    d.node("PersonalAspect", "intrinsicMode", 760, 170, "aspect")
    d.node("Desire", "intrinsicMode", 300, 300, "aspect")
    d.node("Belief", "intrinsicMode", 420, 300, "aspect")
    d.node("Intention", "intrinsicMode", 545, 300, "aspect")
    d.node("ExplanationNeed", "subkind", 300, 420, "aspect")
    d.node("Knowledge", "role", 420, 420, "aspect")
    for i, (n, st) in enumerate([("SupportIntention", "subkind"), ("Decision", "historicalRole"),
                                 ("ExplanationSeekingIntention", "historicalRole")]):
        d.node(n, st, 0, 420 + 62 * i, "aspect")
        right_of(d, n, 545)
    for i, n in enumerate(["PersonalGoal", "PersonalValue", "PersonalPreference",
                           "ExplanationSeekingDisposition", "AffectiveTendency"]):
        d.node(n, "subkind", 0, 250 + 62 * i, "aspect")
        right_of(d, n, 760)

    d.gen_bus("Agent", ["Person", "ArtificialAgent"], 110)
    d.gen_bus("Disposition", ["MentalMoment", "PersonalAspect"], 110)
    d.gen_bus("MentalMoment", ["Desire", "Belief", "Intention"], 240)
    d.gen("ExplanationNeed", "Desire")
    d.gen("Knowledge", "Belief")
    d.gen_trunk("Intention", ["SupportIntention", "Decision", "ExplanationSeekingIntention"], 545)
    d.gen_trunk("PersonalAspect", ["PersonalGoal", "PersonalValue", "PersonalPreference",
                                   "ExplanationSeekingDisposition", "AffectiveTendency"], 760)

    d.assoc(("Disposition", "l"), ("Agent", "r"), stereo="characterization", msrc="0..*", mdst="1")
    desire = d.nodes["Desire"]
    d.assoc(("Desire", "l"), ("Person", "b"), stereo="characterization", msrc="0..*", mdst="1",
            via=[(60, 300)], seg=0)
    return d


# ---------------------------------------------------------------------------
# Figure 2. Decision context, explanation need and deliberation
# ---------------------------------------------------------------------------
def fig_decision_context_and_deliberation():
    d = Diagram("Decision context, explanation need and deliberation")
    Y0, Y1, Y2 = 40, 175, 310
    d.node("EpistemicState", "situation", 290, Y0, "situation")
    d.node("DecisionContext", "situation", 670, Y0, "situation", minw=200)
    d.node("Option", "roleMixin", 960, Y0, "object")
    d.node("Belief", "intrinsicMode", 290, Y1, "aspect")
    d.node("ExplanationNeed", "subkind", 500, Y1, "aspect")
    d.node("PersonalAspect", "intrinsicMode", 725, Y1, "aspect")
    d.node("Decision", "historicalRole", 860, Y1, "aspect")
    d.node("Person", "kind", 36, Y2, "object")
    d.node("Deliberation", "event", 575, Y2, "event", minw=650)

    d.assoc(("EpistemicState", "r"), ("DecisionContext", "l"), name="isProperPartOf",
            msrc="1..*", mdst="0..*", diamond="dst")
    d.assoc(("EpistemicState", "b"), ("Belief", "t"), name="includesBelief", stereo="presence",
            msrc="0..*", mdst="1..*", side="left", msrc_side="left", mdst_side="left")
    d.assoc(("DecisionContext", "b", 625), ("Deliberation", "t", 625), name="triggers",
            stereo="triggering", msrc="1", mdst="0..*", pos=0.2)
    d.assoc(("DecisionContext", "b", 725), ("PersonalAspect", "t", 725), name="includesPersonalAspect",
            stereo="presence", msrc="0..*", mdst="0..*")
    d.assoc(("DecisionContext", "r"), ("Option", "l"), name="includesOption", stereo="presence",
            msrc="0..*", mdst="2..*")
    d.assoc(("Belief", "b"), ("Deliberation", "t", 290), name="manifestedBy", stereo="manifestation",
            msrc="0..*", mdst="0..*")
    d.assoc(("ExplanationNeed", "b", 480), ("Deliberation", "t", 480), name="createdIn",
            stereo="creation", msrc="0..*", mdst="1", side="left", msrc_side="left",
            mdst_side="left")
    d.assoc(("ExplanationNeed", "b", 520), ("Deliberation", "t", 520), name="manifestedBy",
            stereo="manifestation", msrc="0..*", mdst="0..*")
    d.assoc(("PersonalAspect", "b", 725), ("Deliberation", "t", 725), name="manifestedBy",
            stereo="manifestation", msrc="0..*", mdst="0..*")
    d.assoc(("Decision", "b", 860), ("Deliberation", "t", 860), name="createdIn", stereo="creation",
            msrc="0..*", mdst="1")
    d.assoc(("Deliberation", "r"), ("Option", "b"), name="evaluated", msrc="0..*", mdst="2..*",
            via=[(960, Y2)], seg=1)
    d.assoc(("Person", "r"), ("Deliberation", "l"), name="participatedInDeliberation",
            stereo="participation", msrc="1..*", mdst="0..*", msrc_side="below", mdst_side="below")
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
            msrc="0..*", mdst="1")
    return d


# ---------------------------------------------------------------------------
# Figure 4. Personal aspects and options in the decision context
# ---------------------------------------------------------------------------
def fig_personal_aspects_and_options():
    d = Diagram("Personal aspects and options in the decision context")
    d.node("DecisionContext", "situation", 480, 40, "situation", minw=230)
    d.node("PersonalAspect", "intrinsicMode", 170, 160, "aspect")
    d.node("Option", "roleMixin", 880, 160, "object")
    d.node("PersonalGoal", "subkind", 60, 300, "aspect")
    d.node("PersonalValue", "subkind", 210, 300, "aspect")
    d.node("ExplanationSeekingDisposition", "subkind", 425, 300, "aspect")
    d.node("PersonalPreference", "subkind", 660, 300, "aspect")
    d.node("AffectiveTendency", "subkind", 795, 300, "aspect")
    d.node("Goal", "abstract", 60, 430, "abstract")

    d.assoc(("DecisionContext", "l"), ("PersonalAspect", "t"), name="includesPersonalAspect",
            stereo="presence", msrc="0..*", mdst="0..*", via=[(170, 40)], seg=1)
    d.assoc(("DecisionContext", "r"), ("Option", "t"), name="includesOption", stereo="presence",
            msrc="0..*", mdst="2..*", via=[(880, 40)], seg=1, side="left",
            mdst_side="left")
    d.gen_bus("PersonalAspect", ["PersonalGoal", "PersonalValue", "ExplanationSeekingDisposition",
                                 "PersonalPreference", "AffectiveTendency"], 236)
    d.assoc(("PersonalPreference", "r", 292), ("Option", "b", 850), name="prefers", msrc="0..*",
            mdst="1", via=[(850, 292)], seg=0, mdst_side="left")
    d.assoc(("PersonalPreference", "r", 312), ("Option", "b", 910), name="over", msrc="0..*",
            mdst="1..*", via=[(910, 312)], seg=0, side="below", msrc_side="below")
    d.assoc(("PersonalGoal", "b"), ("Goal", "t"), name="hasPropositionalContent", msrc="0..*",
            mdst="1")
    return d


# ---------------------------------------------------------------------------
# Figure 5. Pragmatic explanation
# ---------------------------------------------------------------------------
def fig_pragmatic_explanation():
    d = Diagram("Pragmatic explanation")
    d.node("PersonalAspect", "intrinsicMode", 110, 40, "aspect")
    d.node("DecisionContext", "situation", 450, 40, "situation")
    d.node("Option", "roleMixin", 90, 200, "object")
    d.node("ExplanationQuestion", "abstract", 400, 200, "abstract", minw=210)
    d.node("DecisionSupportExplanation", "event", 740, 200, "event")
    d.node("ExplanationNeed", "subkind", 110, 350, "aspect")
    d.node("PragmaticExplanation", "subkind", 740, 350, "event")
    d.node("AskForExplanation", "event", 400, 480, "event")
    d.node("Deliberation", "event", 740, 480, "event")
    d.node("ExplanationRequirement", "subkind", 770, 40, "abstract")

    d.assoc(("ExplanationRequirement", "l"), ("ExplanationQuestion", "r"), name="specifiesAnswerTo",
            msrc="0..*", mdst="1", via=[(585, 40), (585, 200)], seg=1)
    d.assoc(("ExplanationQuestion", "t", 450), ("DecisionContext", "b", 450), name="askedIn",
            msrc="0..*", mdst="1")
    d.assoc(("ExplanationQuestion", "t", 345), ("PersonalAspect", "r"), name="relevantAspect",
            msrc="0..*", mdst="1..*", via=[(345, 40)], seg=1)
    d.assoc(("ExplanationQuestion", "l", 190), ("Option", "r", 190), name="hasTopic", msrc="0..*",
            mdst="1")
    d.assoc(("ExplanationQuestion", "l", 212), ("Option", "r", 212), name="hasContrastClass",
            msrc="0..*", mdst="1..*", side="below", msrc_side="below", mdst_side="below")
    d.assoc(("ExplanationNeed", "r"), ("ExplanationQuestion", "b", 345), name="concerns",
            msrc="0..*", mdst="1", via=[(345, 350)], seg=0, mdst_side="left")
    d.assoc(("AskForExplanation", "t"), ("ExplanationQuestion", "b", 400), name="posed",
            msrc="0..*", mdst="1", pos=0.62)
    d.assoc(("PragmaticExplanation", "l"), ("ExplanationQuestion", "b", 455), name="answered",
            msrc="0..*", mdst="1", via=[(455, 350)], seg=0)
    d.gen("PragmaticExplanation", "DecisionSupportExplanation")
    d.assoc(("PragmaticExplanation", "b"), ("Deliberation", "t"), name="supported",
            stereo="structural", msrc="0..*", mdst="1", diamond="dst", mdst_side="left")
    return d


# ---------------------------------------------------------------------------
# Figure 6. Explanation requirements
# ---------------------------------------------------------------------------
def fig_explanation_requirements():
    d = Diagram("Explanation requirements")
    Y0, Y1, Y2 = 40, 165, 280
    d.node("Goal", "abstract", 212, Y0, "abstract")
    d.node("Requirement", "subkind", 373, Y0, "abstract")
    d.node("ExplanationNeed", "subkind", 560, Y0, "aspect")
    d.node("ExplanationQuestion", "abstract", 806, Y0, "abstract")
    d.node("SupportIntention", "subkind", 66, Y1, "aspect")
    d.node("ExplanationRequirement", "subkind", 373, Y1, "abstract")
    d.node("PersonalAspect", "intrinsicMode", 840, Y1, "aspect")
    d.node("Belief", "intrinsicMode", 840, Y2, "aspect")
    kids = ["ExplanatoryOutcomeRequirement", "ExplanatoryCapabilityRequirement",
            "ExplanatoryBehaviourRequirement", "ExplanatoryQualityRequirement"]
    x = 0
    for n in kids:
        d.node(n, "subkind", 0, Y2, "abstract")
        k = d.nodes[n]; k.cx = x + k.w / 2; x += k.w + 18
    d.gen("Requirement", "Goal", src_side="l", dst_side="r")
    d.gen("ExplanationRequirement", "Requirement")
    d.gen_bus("ExplanationRequirement", kids, Y2 - 45)
    d.assoc(("SupportIntention", "r"), ("ExplanationRequirement", "l"),
            name="hasPropositionalContent", msrc="0..*", mdst="1..*", msrc_side="below",
            mdst_side="below")
    d.assoc(("ExplanationRequirement", "r", Y1 - 10), ("ExplanationNeed", "b", 520), name="addresses",
            msrc="0..*", mdst="1", via=[(520, Y1 - 10)], seg=1, pos=0.7)
    d.assoc(("ExplanationRequirement", "r", Y1 + 12), ("ExplanationQuestion", "b", 750),
            name="specifiesAnswerTo", msrc="0..*", mdst="1", via=[(750, Y1 + 12)], seg=1,
            side="left", pos=0.45, msrc_side="below")
    d.assoc(("ExplanationNeed", "r"), ("ExplanationQuestion", "l"), name="concerns", msrc="0..*",
            mdst="1", msrc_side="below", mdst_side="below")
    d.assoc(("ExplanationQuestion", "b", 840), ("PersonalAspect", "t"), name="relevantAspect",
            msrc="0..*", mdst="1..*")
    d.assoc(("ExplanationRequirement", "r", Y1 + 26), ("PersonalAspect", "l", Y1 + 26),
            name="derivedFromAspect", msrc="0..*", mdst="0..*", via=[(720, Y1 + 26),
            (720, Y1)], seg=1)
    d.assoc(("ExplanationRequirement", "r", Y1 + 38), ("Belief", "l", Y2),
            name="derivedFromBelief", msrc="0..*", mdst="0..*", via=[(700, Y1 + 38),
            (700, Y2)], seg=1)
    return d


# ---------------------------------------------------------------------------
# Figure 7. Knowledge and its justification
# ---------------------------------------------------------------------------
def fig_knowledge_and_justification():
    d = Diagram("Knowledge and its justification")
    d.node("EpistemicState", "situation", 110, 40, "situation")
    d.node("Belief", "intrinsicMode", 110, 165, "aspect")
    d.node("Knowledge", "role", 110, 290, "aspect")
    d.node("Justification", "relator", 360, 290, "relator")
    d.node("EpistemicGround", "roleMixin", 610, 290, "mixed")

    d.assoc(("EpistemicState", "b"), ("Belief", "t"), name="includesBelief", stereo="presence",
            msrc="0..*", mdst="1..*")
    d.gen("Knowledge", "Belief")
    d.assoc(("Justification", "l"), ("Knowledge", "r"), stereo="mediation", msrc="1..*", mdst="1")
    d.assoc(("Justification", "r"), ("EpistemicGround", "l"), stereo="mediation", msrc="1..*",
            mdst="1..*")
    return d


# ---------------------------------------------------------------------------
# The whole conceptual model, in two panels:
#   (a) the taxonomy: every class and every specialization;
#   (b) the relations: every association, among the classes that take part in one.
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
 "ExplanationRequestReceived":("situation","situation"),"Option":("roleMixin","object"),
 "Deliberation":("event","event"),"AskForExplanation":("event","event"),
 "DecisionSupportExplanation":("event","event"),"PragmaticExplanation":("subkind","event"),
 "ExplanationQuestion":("abstract","abstract"),"Goal":("abstract","abstract"),"Requirement":("subkind","abstract"),
 "ExplanationRequirement":("subkind","abstract"),"ExplanatoryOutcomeRequirement":("subkind","abstract"),
 "ExplanatoryCapabilityRequirement":("subkind","abstract"),"ExplanatoryBehaviourRequirement":("subkind","abstract"),
 "ExplanatoryQualityRequirement":("subkind","abstract")}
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
    d.gen(T("Requirement"), T("Goal")); d.gen(T("ExplanationRequirement"), T("Requirement"))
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
    d.caption_text(20, Y0 - 70, "(b) Relations: every association (classes as in (a))", size=15)
    # separator
    d.ops.append(("line", [(10, Y0 - 95), (X0 + 7 * COLW, Y0 - 95)], None))
    if legend:
        items = [("object", "Object"), ("aspect", "Intrinsic mode"), ("relator", "Relator"), ("event", "Event"),
                 ("situation", "Situation"), ("abstract", "Abstract individual"), ("mixed", "Several natures")]
        lx = 1620
        for i, (nature, label) in enumerate(items):
            n = d.node("legend-" + nature, "", 0, 0, nature)
            n.name, n.stereo, n.w, n.h = "", "", 22, 14
            n.cx, n.cy = lx, 60 + 26 * i
            d.caption_text(lx + 20, 64 + 26 * i, label, size=11)
    r = Router(d)
    r.mark_existing_lines()
    # keep the relation lines out of the taxonomy panel
    for i in range(r._gx(0), r._gx(1800) + 1):
        for j in range(r._gy(-200), r._gy(Y0 - 100) + 1):
            r.blocked.add((i, j))
    full_model_assocs(r)
    r.route_all()
    return d


# ---------------------------------------------------------------------------
# Legend
# ---------------------------------------------------------------------------
def fig_legend():
    d = Diagram("Colour legend")
    items = [("object", "Object (kind, role, category)"), ("aspect", "Intrinsic mode"),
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
    ("legend", fig_legend),
    ("full-model", fig_full_model),
]

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for stem, make in FIGURES:
        W, H = make().save(os.path.join(OUT, stem), png_width_px=10000 if stem == "full-model" else 4200)
        print(f"{stem}: {W:.0f} x {H:.0f} pt")
