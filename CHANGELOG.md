# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.2] - 2026-11-30

### Fixed
- Remove pre-release status note from README and PyPI description
- Fix gallery image URLs to use correct branch

## [0.1.0] - 2026-11-29

### Added
- Initial implementation with eight block types: heading, text, bullet list, KPI row, table, chart, image, break
- Four output formats: Word (.docx), PDF, PowerPoint (.pptx), Excel (.xlsx)
- Bar, line, and pie charts
- Three built-in themes: classic, modern, minimal
- Custom theme files (YAML)
- Font choice per role (heading, body, table, code)
- JSON input with JSON Schema validation
- Command-line interface: render, validate, schema, fonts, examples
- Five runnable examples with synthetic data
- Security: path validation, formula injection protection, size limits
- Plugin extension points for Pro features
