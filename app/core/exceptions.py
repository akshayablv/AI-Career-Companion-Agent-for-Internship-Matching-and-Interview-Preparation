"""Custom domain exceptions for the application."""

from __future__ import annotations


class AppException(Exception):
    """Base exception for the application."""

    def __init__(self, message: str = "An application error occurred"):
        self.message = message
        super().__init__(self.message)


class AuthenticationError(AppException):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Authentication failed"):
        super().__init__(message)


class NotFoundError(AppException):
    """Raised when a requested resource does not exist."""

    def __init__(self, resource: str = "Resource"):
        super().__init__(f"{resource} not found")


class DuplicateError(AppException):
    """Raised when a unique constraint is violated."""

    def __init__(self, field: str = "Record"):
        super().__init__(f"{field} already exists")


class ResumeParsingError(AppException):
    """Raised when resume parsing fails."""

    def __init__(self, message: str = "Failed to parse resume"):
        super().__init__(message)


class RAGError(AppException):
    """Raised when RAG pipeline operations fail."""

    def __init__(self, message: str = "RAG pipeline error"):
        super().__init__(message)


class LLMError(AppException):
    """Raised when the LLM provider is unavailable or returns an error."""

    def __init__(self, message: str = "LLM service unavailable"):
        super().__init__(message)
