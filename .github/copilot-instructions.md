# Copilot Instructions

This is an **educational course repository**, not a software project. Content teaches GitHub Copilot CLI to beginners.

## Architecture

- `00-07/` — Course chapters (analogy → concepts → hands-on → assignment)
- `samples/book-app-project/` — **Primary sample app** (Python CLI book collection). Use this path in all examples.
- `samples/book-app-buggy/` — **Intentional bugs** for debugging exercises. Do NOT fix these.
- `samples/buggy-code/` — **Intentional security bugs** for review exercises. Do NOT fix these.
- `samples/agents/`, `samples/skills/`, `samples/mcp-configs/` — Template examples for chapters 04–06.
- `appendices/` — Supplementary reference material.

## Build & Test

```bash
# Course build (generates demo GIFs)
npm install && npm run release

# Book app tests
cd samples/book-app-project
python3 -m pytest test_books.py -v          # full suite
python3 -m pytest test_books.py -k "mark"   # single test by keyword
```

## Book App Conventions

- Python ≥ 3.10 (`pyproject.toml`). Use built-in generics (`list[Book]`, `Book | None`), not `typing.List`/`Optional`.
- Data persisted to `data.json` via `BookCollection` in `books.py`.
- `book_app.py` — CLI entry point (command dispatch via dict).
- `utils.py` — Display and input helpers.
- `test_books.py` — pytest suite using `tmp_path` + `monkeypatch` for file isolation.

## Content Conventions

- Tone: friendly, encouraging, practical. Explain AI/ML jargon when used.
- Bash examples must be copy-paste ready.
- Use Python/pytest context for all code examples.
- Adding a chapter requires updating the course table in `README.md`.

## Commits

Conventional commits enforced via Commitizen. No dashes or underscores in scope (e.g., `feat(bookapp)` not `feat(book-app)`).

```bash
pre-commit install --hook-type commit-msg
```
