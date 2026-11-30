# Anti-slop checklist (edit or detect)

From `no-ai-slop` and `copywriting/ai-tells`. Run in stage 3 (self-check) and stage 5 (article QA). Never promise "undetectable by AI detectors"; detectors guess. Name patterns and quote lines instead.

Two modes:
- **Edit:** minimum effective changes. Preserve the author's real voice (vocabulary, cadence, bluntness, humor, digressions). Don't invent claims. Return the edit and a short "What changed".
- **Detect (QA):** quote each flagged line, name the pattern, give the fix in a few words. Don't rewrite or score.

## Words to cut

Banned: delve, foster, leverage, utilize, facilitate, empower, streamline, robust, cutting-edge, paradigm shift, game changer, tapestry, realm, beacon, multifaceted, meticulous, intricate, paramount, transformative, elevate, embark, supercharge, harness, ever-evolving, seamless, unlock the power of.

Often empty: just, literally, honestly, simply, actually, truly, fundamentally, importantly, crucially. Phrases: it's worth noting, it's important to note, at the end of the day, when it comes to, at its core, in today's world, in the age of, in terms of, in order to, going forward, in this article, let's dive in.

## Patterns to cut

- **Binary contrast:** "It's not X, it's Y." / "Not just X but Y." State Y.
- **Throat-clearing:** "Here's the thing," "Let me be clear," "The uncomfortable truth is."
- **Faux-insight setups:** "What most people get wrong," "The part everyone misses."
- **Colon reveals:** "The best part: it learns." Write a plain sentence.
- **Superficial -ing clauses:** "highlighting," "underscoring," "showcasing." Replace with the actual consequence.
- **Importance puffery:** "stands as a testament," "marks a pivotal moment," "plays a vital role."
- **Interpretive metadiscourse:** "That last part matters more than it sounds," "The key point is."
- **Weasel attribution:** "experts agree," "studies show." Name the source or cut it. Never invent one.
- **Fake-strong verbs:** "serves as a hub." Use "is" and "has" when clearer.
- **Synonym cycling:** repeat the clear word.
- **Negative listing:** "No setup. No templates. No waiting." Say what does happen.
- **Dramatic fragmentation, rhetorical setups** ("What if I told you...").
- **Fake-profound kickers and summary-recap endings** ("In conclusion", "Ultimately"). End on the last concrete point or next action.
- **Formatting slop:** emoji in headings, bold sprinkled mid-sentence, bullets where two sentences read better, headings over two-sentence sections.
- **Em dashes** as a rhythm crutch: none in short copy, 1–2 at most in long articles.
- **Robotic rhythm:** same sentence shape repeated; stacked punchy fragments.

## Rules of thumb

- **Portability test:** if a sentence works unchanged for another company or product, replace it with a fact, example, mechanism, or judgment.
- Show, don't label ("important", "surprising"). Let facts carry emphasis.
- Make verbs do the work ("decided", not "made a decision").
- Fix from the facts. Swapping synonyms creates new tells. Flag missing proof as `[NEED: ...]`.
- Keep strong opinions, blunt language, humor, and honest admissions if they belong to the author.

## Self-check before delivering

1. Search the draft for the banned words and patterns above.
2. Read every sentence over 20 words; split or cut.
3. Read the intro and the ending aloud; delete throat-clearing and recap.
4. Check each claim has a source or a `[NEED]` marker.
