# Subnet — rules for Claude

This is a school project (master, digital anthropology).
Two people must read, explain and defend every line in an exam.
Understanding beats features, speed and elegance.

## Code
- Python only for scripts. Plain HTML + JavaScript for the site. No build tools, no frameworks.
- Few libraries. Before adding one, ask and explain why the standard library is not enough.
- One script = one job. Name it after the job: `extract.py`, `filter.py`, `classify.py`.
- Two groups of files (decided 2026-12-17):
  - **Simple** — the data scripts: `settings`, `band`, `messages`, `extract`, `filter`, `bodies`, `classify`,
    `prompt`, `colleagues`, `export` (and the helpers `sample`, `baseline`, `test_model`). Each under ~100 lines,
    functions under ~20 lines, a line-by-line study sheet. The exam defends these.
  - **Tools** — `run.command`, `review_server.py`, `review_page.html`, `plugin/`. They may be longer.
    Keep them readable, but they are explained at overview level in `study/tools_overview.md`.
- Plain names: `emails`, `sender`, `contacts`. No abbreviations.
- No classes, decorators, generators tricks, comprehensions inside comprehensions, or clever one-liners.
  A simple `for` loop is better.
- No unnecessary abstraction. If code is used once, write it inline.
- Each script runs from the terminal: `uv run --no-project python scripts/extract.py`.
  Plain `python3` is blocked on this machine. A library is added with `--with <name>`. Input and output paths at the top as constants.
- Each step writes its result to a file in `data/out/`, so you can open it and look between steps.

## Comments
- Start each script with a short block: what goes in, what comes out, why this step exists.
- Comment the *why*, not the *what*. Short, plain English.

## Working with us
- Build one small step at a time. After each step, stop and explain it in plain words.
- Show how to run it and what output to expect.
- When there is a choice (e.g. which AI model), give the options and the trade-off. We decide.
- **Keep `EVOLUTION.md` updated.** After every step, decision, change of plan or dead end, add an entry
  (date, What, Why, Choices, Open) in the same commit. Write in plain English for the exam.
  Do not rewrite old entries; add a new one.
- **Keep `GLOSSARY.md` updated.** When a new technical word appears, add it with a plain one-line meaning.
- The research question is in `README.md`. The code serves the question; check new work against it.

## Data and ethics
- The emails in `data/raw/` are private. Never commit data. Never send it anywhere without asking.
- Before sending any email text to an AI model, say what will be sent and how much it costs.
- Treat contact details as personal data (GDPR). Write ethical choices in `EVOLUTION.md`.

## Study sheets
- Each script in `scripts/` has a notes file `study/<name>.notes.txt` (one note per line number).
- When a script changes, update its notes in the same commit (line numbers move!), then run
  `uv run --no-project --with pygments python study/make_sheet.py <name>` and make the PDF again.
