# Contributing

Thank you for helping keep this analytical framework accurate, disciplined, and cleanly maintained.

## Running Tests & Checks Locally

All scripts use only the Python standard library (Python 3.12 recommended). Before opening a pull request, run the same checks executed by `.github/workflows/ci.yml`:

```bash
# 1. Calculator unit tests
python3 skills/berkshire-letters-analysis/scripts/berkshire_calc.py --self-test

# 2. Verify no PDFs, strict catalog.json validity, unique URLs, and valid relative Markdown links
python3 - <<'PY'
import json, pathlib, re, sys
root = pathlib.Path(".")
pdfs = [str(p) for p in root.rglob("*.pdf") if ".git" not in p.parts]
assert not pdfs, f"Found PDFs: {pdfs}"
catalog = json.loads((root / "letters-index/catalog.json").read_text(encoding="utf-8"), parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))
json.dumps(catalog, allow_nan=False)
docs = catalog["documents"]
assert len(docs) == catalog["total_documents"]
for field in ("source_url", "resolved_url"):
    urls = [d[field] for d in docs]
    assert all(urls) and len(urls) == len(set(urls)), f"Invalid/duplicate {field}"
link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
for md in root.rglob("*.md"):
    if ".git" in md.parts:
        continue
    text = re.sub(r"```.*?```", "", md.read_text(encoding="utf-8"), flags=re.S)
    for m in link_re.finditer(text):
        t = m.group(1).strip()
        if t.startswith(("http://", "https://", "mailto:", "#")):
            continue
        p = t.split("#", 1)[0]
        if p:
            assert (md.parent / p).resolve().exists(), f"Broken link in {md}: {t}"
print("All local checks passed.")
PY
```

## Annual Letter Update Workflow

Berkshire Hathaway publishes its annual shareholder letter once per year (typically in late February). No automated sync is configured. When adding a new letter:

1. Append the new document entry to `letters-index/catalog.json`, updating `total_documents`, `coverage`, and `last_checked`.
2. Add the corresponding row and updated summary counts to `letters-index/catalog.md` and `README.md`.
3. Synthesize key themes and any policy shifts in the relevant brief under `letters-index/notes/` and in `letters-index/evolution-log.md`.
4. Record the change in `CHANGELOG.md`.
5. Run the local checks above before submitting a pull request.

## Strict Copyright & Data Hygiene

- **No PDFs or full-text letters:** Never commit `*.pdf` files or reproduced shareholder letters. Link directly to the public originals on `berkshirehathaway.com`.
- **No multi-sentence verbatim passages:** Write original analytical syntheses; keep any attributed phrases short (under 20 words).
- **No real-company case studies in this public repo:** Keep proprietary or real-company valuation memos in a separate private repository. Public examples must use clearly fictional companies and invented numbers (see `examples/acme-widget-co/`).
