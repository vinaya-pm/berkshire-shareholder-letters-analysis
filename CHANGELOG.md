# Changelog

All notable changes to this repository are documented in this file.

## [1.2.1] - 2026-12-24

### Fixed
- **Float-drift guard (`intrinsic-value-range`):** Rounded `discount_rate ± 0.01` to 10 decimal places and required `(dr_low - terminal_growth) > 1e-9` before generating sensitivity `scenarios`, preventing IEEE 754 drift (e.g., `0.10 - 0.01 == 0.09000000000000001 > 0.09`) from dividing by `~1e-17` and emitting astronomical terminal values.
- **Negative cash-flow scenario labels (`intrinsic-value-range`):** When negative cash flows invert discount-rate sensitivity (`dr + 0.01` produces a higher/less-negative value than `dr - 0.01`), replaced `"conservative"` / `"optimistic"` with rate-based keys (`dr_plus_1pct`, `base`, `dr_minus_1pct`) and appended an explanatory warning.
- **Percentage-style `--incremental-roiic` warning (`intrinsic-value-range`):** Emitted a warning when `incremental_roiic > 1.0` reminding users to pass a decimal (e.g., `0.15` for 15%, not `15`) without blocking legitimate high-ROIIC asset-light businesses; clarified CLI `--help` text.
- **Zero-growth DCF warning suppression (`intrinsic-value-range`):** When neither `--incremental-roiic` nor `--reinvestment-rate` is supplied and both `growth_rate` and `terminal_growth` are `0`, emitted `growth_funding_mode: "zero_growth_no_reinvestment_required"` with no unfunded-growth warning.
- **Documentation sync:**
  - `letters-index/notes/1999-2009-bubble-gfc-and-capital-allocation.md`: synced Buffett (2001) three principles of underwriting discipline (including moral risk).
  - `skills/berkshire-letters-analysis/references/04-insurance-float-and-regulated-assets.md`: removed non-verbatim quotes around `blind`.
  - `skills/berkshire-letters-analysis/references/01-owner-earnings-and-intrinsic-value.md`: mirrored the stock-based compensation (SBC) exclusion note in owner earnings step (b).
  - `adapters/system-prompt.md`, `adapters/cursor-rules.mdc`, and `adapters/claude-project-instructions.md`: added the growth-funding rule (`--incremental-roiic` / `--reinvestment-rate`) so maintenance-only owner earnings are not grown for free.
  - `skills/berkshire-letters-analysis/references/07-india-and-global-adaptations.md`: updated Indian buyback rules with inline primary-source URLs (capital-gains taxation effective April 1, 2026 and additional promoter tax bringing effective rates to 22% domestic corporate / 30% non-corporate; SEBI open-market stock-exchange route discontinued April 1, 2025 – July 31, 2026 and reintroduced August 1, 2026 with a 66 working days window).

### Changed
- Expanded `berkshire_calc.py` unit tests from 15 to 19 covering all v1.2.1 edge cases.

## [1.2.0] - 2026-12-24

