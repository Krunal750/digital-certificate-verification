# CertiCheck — Digital Certificate Verification System

BCA mini-project prototype using Python, Flask, SQLite, HTML/CSS, and QR codes.

## Features
- Verify certificates by unique ID
- Valid, Revoked, and Not Found results
- Admin demo to add/revoke certificates
- QR code generation and QR PNG download
- Sample data automatically inserted on first run

## Run on Windows
1. Extract this ZIP.
2. Open the extracted folder in VS Code.
3. Open a terminal in the project folder.
4. Run:
   `py -m venv venv`
5. Activate:
   `.\venv\Scripts\Activate.ps1`
6. Install dependencies:
   `py -m pip install -r requirements.txt`
7. Start:
   `py app.py`
8. Open `http://127.0.0.1:5000`.

## Demo IDs
- `BCA2026-0001` — Valid
- `BCA2026-0002` — Valid
- `BCA2026-0003` — Revoked
- `BCA2026-9999` — Not Found

## QR code note
The QR code contains a verification URL. For phone scanning, the phone must be able to reach the computer/server. A URL using 127.0.0.1 only works on the computer running the app.

## Security note
This is a classroom prototype. Admin authentication is not implemented, and the secret key is a placeholder. Do not use it for real certificates without authentication, authorization, HTTPS, backups, and audit logging.
