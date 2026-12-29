class BicingError(Exception):
    """Base class for every error this package raises about Bicing's or SMOU's answers."""


class BicingUnavailableError(BicingError):
    """The service could not be reached, or answered with an HTTP error status.

    ``status_code`` is that status, or None if there was no answer. After a timeout, an action
    such as a reservation may still have been carried out.
    """

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class BicingAuthError(BicingError):
    """The email and password, the session or the API key is missing or was refused."""


class BicingDataError(BicingError):
    """The service returned data that does not have the expected shape."""
