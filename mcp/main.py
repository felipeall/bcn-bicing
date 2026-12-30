"""Where Vercel starts the hosted server. Everything it needs is in the environment."""

from bcn_bicing_mcp.config import HostedSettings
from bcn_bicing_mcp.hosted import create_app

app = create_app(HostedSettings())
