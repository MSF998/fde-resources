# Healthcare ontologies: SNOMED CT, ICD, LOINC, FHIR, UMLS and OMOP

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Not checked against an official browser:** SNOMED CT 44054006 |Type 2 diabetes mellitus| and ICD-11 5A11 (checked only through third-party code sites). Look both up in the SNOMED International browser and the WHO ICD-11 browser before quoting them to a client.

**Read first:** [What an ontology is](./what-is-an-ontology.md), [OWL and reasoning](./owl-and-reasoning.md) (for section 2)

*Question this note answers: which terminologies and ontologies does healthcare run on, how do they fit together in a FHIR record, what does India use, and why do LLMs need them to code correctly?*

## Why it matters to me

I chose healthcare as my FDE domain, and every health system I would work on stores clinical meaning as codes from these systems. A clinical RAG or agent that cannot read SNOMED CT, ICD and LOINC codes, or that invents codes, is unusable and unsafe. In India, SNOMED CT is free nationally and ABDM health records are FHIR, so this is the concrete toolset for a portfolio project, and the published LLM coding failures give me a strong story for why grounding matters.

## 1. The map: who does what

| System | Answers | Shape | Owner | Used for |
| --- | --- | --- | --- | --- |
| **SNOMED CT** | "What exactly is this clinical idea?" | Polyhierarchical description-logic ontology (a concept can have several parents) | SNOMED International | Recording diagnoses, findings, procedures, body sites in the clinical record |
| **ICD-10 / ICD-11** | "Which single bucket do we count or bill this in?" | Statistical classification: each code in exactly one place, with "other" and "unspecified" codes | WHO | Mortality and morbidity statistics, claims |
| **LOINC** | "Which lab test or measurement is this?" | Codes built from six parts | Regenstrief Institute | Lab results, vital signs |
| **RxNorm** (US) / **CDCI** (India) | "Which drug, strength and form?" | Normalised drug names | NLM / NRCeS | Prescriptions |
| **HL7 FHIR** | "How do we exchange a record that carries these codes?" | Exchange standard with terminology resources | HL7 | APIs and records (ABDM in India) |
| **UMLS** | "Which codes in different systems mean the same thing?" | Metathesaurus linking many vocabularies by concept ID (CUI) | NLM | Entity linking, cross-walks |
| **OMOP CDM** | "How do we analyse records from many sources the same way?" | Common data model with standard vocabularies | OHDSI | Research and analytics |

The standard pattern: **capture clinically in SNOMED CT, derive ICD through a map for statistics and billing, code labs in LOINC, carry everything in FHIR.**

## 2. SNOMED CT

**Parts.** Concepts (each with a numeric ID), descriptions (human terms, including a fully specified name and synonyms) and relationships. snomed.org says the International Edition has "more than 360,000 concepts", is used in "more than eighty countries", and is released monthly.

**Relationships make it an ontology.** Every concept has `|is a|` parents plus attribute relationships. SNOMED's own Data Analytics Guide defines 154283005 |Pulmonary tuberculosis| as:

| Relationship | Value |
| --- | --- |
| 116680003 \|Is a\| | 64572001 \|Disease\| |
| 246075003 \|Causative agent\| | 113858008 \|Mycobacterium tuberculosis complex\| |
| 116676008 \|Associated morphology\| | 6266001 \|Granulomatous inflammation\| |
| 363698007 \|Finding site\| | 39607008 \|Lung structure\| |

The guide notes the first three are enough to infer the concept: any disease caused by M. tuberculosis with granulomatous inflammation is classified under it by a reasoner.

