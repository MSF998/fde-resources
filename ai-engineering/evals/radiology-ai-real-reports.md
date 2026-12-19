# Radiology AI on real reports: why checklist scores do not survive the full task

**Source:** [Are Radiologists Out of a Job? I Tested 8 AI Models to Find Out](https://radaibench.org/articles/why-impressive-radiology-ai-scores-fall-apart-on-real-ct-reports/), Dr Mark Bekhit (FRANZCR), RadAIBench, updated 18 December 2026. Found via The Daily Diff (tdd.cat), 16 December 2026.

**Read first:** [US healthcare for AI builders](../../consulting/domain-context/us-healthcare.md#6-what-it-means-for-an-agent), [Evals: LLM as judge](./evals.md#llm-as-judge), [RAG and agent evals](./rag-and-agent-evals.md)

A radiologist ran RadAIBench, a blinded public benchmark of 8 frontier and medical AI models on 356 scans (X-ray, CT, MRI) plus real dictation. On narrow yes/no checks the models look strong: top models catch about 90% of limb fractures on X-ray. But when asked to write a full CT report, the best model produced a report with no major error only 13 times in 70, and even with full 3D image access the best was 20 in 70. His conclusion: imaging AI is useful for narrow triage and workflow tools, but "still a long way off safe, standalone reporting", while text-based clinical tasks are far ahead.

## The full CT report study

- **Data:** 70 CT scans with the original radiologist report as the reference. 30 non-contrast chest CTs (from the CT-RATE dataset) and 40 emergency abdominal CTs (from the Merlin dataset, external).
- **Input:** frontier models got 48 axial slices packed into 12 contact sheets (2×2 grids), at High reasoning effort, without the original report. NVIDIA's 3D specialist model NV-Reason-CT got the full 3D volume.
- **Task:** write a normal, full clinical CT report.
- **Judge:** an automated judge (Claude Opus 5.5) compared each draft with the original report for missed actionable findings, made-up abnormalities and wrong locations.

```mermaid
flowchart LR
    CT[CT scan] --> M[Model writes full report]
    REF[Original radiologist report] --> J{LLM judge}
    M --> J
    J --> O[Missed findings]
    J --> F[False findings]
    J --> L[Wrong location]
    J --> C["Clean report: no major error"]
```

## Results: good checklist AUC, poor full reports

| Model | Checklist AUC (6 findings) | Clean reports | Major error rate | Missed / scan | False / scan | Agreement (/5) |
| --- | --- | --- | --- | --- | --- | --- |
| GPT-6.3 Astra (High) | 0.860 | 13/70 (18.6%) | 81.4% | 1.4 | 0.9 | 2.8 |
| Claude Fable 5.2 (High) | 0.830 | 8/70 (11.4%) | 88.6% | 1.6 | 2.1 | 2.5 |
| GPT-6.2 Astra (High) | 0.827 | 7/70 (10.0%) | 90.0% | 1.4 | 0.9 | 2.7 |
| Gemini 4 Neon (High) | 0.794 | 5/70 (7.1%) | 92.9% | 1.8 | 1.6 | 2.3 |
| NV-Reason-CT (5B, 3D) | n/a | 3/70 (4.3%) | 95.7% | 1.9 | 1.1 | 2.1 |

- NV-Reason-CT had 3/30 clean chest reports and **0/40** clean abdominal reports.
- **More reasoning did not help much.** Going from Low to High effort moved GPT-6.3 Astra from 11 to 13 clean reports; the other three frontier models did not improve.
- **Outside evidence agrees.** A November 2026 AJR audit (Lo et al.) of Stanford's native 3D abdominal CT model Merlin found major errors in 62% of reports (31/50), including missed metastases and a missed bowel perforation.

## Narrow checks are patchy too

Models do well on high-contrast findings (pleural effusion, enlarged heart) but are near chance on some basics. For **emphysema** on 30 chest CTs, AUC ranged from about 0.52 to 0.67 (GPT-6.2 Sol 0.665, MedGemma 2 0.543, Gemini 4 Neon 0.515). Across six imaging tracks, GPT-6.3 Astra averaged 0.867 and MedGemma 2 averaged 0.660.

## Update: does giving the model the full 3D volume fix it?

The obvious objection is that slicing and 8-bit PNG conversion threw information away. So three models re-ran with sandboxed access to the full 16-bit volumes (200 to 500 slices per scan) plus windowing, multi-plane views, zoom and measuring tools.

| Model | Chest AUC before → after | Nodule sensitivity | Clean full reports |
| --- | --- | --- | --- |
| GPT-6.3 Astra | 0.819 → 0.882 | 27% → 82% | 13 → 19 of 70 (27.1%), best agreement 3.43/5 |
| Claude Fable 5.2 | 0.770 → 0.841 | 9% → 64% | 8 → 20 of 70 (28.6%) |
| Gemini 4 Neon | 0.796 → 0.798 | not given | 5 → 8 of 70 (11.4%) |

Better input helped a lot with small lesions, but **major errors still appeared in 71.4% to 88.6% of reports**: 1.06 to 1.97 omissions and 0.70 to 1.33 false findings per scan. Emphysema stayed the weakest chest finding (AUC 0.578 to 0.702; 1 detection in 21 model assessments of 7 cases). Slice sampling explains some missed small lesions, but not the made-up findings.

## Dictation: clean benchmarks vs real voices

Seven speech-to-text engines were scored on **clinical safety errors** (left/right swaps, flipped negations, wrong spine level, wrong measurements), not just word error rate, on 120 synthetic dictations and 42 real, de-identified musculoskeletal radiologist dictations with pauses and self-corrections.

| Engine | Clinical errors per 100 clinical tokens: synthetic | Real voice | Real WER |
| --- | --- | --- | --- |
| Gemini 4 Neon (Audio) | 0.61 | 13.54 | 8.8% |
| AssemblyAI Universal-3 Pro Medical | 2.36 | 13.70 | 9.9% |
| Gemini Transcribe 1 | 1.11 | 15.43 | 10.7% |
| OpenAI GPT Transcribe | 1.38 | 17.32 | 11.5% |
| Google MedASR (105M) | 6.58 | 18.58 | 15.1% |
| Groq Whisper Large v3 Turbo | 7.62 | 22.05 | 22.2% |
| Deepgram Nova-3 Medical | 6.82 | 22.52 | 13.9% |

Every engine got much worse on real voices: from 2.8× (MedASR) to 22.2× (Gemini 4 Neon) by the table. The article's text says "10 to 20×" for every engine, which its own table does not support.

## Limits the author states

- Contact sheets and slicing are not how a radiologist reads: no full PACS viewer, no prior scans, no clinical history.
- The automated judge can be wrong.
- Sample sizes are moderate (30 to 120 per track), not multi-centre hospital trials.

## What this means for an FDE

1. **Evaluate the real deliverable, not a proxy.** A 0.86 AUC on six findings said little about whether a full report was safe. Build the eval on the output the client will actually use.
2. **Count errors by type and severity.** Track omissions, fabrications and wrong locations separately, and define a "major error" with a clinician before you start.
3. **Test on the client's real inputs.** Synthetic dictation looked almost perfect; real voices were 3 to 22 times worse. Same for scans from their own machines and protocols.
4. **Fix the input pipeline before blaming the model.** Native 16-bit volumes and tools more than doubled clean reports for two models, so check what resolution and format the model really sees.
5. **Scope healthcare AI as assistive.** Triage, worklist ordering, drafting text and safety checks with a clinician signing off, not standalone diagnosis. This matches the [healthcare domain note](../../consulting/domain-context/us-healthcare.md#6-what-it-means-for-an-agent).
6. **Report the judge as a limit.** If an LLM judge scores clinical output, have clinicians audit a sample of its verdicts.

**Interview line:** "In healthcare I never trust a checklist score as a proxy for the real task. In one radiology benchmark the best model scored 0.86 AUC on findings but wrote a clean full CT report only 13 times in 70. So I eval the actual deliverable on the client's real data, count errors by clinical severity, and keep a clinician signing off."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| How did models do on narrow checks? | Well on obvious findings (about 90% of limb fractures), near chance on emphysema |
| How did they do on full CT reports? | The best had no major error in 13 of 70 reports; 81% to 96% had a major error |
| Did more reasoning effort help? | Barely: 11 to 13 clean reports for the best model, no change for the others |
| Did full 3D volumes fix it? | They helped (up to 20 of 70 clean), but 71% to 89% still had major errors |
| Why measure clinical errors, not just WER? | A flipped negation or left/right swap is dangerous even when the word error rate is low |
| What is the safe use today? | Narrow triage and workflow tools, with radiologist oversight |

## Sources and changes

- **From the article:** everything above unless marked.
- **Added by me:** the diagram, the FDE section and the interview line. I computed the 2.8× to 22.2× range from the article's own dictation table and pointed out that its "10 to 20×" text does not match.
- **Model names** are as the article gives them.

---

[Evals](./README.md) · [Home](../../README.md)
