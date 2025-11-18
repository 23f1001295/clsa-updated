# Contribution Guide

## How to Contribute

1. Fork and clone repo.
2. Copy `.env.example` → `.env` and set up Docker Compose.
3. Follow local dev setup (`README.md`).
4. Write or update code/module.
5. Add/modify tests as needed (unit, integration, e2e).
6. Lint and typecheck (`make lint` or via CI).
7. Open PR; reference relevant acceptance criteria or feature in `CHECKLIST.md`.

---

### Coding Conventions

- Prefer typed code (TypeScript, Python type hints)
- Explicit, readable, modular code; add docstrings/comments
- Write Storybook stories for new frontend components
- Include test coverage for new features

---

### Reviewing & Acceptance

- CI must pass (lint/build/test)
- Features need to be accepted per `CHECKLIST.md`
- Keep architecture/docs up-to-date as you add features

---

MIT Licensed — see [`LICENSE`](../LICENSE)