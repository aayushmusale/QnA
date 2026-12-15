"""Exception types that carry an HTTP status and a user-safe message."""


class AppError(Exception):
    """Error with an HTTP status and a user-safe message."""

    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class QuizGenerationError(AppError):
    """The LLM answered, but its questions kept failing validation."""

    def __init__(
        self,
        message: str = "Could not generate a reliable quiz from this document. Please try again.",
    ):
        super().__init__(message, 422)


class LLMUnavailableError(AppError):
    """Every configured LLM provider failed."""

    def __init__(self, message: str = "Quiz generator is busy. Please retry in a minute."):
        super().__init__(message, 503)
