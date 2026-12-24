# Changelog

All notable changes to this repository are documented in this file.

## [1.1.0] - 2026-12-24

### Fixed
- Prevented debt double-counting in `berkshire_calc.py` `intrinsic-value-range` by adding `--cashflow-basis {equity,enterprise}` (default `equity`): equity-basis owner earnings reject non-zero `--total-debt` with a clear `ValueError`, while `enterprise` basis subtracts debt from `enterprise_intrinsic_value`. Added a warning and `margin_of_safety_pct: null` when equity intrinsic value is negative.
- Enforced strict finite (`math.isfinite`) and domain validation across all calculator functions (`allow_nan=False` JSON output, `intrinsic_value_per_share > 0` in `buyback-hurdle`, `discount_rate > 0` and `> terminal_growth`, positive share/float counts, `buyback_spend < shares_before * buyback_price`).
- Caught `(ValueError, ZeroDivisionError)` in CLI `main()` to emit structured JSON `{"error": "..."}` to stderr with exit code `2`.
- Fixed `"across four competing uses"` -> `"across five competing uses"` in `references/02-capital-allocation-and-buybacks.md` to match the 5-item list.
- Updated `adapters/cursor-rules.mdc` `globs` to `["**/*.md", "**/*.py", "**/*.ipynb"]`.

### Added
- Expanded `berkshire_calc.py` unit tests from 6 to 14 covering happy paths, equity/enterprise basis checks, negative equity warnings, domain/NaN rejections, and CLI JSON error exit code 2.
- Added rolling 5-year `$1 Retained Earnings Test` adjustment guidance (dividends, net equity issuance/buybacks, and inflation context) in `references/02-capital-allocation-and-buybacks.md` and `SKILL.md`, plus matching `--cashflow-basis` documentation in `references/01-owner-earnings-and-intrinsic-value.md` and `SKILL.md`.
- Added `.github/workflows/ci.yml` verifying unit tests, strict `catalog.json` parsing, unique URLs, README count match (50 documents), zero broken relative Markdown links, and zero PDF files.
- Added `CONTRIBUTING.md` and a fictional worked example at `examples/acme-widget-co/README.md` with real calculator JSON outputs.
- Added CI status badge and updated repository map in `README.md`.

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
