"""Console setup shared by the Python command-line entry points."""

import sys


def configure_console() -> None:
    """Emit UTF-8 when a legacy Windows code page would lose Vietnamese text."""
    for stream in (sys.stdout, sys.stderr):
        if stream is not None and stream.encoding not in (None, "utf-8"):
            stream.reconfigure(encoding="utf-8", errors="backslashreplace")
