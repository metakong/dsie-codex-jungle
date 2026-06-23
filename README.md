> **Transparency Notice:** This documentation was authored by Claude Sonnet 4.6 (Anthropic) under direct human oversight — the same iterative, human-in-the-loop AI partnership methodology used to architect and build every system in this portfolio.

> **Portfolio Context** | **Sean Deardorff** — Strategic Operations & Business Development
>
> This repository is an artifact of high-velocity, AI-partnered process engineering. It demonstrates how the author builds resilient, automated business machinery — translating the same decoupled logic, governance, and defensive optimization used to manage open sales territories and corporate operations into working code.
>
> **Career Connection:** This centralized API gateway and authentication layer reflects the same governance-first instinct Sean applied at AP Wireless, where SOP-driven controls at the entry point of a 13-market research operation reduced database error rates from 68% to 7%. Centralized validation and routing — whether applied to a human research team or an API service mesh — prevents data decay and protects downstream system integrity.
>
> [View Full Portfolio →](https://github.com/metakong/sean-deardorff)

---

# DSIE Codex Jungle — API Gateway & Service Router

Centralized API routing, authentication, and rate-limiting layer for The DSIE Codex LLC consultancy services. Built with FastAPI and PocketBase.

## Stack

- FastAPI (Python)
- PocketBase (Auth & Data)
- Rate Limiting & Auth Middleware
- Environment-based Configuration

## Local Development

```bash
pip install -r requirements.txt
python main.py
```

## Architecture

- `routers/` — API route handlers (health, intake, demo)
- `core/` — Auth, config, rate limiting, PocketBase client
- `agents/` — Agent prompt configurations

This project is in active development.
