"""Domain-level exceptions, mapped to HTTP responses in main.py."""


class AppError(Exception):
    """Base class for domain errors."""

    status_code = 400

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404


class ValidationError(AppError):
    status_code = 400
