# OCR versus vision models for documents, and what an image costs

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Read first:** [V1. How an image becomes tokens](./01-how-an-image-becomes-tokens.md), [V2. How a vision-language model is built](./02-how-a-vision-language-model-is-built.md), [counting tokens](../cost/01-counting-tokens.md), [API pricing](../cost/02-api-pricing-and-discounts.md). [Chunking and ingestion](../rag/chunking-and-ingestion.md) helps for section 4.
**Needed for:** [C9. Computer use as an FDE](../computer-use/09-computer-use-as-an-fde.md) (the hospital billing scenario)

*Question this note answers: a client hands me 10,000 scanned forms a month. Do I run OCR, send the pages to a vision model, or both, and what does each cost?*

## Why it matters to me

Healthcare is my chosen FDE domain, and healthcare runs on scans: referral letters, insurance claim forms, lab reports, discharge summaries, handwritten notes. ServiceNow tickets at Accenture carry screenshots of error dialogs that my RAG pipeline currently ignores. My RAG notes say "parse images to text first" in one line. This note is that line opened up: when a classic OCR engine wins, when a vision model wins, how to combine them, and how to price the choice in the same way as my cost notes.

## 1. Two ways to read a document

| | OCR engine | Vision-language model (VLM) |
| --- | --- | --- |
| Examples | Tesseract, docTR (open source); Amazon Textract, Azure Document Intelligence, Google Document AI (managed) | Claude, GPT, Gemini; open models such as Qwen-VL; OCR-specialised VLMs (section 4) |
| What it returns | Characters and words with their positions, and usually a confidence per item | Text it writes: a transcript, a summary, JSON fields, an answer |
| Understands meaning? | No. Managed services add forms (key-value pairs), tables, checkboxes, layout and question answering on top | Yes. "Which box is ticked for 'diabetic'?" works in one call |
| How it fails | Garbled characters, missed handwriting, broken table structure. Errors look wrong | **Rewrites**: outputs the likely word instead of the printed one. Errors look right |
| Audit trail | Each value has a box and a confidence you can store and show | Only what you ask for; coordinates are approximate (V3) |

**The key risk, measured.** A 2026 study, *Do VLMs Read or Rewrite?*, perturbed words on document images and checked whether models copied what was printed. Traditional OCR (Tesseract, docTR) rewrote **0%** of perturbed words. VLMs rewrote from 0% (Gemini-3-Flash) up to **58.63%** (olmOCR-2-7B), with Qwen3.5-4B at 27.35%. Word error rate on English rose by up to 6.9 points for general VLMs, 0.1 to 3.4 for OCR-specialised VLMs, and under 0.8 for traditional OCR. The cause is V2's design: the language model writes the answer and prefers a probable word.

In a medical record that is the worst kind of error. A rare drug name "corrected" to a common one, or a dose that reads as the usual dose, passes every human skim.

## 2. When each wins

| Situation | Pick | Why |
| --- | --- | --- |
| Clean printed pages, high volume, exact text needed (claims, invoices) | **OCR**, then an LLM on the text if needed | Cheaper, faithful, confidence per field |
| Fixed forms with checkboxes and key-value fields | **Managed OCR with forms and tables** (Textract `FORMS`, `TABLES`, `QUERIES`) | Built for it, returns geometry and confidence |
| Messy layouts, charts, stamps, photos of paper, mixed languages | **VLM** | Understands layout and meaning OCR cannot |
| "Is this a discharge summary or a lab report?" | **VLM** (or an LLM on OCR text) | Classification, not transcription |
| Handwriting | Test both on the client's own samples. Textract reads **English** handwriting only | No general winner; depends on script and quality |
| Screenshots of error dialogs in tickets | **VLM** | Short text, needs interpretation ("which app, which error?") |
| Values that drive money, dosage or legal outcomes | **Both**, cross-checked (section 3) | Never trust one reader alone |

**Healthcare constraint first:** before choosing on quality, check where the pages may go. Amazon Textract is HIPAA eligible once a Business Associate Agreement (BAA) is signed with AWS. Any model endpoint that sees patient data needs the same check, and in India the client's own data-protection rules apply. A better model behind the wrong agreement is not an option.

## 3. Combining them: four patterns

