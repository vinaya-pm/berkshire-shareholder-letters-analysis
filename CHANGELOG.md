# Changelog

All notable changes to this repository are documented in this file.

## [1.0.1] - 2026-12-24

### Fixed
- Corrected the 1989 quote wording in `letters-index/evolution-log.md` to `"It's far better to buy a wonderful company at a fair price"`.
- Fixed the broken 2023 letter link in `letters-index/evolution-log.md` (`2023.html` -> `2023ltr.pdf`); verified all 60 unique Berkshire Hathaway URLs return HTTP 200.
- Attributed `"turnarounds" seldom turn` accurately to Buffett's 1979 letter in `letters-index/notes/1977-1985-early-compounding.md`.

## [1.0.0] - 2026-12-24

### Added
- Full 50-document index (`letters-index/catalog.json` schema v1.0.0 and `letters-index/catalog.md`) covering:
  - 48 annual shareholder letters by Warren E. Buffett (1977–2024), including 6 HTML wrapper pages (1998–2003) resolved to their underlying Berkshire Hathaway PDFs.
  - Warren E. Buffett's shareholder message dated November 10, 2025 (`news/nov1025.pdf`, categorized as `news_release`).
  - Gregory E. Abel's inaugural annual shareholder letter for 2025 (`letters/2025ltr.pdf`, dated February 28, 2026).
- `letters-index/evolution-log.md` tracking major shifts in Berkshire Hathaway's analytical and capital-allocation stances from 1977 to 2025.
- Five era-grouped original synthesized briefs in `letters-index/notes/`.
- Open agent-skill package `skills/berkshire-letters-analysis/` containing `SKILL.md`, 7 source-cited analytical reference modules, 2 analysis/checklist templates, and the stdlib-only calculator `scripts/berkshire_calc.py` with unit tests.
- Drop-in tool adapters in `adapters/` (`system-prompt.md`, `claude-project-instructions.md`, and `cursor-rules.mdc`).

### Notes
- No update automation is configured because Berkshire Hathaway publishes shareholder letters annually.
- No full-text letters or PDFs are stored or redistributed in this repository.
