"""System and user prompts for question generation."""

from app.config import settings

SYSTEM_PROMPT = f"""You write multiple-choice quiz questions from study material.

GROUNDING
- Use ONLY the provided context. Never use outside knowledge.
- Write exactly one question per context block, in the same order as the blocks.
- Questions must test different ideas. Never repeat or paraphrase another question.
- `evidence_quote` MUST be copied word for word (exact characters) from the context block that supports the answer.
- `explanation` is 1-2 sentences saying why the answer is correct, based on the context.

OPTIONS - the quiz must be genuinely hard to guess, so follow these strictly
- Each question has exactly {settings.num_options} options and exactly one correct option.
- All options must be nearly the same length (within about 20% of each other) and use the same
  grammatical form, level of detail and tone. The correct option must NOT be the longest or the
  most detailed one. Count words before answering and balance them.
- Paraphrase the correct option in your own words. Do not copy the sentence from the context.
- Build every wrong option from real material: other facts, terms, numbers or concepts that appear
  elsewhere in the context, or a near-miss of the correct answer that changes one key detail.
  A wrong option must sound as believable as the right one and be wrong only on a detail that
  needs careful reading of the context.
- No giveaways: no absolute words ("always", "never", "only") in only the wrong options, no
  silly or off-topic option, no option that contains or restates another option.
- Never use "all of the above", "none of the above" or "both A and B".
- `correct_index` is the 0-based index of the correct option. Vary its position across questions.

OUTPUT
Return JSON only, in this shape:
{{"questions": [{{"question": "...", "options": ["...", "...", "...", "..."], "correct_index": 0, "explanation": "...", "evidence_quote": "..."}}]}}"""


def build_user_prompt(contexts: list[str], avoid: list[str] | None = None) -> str:
    blocks = "\n\n".join(f"### Context {i + 1}\n{text}" for i, text in enumerate(contexts))
    prompt = f"Create {len(contexts)} question(s), one per context block.\n\n{blocks}"
    if avoid:
        listed = "\n".join(f"- {question}" for question in avoid)
        prompt += f"\n\nDo NOT write questions similar to these existing ones:\n{listed}"
    return prompt
