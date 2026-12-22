# How an image becomes tokens

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for the rest of this branch and for [computer use](../computer-use/README.md#the-flow).
**Needed for:** [V2. How a vision-language model is built](./02-how-a-vision-language-model-is-built.md), [V4. OCR versus vision models, and image costs](./04-ocr-vs-vision-models-and-image-costs.md)
**Read first:** [Transformers](../foundations/transformers.md), sections 2 to 4 (embeddings, attention, one block). [Tokens, IDs and decoding](../foundations/tokens-ids-and-decoding.md) helps.

*Question this note answers: a transformer only takes a sequence of vectors. A screenshot is a grid of pixels. What happens in between?*

## Why it matters to me

Every time an agent of mine "looks" at a screenshot, a scanned ServiceNow attachment or a hospital form, the image is cut into squares and each square becomes one token. That single fact explains the three things I get asked about: why images cost what they cost, why small text and small buttons get lost when an image is shrunk, and why a model returns coordinates at all. If I can draw this pipeline I can answer "how does a model read an image?" in an interview without hand waving.

## 1. The answer in one picture

```mermaid
flowchart LR
    I[Image, for example 224 x 224 pixels, 3 colours] --> P[Cut into a grid of patches, 16 x 16 pixels each]
    P --> F[Flatten each patch: 16 x 16 x 3 = 768 numbers]
    F --> L[Linear layer: patch to an embedding vector]
    L --> E[Add a position embedding: which row and column]
    E --> T[Transformer encoder, the same blocks as for text]
    T --> O[One output vector per patch: the image tokens]
```

This is the **Vision Transformer (ViT)**, Dosovitskiy et al., 2020. The title of the paper says it: *An Image is Worth 16x16 Words*. A patch plays the part a word plays in text.

## 2. Step by step, with numbers

Take a 224 x 224 colour image and ViT-Base with 16 x 16 patches.

| Step | What happens | Numbers |
| --- | --- | --- |
| 1. Patchify | Cut the image into non-overlapping squares | 224 ÷ 16 = 14, so 14 x 14 = **196 patches** |
| 2. Flatten | Each patch becomes one long list of pixel values | 16 x 16 pixels x 3 colours = **768 numbers** |
| 3. Project | A trainable linear layer (a matrix) maps each list to an embedding of size D | ViT-Base: D = 768 |
| 4. Add position | A learnable position embedding is added, so the model knows where each patch sat | 196 positions |
| 5. Class token | ViT adds one extra learnable token at the front; its output summarises the image for classification | 196 + 1 = **197 tokens** |
| 6. Encode | 12 transformer blocks with self-attention: every patch can attend to every other patch | Output: 197 vectors of size 768 |

The paper's formula for step 1 is **N = HW / P²**: height times width divided by patch area. That N is the sequence length, which is why it matters for cost (section 4).

Compare with text, from my transformers note:

| | Text | Image |
| --- | --- | --- |
| Unit | A token from the tokenizer | A patch of pixels |
| Unit to vector | Look up a row in the embedding table | Multiply the flattened patch by a matrix |
| Order | Position in the sentence | Row and column in the grid |
| After that | Same attention blocks | Same attention blocks |

So nothing new happens after step 4. Attention, layers and residuals are what I already know. The only new idea is "a patch becomes a vector".

**Sizes from the ViT paper:** ViT-Base 12 layers, 86M parameters; ViT-Large 24 layers, 307M; ViT-Huge 32 layers, 632M. ViT-L/14 means Large with 14 x 14 patches; that is the encoder inside LLaVA (V2).

## 3. How the encoder learns to see: CLIP

A ViT on its own learns whatever its training task asks. The encoder inside most vision-language models was trained with **CLIP** (Radford et al., 2021): 400 million image and caption pairs from the internet, and one task, "predict which caption goes with which image". Pull matching image and text vectors together, push mismatched ones apart (contrastive learning).

The result is an encoder whose image vectors already sit near the words that describe them. That is why a language model can be taught to use them cheaply (V2). It is also why CLIP-style encoders are better at "what is in this picture" than at "read every character on this form": captions rarely spell out small print.

## 4. Why resolution is the whole game

Patch count grows with the **square** of the side length:

| Image side (pixels) | Patches at 14 px | Patches at 28 px |
| --- | --- | --- |
| 224 | 256 | 64 |
| 448 | 1,024 | 256 |
| 896 | 4,096 | 1,024 |

(My arithmetic: side ÷ patch size, squared.)

Two consequences I meet in practice:

1. **Cost and speed.** More patches means more tokens, and attention cost grows faster than linearly with sequence length. So every provider caps the size and shrinks larger images ([V4](./04-ocr-vs-vision-models-and-image-costs.md#5-what-an-image-costs-on-each-provider)).
2. **Small things disappear.** Shrink a 2560 x 1440 screen to fit the cap and a 12-pixel "Save" icon or 8-point text may fall inside one patch with other things, or blur away. This is the root of most "the model clicked the wrong button" bugs ([V3](./03-pointing-at-the-screen-grounding.md)).

**Fixes models use:** cut the image into tiles and encode each (LLaVA-1.5-HD, older Gemini), or let the encoder take any size and then **merge neighbouring patches** to save tokens. Qwen2-VL does the second: 14-pixel patches, then each 2 x 2 group merged into one token, so a 224 x 224 image becomes 64 tokens plus 2 boundary tokens = 66 (its paper). Claude bills one token per 28 x 28 block, which is the same 14-pixel patch with a 2 x 2 merge in effect (my reading of the numbers; Anthropic does not publish its architecture).

## 5. Common misconceptions

| Wrong | Right |
| --- | --- |
| "The model sees the image like I do" | It sees a few hundred to a few thousand patch vectors, after the image was shrunk to fit a cap |
| "Images are free next to text" | An image is often 1,000 to 5,000 tokens, more than a long prompt |
| "Sending a bigger image always helps" | Above the provider's cap it is shrunk anyway; you pay upload time for nothing |
| "Vision models are CNNs" | Older ones were. Today's vision-language models almost all use a transformer encoder |

**Interview line:** "A vision transformer cuts the image into fixed-size patches, flattens each one, projects it to an embedding with a linear layer, adds a position embedding and runs the same attention blocks as text. Tokens grow with the square of the side length, so providers cap resolution, and small text or icons are the first thing lost."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is a patch? | A small square of pixels, 14 to 32 pixels wide, that becomes one token |
| How many patches is 224 x 224 at 16 px? | 196 (plus one class token in ViT = 197) |
| What turns a patch into a vector? | A trainable linear layer applied to the flattened pixels |
| How does the model know where a patch was? | A position embedding is added (learned 1D in ViT; 2D rotary in Qwen2-VL) |
| What did CLIP train the encoder to do? | Match images with their captions, on 400M pairs |
| Why do providers shrink images? | Token count grows with the square of the side; they cap it |
| What is patch merging? | Combining a 2 x 2 group of neighbouring patch vectors into one token to cut cost |

## Sources

- Dosovitskiy et al., [An Image is Worth 16x16 Words](https://arxiv.org/abs/2010.11929), 2020, section 3.1 (patches, N = HW/P², linear projection, class token, 1D position embeddings) and table 1 (model sizes). Read 22 Dec 2026.
- Radford et al., [Learning Transferable Visual Models From Natural Language Supervision](https://arxiv.org/abs/2103.00020) (CLIP), 2021, abstract.
- Wang et al., [Qwen2-VL](https://arxiv.org/abs/2409.12191), 2024: 14-pixel patches, 2 x 2 merge, 66 tokens for 224 x 224, 2D-RoPE.
- Anthropic, [Vision](https://platform.claude.com/docs/en/build-with-claude/vision): 28 x 28 pixel patches per visual token.
- Added by me: the text-versus-image table, the resolution table and the misconceptions. The link between Claude's 28-pixel tokens and a 14-pixel patch with 2 x 2 merge is my inference, not Anthropic's statement.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
