# Third-party notices

patrakit uses the following third-party libraries at runtime. Each is compatible
with the Apache License 2.0 under which patrakit is distributed.

| Library | Licence | Use |
|---|---|---|
| pydantic | MIT | Report model validation |
| python-docx | MIT | Word (.docx) rendering |
| python-pptx | MIT | PowerPoint (.pptx) rendering |
| openpyxl | MIT | Excel (.xlsx) rendering |
| typst | Apache-2.0 | PDF rendering |
| matplotlib | PSF-based (BSD-compatible) | Chart image generation |
| PyYAML | MIT | Theme file loading |
| fonttools | MIT | Font discovery and inspection |

## Optional dependencies

| Library | Licence | Use |
|---|---|---|
| pandas | BSD-3-Clause | DataFrame input support |

## Development dependencies

| Library | Licence | Use |
|---|---|---|
| pytest | MIT | Test runner |
| ruff | MIT | Linter and formatter |
| mypy | MIT | Type checker |
| pypdf | BSD-3-Clause | PDF test verification |
| build | MIT | Package building |
| twine | Apache-2.0 | Package upload verification |

## Bundled fonts

No fonts are currently bundled. When fonts are added, their licences will be
listed here and included in the `src/patrakit/fonts/bundled/` directory.
