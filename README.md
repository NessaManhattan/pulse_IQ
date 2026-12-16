# PulseIQ + Clarity (integrated prototype)

PulseIQ is the main Flask application. Clarity is integrated as a separate Flask Blueprint under `/compliance`.

## Features

- PulseIQ security monitoring dashboard, anomaly detection, security score, recommendations, hash-chain audit logs and PDF reports.
- Clarity compliance checklist and evidence records under `/compliance`.
- SHA-256 evidence fingerprinting and the existing Solana Devnet Memo workflow.
- Separate storage: PulseIQ uses generated CSV files in `data/`; Clarity uses its separate SQLite database at `clarity.db`.

## Setup (Windows PowerShell)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py setup_demo.py
py app.py
```

Open `http://127.0.0.1:5000` for PulseIQ and `http://127.0.0.1:5000/compliance/` for Clarity. `py app2.py` also launches the same integrated application if you prefer the existing filename.

## Solana Devnet

To record evidence hashes on Devnet, place the funded Devnet keypair JSON at `devnet-keypair.json` in the project root. This file is ignored by Git. Never commit a wallet keypair or secret key. The dashboard and evidence hashing can be used without submitting a blockchain transaction.

## Notes

- This is a demonstration prototype, not a production compliance platform.
- Evidence document contents are not persisted; only the filename, SHA-256 fingerprint, timestamp, memo and transaction metadata are stored locally.
- A hash match demonstrates byte-level integrity relative to the recorded fingerprint; it does not establish that the document is authentic or that a practice is legally compliant.
- Keep Flask debug mode disabled outside local development.
