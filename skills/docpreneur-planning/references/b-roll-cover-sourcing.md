# B-roll Cover Photography — Source Evaluation (Docpreneur campaign covers)

Researched 2026-08-26 by BIMOS Creative Director. Drives the "Indonesian doctor in premium clinic" hero imagery that goes behind/around the **Docpreneur Tips** badge on IG carousels (1080×1350) and LinkedIn cards (1200×628).

> Full session deliverable: `/home/bimomos/docpreneur-biz/campaign/60day-plan/assets/research/b-roll-research.md` (102 lines).

## Why this matters
Current covers (LM 01, 06 spot-checked) are pure flat-vector — pale-blue + cream decorative circles only, NO doctor imagery yet. The handover explicitly noted pollinations.ai free at 6/10 fidelity, "cover layer with navy #082849 overlay masks quality". Real B-roll removes the overlay trick and ships a premium look that survives LinkedIn B2B scrutiny.

## Locked brand constraints (carry into every sourcing decision)
- Colors: #0e8de9 (blue), #f59e0b (gold), #082849 (navy)
- Badge text: **Docpreneur Tips** only — NO "Lead Magnet" / LM number / "Lead Magnet" string anywhere on the cover
- Subject: Indonesian medical professional, premium-clinic aesthetic, warm natural light
- CTA funnel integrity: link di bio → landing page → WA group (`https://chat.whatsapp.com/BVuT9M5rB5sKTSiG2ro6Fr`). LM 18 / LM 20 may add direct WA (`https://wa.me/6285190605900`)
- Footer on every slide: "Docpreneur.biz.id • Powered by Nakes.Online"

## Three options compared (cost / quality 1-10 / licensing / turnaround / ID-context / consistency / risk)

| Source | Cost/img | Quality | License | Turnaround | ID-context fidelity | Consistency x20 | Risk |
|---|---|---|---|---|---|---|---|
| Comfy Cloud Flux SDXL | $0.05–0.15 (Hobby $10/mo) | 9 | Generated = full commercial | 30–90s, batch minutes | 9 (prompt-tunable) | 9 (single prompt template) | Paid key needed (user approval); uptime |
| Pexels/Unsplash paid stock | $0–$15; Pexels Pro $10/mo unlimited | 8–9 (premium-clinic picks) | Royalty-free (Pro); check per-image model release for premium clinic | Instant dl; 10–30 min/img curation | 4–7 (most premium stock = Western) | 5–7 (sets drift) | License rules; not all = ID-context |
| pollinations.ai free | $0 | 6 (already failed QA) | Commercial OK per T&C; some platforms flag AI | 30–60s/img | 5 (Asian feature drift) | 6 (seed helps) | 6/10 quality → heavy navy overlay required |

## Winning Flux SDXL prompt template (Comfy Cloud)
```
Indonesian male/female doctor, age 35-45, wearing crisp white coat
over navy scrubs, stethoscope, warm confident smile, standing in
modern premium dental/aesthetic clinic in Jakarta. Soft natural
light from floor-to-ceiling window. Marble floor, gold-leaf accents,
blue brand tones. Shot on Sony A7IV, 85mm f/1.8, shallow DOF.
Editorial quality. No text.
```
Three angle variants for cover flexibility:
1. **Hero** — stethoscope close-up mid-shot, subject right, negative space left for headline
2. **Portrait** — head-and-shoulders, arms crossed, warm smile, clinic reception blurred behind
3. **Context** — consultation scene, doctor + patient across modern desk, golden-hour window light

## Pexels/Unsplash search terms (curated, premium tier)
- "indonesian doctor clinic" / "asian doctor premium clinic"
- "medical professional white coat modern" / "doctor consultation modern clinic"
- Filter: premium / editorial / shallow DOF
- Expect 5–8 usable premium-clinic matches per 100 results for Indonesian-specific context

## Decision matrix offered to dr. Bimo (2026-08-26)
- **A.** Pexels Pro ($10/mo) — ship 24 h, real photos, license-safe
- **B.** Comfy Cloud Hobby ($10/mo) — ship 48 h, needs paid key, AI-generated
- **C.** pollinations.ai free — ship 24 h, $0, 6/10 quality with navy overlay
- **D.** Hybrid A+B — most robust, ~$20/mo cap (Pexels Pro primary + Comfy Cloud top-up for ID-context gaps)

**Recommendation:** A for v1 (fastest ship, premium authenticity, license-safe for Meta/TikTok ad rollout). Add B as $10/mo fallback only if Indonesian-context premium-clinic stock gap appears. Avoid C alone.

## Per-cover cost math (20 covers, hybrid)
- A only: $10/mo total = **$0.50/cover**
- D (A+B): $20/mo total = **$1.00/cover**
- C: $0/cover (quality penalty)

## Pitfalls for future cover B-roll work
- **AI uncanny valley on B2B trust surfaces** — LinkedIn readers spot AI doctor faces. Real stock wins on premium-clinic authenticity even at same nominal quality score.
- **License vs ad platform** — Pexels/Unsplash Pro accepted by Meta/TikTok without flag; some AI art services trigger platform review. Confirm license per channel before rollout.
- **Indonesian-context gap** — global stock skews Western. Plan Comfy Cloud fallback for any LM whose subject needs culturally-specific backdrop (e.g. Indonesian-language signage, local clinic architecture).
- **Overlay-only is not a fix** — 60–70% navy overlay to mask 6/10 fidelity crushes the premium feel. Use real photos OR high-fidelity AI; don't ship overlay-masked AI on LinkedIn.
- **Footer + badge must survive the photo** — when adding real photo under decorative circles, keep the **Docpreneur Tips** badge and bottom footer above the photo with their own solid backgrounds. Photo goes in the center band only, or as a full-bleed subject with overlay panel for headline.
- **Badge leak check** — every sample render: `vision_analyze` the cover and confirm badge text reads "Docpreneur Tips" verbatim, no "LM XX" / "Lead Magnet" string anywhere.