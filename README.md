<p align="center">
  <img src="docs/assets/banner.gif" alt="DExOnto: an ontology of explanations that support people's decisions" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-ff4f9a?style=for-the-badge" alt="version 1.0.0">
  <img src="https://img.shields.io/badge/OWL_2-gUFO_aligned-b084ff?style=for-the-badge" alt="OWL 2, gUFO aligned">
  <img src="https://img.shields.io/badge/OntoUML-Tonto-ff8fc7?style=for-the-badge" alt="OntoUML in Tonto">
  <img src="https://img.shields.io/badge/license-CC_BY_4.0-ffbeaa?style=for-the-badge" alt="CC BY 4.0">
</p>

---

## What is DExOnto?

**DExOnto** is an ontology of **explanation seeking** and **decision-support
explanation** between people and artificial agents. It is grounded in the
Unified Foundational Ontology (**UFO**), written in OntoUML with
[Tonto](https://github.com/nemo-ufes/tonto), and published in OWL 2, aligned
with [gUFO](https://purl.org/nemo/gufo).

Most accounts of explainable AI treat an explanation as an *artefact* that a
system outputs. DExOnto treats explaining as an **event in a person's decision
making**. A decision context triggers a deliberation; in it, the person may come
to *need* an explanation, arising from a trigger in that context, such as a
conflict between their goals and values, a surprise or a gap in what they know.
They pursue it by asking a why-question. An
artificial agent, intending to support the decision, answers that question with
a **pragmatic explanation**: one shaped by the person's goals, values and
preferences, and by the options they are choosing between. When the explanation
meets the applicable **explanation requirements**, the need is satisfied and the
person's epistemic state changes.

| | |
|---|---|
| 🔗 **Ontology IRI** | `https://w3id.org/dexonto` |
| 🏷️ **Namespace** | `https://w3id.org/dexonto#` (prefix `dexonto:`) |
| 📦 **Version** | 1.0.0 |
| 📜 **License** | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| ✍️ **Creator** | Francesca Urgese, Renata Guizzardi, Giancarlo Guizzardi |

---

## What it is for

DExOnto gives a shared, well-founded vocabulary for talking about *why* people
want explanations and *what* makes an explanation serve them. You can use it to:

- **Design explainable decision-support systems.** Derive explanation
  requirements from the user's explanation need, personal aspects and beliefs
  in their decision context, rather than from the model's internals alone.
- **Represent the user behind the question.** Record whose need an
  explanation addresses, which why-question it answers, and which goals, values
  and preferences make a reason relevant.
- **Represent how options are evaluated.** Record the gains, losses and risks a
  person sees in each option, and the preference that results.
- **Check explanations against requirements.** Query which needs were
  satisfied, by which explanation, and under which requirement, and record
  which requirements the resulting epistemic state satisfies.
- **Annotate and analyse explanation dialogues.** Describe studies or logs in
  which people ask for and receive explanations, in a form that can be queried
  and compared.
- **Connect to existing ontologies.** Optional alignment modules relate
  DExOnto to PROV-O, the BDI Ontology, the Explanation Ontology (EO) and SIO.

---

## Core Elements

<p align="center">
  <img src="docs/assets/process.gif" alt="How DExOnto models explanation seeking as a chain of ontological situations, events and mental moments" width="100%">
</p>

| Concept | UFO category | In a sentence |
|---|---|---|
| 🧍 `Person` · 🤖 `ArtificialAgent` | kind | The agents: one deliberates and asks, the other explains. |
|  `DecisionContext` | situation | A choice among two or more `Option`s, with the person's epistemic state, personal aspects and explanation triggers. |
|  `Option` | role mixin | An alternative the person chooses among, such as a treatment, a mortgage or an energy contract. |
|  `EpistemicState` | situation | The beliefs an agent holds at a given time; part of the decision context, and created anew by an explanation. |
|  `ExplanationTrigger` | situation | A situation in the decision context from which an explanation need arises, once it becomes effective in deliberation. |
|  `AspectConflict` | subkind of `ExplanationTrigger` | Forward trigger: two or more personal aspects favour different options. |
|  `KnowledgeGap` | subkind of `ExplanationTrigger` | Backward trigger: the person believes that they lack knowledge needed to evaluate an option. |
|  `Surprise` | subkind of `ExplanationTrigger` | Backward trigger: an expectation is contradicted by another belief. |
| 💭 `Deliberation` | event | The person evaluates the options against their beliefs and personal aspects, and may arrive at a `Decision`. |
|  `ExplanationNeed` | intrinsic mode (desire) | A desire to overcome, through an explanation, an epistemic limitation that hinders the deliberation; created in it, from one or more triggers. |
| ❓ `ExplanationQuestion` | abstract individual | *Why P rather than Q?*: a topic, a contrast class and the relevant personal aspects. |
| 🙋 `AskForExplanation` | event | The person, manifesting an intention to seek an explanation, poses the why-question to an agent. |
|  `SupportIntention` | intrinsic mode (intention) | The agent's intention to support the decision, arising once the request is received; its content is one or more explanation requirements. |
| 💡 `PragmaticExplanation` | event | The explanation that answers the why-question within the deliberation. |
| 📋 `ExplanationRequirement` | abstract individual | What an explanation must achieve, or what the agent and its explanations must be like (outcome, capability and behaviour requirements are functional, quality requirements non-functional); derived from personal aspects and beliefs. |
| `PersonalAspect` | intrinsic mode | The person's goals, values, preferences, affective tendencies and disposition to seek explanations. |
| `ValueAscription` · `Value` | extrinsic mode · quality | The person's judgement of what an option is worth to them, made up of gains and losses in the light of their personal aspects, and the value so judged. |
| `RiskAssessment` · `Risk` | subkind of `ValueAscription` · of `Value` | The person's judgement of what may go wrong with an option, and the risk so judged. |
| 📚 `Knowledge` · `Justification` · `EpistemicGround` | role · relator · role mixin | A justified belief, the relationship that justifies it, and what it is held on. |

Every class and relation carries a definition (`rdfs:comment`) in the OWL file.

### Reused ontologies

DExOnto reuses concepts from three UFO-based ontologies. They are modelled in
DExOnto itself, not imported, and adapted where noted.

| Ontology | What DExOnto reuses | Adaptation |
|---|---|---|
| [DMOnto](https://ceur-ws.org/Vol-2728/paper1.pdf), the Core Ontology on Decision Making | Deliberation, decision as an intention created in it, preference, value ascription as a mode of the person | Options are judged in the light of personal aspects, and not of intentions alone. |
| [COVER](https://github.com/unibz-core/value-and-risk-ontology), the Common Ontology of Value and Risk | Value ascription and its gain and loss components, value, risk assessment, risk | Value ascription is a mode, as in DMOnto, and not a relator; risk is ascribed directly to an option. |
| [NFRO](https://github.com/OntoUML/ontouml-models/tree/master/models/guizzardi2014nfr), the Non-Functional Requirements Ontology | Goals as the content of intentions, functional and non-functional requirements as goals, situations that satisfy goals | `Requirement` is added to group the kinds of requirement; an intention may have several goals as its content; only epistemic states are said to satisfy goals. |

<details>
<summary>🖼️ <b>See the model diagrams</b></summary>
<br>

**Asking for and giving a decision-support explanation**

<img src="figures/fig3-explanation-process.png" alt="Asking for and giving a decision support explanation" width="100%">

**Explanation requirements**

<img src="figures/fig6-explanation-requirements.png" alt="Explanation requirements" width="100%">

**Value and risk of the options**

<img src="figures/fig9-value-and-risk-of-options.png" alt="Value and risk of the options" width="100%">

The [whole conceptual model](figures/full-model.svg) and all the other figures
are in [`figures/`](figures/).
</details>

---

## 💬 A worked example

Alex is choosing between two energy contracts, **greenFlex** and **basicFix**.
Alex values the environment and keeps to a monthly budget. While deliberating,
Alex wants to know *why greenFlex rather than basicFix?*, and asks an energy
assistant.

Alex's need arises from explanation triggers of the decision context. DExOnto
distinguishes three kinds, and Alex's need arises from one of each:

- **AspectConflict** (forward): personal aspects favour different options. Valuing the environment favours greenFlex, while the budget favours basicFix.
- **Surprise** (backward): an expectation is contradicted by another belief. Alex expected green contracts to cost about the same, and knows that greenFlex costs more.
- **KnowledgeGap** (backward): the person believes that they lack knowledge needed to evaluate an option. Alex does not know what greenFlex's green certificate guarantees.

Alex also evaluates the contracts. At first, greenFlex is a gain for the environment but a loss for the budget (`ValueAscription.hasComponent`), and Alex sees a risk in it: being locked into a contract whose price rises (`RiskAssessment`). With the explanation, Alex judges both contracts again and comes to prefer greenFlex (`PersonalPreference.comparesAscription`).

End-to-end, a trigger gives rise to a need (`ExplanationNeed.arisesFrom`), the need concerns a question (`ExplanationNeed.concerns`), an explanation requirement addresses the need and specifies an answer (`addresses` and `specifiesAnswerTo`), and the requirement can be traced to personal aspects or beliefs of the decision context (`derivedFromAspect` and `derivedFromBelief`), typically those involved in the trigger. The requirements are the content of the agent's support intention (`SupportIntention.hasPropositionalContent`), which is manifested by the pragmatic explanation (`SupportIntention.manifestedBy`): the explanation thus follows the requirements, answers the same question (`PragmaticExplanation.answered`) and terminates the need (`ExplanationNeed.terminatedBy`).

<p align="center">
  <img src="docs/assets/chat.gif" alt="Alex asks the energy assistant why greenFlex rather than basicFix, and the assistant answers" width="80%">
</p>

The whole scenario is in [`examples/energy-contract.ttl`](examples/energy-contract.ttl).
It instantiates every class and every relation of DExOnto at least once.
Here is its core:

```turtle
@prefix dexonto: <https://w3id.org/dexonto#> .
@prefix ex:      <https://example.org/energy-contract#> .

ex:q1 a dexonto:ExplanationQuestion ;
    dexonto:ExplanationQuestion.hasTopic         ex:greenFlex ;
    dexonto:ExplanationQuestion.hasContrastClass ex:basicFix ;
    dexonto:ExplanationQuestion.relevantAspect   ex:environment , ex:budget ;
    dexonto:ExplanationQuestion.askedIn          ex:c1 .

ex:n1 a dexonto:ExplanationNeed ;
    dexonto:ExplanationNeed.arisesFrom   ex:ac1 , ex:sp1 , ex:kg1 ;
    dexonto:ExplanationNeed.createdIn    ex:d1 ;
    dexonto:ExplanationNeed.concerns     ex:q1 ;
    dexonto:ExplanationNeed.terminatedBy ex:e1 .

ex:e1 a dexonto:PragmaticExplanation ;
    dexonto:PragmaticExplanation.answered  ex:q1 ;
    dexonto:PragmaticExplanation.supported ex:d2 .
```

The [instance diagram](figures/fig8-application.svg) draws its core: the decision
context and its triggers, the need, the question and the request, the
assistant's side, the explanation and the decision.

---

## Getting started

### Open it in Protégé

1. Download or clone this repository.
2. In Protégé, open **`dexonto.ttl`** for the core ontology, or
   **`dexonto-alignments.ttl`** to load it together with PROV-O and the BDI
   Ontology.
3. Protégé reads [`catalog-v001.xml`](catalog-v001.xml) and resolves the
   imports between the local files. gUFO, PROV-O, BDI and EO are retrieved from
   their own IRIs, so the first load needs a network connection.

### Query it from Python

```python
from rdflib import Graph

g = Graph()
g.parse("dexonto.ttl")
g.parse("examples/energy-contract.ttl")

with open("examples/queries/q1-answered-questions.rq") as f:
    for question, explanation, person in g.query(f.read()):
        print(f"{person} asked “{question}”, answered by {explanation}")
```

```
Alex asked “Why greenFlex rather than basicFix?”, answered by the assistant's explanation of greenFlex over basicFix
```

Three ready-made queries are in [`examples/queries/`](examples/queries/):

| Query | It answers |
|---|---|
| [`q1-answered-questions.rq`](examples/queries/q1-answered-questions.rq) | Which why-questions were answered, by which explanation, and for whom? |
| [`q2-relevant-aspects.rq`](examples/queries/q2-relevant-aspects.rq) | What is each question's topic and contrast, and which personal aspects make reasons relevant? |
| [`q3-satisfied-needs.rq`](examples/queries/q3-satisfied-needs.rq) | Which explanation needs were satisfied, by which explanation, under which requirement? |

### Infer and validate

[`dexonto-rules.ttl`](dexonto-rules.ttl) adds two relations that a reasoner
infers. Open it in Protégé together with your data and start an OWL 2 DL
reasoner. (gUFO uses the datatype `xsd:date`, which HermiT rejects unless told
to ignore unsupported datatypes: `--ignoreUnsupportedDatatypes` on its command
line.)

| If | then |
|---|---|
| an explanation manifests a support intention whose content includes a requirement | the explanation *followed* that requirement (`DecisionSupportExplanation.followed`) |
| a pragmatic explanation answered a question to which a personal aspect is relevant | the explanation *took into account* that aspect (`PragmaticExplanation.tookIntoAccount`) |

[`dexonto-shapes.ttl`](dexonto-shapes.ttl) checks data against the conditions
stated in the definitions, for example that a requirement is derived only from
aspects included in the decision context in which its question is asked. With [pySHACL](https://github.com/RDFLib/pySHACL):

```sh
pip install pyshacl
pyshacl -s dexonto-shapes.ttl -e dexonto.ttl examples/energy-contract.ttl
```

### Use it in your own ontology or data

- **Describe data** with DExOnto terms, as in the example: type your
  individuals with its classes and link them with its properties.
- **Reuse it** by importing `https://w3id.org/dexonto` and specializing its
  classes. For example, a medical application might add:

  ```turtle
  :TreatmentOption rdfs:subClassOf dexonto:Option .
  :ClinicalExplanationRequirement rdfs:subClassOf dexonto:ExplanationRequirement .
  ```

- **Note on property names.** As in every gUFO export from OntoUML, a property
  IRI is prefixed with the class it starts from. For example,
  `dexonto:ExplanationNeed.concerns` links an explanation need to the question
  it concerns.

### Edit the model

The source of truth is **`dexonto.tonto`**. Open the folder in VS Code with the
Tonto extension, edit the model, check it (no errors or warnings), and run the
gUFO export to regenerate `dexonto.ttl`. The namespace comes from the
`@namespace` tag in the header. Never edit `dexonto.ttl` by hand.

---

## 🔗 Modules and alignments

| Module | Imports | What it adds |
|---|---|---|
| [`dexonto.ttl`](dexonto.ttl) | gUFO | The ontology itself. |
| [`dexonto-alignments.ttl`](dexonto-alignments.ttl) | DExOnto, PROV-O, BDI | Correspondences with PROV-O (agents, activities, generation, association) and the BDI Ontology (beliefs, desires, intentions, justification, goals, actions, world states). |
| [`dexonto-eo-alignments.ttl`](dexonto-eo-alignments.ttl) | DExOnto, EO (and SIO) | Correspondences with the Explanation Ontology of Chari et al. and with SIO. |
| [`dexonto-rules.ttl`](dexonto-rules.ttl) | DExOnto | Two relations inferred by property chains. |
| [`dexonto-shapes.ttl`](dexonto-shapes.ttl) | none | SHACL shapes that check data against the conditions in the definitions. |

In the alignment modules, a logical axiom (`rdfs:subClassOf`,
`rdfs:subPropertyOf`) is asserted only where every commitment of the imported
term holds of every instance of the DExOnto term. Looser correspondences are
SKOS mappings (`skos:closeMatch`, `skos:relatedMatch`, `skos:narrowMatch`),
which carry no logical entailment. The core ontology commits to gUFO alone, so
you can use it without any of the aligned ontologies.

---

## What's in this repository

```
dexonto.tonto                 the source model (OntoUML, in Tonto)
dexonto.ttl                   the OWL 2 ontology, generated from the source
dexonto-alignments.ttl        alignment module: PROV-O and BDI
dexonto-eo-alignments.ttl     alignment module: EO and SIO
dexonto-rules.ttl             rules module: relations inferred by property chains
dexonto-shapes.ttl            SHACL shapes that check DExOnto data
catalog-v001.xml              maps the ontology IRIs to the local files
examples/
  energy-contract.ttl         the worked example, as instance data
  queries/                    example SPARQL queries
figures/                      the paper's figures (SVG, PNG) and their scripts
docs/                         the README's animations and the script that draws them
```

<details>
<summary>🛠️ <b>Regenerating the figures and animations</b></summary>
<br>

The figures and animations are drawn by Python scripts. A figure script does
not write a figure in which boxes, lines or texts collide; it lists the
collisions instead. The scripts need Python 3 with Pillow and ReportLab:

```sh
pip install pillow reportlab
cd figures
python make_figures.py      # figures 1–7 and 9, the colour legend and the full model
python make_fig8.py         # figure 8, the instance diagram of the worked example
cd ../docs
python make_readme_gifs.py  # the animations in this README
```

The scripts use the Arial fonts in `/System/Library/Fonts/Supplemental/`
(macOS). On another system, change `FONT_DIR` in
`figures/ontouml_render.py` and `docs/make_readme_gifs.py`.
</details>

---

## 📖 Citing DExOnto

If you use DExOnto, please cite it as:

```bibtex
@misc{dexonto2026,
  author  = {Urgese, Francesca and Guizzardi, Renata and Guizzardi, Giancarlo},
  title   = {{DExOnto}: An Ontology of Explanation Seeking and Decision-Support Explanation},
  year    = {2026},
  version = {1.0.0},
  url     = {https://w3id.org/dexonto}
}
```

---

## 📜 License
DExOnto and this repository are licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). You may share and adapt the material for any purpose, provided you give appropriate credit.

<p align="center">💗</p>