### Fixed
- **Owner Earnings DCF (`intrinsic-value-range`):** Eliminated the "free growth" flaw by adding `--incremental-roiic` (takes precedence, computing `explicit_reinvestment_rate = max(0, growth_rate / incremental_roiic)` and `terminal_reinvestment_rate = max(0, terminal_growth / incremental_roiic)`) and `--reinvestment-rate` (`[0, 1)`). When neither is supplied, emits `growth_funding_mode: "unfunded_assumption_check_owner_earnings"` with a warning reminding users that maintenance-only owner earnings require growth investment deducted unless growth is capital-free.
- **Intrinsic-Value Scenarios & Cash Note:** Added a `scenarios` sensitivity object (`conservative`, `base`, `optimistic` at `discount_rate + 0.01`, `discount_rate`, `discount_rate - 0.01` when bounds permit) and a double-counting reminder `note` when `excess_cash > 0` on `equity` basis.
- **`$1` Retained-Earnings Test (`retained-dollar-test`):** Fixed dividend double-counting in `SKILL.md`, `references/02-capital-allocation-and-buybacks.md`, and calculator docs—dividends are already net of retained earnings and must NOT be added back to the numerator over cumulative retained earnings. Added `--net-equity-issuance` (positive for dilution, negative for buybacks) and rejected `start_market_cap <= 0` / `end_market_cap < 0`.
- **Buyback Hurdle (`buyback-hurdle`):** Fixed float-rounding false positive at `price == intrinsic_value` by evaluating `is_value_accretive = (buyback_spend > 0) and (buyback_price < intrinsic_value_per_share)` directly. Added warnings for extreme share retirements (`>= 50%`) and zero/negative post-buyback intrinsic value.
- **Owner Earnings & Look-Through Earnings:** Returned `owner_earnings_to_reported: None` whenever `reported_earnings <= 0` and documented excluding stock-based compensation (SBC) from `other_non_cash` in `berkshire_calc.py`, `SKILL.md`, and `adapters/system-prompt.md`. Added a reminder `note` in `look_through_earnings` when `tax_rate == 0.0`.
- **Strict Decimal & Domain Validation:** Added bounds checks (`-1.0 <= treasury_yield <= 1.0`, `-1.0 < growth_rate <= 1.0`, `0 < discount_rate <= 1.0`, `-0.99 < terminal_growth < discount_rate`, `1 <= years <= 200`, `market_price > 0`, `excess_cash >= 0`, `total_debt >= 0`), wrapped `json.dumps` inside the `try` block, and caught `(ValueError, ZeroDivisionError, OverflowError)` in CLI `main()` to emit structured stderr JSON with exit code `2`.
- **Primary-Letter Historical Corrections:**
  - `references/04-insurance-float-and-regulated-assets.md`: corrected Buffett's 2001 underwriting discipline to the actual **three key principles** (avoid "blind" risks, cap solvency exposure, and avoid **moral risk**), moving pricing discipline and flexible overhead to Berkshire's broader culture / 2004 NICO discussion.
  - `references/05-accounting-hygiene-and-mistakes.md` and `letters-index/notes/2010-2020-industrial-base-and-buybacks.md`: corrected Energy Future Holdings (EFH) debt loss citation to the **2013 letter** (published February 2014).
  - `letters-index/evolution-log.md`: sharpened the 2012 buyback cap note (raised from 110% to 120% when a large block became available) and completed the airline arc (2016 re-entry into the four major U.S. airlines and 2020 exit).
- **CHANGELOG `[1.0.1]`:** Corrected stale URL count from `"60 unique Berkshire Hathaway URLs"` to `56 unique URLs in catalog.json (57 across the repository)`.

### Changed
- Expanded `berkshire_calc.py` unit tests from 14 to 15 comprehensive test methods covering all v1.2.0 fixes and edge cases.
- Regenerated `examples/acme-widget-co/README.md` with fresh v1.2.0 JSON outputs explicitly contrasting unfunded vs. `--incremental-roiic 0.15` valuations (showing how realistic growth funding reverses Acme's margin of safety cushion and flips the buyback verdict).
- Updated `README.md` to state **Python 3.10+** and clarify standalone copy-only vs. full-clone paths (including `adapters/cursor-rules.mdc`).
- Hardened `.github/workflows/ci.yml`: pinned `actions/checkout` and `actions/setup-python` by full commit SHA, added Python `["3.10", "3.12"]` matrix, made PDF scan case-insensitive while excluding `.git`, verified `catalog.json` count against both `README.md` and `letters-index/catalog.md`, and validated JSON blocks in `examples/acme-widget-co/README.md` with `allow_nan=False`.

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
- Fixed the broken 2023 letter link in `letters-index/evolution-log.md` (`2023.html` -> `2023ltr.pdf`); verified 56 unique URLs in `catalog.json` (57 across the repository) return HTTP 200 after `case-studies/` moved to a private repository.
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
