---
version: 1
slug: "frontend-src-features-upload-uploadscreen-tsx"
primary_target: "frontend/src/features/upload/UploadScreen.tsx"
related_targets: []
---

# Upload screen

Mode: Operate. A learner uploads one PDF and waits for a five-question quiz.

## Task
Pick or drop a PDF, see it accepted or rejected in plain language, start generation, watch an honest waiting state for 15 to 30 seconds, then hand the quiz to the next screen.

## Direction contract

THESIS: A study desk with one highlighter. The interface stays quiet and the highlighter stroke is the only expressive move. Refuses the gradient-hero, glass-card, indigo SaaS template.

OWN-WORLD: Cool sage paper ground with a slightly deeper shell for the header, near-white panels, graphite-teal ink, deep teal for the single primary action. Three marker colours carry meaning: yellow marks the current thing, green marks correct, coral marks wrong. One workhorse face, Atkinson Hyperlegible Next, chosen for legibility. Hairline borders, one soft shadow, 12 to 16px radii.

STORY: The learner understands in one glance that a PDF becomes a five-question quiz, trusts that questions come only from their document, and knows the single next action at every moment.

FIRST VIEWPORT: Slim shell with wordmark left and a Upload / Quiz / Results step indicator right. Below, a left-aligned 720px column: a two-line headline with "five-question quiz" highlighted, one supporting sentence, then a dashed drop zone as the dominant element. No imagery.

FORM: Operate shell with standard controls (native file input, buttons, ordered list for stages). Signature move: the highlighter stroke that sweeps across the current stage label while generating, and later across the chosen option and the review marks. Seed: none (brief-pinned direction, roll not used).

FINISH: unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance
