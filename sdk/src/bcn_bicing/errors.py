class BicingError(Exception):
    """Base class for every error this package raises about Bicing's or SMOU's answers.

    After ``reserve`` or ``unlock``, any of these except an unsent BicingAuthError can mean that
    the action was carried out all the same. Check before trying again.
    """


class BicingUnavailableError(BicingError):
    """The service could not be reached, or answered with an HTTP error status.

    ``status_code`` is that status, or None if there was no answer.
    """

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class BicingAuthError(BicingError):
    """The email and password, the session or the API key is missing or was refused.

    ``status_code`` is the HTTP status, or None if nothing was sent. From Bicing, 401
    usually means a refused session, and 403 a refused API key.
    """

    def __init__(self, message: str, *, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class BicingDataError(BicingError):
    """The service returned data that does not have the expected shape."""
