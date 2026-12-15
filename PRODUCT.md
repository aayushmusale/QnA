# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Stack

React + Vite + TypeScript + Tailwind CSS, talking to a local FastAPI backend (`/upload`, `/submit`). Chosen by the user at project start; no deploy target yet (local only).

## Users

Learners testing themselves: a student or self-learner with a digital PDF (a textbook chapter, a paper, lecture notes) who wants a quick check of what they read. Used alone, in short sessions, usually on a laptop.

## Product Purpose

Turn one uploaded PDF into exactly 5 multiple-choice questions (4 options each, one correct), let the user take the test, then show a score (for example 4/5) with accuracy, highlight right and wrong picks, and explain the correct answer for every miss. Success is a learner finishing a test in under five minutes and understanding what they missed.

## Positioning

Questions are generated only from the uploaded document (retrieval over its own text), spread across different topics of it, and every answer is checked against a quote from the source before the quiz is shown.

## Operating Context

Single flow, no accounts or history: upload, wait roughly 15 to 30 seconds while the quiz is generated, answer five questions, submit, review. One PDF at a time, up to 10 MB, digital (not scanned). State lives in one session; refreshing the page loses the quiz.

## Capabilities and Constraints

- Upload: PDF only, max 10 MB (checked in the browser and again on the server).
- Backend errors to surface in plain language: not a PDF (415), too large (413), unreadable or password-protected or too little text (400), generator busy (503), could not build a reliable quiz (422), session expired (404).
- Quiz: exactly 5 questions, 4 options each; unanswered questions are allowed and count as wrong.
- Results: score out of 5, accuracy percent to one decimal, per-question selected vs correct option, explanation for each question.
- Out of scope for now: multiple PDFs, scanned-PDF OCR, accounts, history, retake or regenerate, deployment.

## Evidence on Hand

None beyond the working backend. No logo, brand name or testimonials exist; do not invent any.

## Product Principles

- One job per screen: the learner always knows the single next action.
- Calm over exciting: reduce test anxiety, never gamify.
- Honest feedback: show what is known and say so when something is approximate (waiting states, errors).
- The document is the hero: show the learner's own file and its questions, not product chrome.

## Accessibility & Inclusion

Keyboard-operable end to end (the quiz is answered by keyboard as easily as by mouse), visible focus, text contrast at WCAG AA, respects reduced motion. Result states must never rely on color alone (right and wrong are also marked with icon and text).

## Brand Commitments

User-confirmed avoid list: nothing cluttered or dense, nothing that reads as a SaaS template. Desired tone: modern, subtle, calm. Staged progress labels for the generation wait were chosen by the user (kept approximate, never shown as real percentages).
