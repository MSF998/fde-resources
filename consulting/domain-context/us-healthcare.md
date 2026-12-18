# US healthcare for AI builders

**Source:** Cohort session "sailing into healthcare" (2026-10-15), with the horizontal and vertical framing from the 2026-10-13 session. Instructor Vinay Kumar, who has worked in US healthcare for about nine years.

**Read first:** [Verticals and horizontals](./verticals-and-horizontals.md) for why an FDE needs domain knowledge at all.

*Question this note answers: what do I need to know about US healthcare to talk to a clinician, read a medical record, and choose who a healthcare AI project is for?*

```mermaid
flowchart LR
    A["1. Who is in the market"] --> B["2. What happens in a visit"]
    B --> C["3. What a medical record holds"]
    C --> D["4. Coding and money"]
    D --> E["5. Learn it fast"]
    E --> F["6. What it means for an agent"]
```

The instructor's point: the same knowledge carries over to the UK, the UAE and Canada, because those systems are close cousins of the US one. India is different (for example you can see a specialist directly).

## 1. Who is in the market

| Player | What it does |
| --- | --- |
| **Provider** | Gives care: hospital, physician, nursing home, home health, pharmacy |
| **Payer** | Collects money and pays for care: insurance companies, government schemes, an employer, or the patient out of pocket |
| **Supplier and distributor** | Make and deliver the medicines, needles and equipment that providers use |
| **Regulator** | Sets the rules for how everyone operates |
| **Employer** | Often buys the insurance for its staff |

**Government schemes.** Medicare covers older people. Medicaid covers people with low income (see Notes: the session described it more loosely).

**Primary care first.** In the US you usually cannot walk in to a specialist. You see a primary care physician (PCP), who refers you.

### How an insurer works: risk pooling

The instructor's role-play: five neighbours each put 20,000 a year in a common fund, and whoever falls ill draws on it. That works while everyone is similarly healthy. When a smoker joins, the others object to paying the same, because he will draw more often. So the fund manager (the insurer) **assesses risk** and prices it. The idea is **risk pooling**: the risk moves from one person to the group.

### In network and out of network

The payer also **negotiates**. It knows what a treatment usually costs across many hospitals. Hospitals in its **network** have agreed a rate per procedure, with a ceiling. A hospital outside the network, or a patient negotiating alone, has no such ceiling, so the price can be far higher. That is why the hospital waits for the payer's approval before a big procedure: the payer may push the quote down.

## 2. What happens in a visit

```mermaid
flowchart TD
    A["Patient arrives<br/>sick, injured or healthy"] --> B["Check vitals first"]
    B --> C["Chief complaint and history"]
    C --> D["Examine the patient"]
    D --> E{"Sure of the cause?"}
    E -->|"no"| F["Differential diagnosis:<br/>a list of possible causes"]
    F --> G["Order tests: blood, urine,<br/>X-ray, CT, MRI, culture"]
    G --> H["Final diagnosis"]
    E -->|"yes"| H
    H --> I["Plan: lifestyle change,<br/>drugs, surgery, or admit and discharge"]
```

| Term | Plain meaning |
| --- | --- |
| **Chief complaint** | The one thing that brought the patient in |
| **Symptom** | What the patient feels and says. Subjective |
| **Sign** | What someone else measures or sees. Objective: a thermometer reading, a pain score out of 10 |
| **Vitals** | Heart rate, blood pressure, breathing rate, oxygen saturation (SpO2), temperature. They show whether the vital organs work, so they come first, especially in an emergency |
| **History of present illness** | How long, and how, the problem has been going on |
| **Differential diagnosis** | The list of possible diseases that fit the symptoms and signs. It is a list of candidates, not a diagnosis |
| **Culture** | A lab test that grows a sample (blood, urine, wound) to find the organism, then tests which drugs kill it. The report is a susceptibility report |

**Doctors act on signs, not on symptoms alone.** "I have a high fever" is a symptom. A measured 100 is a sign. The two together narrow the differential.

## 3. What a medical record holds

A typical admission note (a **history and physical**, written H&P) has these parts, in this order:

| Part | Content |
| --- | --- |
| Chief complaint, history of present illness | Why they came and for how long |
| Past medical, family and social history | Earlier disease, heart attack or diabetes in the family, smoking, drinking, work |
| Immunisations and birth history | Relevant for children |
| **Allergies** and **medications** | What they are on now, and what harms them |
| Review of systems and physical examination | A body-part-by-body-part check, plus vitals |
| Labs, assessment, plan | Results, the diagnosis, and what happens next |

