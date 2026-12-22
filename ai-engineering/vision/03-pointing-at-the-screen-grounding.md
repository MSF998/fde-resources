# Pointing at the screen: how vision models ground "the Save button" to a spot

**Status:** unreviewed. Tick it in the learning progress issue once you have read it.

**Prerequisite** for [C1. How computer-use agents see and act](../computer-use/01-how-computer-use-agents-see-and-act.md) and [C6. NOCA controllers](../computer-use/06-noca-controllers.md).
**Read first:** [V1. How an image becomes tokens](./01-how-an-image-becomes-tokens.md), [V2. How a vision-language model is built](./02-how-a-vision-language-model-is-built.md)

*Question this note answers: the agent says "click the Save button". Something has to turn those words into x = 812, y = 440 on a real screen. How, and where does it go wrong?*

## Why it matters to me

This is the step C1 called a black box. In a computer-use agent, a wrong point is not a wrong sentence, it is a click on "Delete" with my client's permissions. The same skill reads a form: "where is the patient's date of birth on this scan?" is grounding too. Knowing the three ways to ground, the coordinate maths and where models fail lets me design the agent so a bad point is caught before it becomes a bad click.

## 1. What grounding is

**Grounding** means linking words to a region of an image. On a screen it comes in three output shapes:

| Shape | Example | Used for |
| --- | --- | --- |
| A point | `[812, 440]` | Clicking |
| A box | `[760, 420, 864, 460]` as top-left and bottom-right corners | Highlighting, cropping, checking what is under a point |
| An element ID | `"click element 14"` | Browser agents and set-of-marks (section 3) |

The model only outputs text (V2), so a point is two numbers it writes. It learned to write them from training data that paired screenshots and instructions with correct coordinates.

## 2. Way one: the model writes coordinates directly

The vision-language model reads the screenshot and replies with numbers. This is how Claude's computer use tool works, and how open models such as Qwen2-VL report boxes.

**Two conventions, and mixing them up is a classic bug:**

| Model | Coordinate style |
| --- | --- |
| Claude | Absolute pixels in the image it processed. Anthropic says Claude works poorly when asked for normalised 0 to 1000 numbers; ask for pixels and normalise in code |
| Qwen2-VL | Normalised to 0 to 1000, written as `(x1,y1),(x2,y2)` between special box tokens |

Always ask for the format explicitly in the prompt, and use a JSON schema so the numbers come back machine-readable.

**Strength:** works on any app, even a remote desktop where there is no structure to read.
**Weakness:** small targets on large screens (section 5).

## 3. Way two: set-of-marks, so the model picks a label instead of a pixel

**Set-of-Mark prompting** (Yang et al., Microsoft, 2023) runs a separate segmentation model (SAM or SEEM) to split the image into regions, then draws a mark on each region: a number, a box or a mask. The vision model is asked "which mark?" and answers "12". Code already knows where mark 12 is.

On screens the standard tool is **OmniParser** (Microsoft, 2024). It has two models:

1. A **detection model** that finds interactable regions (buttons, icons, fields) in a screenshot.
2. A **caption model** that describes what each detected element does ("settings gear", "export to PDF").

The paper reports that GPT-4V did much better on the ScreenSpot benchmark with OmniParser's output, and that on Mind2Web and AITW, screenshot-plus-OmniParser beat GPT-4V baselines that had extra information such as HTML. NOCA can call OmniParser as an optional parser ([C6](../computer-use/06-noca-controllers.md#5-screen-parsing-optional)).

**Strength:** turns a hard regression problem (exact pixels) into an easy choice (pick a number).
**Weakness:** if the detector misses the element, the model cannot pick it; one more model to host and keep in step.

## 4. Coordinates are in the image's pixels, not the screen's

Providers shrink large images (V1). The point the model returns is in the **shrunk** image. Three conversions can stand between it and the real click:

```mermaid
flowchart LR
    A[Model's point in the processed image] -->|"x scale = screenshot width / processed width"| B[Point in the screenshot]
    B -->|"divide by display scale, e.g. 2 on a Retina or 200% screen"| C[Point in the OS's logical coordinates]
    C --> D[Input injection: the click]
```

**Claude's resize rule** (Anthropic's coordinates guide, read 22 Dec 2026): find the largest aspect-preserving size where no side exceeds the edge limit and `ceil(w/28) x ceil(h/28)` stays within the token budget. Standard tier: 1,568 px and 1,568 tokens. High-resolution tier (Claude 4.7 and later models): 2,576 px and 4,784 tokens.

Worked with Anthropic's reference function (my runs):

| Screen | Standard tier processes it at | High-resolution tier |
| --- | --- | --- |
| 1920 x 1080 | 1456 x 819 | 1920 x 1080 (no resize) |
| 2560 x 1440 | 1456 x 819 | 2560 x 1440 (exactly 4,784 tokens) |
| 2880 x 1800 Retina | 1389 x 868 | 2420 x 1512 |

