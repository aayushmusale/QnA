---
name: Recap
description: A calm study desk for turning a PDF into a quiz, with one highlighter.
colors:
  ground: "oklch(96.5% 0.012 165)"
  shell: "oklch(93.5% 0.018 165)"
  surface: "oklch(99% 0.005 165)"
  line: "oklch(87% 0.016 170)"
  line-strong: "oklch(74% 0.025 175)"
  ink: "oklch(24% 0.025 200)"
  ink-soft: "oklch(40% 0.025 200)"
  ink-faint: "oklch(50% 0.022 200)"
  accent: "oklch(44% 0.09 185)"
  accent-strong: "oklch(37% 0.085 185)"
  marker: "oklch(91% 0.16 100)"
  marker-correct: "oklch(87% 0.14 155)"
  marker-wrong: "oklch(85% 0.1 22)"
  danger-ink: "oklch(40% 0.14 25)"
  danger-surface: "oklch(96.5% 0.022 25)"
  danger-line: "oklch(82% 0.07 25)"
typography:
  body:
    fontFamily: "Atkinson Hyperlegible Next Variable, ui-sans-serif, system-ui, sans-serif"
    fontSize: "1rem"
    fontWeight: 400
    lineHeight: 1.6
---

## Overview

A study desk with one highlighter. Paper-like sage surfaces, deep-teal actions, and a
single signature gesture: a highlighter stroke drawn behind text. Operate mode: the task
(upload, answer, review) always outranks decoration.

## Colors

One cool sage hue at several lightness steps carries every neutral. Deep teal (`accent`)
is reserved for actions and focus. The three marker colors carry meaning and nothing else:
yellow = current or selected, green = correct, coral = incorrect. Color is never the only
cue; pair markers with an icon or label.

## Typography

Atkinson Hyperlegible Next, self-hosted, one family. Hierarchy comes from size and weight
on a fixed rem scale, not from extra typefaces. No gradient text.

## Layout

Single centered column inside `AppShell`, with a step indicator (Upload, Quiz, Results)
above the content. Mobile first; the step connector hides below the `sm` breakpoint.

## Elevation & Depth

Flat paper. A single soft `shadow-panel` lifts the main panel; borders use `line`.

## Shapes

Gently rounded panels and buttons. Focus rings are 2px `accent` with a 3px offset.

## Components

- **Button**: `primary` (accent fill) and `quiet` (outlined). Disabled state stays legible.
- **Alert**: danger tokens, icon plus message, with an optional retry action.
- **Marker** (`.marker`): highlighter stroke behind inline text; swipe-in animation
  (`.marker-swipe`) honors reduced motion.
- **DropZone**: dashed `line-strong` border; accent border and marker tint on drag-over.
- **GeneratingPanel**: staged status labels with an indeterminate progress bar and cancel.

## Do's and Don'ts

- Do keep motion between 150 and 250 ms and respect `prefers-reduced-motion`.
- Do use lucide icons for status; do not use emoji as icons.
- Don't add eyebrow labels, side-stripe borders, or gradient text.
- Don't use marker colors decoratively; they always mean current, correct, or incorrect.
