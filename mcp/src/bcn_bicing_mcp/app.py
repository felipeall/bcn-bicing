"""Where the host starts the server. Everything it needs is in the environment."""

from .config import HostedSettings
from .hosted import create_app

app = create_app(HostedSettings())