**Logic.** "SNOMED CT's semantics are based on Description Logic." Each release can be converted to OWL 2 and classified by Snorocket, ELK or FaCT++. It fits the OWL 2 EL profile, which the W3C designed for exactly this scale (see [OWL and reasoning](./owl-and-reasoning.md#4-profiles-trade-expressiveness-for-speed)).

**Expression Constraint Language (ECL)** selects sets of concepts. From the official quick reference:

| ECL | Meaning |
| --- | --- |
| `<< 73211009 \|Diabetes mellitus\|` | Diabetes mellitus and every descendant (all types of diabetes) |
| `< 73211009 \|Diabetes mellitus\|` | Descendants only |
| `<! 362965005 \|Disorder of body system\|` | Direct children |
| `> 279420009 \|Hematoma of skin\|` | Ancestors |
| `< 19829001 \|Disorder of lung\| AND < 87628006 \|Bacterial infectious disease\|` | Both at once: bacterial lung disorders |
| `< 385494008 \|Hematoma\| : < 370135005 \|Pathological process\| = < 441862004 \|Infectious process\|` | Refinement: hematomas whose pathological process is infectious |

`<<` is SNOMED's version of SPARQL's `a/rdfs:subClassOf*`. A cohort query such as "all diabetic patients" is one ECL expression, not a hand-made list of codes.

**India.** India became a SNOMED International member in March 2014, and the Government of India offers the licence "for all healthcare professionals and vendors of India at no cost". You register on MLDS (the member licensing site), accept the Affiliate Licence and submit usage reports. NRCeS (National Resource Centre for EHR Standards, under MoHFW, published with C-DAC) releases Indian extensions under namespace IN1000189: India Drug Extension, India Reference Sets, AYUSH Extension, Patient Instructions and GeoLocation.

## 3. ICD-10 and ICD-11

ICD is a **classification**, not an ontology. Each statistical code lives in one place in a tree, and residual codes ("other specified", "unspecified") make the categories exhaustive and non-overlapping, which is what counting and billing need.

- **ICD-11** was adopted in May 2019 and "came into effect on 1st January 2022", under a CC BY-ND 3.0 IGO licence.
- It has two layers. The **Foundation** is a polyhierarchical ontology of about 85,000 entities with stable URIs (for example `http://id.who.int/icd/entity/761947693` is essential hypertension). The **MMS linearization** is the strict tree of more than 17,000 statistical codes derived from it.
- **Postcoordination** builds detail from a stem code plus extension codes: `FA01.Z & XK9K` is osteoarthritis of the knee, right side. ICD-11 has 41 extension axes.
- **Examples:** type 2 diabetes is E11 in ICD-10 (E11.9 without complications) and 5A11 in ICD-11.
- **India:** the Central Bureau of Health Intelligence marked the start of India's ICD-10 to ICD-11 transition at a workshop on 18 and 19 Mar 2024. ICD-10 is still widely used.

**SNOMED to ICD-10 map.** SNOMED publishes a rule-based map: each row has a map group, priority, rule and target. Rules look like `IFA <concept>` (if the patient also has, or is of this age), `TRUE` and `OTHERWISE TRUE`, and several groups give one-to-many maps (for example a primary code plus a manifestation code). So the right ICD code can depend on patient context, which a one-sentence LLM prompt does not have.

## 4. LOINC, RxNorm and Indian drug codes

**LOINC** names an observation by six parts: Component (what is measured), Property, Time, System (specimen), Scale and Method. Example 806-0 is `Leukocytes:NCnc:Pt:CSF:Qn:Manual count`, long name "Leukocytes [#/volume] in Cerebral spinal fluid by Manual count".

**RxNorm** (US, NLM) normalises drugs to ingredient + strength + dose form, such as "Naproxen 250 MG Oral Tablet", with a persistent concept ID (RXCUI) and term types such as SCD (clinical drug) and SBD (branded drug). It needs a free UTS account.

**India: Common Drug Codes for India (CDCI).** A SNOMED CT national drug extension from NRCeS, released 13 Mar 2026: 91,094 branded drugs and 10,055 generics (with the International Edition), drawn from NLEM, PM Jan Aushadhi and other national lists. For an Indian product, normalise drugs to CDCI rather than RxNorm.

## 5. FHIR terminology

FHIR carries a code as a **Coding** (system + code + display) inside a **CodeableConcept** (a list of codings plus free text). The official R4 Condition example, trimmed:

```json
{
  "resourceType": "Condition",
  "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active"}]},
  "code": {
    "coding": [{"system": "http://snomed.info/sct", "code": "39065001", "display": "Burn of ear"}],
    "text": "Burnt Ear"
  },
  "bodySite": [{"coding": [{"system": "http://snomed.info/sct", "code": "49521004", "display": "Left external ear structure"}]}],
  "subject": {"reference": "Patient/example"},
  "onsetDateTime": "2012-05-24"
}
```

The `coding` list can hold several codes for the same idea, such as a SNOMED code plus an ICD-10 code, and `text` keeps what the clinician wrote.

Terminology resources and operations a **terminology server** offers (examples from the R4 spec):

| Operation | What it does | Example |
| --- | --- | --- |
| `CodeSystem/$lookup` | Get a code's display and properties | `?system=http://loinc.org&code=1963-8` |
| `ValueSet/$validate-code` | Is this code in this value set? | Validate before saving |
| `ValueSet/$expand` | List a value set's codes, with a text filter | `?filter=abdo` for autocomplete |
| `CodeSystem/$subsumes` | Is A an ancestor of B? Returns `equivalent`, `subsumes`, `subsumed-by` or `not-subsumed` | `system=http://snomed.info/sct&codeA=235856003&codeB=3738000` |
| `ConceptMap/$translate` | Map a code to another system | SNOMED to ICD-10 |

`$subsumes` is the FHIR way of asking the ECL `<<` question for two codes. Snowstorm and Ontoserver are common SNOMED-capable terminology servers.

**India's ABDM FHIR IG** (NRCeS, v6.5.0, 8 May 2025, FHIR R4 4.0.1) defines record types such as OPConsultRecord, DischargeSummaryRecord, DiagnosticReportRecord and PrescriptionRecord. The index page I read did not state which code systems are bound to each field; check the IG's terminology page.

## 6. UMLS and OMOP

**UMLS** (NLM) has three parts: the Metathesaurus (concepts from many vocabularies grouped under one concept ID, a CUI), the Semantic Network (135 semantic types and 54 relationships in the release NLM describes) and the SPECIALIST Lexicon. A CUI is the bridge between, say, a SNOMED code and a MeSH heading. scispaCy's entity linker maps text mentions to UMLS CUIs (example from its README: "bulbar muscular atrophy" → C1839259).

**OMOP CDM** (OHDSI) stores every event against one **standard concept**: SNOMED for conditions, RxNorm for drugs, LOINC and SNOMED for measurements. Source codes reach standard concepts through "Maps to" links. Atrial fibrillation is standard SNOMED 49436004, and ICD-9-CM 427.31 maps to it. A map can go "up hill" to a broader concept: ICD-10-CM W61.51 "Bitten by goose" maps to SNOMED 217716004 "Peck by bird". Vocabularies are downloaded from Athena.

## 7. LLMs and clinical codes

**The evidence.** Soroush et al., "Large Language Models Are Poor Medical Coders" (NEJM AI, April 2024), asked GPT-4, GPT-3.5, Gemini Pro and Llama 2 70B to produce codes from descriptions for over 27,000 codes from Mount Sinai. The best model, GPT-4, matched exactly only 33.9% of ICD-10-CM codes, 45.9% of ICD-9-CM and 49.8% of CPT. Errors were often "technically correct but incomplete" codes.

**Grounding fixes most of it.** Kwan (arXiv 2407.12849, 2024) retrieved the top 15 candidate ICD-10-CM codes with ColBERT and had GPT-3.5 rerank them: 100% top-1 accuracy against 6% for GPT-3.5 alone, but only on 100 short, simple diagnosis descriptions. Treat that as a direction, not a production number.

**Worked example: code a clinical sentence safely.** Input: "Known case of type 2 diabetes, on metformin."

1. **Extract the mention** with the LLM: `{"condition": "type 2 diabetes"}`. No codes from the model.
2. **Generate candidates from the real terminology:** search SNOMED descriptions (vector or text index) restricted with ECL to `<< 73211009 |Diabetes mellitus|`. Candidates include the type 2 concept, believed to be 44054006 (verify).
3. **Let the LLM pick** among the candidates, with their names and parents in the prompt.
4. **Validate** with `$validate-code` against the value set the record allows.
5. **Derive ICD** (E11 or 5A11) through the official map or `$translate`, not by asking the LLM.
6. **Store** a FHIR Condition with the SNOMED coding, the derived ICD coding and the original text.

```mermaid
flowchart LR
    T[Clinical text] --> M[LLM extracts mention]
    M --> C[Candidates from SNOMED, filtered by ECL]
    C --> P[LLM picks one]
    P --> V[Terminology server validates]
    V --> I[Map to ICD]
    I --> F[FHIR Condition]
```

The ontology does three jobs here: it limits the candidates (ECL), checks the answer (`$validate-code`) and derives the billing code (map). The LLM only reads text and chooses.

**Interview line:** "Healthcare runs on SNOMED CT for clinical meaning, ICD for statistics and billing, LOINC for labs and FHIR for exchange. SNOMED is an OWL EL ontology, so 'all diabetes' is one ECL expression. LLMs alone are poor coders, with GPT-4 under 50% exact match in the NEJM AI study, so I never let a model emit a code from memory: it extracts the mention, the terminology supplies candidates, the model picks, a terminology server validates, and ICD comes from the official map. In India SNOMED is free nationally through NRCeS, and ABDM records are FHIR R4."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| SNOMED CT vs ICD? | SNOMED: polyhierarchical clinical ontology for recording meaning. ICD: single-bucket classification for statistics and billing |
| What logic is SNOMED built on? | Description logic, fitting OWL 2 EL; classified with ELK, Snorocket or FaCT++ |
| What does `<< 73211009` mean in ECL? | Diabetes mellitus and all its descendants |
| ICD-11 Foundation vs MMS? | Foundation: polyhierarchical ontology of ~85k entities. MMS: the strict statistical tree derived from it |
| What is a FHIR CodeableConcept? | A list of codings (system, code, display) for one idea plus the original text |
| Which FHIR operation asks "is A a kind of B"? | `CodeSystem/$subsumes` |
| What is a UMLS CUI? | A concept ID that groups equivalent terms across many vocabularies |
| Can I use SNOMED CT in India for free? | Yes, through the national licence: register on MLDS and report usage to NRCeS |
| Why not let an LLM write codes? | Best exact match under 50% in the NEJM AI study. Retrieve candidates from the terminology and validate instead |

## Sources

- SNOMED International: [What is SNOMED CT](https://snomed.org/what-is-snomed-ct), [Data Analytics Guide 6.4](https://docs.snomed.org/snomed-ct-practical-guides/snomed-ct-data-analytics-guide/6-snomed-ct-analytic-techniques/6.4-description-logic-over-terminology), [ECL quick reference](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-expression-constraint-language/appendices/appendix-d-ecl-quick-reference), [SNOMED CT to ICD-10 map specification](https://docs.snomed.org/snomed-ct-specifications/snomed-ct-to-icd-10-map-specification/map-structure/4-map-data-sets), [India member page](https://www.snomed.org/member/india).
- [W3C OWL wiki: EL](https://www.w3.org/2007/OWL/wiki/EL.html) (EL++ and SNOMED classification).
- NRCeS: [SNOMED CT in India](https://www.nrces.in/standards/snomed-ct), [national releases](https://www.nrces.in/services/national-releases), [India Drug Extension release notes, 13 Mar 2026](https://www.nrces.in/download/files/pdf/doc_SnomedCT-IndiaDrugExtension-PRODUCTION-ReleaseNotes_Current-en-US_IN1000189_20260313.pdf), [ABDM FHIR IG](https://nrces.in/ndhm/fhir/r4/index.html).
- WHO: [ICD page](https://www.who.int/standards/classifications/classification-of-diseases), [ICD-11 content structure briefing, Sept 2026](https://cdn.who.int/media/docs/default-source/classification/cat-webinars/using-the-icd-11-api--a-technical-briefing/icd-11-content-structure_01sept2026.pdf?sfvrsn=a5c38dd2_1). [UNESCAP: India's ICD-11 transition](https://crvs.unescap.org/news/launching-indias-transition-icd-10-icd-11?page=1). 5A11 via [findacode](https://www.findacode.com/icd-11/code-119724091.html); E11 via [gesund.bund.de](https://gesund.bund.de/en/icd-code-suche/e11).
- [LOINC getting started](https://loinc.org/get-started/03.html), [NLM RxNorm overview](https://www.nlm.nih.gov/research/umls/rxnorm/overview.html), [NLM About UMLS](https://www.nlm.nih.gov/research/umls/about_umls.html), [scispaCy](https://github.com/allenai/scispacy).
- HL7: [FHIR R4 terminology service](https://www.hl7.org/fhir/R4/terminology-service.html), [R4 Condition example](https://hl7.org/fhir/R4/condition-example.json.html).
- [The Book of OHDSI: Standardized Vocabularies](https://ohdsi.github.io/TheBookOfOhdsi/StandardizedVocabularies.html).
- Soroush et al., "Large Language Models Are Poor Medical Coders", NEJM AI, 2024 (figures from the [Mount Sinai press release](https://www.mountsinai.org/about/newsroom/2024/despite-ai-advancements-human-oversight-remains-essential)); Kwan, [LLMs are good medical coders, if provided with tools](https://arxiv.org/pdf/2407.12849), 2024.
- Added by me: the map table, the coding pipeline and the diagrams.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