1. **OCR first, LLM second.** OCR the page, send the text (not the image) to an LLM to extract JSON. Cheapest, and the text can be indexed for RAG. Loses layout cues.
2. **VLM extracts, OCR verifies.** The VLM fills the schema; code checks that each extracted value appears in the OCR words near where the VLM says it is. Mismatch goes to a human. This catches rewriting.
3. **Route by confidence.** OCR every page; send only pages with low OCR confidence, handwriting or charts to the VLM. Keeps the expensive path small.
4. **Skip OCR for retrieval.** Index page images directly with a vision retriever such as **ColPali**, which produces multi-vector embeddings of page images and matches them with late interaction (its paper also introduced the ViDoRe benchmark). Retrieve the page image, then let a VLM answer from it. Good for slide decks and reports full of charts; transcription still needs pattern 1 or 2 if the text must be stored.

## 4. OCR-specialised vision models

A newer middle ground: VLMs trained mainly to transcribe documents, often small enough to self-host. **DeepSeek-OCR** (2025) frames it as compression: below a 10x ratio of text tokens to vision tokens it reports **97%** OCR precision, and about **60%** at 20x. On OmniDocBench it reports beating GOT-OCR2.0 (256 tokens per page) with 100 vision tokens, and MinerU2.0 (over 6,000 tokens per page) with under 800, at 200,000+ pages a day on one A100-40G for generating training data. The rewrite study above found OCR-specialised VLMs degrade less than general ones but more than traditional OCR. Treat them as a cheaper VLM, not as a faithful OCR engine.

## 5. What an image costs on each provider

Each provider turns pixels into tokens its own way, then bills them at the model's input price. Figures read on 22 December 2026.

| Provider | Rule | Cap |
| --- | --- | --- |
| **Claude** | `ceil(width/28) x ceil(height/28)` tokens | Standard tier: 1,568 px edge and 1,568 tokens. High-resolution tier (Claude 4.7 and later): 2,576 px and 4,784 tokens. Larger images are shrunk |
| **OpenAI, patch models** (gpt-5.x, gpt-6) | `ceil(width/32) x ceil(height/32)` patches, times a multiplier (1.2 for these; 1.62 for gpt-4.1-mini, which also shuts down on 14 Jan 2027) | `detail: low` fits 512 x 512; `high` caps at 2,500 patches (limits differ by model) |
| **OpenAI, tile models** (gpt-4o, gpt-4.1). **Legacy:** OpenAI shuts these down on 14 Jan 2027 and names gpt-6-luna as the replacement | 85 base + 170 per 512 x 512 tile (`low` = 85 only) | Fit 2048 x 2048, short side to 768 |
| **Gemini 3 and 4** | Fixed per image by `media_resolution`: low 280, medium 560, high 1,120 (the default), ultra_high 2,240 | Per image |
| **Older Gemini** | 258 tokens if both sides are 384 px or less; otherwise 258 per 768 x 768 tile | Per tile |

**Worked example: one A4 page scanned at 150 DPI (1240 x 1754 pixels).** My arithmetic from the rules above.

| Model | Image tokens | Input cost per page | 10,000 pages a month |
| --- | --- | --- | --- |
| Claude Opus 5.5, high-res tier ($4 per MTok) | 45 x 63 = 2,835 | $0.0113 | $113 |
| Claude Haiku 5.5 ($0.10 per MTok, prompt under 100K) | 2,835 | $0.00028 | $2.84 |
| A standard-tier Claude model (shrunk to 924 x 1307) | 1,551 | price x 1,551 | |
| OpenAI gpt-6-astra, `high` (39 x 55 = 2,145 patches x 1.2) | 2,574 | price x 2,574 | |
| Gemini 3, default resolution | 1,120 | $0.00028 on gemini-3.1-flash-lite ($0.25 per MTok) | $2.80 |
| **Same page as OCR text** (about 500 words x 1.33) on Opus 5.5 | about 665 | $0.0027 | $27 |

