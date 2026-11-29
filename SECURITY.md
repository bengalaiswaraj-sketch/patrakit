# Security Policy

## Reporting a vulnerability

If you discover a security vulnerability in patrakit, please report it privately.

**Do not open a public GitHub issue for security vulnerabilities.**

Send your report to the repository maintainer via GitHub's private vulnerability reporting
feature, or contact the maintainer directly.

Include:
- A description of the vulnerability
- Steps to reproduce it
- The potential impact
- A suggested fix, if you have one

We will acknowledge your report within 72 hours and work with you to understand and
address the issue.

## Scope

This policy covers the patrakit Python package and its CLI. It does not cover:
- The PyPI infrastructure
- Third-party dependencies (report those to their maintainers)
- The user's own report content or templates

## Security design

patrakit treats report content and JSON input as untrusted:
- Image paths are resolved and confined to the asset root
- Typst templates receive data only through JSON, never string interpolation
- Spreadsheet cells that start with formula characters are prefixed to prevent injection
- YAML is loaded with `safe_load`
- File size and content limits are enforced
- Macro-enabled file formats are rejected
