from app.schemas import LLMQuestion


class EchoRouter:
    """Offline stand-in for the LLM router. Builds one valid question per context,
    quoting the context itself, so the quality gate passes without any API call."""

    last_provider = "echo"

    def __init__(self):
        self.calls = 0

    def generate_questions(self, contexts, avoid=None):
        self.calls += 1
        out = []
        for c in contexts:
            snippet = " ".join(c.split()[:12])
            out.append(
                LLMQuestion(
                    question=f"According to the text, what is stated about: {snippet}?",
                    options=[
                        "correct answer",
                        "wrong answer one",
                        "wrong answer two",
                        "wrong answer three",
                    ],
                    correct_index=0,
                    explanation=f"The text says: {snippet}",
                    evidence_quote=snippet,
                )
            )
        return out
