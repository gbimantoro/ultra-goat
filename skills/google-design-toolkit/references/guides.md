# Google AI Design & Media Guides (Resources 8–11)

## 8. Nano Banana Prompting Guide (Image Generation & Editing)

Source: `https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-nano-banana`

- **Models:** Gemini 3.1 Flash Image (`Nano Banana 2`, up to 131k input tokens, 0.5K–4K, search-grounded) and Gemini 3 Pro Image (`Nano Banana Pro`, 1K–4K). Both support up to **14 reference images** and aspect ratios `1:1`, `3:2`, `2:3`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9` (plus `1:4`, `4:1`, `1:8`, `8:1` on Nano Banana 2).
- **Generation formula:** `[Reference images] + [Relationship instruction] + [New scenario]`. Start with a strong verb.
- **Semantic masking (inpainting):** describe what to change and explicitly state what must stay identical.
- **Text rendering & localization:**
  - Enclose exact copy in quotes (`"URBAN EXPLORER"`).
  - Specify typography style (`"bold, white, sans-serif font"`).
  - *Text-first hack:* converse to finalize copy first, then generate the image with that exact text.
- **Pipeline:** Gemini (creative direction) → Nano Banana (keyframes/assets) → Veo 3.1 (animation) → Lyria (soundtrack).

## 9. Veo 3.1 Prompting Guide (Video & Audio Generation)

Source: `https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1`

- **Capabilities:** `720p` / `1080p`, `16:9` or `9:16`, `4s` / `6s` / `8s` clips, synchronized dialogue + SFX + ambient audio.
- **Prompt formula:** `[Cinematography] + [Subject] + [Action] + [Context] + [Style & ambiance]`
  - **Audio cues:** put spoken dialogue in quotes after the speaker, sound effects after `SFX:`, background audio after `Ambient noise:`.
  - **Exclusions:** describe what is present instead of negative phrasing (`"a desolate landscape with no buildings or roads"` rather than `"no man-made structures"`).
- **Advanced workflows:**
  1. *First & last frame:* generate start/end keyframes in Nano Banana, then let Veo animate the transition.
  2. *Ingredients to video:* pass character/setting reference images for multi-shot consistency with dialogue.
  3. *Timestamp prompting:* assign distinct shots/actions to timed segments inside a single generation.

## 10. Google's AI-Era Visual Identity

Source: `https://design.google/library/google-ai-era-visual-identity`

- **Hue-shifted gradients:** instead of mixing white (which looks dull) or muddy blends, shift core hues into neighboring spectrums; overlapping layers spark an unexpected third hue (`1 + 1 = 3`) to signal activation/energy.
- **Single-hue recognition:** dominant single hues replace multi-color clutter so users scan tools faster, while keeping recognizable silhouettes when color is removed.
- **Unified contours:** echo physical hardware curves (Pixel, Search bar) across software surfaces.
- **Bioluminescent motion:** shapes collide/intersect and iconic details emerge from the interaction rather than decorative bounce.

## 11. Learn Responsive Design (`web.dev/learn/design`)

Source: `https://web.dev/learn/design`

Core modules to apply on every web layout:
- **Media & container queries:** adapt components to their container width (`@container`), not just viewport breakpoints.
- **Macro & micro layouts:** CSS Grid for page-level structure, Flexbox for component alignment and wrapping.
- **Fluid typography & spacing:** `clamp()`, relative units (`rem`, `ch`, `dvh`), readable line lengths (`45–75ch`).
- **Responsive media & icons:** `srcset`/`sizes`, `<picture>`, aspect-ratio preservation, crisp SVG/vector scaling.
- **Internationalization & themes:** logical properties (`margin-inline`, `padding-block`), RTL support, light/dark `prefers-color-scheme`, and `prefers-reduced-motion`.
