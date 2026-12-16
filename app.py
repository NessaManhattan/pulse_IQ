"""Canonical entry point for the integrated PulseIQ + Clarity application."""

import os
from pathlib import Path
from app2 import app

if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent
    os.chdir(BASE_DIR)

    cert_file = BASE_DIR / "certs" / "localhost.pem"
    key_file = BASE_DIR / "certs" / "localhost-key.pem"

    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        ssl_context=(str(cert_file), str(key_file))
    )