# How a vision-language model is built, and what that means when I call one

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for [computer use](../computer-use/README.md#the-flow).
**Needed for:** [V3. Pointing at the screen](./03-pointing-at-the-screen-grounding.md), [V4. OCR versus vision models, and image costs](./04-ocr-vs-vision-models-and-image-costs.md)
**Read first:** [V1. How an image becomes tokens](./01-how-an-image-becomes-tokens.md). [Fine-tuning and LoRA](../foundations/fine-tuning-and-lora.md) helps for section 4.

*Question this note answers: how does a language model, which was trained on text, end up answering questions about a picture, and what does that design change for me as someone who calls these models through an API?*

## Why it matters to me

I never train a vision model. I send screenshots and scanned forms to Claude on Bedrock, or to an open model, and I build LangGraph agents around the answers. Knowing the three parts inside tells me why the model can describe a form but misread a digit, why images take so many tokens of my context, why Bedrock has a smaller image size limit than the Claude API, and what "fine-tune a vision model on our forms" would really involve if a client asks.

## 1. Three parts: encoder, projector, language model

```mermaid
flowchart LR
    IMG[Image] --> ENC[Vision encoder: a ViT, often CLIP-trained]
    ENC --> PRJ[Projector: a small MLP]
    PRJ --> TOK[Image tokens in the LLM's embedding space]
    TXT[Text prompt] --> EMB[Text token embeddings]
    TOK --> LLM[Language model: the usual decoder]
    EMB --> LLM
    LLM --> OUT[Text out: an answer, JSON, or coordinates]
```

| Part | Job | In LLaVA-1.5 |
| --- | --- | --- |
| **Vision encoder** | Turn the image into patch vectors (V1) | CLIP ViT-L/14 at 336 x 336 pixels |
| **Projector** | Translate those vectors into the language model's embedding space, so they look like word embeddings to it | A two-layer MLP (the first LLaVA used a single linear layer) |
| **Language model** | Read image tokens and text tokens together and write the answer | Vicuna 7B or 13B |

The image tokens are simply placed in the sequence next to the text tokens, often between special markers (Qwen2-VL wraps them in `<|vision_start|>` and `<|vision_end|>`). From there the language model does what it always does: attention over the whole sequence, then predict the next text token. **The model only ever outputs text.** A bounding box or a click point is text that happens to be numbers.

**Token count, worked:** 336 ÷ 14 = 24, so LLaVA-1.5 feeds 24 x 24 = 576 image tokens per image (my arithmetic; the paper does not state the figure).

## 2. How it is trained, in two stages

LLaVA-1.5 is the clearest public recipe, and the paper shows how cheap the "glue" is:

1. **Align.** Freeze the encoder and the LLM; train only the projector on 558K image and caption pairs. The projector learns to translate.
2. **Instruction-tune.** Train the projector and the LLM on 665K visual instruction examples ("What is in this receipt?" with a good answer). The encoder stays frozen.

The whole 13B model trained in about a day on one node of 8 A100 GPUs, on 1.2M public examples. The expensive parts, the CLIP encoder and the LLM, were trained by someone else first.

Other designs exist. Some models feed image features into the LLM through extra cross-attention layers instead of placing them in the sequence (DeepMind's Flamingo, 2022), and frontier providers describe their models as trained on mixed images and text from the start. I have not checked their internals and they do not publish them. For me as a caller, the encoder, projector and LLM picture explains the behaviour well enough.

## 3. What the design means when I call one

| Fact about the design | What I see at the API |
| --- | --- |
| Image tokens share the context window with text | A screenshot can be 1,500 to 5,000 tokens. Ten screenshots in an agent's history can crowd out the instructions. Drop or shrink old screenshots |
| The image was shrunk to fit a cap first | Coordinates come back in the shrunk image's pixels, not my screen's ([V3](./03-pointing-at-the-screen-grounding.md#4-coordinates-are-in-the-images-pixels-not-the-screens)) |
| The LLM writes the answer from its own language knowledge | It can "read" a word it expects instead of the word on the page ([V4](./04-ocr-vs-vision-models-and-image-costs.md#1-two-ways-to-read-a-document)) |
| The encoder was trained on captions | Good at "what is this?"; weaker at exact counting, small print and precise positions |
| Output is text only | Ask for JSON with a schema; ask for pixel coordinates explicitly |

**How an image goes in.** It is one more content block in a message. Claude's Messages API takes `{"type": "image", "source": {...}}` with base64, a URL or a Files API id; on Amazon Bedrock only base64 works. In LangChain I put the same block in a `HumanMessage`'s content list. Anthropic's docs advise placing images before the text that refers to them.

**Limits worth remembering (Claude API, read 22 Dec 2026):**

- Up to 100 images per request on 200K-context models and 600 on others; 8000 x 8000 pixels maximum per image.
- With more than 20 images in one request, no image may exceed 3,000 pixels on a side.
- Base64 file size: **5 MB on Amazon Bedrock**, 10 MB on the Claude API. This is the one that bites at Accenture, where I call Claude through Bedrock: a phone photo of a form can exceed it. Resize before sending.
- JPEG, PNG, GIF and WebP. Heavy JPEG compression can make text unreadable.

## 4. If a client asks "can we fine-tune it on our forms?"

The two-stage recipe tells me the options, cheapest first:

1. **Do not train.** Better prompt, a JSON schema, a crop of the region that matters, a higher resolution. Try this first; it often closes the gap.
2. **Few-shot examples.** Put one or two example images with correct answers in the prompt (cost: their image tokens on every call, so cache the prefix).
3. **Fine-tune an open VLM with LoRA** on the language model, sometimes the projector too, keeping the encoder frozen. Same ideas as [fine-tuning and LoRA](../foundations/fine-tuning-and-lora.md). Needs a few hundred to a few thousand labelled images and an eval set.
4. **Train an encoder.** Almost never an FDE's job.

**Interview line:** "A vision-language model is a vision encoder, usually a CLIP-trained ViT, a small projector that maps its patch vectors into the LLM's embedding space, and an ordinary LLM that reads those image tokens alongside text. LLaVA trained only the projector first, then the projector and LLM on instructions, in about a day on eight A100s. At the API that means images eat context, coordinates are in the resized image, and the answer is still text the LLM wrote."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| Name the three parts | Vision encoder, projector, language model |
| What does the projector do? | Maps image vectors into the LLM's word-embedding space |
| What does a VLM output? | Text only; boxes and points are numbers in text |
| What is trained in LLaVA's first stage? | Only the projector, on 558K image-caption pairs |
| Why can a VLM misread a clear digit? | The LLM writes the answer and can prefer the likely word over the visible one |
| Bedrock image size limit for Claude? | 5 MB base64 per image, base64 only |
| First thing to try before fine-tuning? | Prompt, schema, crop, resolution, then few-shot examples |

## Sources

- Liu et al., [Improved Baselines with Visual Instruction Tuning](https://arxiv.org/abs/2310.03744) (LLaVA-1.5), 2023: CLIP ViT-L at 336 px, two-layer MLP projector replacing LLaVA's linear layer, Vicuna, 558K and 665K data, about one day on 8 A100s. Read 22 Dec 2026.
- Wang et al., [Qwen2-VL](https://arxiv.org/abs/2409.12191), 2024: vision start and end tokens.
- Anthropic, [Vision](https://platform.claude.com/docs/en/build-with-claude/vision): request limits, file sizes per platform, formats, image placement, base64-only on Bedrock. Read 22 Dec 2026.
- Alayrac et al., Flamingo, 2022: cross-attention design. **Not re-checked for this note.**
- Added by me: the "what I see at the API" table and the fine-tuning ladder.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
