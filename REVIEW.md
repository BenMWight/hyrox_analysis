# Security review: hyrox_analysis (fork of imterence/hyrox_analysis)

Reviewed 2026-12-08 at upstream commit `6d5c59e` (the only commit: "initial commit", Sep 2025, one author).

**Verdict: no sign of poisoning, prompt injection or malicious code.** It is safe to read and to use the CSV as data. The issues below are about hygiene and analysis quality, not attacks.

## What was checked

| Check | Result |
|---|---|
| `hyrox_scraper.py`, `hyrox_analysis.py` read line by line | Clean. Only network target is `results.hyrox.com`. No `eval`/`exec`, `subprocess`, `os.system`, sockets, `pickle`, base64, env or credential access, file writes outside its own CSV/PNG output |
| `__pycache__/hyrox_scraper.cpython-313.pyc` (compiled code can hide a different program from its `.py`) | Loaded with `marshal` (no execution) and compared every name and constant with a fresh compile of the source: **identical** |
| `requirements.txt` for typosquatted packages | All real, well-known names: requests, beautifulsoup4, pandas, lxml, matplotlib, seaborn, numpy, scipy (minimums only, not pinned) |
| Hidden Unicode (zero-width, bidi overrides, tag characters) in all text files | None. Only en dashes, emoji in print statements, and accented letters in athlete names |
| HTML comments or hidden text in the Markdown | None |
| CSV: prompt-injection text, URLs, script tags | None. The only "Claude" hits are athletes' real names (Jean-Claude etc.) |
| CSV: spreadsheet formula injection (cells starting `=`, `+`, `@`) | None |
| CSV: structure | Every row has the same 26 columns; no overlong fields; `athlete_url` is always a relative `?content=detail...` link |
| CSV: integrity (poisoned data tends to break internal arithmetic) | Splits sum to the total within 20 s for 97.8% of rows (a steady ~8 s gap from per-split rounding). The large outliers are all Berlin 2024, where Roxzone times run about 11.5 min: a venue quirk, not tampering. Ranks increase with total time throughout |
| PNG images: metadata or data appended after the image | Only the standard Matplotlib "Software" tag; nothing after the end marker |
| Git history, branches, tags, `.github/` workflows | One commit, one branch, no tags, no workflows |

## MITRE ATLAS mapping

Techniques this kind of repo could carry, and what was found. Check IDs against <https://atlas.mitre.org> before quoting them.

| ATLAS technique | How it would show up here | Finding |
|---|---|---|
| AML.T0010 ML Supply Chain Compromise | Malicious dependency, or tampered code or artifact in the repo | Not found: dependencies are real, and the `.pyc` matches the source |
| AML.T0019 Publish Poisoned Datasets / AML.T0020 Poison Training Data | Fabricated or skewed rows meant to mislead whoever trains on or analyses the CSV | Not found: the rows are internally consistent and match how Hyrox results really look. The sample is still biased (see below), which is a quality problem, not an attack |
| AML.T0051 LLM Prompt Injection (indirect) | Instructions hidden in README, Markdown, CSV cells or image metadata that an AI agent reading the repo would obey | Not found |
| AML.T0011 User Execution | The repo gets you to run code (`pip install`, `python hyrox_scraper.py`) | Low risk because the code is clean, but see "Running it" below |

## Non-security findings

1. **The analysis conclusions are unreliable.** `Top3_AG` is a 0/1 flag; correlating it with station times gives r ≈ 0.04 (meaningless), and `ANALYSIS_SUMMARY.md` ranks stations on that.
2. **Sample bias:** it is men's Open only, season 8 (2023/24), and the scraper stopped at the fast end (finish times 51–73 min). Typical finishers are not in it.
3. **195 duplicate athlete+event rows** (overlapping pages while scraping). Remove them before analysing.
4. **Scraper etiquette:** it sends a fake Chrome User-Agent, and requests each athlete's detail page with no delay (it only sleeps between list pages). A full 500-page run makes about 12,500 rapid requests. Check results.hyrox.com's terms before running it.
5. **No licence:** under GitHub's terms you may view and fork it, but you have no right to reuse the code elsewhere. The data is real people's public race results (name, nationality, age group). Fine for private analysis; think twice before republishing.
6. Small bugs: the README mentions `test_hyrox_scraper.py`, which does not exist; the summary lists images that are not in the repo; `load_data` prints an entire boolean Series instead of a count; the `.pyc` should not be committed.

## How to review it yourself

Work from `C:\Temp\Code-Github\hyrox_analysis`.

1. **Don't run anything yet.** Read first.
2. **History:** `git log --stat` and `git remote -v` (`origin` is your fork, `upstream` is the original). Later, `git fetch upstream && git diff master upstream/master` shows anything the author changed after this review.
3. **Code:** read both `.py` files. Search for the risky calls:
   `git grep -nE "eval|exec|subprocess|os\.system|socket|pickle|base64|marshal|requests\.(get|post)|open\("`
   Every network call should go to `results.hyrox.com`; every file write should be its own CSV or PNG.
4. **Compiled files:** any `.pyc`, `.so`, `.whl` or notebook output can hide code. Delete them (`git rm -r __pycache__`) or compare them with the source as done above.
5. **Dependencies:** check each name in `requirements.txt` on pypi.org (right spelling, real project, plenty of downloads).
6. **Hidden prompt injection:** in VS Code, turn on *Editor: Render Control Characters*, and leave *Unicode Highlight* on so invisible or lookalike characters are highlighted. View Markdown as raw text, not the preview, so comments show. For the CSV, scan for long or odd cells, URLs and words like "ignore", "instruction", "system".
7. **Data sanity:** for a results file, check the parts add up to the total and the ranks follow the times. Fabricated data rarely survives that.
8. **Running it:** use a virtual environment, never your global Python:
   `python -m venv .venv && .venv\Scripts\activate && pip install -r requirements.txt`
   `hyrox_analysis.py` only reads the CSV and writes PNGs, so it is fine to run. Run `hyrox_scraper.py` only if you want fresh data, and lower `MAX_PAGES` first.