**Example.** A 2880 x 1800 Retina screenshot sent to a high-resolution-tier model is processed at 2420 x 1512. The model says click `(1210, 756)`. Scale to the screenshot: 1210 x 2880/2420 = 1440, 756 x 1800/1512 = 900. The display scale is 2, so the OS click is at `(720, 450)`. Skip either step and the click lands somewhere else.

**Rules from Anthropic's guide that I'd follow:**

- **Resize the image myself** to the size Claude would use, so the returned coordinates need no conversion. Note the trap: 1920 x 1080 goes to 1456 x 819 on the standard tier, not 1568 x 882, because the token budget binds before the edge limit.
- Screenshots returned to the **computer use tool are not resized for me**: an oversized `tool_result` image is rejected, so the harness must resize.
- Set `"oversized_image": "error"` on image blocks where coordinates matter, so a model change that would silently resize becomes a visible error.
- Claude pads to a multiple of 28 on the bottom and right; divide by the resized size, **not** the padded size.
- For fine targets, **crop and zoom**: send a crop of the region, then add the crop's origin back to the returned point.

## 5. Where grounding fails: small targets on big screens

**ScreenSpot-Pro** (Li et al., 2025) tested grounding on high-resolution professional software: 23 applications across five industries and three operating systems. The best model then reached only **18.9%**. Their fix, **ScreenSeekeR**, used a planner to guess the likely region and searched in stages, zooming in each time; it reached **48.1% without extra training**. Models have improved since that paper, so treat the numbers as a picture of the problem, not today's scores.

The lesson holds: **zooming in is as important as the model.** A pipeline that crops to the likely panel, then grounds inside it, beats one big screenshot.

## 6. Way three: skip pixels when structure exists

The most reliable grounding is none at all. If the app exposes an accessibility tree or a DOM, act on the element ("press the node named Save") rather than a guessed point ([C1, sections 3 and 4](../computer-use/01-how-computer-use-agents-see-and-act.md#3-seeing-the-desktop-pixels-accessibility-trees-and-screen-parsing)). Use pixels when there is nothing else: Citrix, remote desktop, canvas apps, scanned images.

**My order of preference:** API, then terminal, then DOM or accessibility element, then set-of-marks, then raw coordinates, and always a check before acting (below).

## 7. Check the point before you click

A grounding answer is a proposal. Before a state-changing click:

1. **Is the point on the expected element?** Ask the accessibility tree or the parser what is under `(x, y)` and compare with the target's name.
2. **Is the screenshot still current?** NOCA binds each action to the observation it came from and refuses it if the window moved or changed ([C6](../computer-use/06-noca-controllers.md#2-computer-controller-state-bound-actions)).
3. **Is the action reversible?** If not, ask a human ([authorising agent actions](../safety/authorising-agent-actions.md)).

**Interview line:** "Grounding turns 'the Save button' into a point or box. Either the VLM writes pixel coordinates, or a parser like OmniParser labels elements and the model picks a label, or you skip pixels and use the accessibility tree or DOM. Coordinates come back in the resized image, so the harness must map them through the provider's resize and the display scale, crop to zoom for small targets, and check what is under the point before clicking."

## Quick Q&A

| Question | Short answer |
| --- | --- |
| What is grounding? | Linking words to a region of an image: a point, a box or an element label |
| What does set-of-marks change? | The model picks a drawn label instead of computing pixels |
| What are OmniParser's two models? | An interactable-region detector and an icon caption model |
| Claude's coordinate system? | Absolute pixels of the image it processed, origin top-left |
| A 1920 x 1080 screenshot on Claude's standard tier is processed at? | 1456 x 819 |
| Best score on ScreenSpot-Pro in its paper, and with ScreenSeekeR? | 18.9%; 48.1% with staged zoom-in search |
| Most reliable alternative to pixels? | The accessibility tree or the DOM |

## Sources

- Anthropic, [Coordinates and bounding boxes](https://platform.claude.com/docs/en/build-with-claude/vision-coordinates) and [Vision](https://platform.claude.com/docs/en/build-with-claude/vision): resize rule, tiers, padding, `oversized_image`, computer-use screenshots not resized, pixel over normalised coordinates. Read 22 Dec 2026.
- Yang et al., [Set-of-Mark Prompting](https://arxiv.org/abs/2310.11441), 2023, abstract.
- Lu et al., [OmniParser for Pure Vision Based GUI Agent](https://arxiv.org/abs/2408.00203), 2024, abstract.
- Li et al., [ScreenSpot-Pro](https://arxiv.org/abs/2504.07981), 2025, abstract (18.9%, 48.1%, 23 applications).
- Wang et al., [Qwen2-VL](https://arxiv.org/abs/2409.12191), 2024: boxes normalised to [0, 1000).
- Added by me: the three output shapes, the conversion diagram, the Retina example (computed with Anthropic's reference resize function), the order of preference and the checklist.

---

[Up one level](./README.md) · [Prerequisites tree](../learning-tree.md#the-prerequisites-tree-note-by-note) · [Tree](../learning-tree.md)
