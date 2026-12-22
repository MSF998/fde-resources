# Vision models, applied

How models read images, from the point of view of someone who **calls** them, not someone who trains them: how a picture becomes tokens, what is inside a vision-language model, how a model points at a spot on a screen, and when to use OCR instead, with what each image costs.

Added on 22 December 2026 as the prerequisites for [computer use and NVIDIA NOCA](../computer-use/README.md#the-flow), and for any document work (scanned forms, invoices, medical records). Start after [transformers](../foundations/transformers.md), sections 2 to 4.

**Left out on purpose:** convolutional networks (CNNs) and their history, training vision models from scratch, and image generation. I call these models; I don't build them.

## The flow

Read in this order. Each note has a **Read first** line, a "Why it matters to me" section, an interview line and a Quick Q&A.

```mermaid
flowchart TD
    T["Transformers (foundations)"] --> V1["V1. How an image becomes tokens"]
    V1 --> V2["V2. How a vision-language model is built"]
    V2 --> V3["V3. Pointing at the screen: grounding"]
    V2 --> V4["V4. OCR versus vision models, and image costs"]
    V3 --> C1["C1. How computer-use agents see and act"]
    V4 --> C9["C9. Computer use as an FDE"]
```

| # | Note | What it covers |
| --- | --- | --- |
| V1 | [How an image becomes tokens](./01-how-an-image-becomes-tokens.md) | Patches, the Vision Transformer step by step with numbers, CLIP, why resolution drives cost and loses small text, patch merging |
| V2 | [How a vision-language model is built](./02-how-a-vision-language-model-is-built.md) | Encoder, projector and LLM; LLaVA's two-stage training; what the design means at the API; Claude's image limits, including Bedrock's 5 MB; fine-tuning options |
| V3 | [Pointing at the screen: grounding](./03-pointing-at-the-screen-grounding.md) | Points, boxes and labels; direct coordinates vs set-of-marks and OmniParser; the resize and display-scale maths; ScreenSpot-Pro; checking before a click |
| V4 | [OCR versus vision models, and image costs](./04-ocr-vs-vision-models-and-image-costs.md) | What each reader returns and how it fails; VLM rewriting measured; four ways to combine them; ColPali; DeepSeek-OCR; image token rules for Claude, OpenAI and Gemini; a priced A4 page |

## In one paragraph

A vision model cuts an image into small squares (patches) and turns each into a vector, so an image becomes a few hundred to a few thousand tokens ([V1](./01-how-an-image-becomes-tokens.md)). A small projector maps those vectors into a language model's embedding space, and the language model reads them beside the text and writes the answer, which is always text ([V2](./02-how-a-vision-language-model-is-built.md)). To click, the model writes coordinates in the resized image, or picks a label a parser drew, and the harness maps that to the real screen and checks it ([V3](./03-pointing-at-the-screen-grounding.md)). For documents, an OCR engine copies faithfully while a VLM understands but can rewrite, so high-stakes pipelines use both ([V4](./04-ocr-vs-vision-models-and-image-costs.md)).

## Check yourself

Answer from memory, then open the note.

1. How many patches does a 224 x 224 image give at 16 pixels? What turns a patch into a vector?
2. Why does doubling the side of an image roughly quadruple its tokens, and what two things does that cause?
3. Name the three parts of a vision-language model and what LLaVA trained in its first stage.
4. Why can a VLM misread a clearly printed digit, when an OCR engine would not?
5. A 1920 x 1080 screenshot goes to a standard-tier Claude model. At what size does it see it, and how do you map its click back?
6. What does set-of-marks change about the grounding problem, and what is its weakness?
7. A client sends 10,000 scanned claim forms a month. Which pipeline, and what would you cross-check?
8. Price one 1240 x 1754 page on Claude's high-resolution tier, and say how that compares with its text.

## Related

- [C1. How computer-use agents see and act](../computer-use/01-how-computer-use-agents-see-and-act.md) and [C6. NOCA controllers](../computer-use/06-noca-controllers.md): where grounding is used.
- [Chunking and ingestion](../rag/chunking-and-ingestion.md): parsing tables and images before RAG.
- [Counting tokens](../cost/01-counting-tokens.md) and [API pricing](../cost/02-api-pricing-and-discounts.md): the cost method V4 follows.
- [Healthcare ontologies](../ontologies/healthcare-ontologies.md): what the extracted fields map to.

---

[Up one level](../README.md) · [Home](../../README.md) · [Tree](../learning-tree.md)
