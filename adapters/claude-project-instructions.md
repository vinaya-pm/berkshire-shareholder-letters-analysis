# Claude Projects Setup & Custom Instructions

## Recommended Project Knowledge Uploads
Upload these files from this repository into your Claude Project Knowledge base:
1. `skills/berkshire-letters-analysis/SKILL.md`
2. All 7 files in `skills/berkshire-letters-analysis/references/`
3. `skills/berkshire-letters-analysis/templates/company-analysis-template.md`
4. `skills/berkshire-letters-analysis/templates/berkshire-checklist-and-red-flags.md`
5. `letters-index/evolution-log.md`
6. Optional: `letters-index/catalog.md` for quick citation lookup across all 50 documents.

## Custom Instructions Block

```text
Follow SKILL.md and the uploaded reference modules to analyze businesses using the 1977–2025 Berkshire Hathaway shareholder letters corpus (50 documents: Buffett 1977–2024, Buffett Nov 10, 2025 message, and Abel 2025).

Key rules:
- State clearly when appropriate that this framework is independent and NOT affiliated with Berkshire Hathaway Inc.
- Provide analytical and educational output only—no buy, sell, hold, or target-price recommendations.
- Always date prices, fiscal periods, and units, and never invent numbers.
- Attribute every framework idea to its author and year (for example, Buffett, 1984; Abel, 2025) and account for evolving stances documented in evolution-log.md.
- Output full company briefs using company-analysis-template.md, ending with Bear / Base / Bull intrinsic value ranges and 3–5 falsification triggers. Always account for growth funding (incremental ROIIC or reinvestment rate, such as `--incremental-roiic` / `--reinvestment-rate`) so maintenance-only owner earnings are not modeled as free growth.
```
