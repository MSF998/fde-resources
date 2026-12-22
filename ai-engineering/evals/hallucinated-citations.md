# The rise and fall of hallucinated citations

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

## Why it matters to me

My madhhab-aware Islamic Q&A RAG lives or dies on its citations: a fatwa or hadith reference that does not exist is worse than no answer. Healthcare answers carry the same risk. This study gives real numbers on how often AI-assisted writing invents references, shows that the rate fell about 65% from its peak, and gives the clearest single lesson I have seen: on papers the model could not have memorised, one model refused almost every time without tools and reached about 90% accuracy with a search or library tool. That is the case for grounding every citation in retrieval, and the study's checking pipeline is a template for a citation eval I can build into my own RAG.

**Source:** [The rise and fall of hallucinated citations](https://paperpile.com/blog/rise-and-fall-hallucinations/), Gregory Jordan and Ivaylo Sakelariev, Paperpile blog, 17 December 2026. Read from a stored copy dated 21 December 2026. Picked for the daily AI engineering reading list, 22 December 2026.

**Read first:** [Classifier metrics](./classifier-metrics.md), [Statistics for evals](./statistics-for-evals.md), [RAG and agent evals](./rag-and-agent-evals.md)

*Question this note answers: how common are made-up citations in AI-assisted writing now, how were they measured, and what brought them down?*

## The headline

- Hallucinated citations in arXiv computer science preprints **peaked in November 2025**.
- By **September 2026** the rate was **0.51 errors per 100 references**, **65% below the peak**, which the authors call at or near the pre-AI baseline.
- The fall started about **six months before** arXiv's May 2026 policy (a one-year ban for inaccurate AI-attributable references), so the policy did not start it.
- Meanwhile **AI-written abstracts kept rising** in a roughly linear trend. More AI writing, fewer fake references.

## How they measured it

| Step | What they did |
| --- | --- |
| Sample | 16,000 arXiv CS papers, randomly chosen each month studied |
| Extract | Pulled 500,000 references out of the PDFs with Grobid |
| Match | Checked each reference against literature databases |
| Second look | Unmatched references got a web search and an LLM check; non-academic sources were excluded |
| Bias | Built to be conservative, so the true error rate is likely **higher** |
| AI-use measure | Pangram 4.1 on abstracts ("AI Generated" or "AI Detected" counted as AI-written); about 2,000 preprints each from five other servers, early 2024 vs mid-2026 |

This is a good eval pattern: extract structured claims, match them against a trusted source, send only the misses to slower checks, and prefer missing some errors over false alarms.

## What brought it down, by the article's tests

1. **Better models.** Newer models make fewer errors and are more willing to say "I don't know". Comparing two sizes of the same generation (Sol vs Astra) was used to separate size from training.
2. **Tool use.** On recent papers that could not be in training data, GPT-6 Astra "refused to answer in almost every case" without tools, and "immediately reached ~90% accuracy" with web search or Paperpile's tools.

**Important:** these tests are separate controlled experiments. The arXiv timeline itself does **not** show which cause drove the decline. The headline "mostly from tool use" is a reasonable reading, not a measured result.

## Caveats

- Paperpile sells citation software and the post promotes its tools.
- Pangram, the AI-detector, funded part of the work with a grant.
- The AI-detection control was only 87 human-written papers.
- The model experiments used paraphrased descriptions in a simulated setup, not real submissions.
- No per-model or per-field error rates are given in the text.

## What this means for an FDE

- **Never let the model write a citation from memory.** Generate it from a retrieved document's metadata (title, ID, page), so a fake one cannot appear. For the Islamic Q&A RAG that means quoting the book, chapter and hadith number from the retrieved chunk, not from the model's text.
- **Verify after generation too.** Extract every cited reference from the answer and match it against the source store, exactly like the study's pipeline. Count unmatched citations per 100 as an eval metric and alert on it.
- **Reward "I don't know".** The models improved partly by declining when unsure; a RAG that answers only from retrieved sources should say so when retrieval finds nothing.
- **Treat vendor studies as leads.** Check who funded and who sells before quoting a number to a client ([benchmarks and contamination](./benchmarks-and-contamination.md)).

**Interview line:** "Fake citations in arXiv CS papers fell 65% from their late-2025 peak even as AI writing kept rising. In a controlled test, a model with no tools refused almost every question about recent papers but hit about 90% accuracy once it could search. So in a RAG I build citations from retrieved metadata, never from the model's memory, and I run a citation-match check as an eval."

## Interview question

*You are shipping a medical Q&A assistant that must cite guidelines. How do you keep fabricated citations near zero, and how do you measure it?*

Answer outline: citations come only from retrieved documents' metadata; the model may refuse when retrieval is empty; post-generation, extract each citation and match it against the guideline store; track unmatched citations per 100 references on a held-out question set and in production sampling; review misses by hand, since automatic matching misses some.

## Quick Q&A

| Question | Short answer |
| --- | --- |
| When did hallucinated citations peak? | November 2025 |
| What was the latest rate? | 0.51 per 100 references (September 2026), 65% below the peak |
| Did arXiv's ban cause the fall? | No, it began about six months earlier |
| What did tools change in the test? | From refusing almost always to about 90% accuracy |
| Is the true rate higher or lower? | Likely higher; the pipeline was conservative |
| Main conflict of interest? | Paperpile sells citation tools; Pangram funded part of it |

## Sources

- [The rise and fall of hallucinated citations](https://paperpile.com/blog/rise-and-fall-hallucinations/), Jordan and Sakelariev, Paperpile, 17 December 2026. All numbers above are from this post.