The **SOAP note** (Subjective, Objective, Assessment, Plan) is the other common shape. Other document types: emergency note, specialist consult, nurse and progress notes, discharge summary. The instructor said there are about 43 to 50 major types.

**Sample data.** The MTSamples site holds free-text transcribed medical reports across many specialities, and was used by companies to start. Use it to see what the documents look like.

## 4. Coding and money

In India a hospital is paid mostly for what it did. In the US, what it can recover depends on how the record is **coded**. A **medical coder** reads the record and assigns standard codes (ICD-10 for diseases, SNOMED for clinical terms). A patient who came in with COVID and also had diabetes needed harder management. A good coder captures that, so the claim justifies a higher payment than plain COVID. This is why automating medical coding is a real business.

**Interview line:** "In US healthcare the payer is a second customer. The record is not only care documentation, it is the evidence for the claim, so coded accuracy decides revenue."

## 5. Learn a domain fast

The instructor's method, which he used for each new problem:

1. **Do not try to learn all of it.** He estimates he knows about 5 percent after nine years.
2. **Pick the top ten diseases** (heart disease, diabetes and so on) and build for those. Sell it, then add the eleventh, the twelfth.
3. **Tell your manager you need two days** to learn the topic before building. For the cultures project he looked at the data and found that blood, urine, stool and wound cover most of the 43 culture types.
4. **Use patient-level explainers.** Khan Academy's health and medicine videos were his first stop. He also named Apollo's patient pages, edX, Udemy and a medical coding and billing site.
5. **Ask the domain expert sharper questions.** An hour with a clinician goes further when you already know the vocabulary.

## 6. What it means for an agent

- **Memory.** The patient facts the system must never lose are the allergies, the current medications and the chronic conditions. A medication suggestion that ignores an allergy is a serious failure. In memory terms these are mandatory, always-loaded facts, not optional retrieval. See [memory](../../ai-engineering/agents/applied-ai-04-memory-and-multi-agent.md#part-1-memory-stage-4).
- **Privacy.** Medical text carries PHI (protected health information). Strip or control it at the input guardrail. See [production architecture in layers](../../ai-engineering/production-architecture-layers.md).
- **Who is it for?** "A healthcare project" is not a spec. Name the stakeholder first: a physician, a hospital, a payer, a patient, a supplier. The instructor's advice: start with one (for example physicians), then widen.
- **Do not trust a model's diagnosis.** The instructor said an LLM can help but its diagnosis should not be trusted. Keep a clinician in the loop.
- **Data standards.** HL7 (and FHIR) are standard formats for exchanging patient data between systems. The instructor chose not to teach them because they add a lot of detail.

## Quick Q&A

| Question | Answer |
| --- | --- |
| Symptom or sign? | Symptom is what the patient says. Sign is what someone measures |
| Why check vitals first? | They show whether the vital organs are working, which decides how urgent it is |
| What is a differential diagnosis? | The list of possible causes before tests confirm one |
| What does an insurer do? | Pools money, prices risk, negotiates rates, and pays claims |
| Why does coding matter? | It decides what the hospital can recover |
| Which patient facts must memory never lose? | Allergies, medications, chronic conditions |

## Notes

- **Corrected:** the session described Medicaid as aid for "a normal worker" and Medicare for the aged. Medicare is mainly for people 65 and over (and some with disabilities). Medicaid is for low-income people. The session also said "PHI stands for physical examination". The note is a history and physical (H&P). PHI means protected health information.
- **Added by me:** the visit flow diagram, the term table, the interview line, the memory and privacy points in section 6, and the explanation that "TPA approval" in India matches a payer's prior approval (my reading of the story, which used the Indian term).
- **Not verified:** the spending figures the instructor read from the national health expenditure fact sheet (the US near 17 percent of GDP, India near 3.3 percent) and the "43 to 50 document types" count. Check the source before quoting.
- **Left out:** the 2008 financial crisis tangent, the baby heart-defect story, the salary stories and the individual class chatter. The audio garbled the first spending figure ("4.6 to 3.8 trillion"), so I did not use it.

---

[Domain context](./README.md) · [Home](../../README.md)
