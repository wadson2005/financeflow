class DomainError(Exception):
    """Base class for domain-level errors raised by services."""


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class ForbiddenError(DomainError):
    pass


class UnauthorizedError(DomainError):
    pass


class BadRequestError(DomainError):
    """A request that is well-formed but rejected by a business rule (400).
    Distinct from UnauthorizedError so the client doesn't mistake it for an
    expired session."""
