# Save Firecrawl Results as Markdown Files

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Save each Firecrawl search result as a markdown file in `knowledge/raw/`, named by slugified title.

**Architecture:** Add `import re` and a slugify helper, then after the existing print loop, create the output directory and write each result's markdown content to a `.md` file. Overwrite on re-run.

**Tech Stack:** Python stdlib only (`re`, `pathlib`)

---

### Task 1: Add markdown-saving logic to scape-pipeline.py

**Files:**
- Modify: `scape-pipeline.py:1-51`

- [ ] **Step 1: Add `import re` to the imports**

Add `re` to the existing imports at the top of `scape-pipeline.py`:

```python
import re
```

- [ ] **Step 2: Add slugify helper and file-saving logic after the print loop**

Append the following after line 51 (end of the `for r in results` print loop):

```python
# --- Step 02: Save results as markdown files ---

def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    return re.sub(r"[\s_]+", "-", text).strip("-")

out_dir = Path(__file__).resolve().parent / "knowledge" / "raw"
out_dir.mkdir(parents=True, exist_ok=True)

saved = 0
for r in results:
    markdown = r.get("markdown") or ""
    if not markdown:
        continue
    filename = slugify(r.get("title") or "untitled") + ".md"
    (out_dir / filename).write_text(markdown, encoding="utf-8")
    saved += 1

print(f"Saved {saved} markdown files to {out_dir}")
```

- [ ] **Step 3: Add `knowledge/` to `.gitignore`**

Append to `.gitignore`:

```
knowledge/
```

This keeps scraped content out of version control.

- [ ] **Step 4: Run the script to verify**

Run: `python scape-pipeline.py`

Expected: The script prints `Saved N markdown files to .../knowledge/raw/` and `.md` files appear in `knowledge/raw/` with slugified-title filenames.

- [ ] **Step 5: Verify file contents**

Run: `ls knowledge/raw/`

Expected: Files like `chipotle-q1-2026-earnings.md` with markdown content inside.

- [ ] **Step 6: Commit**

```bash
git add scape-pipeline.py .gitignore
git commit -m "feat: save Firecrawl results as markdown files in knowledge/raw/"
```
