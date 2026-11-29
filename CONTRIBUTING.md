# Contributing to patrakit

Thank you for your interest in contributing to patrakit.

## Getting started

1. Fork the repository
2. Clone your fork
3. Create a virtual environment:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   ```
4. Install in development mode:
   ```bash
   pip install -e ".[dev]"
   ```

## Development workflow

1. Create a branch for your change
2. Write tests alongside your code
3. Run the test suite:
   ```bash
   pytest
   ```
4. Run the linter:
   ```bash
   ruff check src/ tests/
   ```
5. Run the type checker:
   ```bash
   mypy src/patrakit/
   ```

## Pull request guidelines

- Keep changes focused: one feature or fix per PR.
- Add or update tests for your changes.
- Update documentation if the user-facing API changes.
- Use synthetic data only. Do not include real company names, client data, or API keys.
- Do not add dependencies without checking their licence compatibility with Apache-2.0.

## Reporting security issues

Please follow the process in [SECURITY.md](SECURITY.md). Do not open a public issue
for security vulnerabilities.

## Code of conduct

Be respectful and constructive. We are all here to build good software.
