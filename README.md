<p align="center">
  <img src="docs/assets/banner.gif" alt="DExOnto: an ontology of explanations that support people's decisions" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/version-1.0.0-ff4f9a?style=for-the-badge" alt="version 1.0.0">
  <img src="https://img.shields.io/badge/OWL_2-gUFO_aligned-b084ff?style=for-the-badge" alt="OWL 2, gUFO aligned">
  <img src="https://img.shields.io/badge/OntoUML-Tonto-ff8fc7?style=for-the-badge" alt="OntoUML in Tonto">
  <img src="https://img.shields.io/badge/license-CC_BY_4.0-ffbeaa?style=for-the-badge" alt="CC BY 4.0">
</p>

<p align="center">
  <b>
    <a href="#-what-is-dexonto">About</a> ·
    <a href="#-what-it-is-for">Purpose</a> ·
    <a href="#-core-ideas">Core ideas</a> ·
    <a href="#-a-worked-example">Example</a> ·
    <a href="#-getting-started">Getting started</a> ·
    <a href="#-whats-in-this-repository">Contents</a> ·
    <a href="#-citing-dexonto">Cite</a>
  </b>
</p>

---

## 🌸 What is DExOnto?

**DExOnto** is an ontology of **explanation seeking** and **decision-support
explanation** between people and artificial agents. It is grounded in the
Unified Foundational Ontology (**UFO**), written in OntoUML with
[Tonto](https://github.com/nemo-ufes/tonto), and published in OWL 2, aligned
with [gUFO](https://purl.org/nemo/gufo).

Most accounts of explainable AI treat an explanation as an *artefact* that a
system outputs. DExOnto treats explaining as an **event in a person's decision
making**. A decision context triggers a deliberation; in it, the person may come
to *need* an explanation, which they pursue by asking a why-question. An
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
| ✍️ **Creator** | Francesca Urgese |

---

## 🎯 What it is for

DExOnto gives a shared, well-founded vocabulary for talking about *why* people
want explanations and *what* makes an explanation serve them. You can use it to:

- 💗 **Design explainable decision-support systems.** Derive explanation
  requirements from the user's decision context, explanation need and
  personal aspects, rather than from the model's internals alone.
- 🧠 **Represent the user behind the question.** Record whose need an
  explanation addresses, which why-question it answers, and which goals, values
  and preferences make a reason relevant.
- ✅ **Check explanations against requirements.** Query which needs were
  satisfied, by which explanation, and under which requirement.
- 🗂️ **Annotate and analyse explanation dialogues.** Describe studies or logs in
  which people ask for and receive explanations, in a form that can be queried
  and compared.
- 🔗 **Connect to existing ontologies.** Optional alignment modules relate
  DExOnto to PROV-O, the BDI Ontology, the Explanation Ontology (EO) and SIO.

---

## ✨ Core ideas

<p align="center">
  <img src="docs/assets/process.gif" alt="The explanation process in six steps, from decision context to a new epistemic state" width="100%">
</p>

| Concept | UFO category | In a sentence |
|---|---|---|
| 🧍 `Person` · 🤖 `ArtificialAgent` | kind | The agents: one deliberates and asks, the other explains. |
| 🌷 `DecisionContext` | situation | A choice among two or more `Option`s, with the person's epistemic state and personal aspects. |
| 💭 `Deliberation` | event | The person evaluates the options against their beliefs and personal aspects. |
| 💌 `ExplanationNeed` | intrinsic mode (desire) | A desire, arising in the deliberation, to obtain an explanation for the decision. |
| ❓ `ExplanationQuestion` | abstract individual | *Why P rather than Q?*: a topic, a contrast class and the relevant personal aspects. |
| 🙋 `AskForExplanation` | event | The person poses the why-question to an agent. |
| 🎀 `SupportIntention` | intrinsic mode (intention) | The agent's intention to support the decision; its content is an explanation requirement. |
| 💡 `PragmaticExplanation` | event | The explanation that answers the why-question within the deliberation. |
| 📋 `ExplanationRequirement` | abstract individual | What an explanation must achieve, or what the agent and its explanations must be like (outcome, capability, behaviour, quality). |
| 🧩 `PersonalAspect` | intrinsic mode | The person's goals, values, preferences and disposition to seek explanations. |
| 📚 `Knowledge` · `Justification` · `EpistemicGround` | role · relator · role mixin | A justified belief, the relationship that justifies it, and what it is held on. |

Every class and relation carries a definition (`rdfs:comment`) in the OWL file.

<details>
<summary>🖼️ <b>See the model diagrams</b></summary>
<br>

**Asking for and giving a decision-support explanation**

<img src="figures/fig3-explanation-process.png" alt="Asking for and giving a decision support explanation" width="100%">

**Explanation requirements**

<img src="figures/fig6-explanation-requirements.png" alt="Explanation requirements" width="100%">

The [whole conceptual model](figures/full-model.pdf) and all the other figures
are in [`figures/`](figures/).
</details>

---

## 💬 A worked example

Alex is choosing between two energy contracts, **greenFlex** and **basicFix**.
Alex values the environment and keeps to a monthly budget. While deliberating,
Alex wants to know *why greenFlex rather than basicFix?*, and asks an energy
assistant.

<p align="center">
  <img src="docs/assets/chat.gif" alt="Alex asks the energy assistant why greenFlex rather than basicFix, and the assistant answers" width="80%">
</p>

The whole scenario is in [`examples/energy-contract.ttl`](examples/energy-contract.ttl).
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
    dexonto:ExplanationNeed.createdIn    ex:d1 ;
    dexonto:ExplanationNeed.concerns     ex:q1 ;
    dexonto:ExplanationNeed.terminatedBy ex:e1 .

ex:e1 a dexonto:PragmaticExplanation ;
    dexonto:PragmaticExplanation.answered  ex:q1 ;
    dexonto:PragmaticExplanation.supported ex:d1 .
```

The [instance diagram](figures/fig8-application.pdf) draws the full scenario.

---

## 🚀 Getting started

### 🦋 Open it in Protégé

1. Download or clone this repository.
2. In Protégé, open **`dexonto.ttl`** for the core ontology, or
   **`dexonto-alignments.ttl`** to load it together with PROV-O and the BDI
   Ontology.
3. Protégé reads [`catalog-v001.xml`](catalog-v001.xml) and resolves the
   imports between the local files. gUFO, PROV-O, BDI and EO are retrieved from
   their own IRIs, so the first load needs a network connection.

### 🐍 Query it from Python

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

### 🌱 Use it in your own ontology or data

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

### 🎨 Edit the model

The source of truth is **`dexonto.tonto`**. Open the folder in VS Code with the
Tonto extension, edit the model, check it (no errors or warnings), and run the
gUFO export to regenerate `dexonto.ttl`. The namespace comes from the
`@namespace` tag in the header. Never edit `dexonto.ttl` by hand.

---

## 🔗 Modules and alignments

| Module | Imports | What it adds |
|---|---|---|
| [`dexonto.ttl`](dexonto.ttl) | gUFO | The ontology itself. |
| [`dexonto-alignments.ttl`](dexonto-alignments.ttl) | DExOnto, PROV-O, BDI | Correspondences with PROV-O (agents, activities, generation) and the BDI Ontology (beliefs, desires, intentions, justification, goals, actions). |
| [`dexonto-eo-alignments.ttl`](dexonto-eo-alignments.ttl) | DExOnto, EO (and SIO) | Correspondences with the Explanation Ontology of Chari et al. and with SIO. |

A logical axiom (`rdfs:subClassOf`, `rdfs:subPropertyOf`) is asserted only
where every commitment of the imported term holds of every instance of the
DExOnto term. Looser correspondences are SKOS mappings (`skos:closeMatch`,
`skos:relatedMatch`, `skos:narrowMatch`), which carry no logical entailment.
The core ontology commits to gUFO alone, so you can use it without any of the
aligned ontologies.

---

## 🗂️ What's in this repository

```
dexonto.tonto                 the source model (OntoUML, in Tonto)
dexonto.ttl                   the OWL 2 ontology, generated from the source
dexonto-alignments.ttl        alignment module: PROV-O and BDI
dexonto-eo-alignments.ttl     alignment module: EO and SIO
catalog-v001.xml              maps the ontology IRIs to the local files
examples/
  energy-contract.ttl         the worked example, as instance data
  queries/                    example SPARQL queries
figures/                      the paper's figures (PDF, SVG, PNG) and their scripts
views/                        diagram views for the Tonto extension for VS Code
docs/                         the README's animations and the script that draws them
```

<details>
<summary>🛠️ <b>Regenerating the figures and animations</b></summary>
<br>

The figures and animations are drawn by Python scripts, from hand-written
layouts. They need Python 3 with Pillow and ReportLab:

```sh
pip install pillow reportlab
cd figures
python make_figures.py      # figures 1–7, the colour legend and the full model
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
  author  = {Urgese, Francesca, Guizzardi, Renata, Guizzardi Giancarlo},
  title   = {{DExOnto}: An Ontology of Explanation Seeking and Decision-Support Explanation},
  year    = {2026},
  version = {1.0.0},
  url     = {https://w3id.org/dexonto}
}
```

---

## 📜 License

DExOnto is released under the
[Creative Commons Attribution 4.0 International License](https://creativecommons.org/licenses/by/4.0/).
You may share and adapt it for any purpose, provided you give appropriate credit.

<p align="center">💗</p>
