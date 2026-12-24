# Security Policy

## Supported release

The current main branch is the supported development line.

## Reporting a vulnerability

Do not publish credentials, personal data, or exploit details in a public issue. Use GitHub's private vulnerability reporting feature for this repository when available. If private reporting is unavailable, contact the repository maintainer through a private channel and provide a concise reproduction and impact description.

## Deployment security

- RIPE binds to 127.0.0.1 by default and does not implement user authentication, authorization, or tenant isolation.
- Do not expose the application directly to the public internet or an untrusted network. Remote binding requires RIPE_ALLOW_REMOTE=1; use it only behind an authenticated gateway and a TLS-terminating reverse proxy.
- Project data is stored as plaintext JSON. Protect the host volume with operating-system permissions and encrypted backups appropriate to the data classification.
- Do not enter personal, beneficiary-identifying, confidential, or sensitive household data into the initial release.
- Keep .env files and the local data/*.json store out of version control.
- Review and validate proposals independently. RIPE scores do not authorize expenditure or replace statutory, engineering, financial, environmental, or community safeguards.