Input only; add the prompt, the output JSON and any retries, as in [worked examples](../cost/03-worked-examples.md). Prices from [API pricing](../cost/02-api-pricing-and-discounts.md#2-prices-on-21-december-2026) (21 Dec 2026). The OCR row leaves out the OCR service's own per-page price, which I did not check here; read the AWS price list before quoting Textract.

**What the table says:**

- The image of a page costs about **4x** the tokens of its text on Claude's high-resolution tier. At volume, OCR-then-LLM is cheaper unless the layout itself carries meaning.
- **Model choice dwarfs format choice.** Haiku on images is far cheaper than Opus on text. Test the small model first.
- **Resolution is a cost dial.** Dropping to the standard tier's size, or Gemini's `low`, halves or quarters tokens, at the price of small print (V1). Measure accuracy at each size on the client's own pages before picking.
- **Cache repeated images.** A form template or few-shot example images sent on every call belong in a cached prefix ([cost levers](../cost/02-api-pricing-and-discounts.md#3-discounts-and-premiums)).
- **Count, don't guess.** Anthropic's token-counting endpoint estimates image tokens from dimensions; OpenAI publishes a calculator. Billing can differ by a token.

**Interview line:** "OCR engines copy what is printed and give positions and confidence; VLMs understand layout and meaning but can rewrite a word into a likelier one, which a 2026 study measured at up to 59% on perturbed words. For high-volume, high-stakes documents I OCR first, use a VLM where layout matters or confidence is low, and cross-check values the VLM extracts against the OCR words. Image tokens are priced per patch or per tile, so a scanned page is several thousand tokens, roughly four times its text."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What does OCR give that a VLM does not? | Faithful characters with positions and confidence |
| What is the VLM's typical document error? | Rewriting a printed word into a more likely one |
| Pattern to catch VLM rewriting? | Verify each extracted value against OCR words at that location |
| Claude image tokens for 1240 x 1754 on the high-res tier? | 2,835 |
| Gemini 3 default tokens per image? | 1,120 |
| OpenAI gpt-4o tile rule? | 85 + 170 per 512 x 512 tile (legacy: gpt-4o and gpt-4.1 shut down 14 Jan 2027) |
| Is Textract HIPAA eligible? | Yes, with a signed BAA |
| What does ColPali do? | Embeds page images for retrieval, skipping OCR |

## Sources

- Anthropic, [Vision](https://platform.claude.com/docs/en/build-with-claude/vision): 28-pixel token rule, tiers, caps. Read 22 Dec 2026.
- OpenAI, [Images and vision](https://developers.openai.com/api/docs/guides/images-vision): patch and tile rules, multipliers, detail levels, the 2,500-patch cap. Read 22 Dec 2026 (stored copy dated 19 Dec 2026).
- OpenAI, [Deprecations](https://developers.openai.com/api/docs/deprecations): gpt-4o, gpt-4o-mini, gpt-4.1 and gpt-4.1-mini (and their dated and fine-tuned versions) shut down on 14 Jan 2027, notice given 14 Oct 2026, replacement gpt-6-luna. Read 23 Dec 2026.
- Google, [Media resolution](https://ai.google.dev/gemini-api/docs/media-resolution) (Gemini 3 and 4 tokens) and [Understand and count tokens](https://ai.google.dev/gemini-api/docs/tokens) (258 tokens, 768 x 768 tiles; the page does not say which models). Read 22 Dec 2026.
- [Do VLMs Read or Rewrite? On Transcription Faithfulness in Vision-Language Models](https://arxiv.org/abs/2607.21617), 2026: rewrite rates and WER degradation.
- Wei et al., [DeepSeek-OCR: Contexts Optical Compression](https://arxiv.org/abs/2510.18234), 2025, abstract.
- Faysse et al., [ColPali](https://arxiv.org/abs/2407.01449), 2024, abstract.
- AWS, [Analyzing documents](https://docs.aws.amazon.com/textract/latest/dg/how-it-works-analyzing.html) (FORMS, TABLES, QUERIES, SIGNATURES, LAYOUT) and [Textract FAQs](https://aws.amazon.com/textract/faqs/) (HIPAA eligible with a BAA; English handwriting; printed text in 40+ languages).
- Added by me: both comparison tables, the four patterns, the worked cost example and the 4x ratio. **Unverified:** Textract per-page prices (not quoted).

---

[Up one level](./README.md) · [Learning path](../learning-tree.md#the-learning-path) · [Tree](../learning-tree.md)
