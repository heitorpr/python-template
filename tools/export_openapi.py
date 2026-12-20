"""Export the app's OpenAPI schema as a stable, diffable JSON document.

Usage: PYTHONPATH=. uv run python tools/export_openapi.py
"""

import json
import logging
import sys

# The app configures JSON logging on import; keep stdout reserved for the schema.
logging.disable(logging.INFO)

from src.core.main import app  # noqa: E402


def main() -> None:
    sys.stdout.write(json.dumps(app.openapi(), indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
