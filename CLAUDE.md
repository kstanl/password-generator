# CLAUDE.md

This file provides guidance for AI assistants working with this repository.

## Project Overview

A minimal Python CLI tool that generates secure, random passwords using Python's standard library. Single-file project with no external dependencies.

## Repository Structure

```
password-generator/
├── multiple_password.py   # Main script (entire application)
├── README.md              # Project documentation
└── CLAUDE.md              # This file
```

## Running the Application

```bash
python multiple_password.py
```

The script is interactive — it prompts for:
1. Password length (integer, 8–20)
2. Whether to include uppercase letters (y/n)
3. Whether to include lowercase letters (y/n)
4. Whether to include digits (y/n)
5. Whether to include symbols (y/n)
6. Number of passwords to generate (positive integer)

## Code Structure

All logic lives in `multiple_password.py`:

- **Constants** (`min_length = 8`, `max_length = 20`): Enforce password length bounds.
- **`generate_password(length, character_sets)`**: Core function. Guarantees at least one character from each selected set, fills the rest randomly, then shuffles.
- **Top-level script**: Collects user input with validation loops, then calls `generate_password` for each requested password.

### Key Design Decisions

- Uses `secrets.choice()` for cryptographic-grade randomness (not `random.choice()`).
- Uses `random.shuffle()` to randomize position of the guaranteed characters — this is intentional and acceptable since position randomization doesn't need to be cryptographically secure.
- Raises `ValueError` if no character sets are selected (validated both in the function and at the script level).

## Development Conventions

- **Language**: Python 3 (uses f-strings, `secrets` module).
- **Style**: Simple, procedural — no classes, no external libraries.
- **No formatter/linter configured** — follow PEP 8 when making changes.
- **No test suite** — manual testing via CLI interaction.

## Dependencies

None. Only Python standard library modules:
- `secrets` — secure random selection
- `string` — character set constants (`ascii_uppercase`, `ascii_lowercase`, `digits`, `punctuation`)
- `random` — shuffle only

## Making Changes

- Keep everything in `multiple_password.py` unless scope significantly expands.
- Do not add external dependencies without strong justification.
- Do not replace `secrets.choice()` with `random.choice()` — the `secrets` module is required for security.
- Input validation should handle both invalid types (non-integer) and out-of-range values.

## Git Workflow

- Main branch: `main`
- Feature branches follow the pattern: `claude/<description>-<id>`
- Commit messages use imperative style (e.g., "Add README", "Add files via upload").
