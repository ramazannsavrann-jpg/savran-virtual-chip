---
name: hardware-security-audit
description: Security for SAVRAN: secrets, access per agent, cloud compute policy, supply chain of tools, IP records. Use when touching credentials, servers, CI or publishing.
---

# Security

- No secrets in the repo; use GitHub Actions secrets. Agents never read `security/` or secret files.
- Pin tool versions; install from official repositories.
- Cloud: check provider terms before any mining (many forbid it or require written approval).
- IP: dated commits; record novel ideas in `docs/ip-log.md`.
