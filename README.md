# Berkshire Shareholder Letters Analysis

[![CI](https://github.com/vinaya-pm/berkshire-shareholder-letters-analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/vinaya-pm/berkshire-shareholder-letters-analysis/actions/workflows/ci.yml)

Portable, source-grounded AI agent skill, letter catalog, evolution tracker, Python calculator, and drop-in prompt adapters built from 50 Berkshire Hathaway Inc. primary shareholder communications spanning 1977–2025.

- **Documents indexed:** 50 primary documents (48 annual letters by Warren E. Buffett for 1977–2024, 1 news-release message by Warren E. Buffett dated November 10, 2025, and 1 annual letter by Gregory E. Abel for 2025)
- **Extraction coverage:** 50 of 50 documents extracted and verified in full (21 direct HTML letters, 6 HTML wrapper pages resolved to PDFs for 1998–2003, and 23 direct PDFs; 579 total PDF pages and 624,989 total words)
- **Latest letter indexed:** 2025 Annual Shareholder Letter by Gregory E. Abel (dated February 28, 2026)
- **License:** MIT (framework, synthesized notes, scripts, and adapters only; no PDFs or full-text letters redistributed)

## Repository Map

```text
berkshire-shareholder-letters-analysis/
├── README.md
├── LICENSE                                  # MIT License (2026, Vinaya Sathyanarayana)
├── CHANGELOG.md
├── CONTRIBUTING.md                          # Local checks, annual-update workflow, copyright hygiene
├── .gitignore                               # Guards against committing *.pdf or scratch files
├── .github/
│   └── workflows/
│       └── ci.yml                           # Unit tests, catalog integrity, link & PDF checks
├── examples/
│   └── acme-widget-co/
│       └── README.md                        # Fictional worked example with real calculator outputs
├── skills/
│   └── berkshire-letters-analysis/
│       ├── SKILL.md                         # Open agent-skill orchestrator (7-step workflow)
│       ├── references/                      # 7 deep, source-cited analytical modules
│       │   ├── 01-owner-earnings-and-intrinsic-value.md
│       │   ├── 02-capital-allocation-and-buybacks.md
│       │   ├── 03-economic-castles-and-moats.md
│       │   ├── 04-insurance-float-and-regulated-assets.md
│       │   ├── 05-accounting-hygiene-and-mistakes.md
│       │   ├── 06-governance-incentives-and-culture.md
│       │   └── 07-india-and-global-adaptations.md
│       ├── templates/
│       │   ├── company-analysis-template.md
│       │   └── berkshire-checklist-and-red-flags.md
│       └── scripts/
│           └── berkshire_calc.py            # Stdlib-only CLI & module (+ unit tests)
├── adapters/
│   ├── system-prompt.md                     # ChatGPT Custom GPT, Gemini Gem, Perplexity Project
│   ├── claude-project-instructions.md       # Claude Projects setup + custom instructions
│   └── cursor-rules.mdc                     # Drop into .cursor/rules/berkshire-letters-analysis.mdc
└── letters-index/
    ├── catalog.json                         # Machine-readable 50-document index (schema v1.0.0)
    ├── catalog.md                           # Human-readable stats & full 50-document table
    ├── evolution-log.md                     # Tracker of where Berkshire's thinking changed (1977–2025)
    └── notes/                               # Original synthesized briefs grouped by era
        ├── 1977-1985-early-compounding.md
        ├── 1986-1998-owner-earnings-and-moats.md
        ├── 1999-2009-bubble-gfc-and-capital-allocation.md
        ├── 2010-2020-industrial-base-and-buybacks.md
        └── 2021-2025-transition-and-abel.md
```

## Quick Start Across AI Tools

### Perplexity Computer / Open Agent Skills (`SKILL.md`)
Copy `skills/berkshire-letters-analysis/` into your skills folder, or import `SKILL.md` plus `references/`, `templates/`, and `scripts/` directly into your workspace skill library. Note that relative links to `../../letters-index/` are optional for standalone copies; clone the full repository if you want `catalog.md`, `catalog.json`, `evolution-log.md`, and the era briefs available locally.

### Claude Code / OpenAI Codex
```bash
git clone https://github.com/vinaya-pm/berkshire-shareholder-letters-analysis.git
cp -r berkshire-shareholder-letters-analysis/skills/berkshire-letters-analysis ~/.claude/skills/
# For Codex or repo-local usage, copy into .codex/skills/ or .agents/skills/
```
(Standalone copy-only installs do not include `../../letters-index/`; keep the cloned repo if you want the local index and evolution log.)

### Cursor
```bash
mkdir -p .cursor/rules
cp berkshire-shareholder-letters-analysis/adapters/cursor-rules.mdc .cursor/rules/berkshire-letters-analysis.mdc
```
Note: `adapters/cursor-rules.mdc` references `skills/berkshire-letters-analysis/scripts/berkshire_calc.py`; adjust that path if you drop the rule into a different repository without copying `skills/` and `letters-index/`.

### Claude Projects
Follow [`adapters/claude-project-instructions.md`](adapters/claude-project-instructions.md): upload `SKILL.md`, all 7 files in `references/`, `letters-index/evolution-log.md`, and both templates into Project Knowledge, then paste the instructions block.

### ChatGPT Custom GPT / Gemini Gems / Perplexity Projects
Paste the prompt block inside [`adapters/system-prompt.md`](adapters/system-prompt.md) directly into custom instructions.

## Analytical Calculator (`berkshire_calc.py`)

Zero external dependencies (**Python 3.10+**, standard library only). Verify locally with:

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py --self-test
```

Subcommands: `owner-earnings`, `retained-dollar-test`, `float-cost`, `look-through-earnings`, `buyback-hurdle`, and `intrinsic-value-range` (defaults to `--cashflow-basis equity` for post-interest owner earnings so debt is never double-counted; use `--cashflow-basis enterprise` for pre-interest unlevered cash flows, and pass `--incremental-roiic` or `--reinvestment-rate` whenever growth requires incremental capital). See [`examples/acme-widget-co/README.md`](examples/acme-widget-co/README.md) for a fictional worked walkthrough with sample JSON outputs showing the unfunded vs. funded growth effect.

Example (computing owner earnings from reported earnings, depreciation, non-cash charges, maintenance capex, and incremental working capital):

```bash
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py owner-earnings \
  --reported-earnings 1000 --depreciation 220 --other-non-cash 30 \
  --maintenance-capex 260 --incremental-working-capital 40
```

## Letter Index, Evolution Log & Annual Cadence

Explore all 50 documents in [`letters-index/catalog.md`](letters-index/catalog.md) (human-readable) or [`letters-index/catalog.json`](letters-index/catalog.json) (machine-readable schema v1.0.0), and review how key principles evolved across nearly five decades in [`letters-index/evolution-log.md`](letters-index/evolution-log.md).

No automated update workflow is configured because Berkshire Hathaway publishes its annual shareholder letter once per year. New annual letters can be appended manually to `letters-index/catalog.json`, `letters-index/catalog.md`, and the relevant era note.

## Copyright Notice

No PDFs or full-text shareholder letters from Berkshire Hathaway Inc. are stored or redistributed in this repository. All briefs in `letters-index/notes/` and modules in `references/` are original analytical syntheses with sparse, short attributed phrases (under 20 words) linking directly to the publicly hosted originals on [berkshirehathaway.com](https://www.berkshirehathaway.com/letters/letters.html).

## Disclaimer

This repository is an independent educational and analytical project. It is NOT affiliated with, sponsored by, or endorsed by Berkshire Hathaway Inc., Warren E. Buffett, or Gregory E. Abel. Nothing in this repository constitutes financial, investment, tax, or legal advice, nor a recommendation to buy, sell, or hold any security.
