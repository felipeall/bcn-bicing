class BicingError(Exception):
    """Base class for every error this package raises."""


class BicingUnavailableError(BicingError):
    """Bicing could not be reached, or answered with an HTTP error status."""


class BicingDataError(BicingError):
    """Bicing returned data that does not have the expected shape."""
